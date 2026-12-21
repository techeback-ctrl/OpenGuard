"""Authenticated family and child management, compiled into ordinary device policies."""
from contextlib import closing
from hashlib import sha256
from ipaddress import ip_address
import sqlite3

from fastapi import Request
from starlette.concurrency import run_in_threadpool

from server.auth_ui import valid_session_csrf
from server.commands import parent_identity
from server.db import connect
from server.device_api import read_object
from server.device_names import names_for_parent
from server.enrollment_api import reply
from server.nt6_catalog import latest_catalog
from server.parent_policy import EDIT, validated_base
from server.policy_changes import changes, inheritance_changes
from server.policy_layers import RULES, compose, difference, index, key, legacy, release_overrides
from server.report_ui import safe
from shared.browser_defaults import CHAT_DOMAINS, CHAT_HOSTS, GITHUB_DOMAIN
from shared.domain_categories import CATEGORIES, DEFAULT_BLOCK
from shared.policy import canonical


def defaults():
    return {"allow": [{"domain": domain, "include_subdomains": domain not in CHAT_HOSTS}
                      for domain in [*CHAT_DOMAINS, GITHUB_DOMAIN, *sorted(CHAT_HOSTS)]],
            "categories": {k: k not in DEFAULT_BLOCK for k in sorted(CATEGORIES)}}


def profiles(db, fields, parent):
    names = {}
    for child, sealed in db.execute("SELECT id,display_alias FROM child WHERE parent_id=? ORDER BY rowid", (parent,)):
        try:
            names[child] = fields.open_alias(child, parent, sealed)
        except ValueError:
            names[child] = "Hồ sơ " + str(len(names)+1)
    return names


class Workspace:
    def __init__(self, editor, db, session, target):
        self.editor, self.db, self.layers = editor, db, editor.layers
        self.now = editor.policies.clock()
        self.parent = parent_identity(db, session, self.now)
        if not self.parent:
            raise PermissionError
        fields = editor.enrollment.fields
        self.children = profiles(db, fields, self.parent)
        self.child = None if target == "family" else target.removeprefix("child-")
        if target != key(self.child) or (self.child is not None and self.child not in self.children):
            raise PermissionError
        self.names = names_for_parent(db, fields, self.parent)
        self.family_version, self.base = self.layers.read(db, self.parent)
        self.groups = {}
        for child in self.children:
            if self.child is None or self.child == child:
                self.groups[child] = self.group(child)
        self.version = self.groups[self.child]["version"] if self.child else self.family_version
        self.current = self.groups[self.child]["data"] if self.child else self.base
        versions = [(child, g["version"], g["devices"]) for child, g in self.groups.items()]
        self.stamp = sha256(canonical([self.parent, target, self.family_version, versions])).hexdigest()

    def group(self, child):
        devices = self.layers.devices(self.db, self.parent, child, self.now)
        version, patch = self.layers.read(self.db, self.parent, child)
        data, source = compose(self.base, patch), None
        if data is None:
            data, source = legacy(self.editor, self.db, child, devices)
        return dict(devices=devices, version=version, patch=patch, data=data, source=source)

    def model(self):
        devices = [dict(id=d, name=self.names[d], version=v, child=self.children[c], profile=key(c))
                   for c, g in self.groups.items() for d, v in g["devices"].items()]
        group = self.groups.get(self.child, {})
        return dict(version=self.version, stamp=self.stamp, policy=self.current, family=self.base,
                    target=key(self.child), profiles=[dict(target=key(c), name=n) for c,n in self.children.items()],
                    devices=devices, source=group.get("source"), defaults=defaults(),
                    nt6_catalog=latest_catalog(self.db), overrides=group.get("patch"))

    def prepare(self, data, reset, inherit):
        for group in RULES:
            index(data, group)
        plans = []
        for child, item in self.groups.items():
            patch = item["patch"]
            if self.child:
                if inherit:
                    patch = release_overrides(self.base, data, patch, inherit)
                patch = difference(self.base, data, None if reset else patch)
                effective = compose(self.base, patch)
            else:
                if patch is None and item["data"] and self.base is None:
                    # Carry forward existing settings, never suppress a newly introduced family rule.
                    old = item["data"]
                    patch = difference(data, old)
                    for group in RULES:
                        patch[group] = {k:v for k,v in patch[group].items() if v is not None}
                effective = compose(data, patch)
            plans.append((child, patch, effective))
        return plans

    def save(self, data, plans, source):
        if not self.child:
            self.layers.save(self.db, self.parent, None, data)
        notified = []
        for child, patch, effective in plans:
            group = self.groups[child]
            if self.child or patch != group["patch"]:
                self.layers.save(self.db, self.parent, child, patch)
            self.layers.distribute(self.db, self.parent, child, group["devices"], effective, source, self.now)
            notified.extend(group["devices"])
        return notified

    def submit(self, payload, preview, source):
        if not isinstance(payload, dict):
            return 400, None, []
        fields = payload.copy()
        stamp = fields.pop("stamp", None)
        reset = fields.pop("reset", False)
        if "inherit" in fields and (not self.child or reset or not fields["inherit"]):
            return 400, None, []
        inherit = fields.pop("inherit", None)
        if type(reset) is not bool or reset and (not self.child or self.base is None):
            return 400, None, []
        try:
            version = validated_base("template", fields)
            data = {k:fields[k] for k in EDIT}
            if version != self.version or stamp != self.stamp:
                return 409, None, []
            if reset and data != self.base:
                return 400, None, []
            plans = self.prepare(data, reset, inherit)
        except (ValueError, TypeError, KeyError, RecursionError):
            return 400, None, []
        if preview:
            rows = changes(self.current, data)
            if not self.child and rows:
                for child, patch, effective in plans:
                    if patch and any(patch.values()):
                        count = len(changes(self.groups[child]["data"], effective))
                        rows.append((self.children[child] + " · Giữ thiết lập riêng",
                                     str(len(self.groups[child]["devices"])) + " máy",
                                     f"{count} mục thay đổi"))
            if reset:
                rows.append(("Quy tắc riêng", "Đang tùy chỉnh", "Theo gia đình"))
            elif inherit:
                rows.extend(inheritance_changes(inherit, self.base, self.current))
            if not self.version and self.current and self.groups[self.child]["source"]:
                rows.append(("Phạm vi", "Từng máy", "Tất cả máy của trẻ"))
            return 200, dict(base=self.version, changes=rows), []
        return 201, None, self.save(data, plans, str(ip_address(source)))


def transaction(editor, session, target, payload=None, source=None, preview=False):
    try:
        with closing(connect(editor.policies.path)) as db:
            db.execute("BEGIN IMMEDIATE" if source and not preview else "BEGIN")
            workspace = Workspace(editor, db, session, target)
            if source is None:
                return 200, workspace.model()
            code, result, devices = workspace.submit(payload, preview, source)
            if code == 201:
                result = Workspace(editor, db, session, target).model()
                db.commit()
                for device in devices:
                    editor.signals.publish(device)
            return code, result
    except PermissionError:
        return 403, None
    except (ValueError, TypeError, KeyError, sqlite3.Error, RecursionError):
        return 503, None


def register_layers(app, editor):
    @app.get("/parent/policies/{target}")
    async def read(request: Request, target: str):
        if not safe(request):
            return reply(status=403)
        code, model = await run_in_threadpool(transaction, editor, request.cookies.get("session"), target)
        return reply(model, code)

    @app.post("/parent/policies/{target}")
    @app.post("/parent/policies/{target}/preview")
    async def write(request: Request, target: str):
        session = request.cookies.get("session")
        tokens = request.headers.getlist("x-csrf-token")
        if (not safe(request) or not request.client or len(tokens) != 1
                or not valid_session_csrf(editor.enrollment, session, tokens[0])):
            return reply(status=403)
        data = await read_object(request, limit=121000)
        code, result = await run_in_threadpool(transaction, editor, session, target, data,
                                              request.client.host, request.url.path.endswith("/preview"))
        return reply(result, code)
