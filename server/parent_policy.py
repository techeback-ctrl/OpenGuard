"""Parent policy editing; transactional ownership, revision and encrypted audit."""
import hmac
import sqlite3
import uuid
from contextlib import closing
from ipaddress import ip_address

from server.audit_store import append_audit
from server.commands import parent_identity
from server.db import connect
from server.nt6_catalog import latest_catalog
from server.policy_changes import changes
from server.device_auth import managed_target
from shared.policy import valid_id,validate_policy
from shared.policy_crypto import seal_json

EDIT = {"quota","schedule","app_rules","domain_rules"}
DRAFT = EDIT | {"expected_version"}


def audit_aad(audit_id,purpose):
    return b"OGK-POLICY-AUDIT-V1:"+audit_id.encode("ascii")+b":"+purpose


def draft_value(device,child,version,data):
    return {"policy_id":str(uuid.uuid4()),"version":version,
            "scope":{"device_id":device,"child_id":child},
            **{k:data[k] for k in EDIT},"safety_constraints":{"nt6_required":True}}


def public_policy(value,device,version):
    return {"device_id":device,"version":version,
            "policy":None if value is None else {k:value[k] for k in EDIT|{"policy_id","safety_constraints"}}}


def validated_base(device, data):
    if not isinstance(data, dict) or set(data) != DRAFT or not valid_id(device):
        raise ValueError("invalid draft fields")
    expected = data["expected_version"]
    if type(expected) is not int or not 0 <= expected < 2**63 - 1:
        raise ValueError("invalid expected revision")
    validate_policy(draft_value(device, "validation", expected + 1, data))
    return expected


class ParentPolicies:
    def __init__(self,policies,enrollment):
        self.policies,self.enrollment = policies,enrollment
        self.delivery = self.signals = None

    def _authorize(self,db,session,device,now):
        parent = parent_identity(db,session,now)
        if not parent or not valid_id(device):
            return None
        row = managed_target(db, parent, device, now, self.enrollment.has_consent)
        return (parent, *row) if row else None

    def can_pick_application(self, session, device):
        with closing(connect(self.policies.path)) as db:
            db.execute("BEGIN")
            return self._authorize(db, session, device, self.policies.clock()) is not None

    def read(self,session,device):
        with closing(connect(self.policies.path)) as db:
            db.execute("BEGIN")
            identity = self._authorize(db,session,device,self.policies.clock())
            if identity is None:
                return 403,None
            _,child,version = identity
            try:
                value = self.policies.read_revision(db,device,child,version)
                model = public_policy(value,device,version)
                if value is None and (catalog := latest_catalog(db)) is not None:
                    model["nt6_catalog"] = catalog
                return 200,model
            except (ValueError,TypeError,KeyError,sqlite3.Error):
                return 503,None

    def write(self,session,csrf,device,data,source):
        if not isinstance(session,str) or not session or len(session)>256 or not session.isascii():
            return 403,None
        if not isinstance(csrf,str) or not csrf.isascii() or not hmac.compare_digest(
                self.enrollment.csrf(session),csrf):
            return 403,None
        try:
            source = str(ip_address(source))
            expected = validated_base(device, data)
        except (ValueError,TypeError,KeyError,RecursionError):
            return 400,None
        try:
            with closing(connect(self.policies.path)) as db:
                db.execute("BEGIN IMMEDIATE")
                now = self.policies.clock()
                identity = self._authorize(db,session,device,now)
                if identity is None:
                    return 403,None
                parent,child,version = identity
                if expected!=version:
                    return 409,None
                return self._write(db,parent,child,device,version,data,source,now)
        except (ValueError,TypeError,KeyError,sqlite3.Error):
            return 503,None

    def preview(self, session, device, data):
        try:
            expected = validated_base(device, data)
        except (ValueError, TypeError, KeyError, RecursionError):
            return 400, None
        code, model = self.read(session, device)
        if code != 200:
            return code, None
        if model["version"] != expected:
            return 409, None
        base = model["policy"]
        value = {**data, "safety_constraints": base["safety_constraints"] if base else {}}
        return 200, {"base": expected, "changes": changes(base, value)}

    def _write(self,db,parent,child,device,version,data,source,now):
        old = self.policies.read_revision(db,device,child,version)
        new = draft_value(device,child,version+1,data)
        saved = self.policies.store_revision(db,new)
        new["safety_constraints"] = saved["safety_constraints"]
        self._audit(db,parent,child,device,now,source,old,new)
        if self.delivery is not None:
            self.delivery.published(db, device, version+1, now)
        db.commit()
        return 201,public_policy(new,device,version+1)

    def _audit(self,db,parent,child,device,now,source,old,new,*,appeal=None):
        ident = "policy-"+str(uuid.uuid4())
        before = None if old is None else {k:old[k] for k in new}
        change = new if appeal is None else {**new, 'approved_appeal': appeal}
        values = (source,before,change)
        encrypted = tuple(seal_json(value,self.policies.storage_key,audit_aad(ident,purpose))
                          for value,purpose in zip(values,(b"ip",b"old",b"new")))
        append_audit(db, self.enrollment.fields, ident, parent, child, device, now, encrypted)
