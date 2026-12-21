"""Parent templates and child exceptions. Devices receive ordinary signed revisions."""
import uuid
from contextlib import closing

from server.db import connect
from server.device_auth import managed_target
from shared.policy import canonical, validate_policy
from shared.policy_crypto import open_json, seal_json

EDIT = {"quota","schedule","app_rules","domain_rules"}


def draft_value(device,child,version,data):
    return {"policy_id":str(uuid.uuid4()),"version":version,
            "scope":{"device_id":device,"child_id":child},
            **{k:data[k] for k in EDIT},"safety_constraints":{"nt6_required":True}}


TABLE = """CREATE TABLE IF NOT EXISTS policy_layer (
    parent_id TEXT NOT NULL REFERENCES parent(id) ON DELETE CASCADE,
    scope TEXT NOT NULL,
    child_id TEXT REFERENCES child(id) ON DELETE CASCADE,
    revision INTEGER NOT NULL CHECK(revision>0),
    sealed BLOB NOT NULL CHECK(length(sealed)>=29),
    PRIMARY KEY(parent_id,scope),
    CHECK((child_id IS NULL AND scope='family') OR (child_id IS NOT NULL AND scope='child-'||child_id))
) STRICT"""
RULES = {"app_rules": "sha256", "domain_rules": "domain"}


def key(child):
    return "child-" + child if child else "family"


def index(data, group):
    rows = (data or {}).get(group, [])
    mapping = {rule[RULES[group]]: rule for rule in rows}
    if len(mapping) != len(rows):
        raise ValueError("duplicate policy rule")
    return mapping


def difference(base, data, previous=None):
    """Remember explicit removals. An unchanged exception survives a coincident family edit."""
    old = previous or {}
    parent = base or {"quota": {}, "schedule": "1"*336}
    result = {"quota": {}, "slots": {}}
    for name, value in data["quota"].items():
        if value != parent["quota"].get(name) or old.get("quota", {}).get(name) == value:
            result["quota"][name] = value
    for slot, bit in enumerate(data["schedule"]):
        if bit != parent["schedule"][slot] or old.get("slots", {}).get(str(slot)) == bit:
            result["slots"][str(slot)] = bit
    for group in RULES:
        family, chosen = index(base, group), index(data, group)
        prior = old.get(group, {})
        result[group] = {k: chosen.get(k) for k in dict.fromkeys([*family, *chosen, *prior])
                         if family.get(k) != chosen.get(k) or (k in prior and prior[k] == chosen.get(k))}
    return result


def release_overrides(base, data, previous, inherit):
    """Drop only saved exceptions whose submitted value matches the family, including absences."""
    if not base or not previous or not isinstance(inherit, dict) or not inherit:
        raise ValueError("missing family or exceptions")
    changed = difference(base, data)
    retained = {group: entries.copy() for group, entries in previous.items()}
    for group, keys in inherit.items():
        if group not in changed or not isinstance(keys, list) or not keys:
            raise ValueError("invalid inheritance group")
        for item in keys:
            if not isinstance(item, str) or item not in retained[group] or item in changed[group]:
                raise ValueError("unknown, duplicate or inconsistent exception")
            del retained[group][item]
    return retained


def compose(base, patch):
    if patch is None:
        return base
    parent = base or {"quota": {}, "schedule": "1"*336}
    data = {"quota": {**parent["quota"], **patch["quota"]},
            "schedule": "".join(patch["slots"].get(str(i), bit) for i, bit in enumerate(parent["schedule"]))}
    for group in RULES:
        merged = {**index(base, group), **patch[group]}
        data[group] = [rule for rule in merged.values() if rule is not None]
    validate_policy(draft_value("validation", "child", 1, data))
    return data


def legacy(editor, db, child, devices):
    # Device-local counters are not comparable. SQLite serializes inserts across all devices.
    rows = db.execute("""SELECT v.device_id,v.version FROM policy_version v JOIN device d
        ON d.device_id=v.device_id AND d.policy_version=v.version
        WHERE v.child_id=? AND d.status='active' ORDER BY v.rowid DESC""", (child,))
    for device, version in rows:
        if device in devices:
            data = editor.policies.read_revision(db, device, child, version)
            return {k: data[k] for k in EDIT}, device
    return None, None


class Layers:
    def __init__(self, editor):
        self.editor = editor
        self.storage = editor.policies.storage_key
        with closing(connect(editor.policies.path)) as db:
            db.execute(TABLE)

    def read(self, db, parent, child=None):
        row = db.execute("SELECT revision,sealed FROM policy_layer WHERE parent_id=? AND scope=?",
                         (parent, key(child))).fetchone()
        if row is None:
            return 0, None
        aad = canonical(["policy-layer-v1", parent, key(child), row[0]])
        return row[0], open_json(row[1], self.storage, aad)

    def save(self, db, parent, child, value):
        version = self.read(db, parent, child)[0]+1
        aad = canonical(["policy-layer-v1", parent, key(child), version])
        db.execute("""INSERT INTO policy_layer VALUES (?,?,?,?,?)
            ON CONFLICT(parent_id,scope) DO UPDATE SET revision=excluded.revision,sealed=excluded.sealed""",
                   (parent, key(child), child, version, seal_json(value, self.storage, aad)))

    def active(self, db, parent, child):
        return db.execute("SELECT 1 FROM policy_layer WHERE parent_id=? AND scope IN (?,?)",
                          (parent, "family", key(child))).fetchone() is not None

    def devices(self, db, parent, child, now):
        rows = db.execute("""SELECT d.device_id,d.policy_version FROM device d JOIN child c ON c.id=d.child_id
            WHERE c.parent_id=? AND c.id=? AND d.status='active' ORDER BY d.device_id""", (parent, child))
        consent = self.editor.enrollment.has_consent
        return {d: v for d, v in rows if managed_target(db, parent, d, now, consent) == (child, v)}

    def distribute(self, db, parent, child, devices, data, source, now, appeal=None):
        for device, version in devices.items():
            old = self.editor.policies.read_revision(db, device, child, version)
            new = draft_value(device, child, version+1, data)
            saved = self.editor.policies.store_revision(db, new)
            new["safety_constraints"] = saved["safety_constraints"]
            self.editor._audit(db, parent, child, device, now, source, old, new,
                               appeal=appeal[1] if appeal and device == appeal[0] else None)
            if self.editor.delivery:
                self.editor.delivery.published(db, device, version+1, now)

    def enroll(self, db, parent, child, device, now):
        _, base = self.read(db, parent)
        _, patch = self.read(db, parent, child)
        data = compose(base, patch)
        if data is not None:
            if not self.editor.enrollment.has_consent(db, device, child, now):
                raise ValueError("missing consent")
            self.editor.policies.store_revision(db, draft_value(device, child, 1, data))
            self.editor.delivery.published(db, device, 1, now)

    def grant(self, db, parent, child, data, source, now, appeal):
        _, base = self.read(db, parent)
        _, patch = self.read(db, parent, child)
        updated = difference(base, data, patch)
        self.save(db, parent, child, updated)
        devices = self.devices(db, parent, child, now)
        self.distribute(db, parent, child, devices, compose(base, updated), source, now, appeal)
