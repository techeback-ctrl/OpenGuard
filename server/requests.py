"""Child request state machine using existing encrypted schema and atomic effects."""
import sqlite3
from contextlib import closing
from ipaddress import ip_address

from server.auth_ui import valid_session_csrf
from server.commands import parent_identity
from server.device_auth import lookup_device,now_us
from server.child_web_state import child_identity
from server.request_effects import DecisionConflict,audit,grant
from server.request_activity import record_transition
from server.device_names import names_for_child, names_for_parent
from server.request_views import (decision_value,matches_creation,public_view,recent,
                                  request_aad,request_key,row_for,seal_subject,subject_value)
from shared.commands import valid_command_id
from shared.events import RETENTION_US
from shared.policy_crypto import seal_json
from shared.requests import MAX_LIST,MAX_PENDING,valid_create,valid_decision,valid_page


def active_child_device(db,child,device,now):
    return db.execute("""SELECT d.device_id FROM device d JOIN device_credential k
        ON k.device_id=d.device_id WHERE d.device_id=? AND d.child_id=?
        AND d.status='active' AND k.revoked_at IS NULL AND k.expiry>?""",(device,child,now)).fetchone()


def devices_for_child(db,child,now):
    return [row[0] for row in db.execute("""SELECT d.device_id FROM device d JOIN device_credential k
        ON k.device_id=d.device_id WHERE d.child_id=? AND d.status='active'
        AND k.revoked_at IS NULL AND k.expiry>? ORDER BY d.device_id LIMIT ?""",(child,now,MAX_LIST))]


def owned_request(db,row,parent,now):
    return (row is not None and now-RETENTION_US<row[7]<=now and parent is not None
            and db.execute("SELECT 1 FROM child WHERE id=? AND parent_id=?",(row[1],parent)).fetchone())


class Requests:
    def __init__(self,events,enrollment,commands,editor,clock=now_us):
        self.events,self.enrollment,self.commands,self.editor=events,enrollment,commands,editor
        self.key,self.clock=request_key(events),clock
        self.on_created = None

    def create(self,data,*,session=None,csrf=None,token=None,device_auth=False):
        from shared.app_picker import valid_identity
        digest = None
        if device_auth and isinstance(data, dict) and "app_sha256" in data:
            data = data.copy()
            digest = data.pop("app_sha256")
            if data.get("subject_type") != "app" or not valid_identity(dict(name=data.get("subject"), sha256=digest)):
                return 400,None
        if not valid_create(data,self.events.domains):
            return 400,None
        if digest:
            data["app_sha256"] = digest
        if not device_auth and not valid_session_csrf(self.enrollment,session,csrf):
            return 403,None
        try:
            with closing(self.events._connect()) as db:
                db.execute("BEGIN IMMEDIATE")
                now=self.clock()
                if device_auth:
                    identity=lookup_device(db,token,now)
                    if identity is None:
                        return 401,None
                    if identity[0]!=data["device_id"]:
                        return 403,None
                    child=identity[1]
                else:
                    child = child_identity(db, session, now, self.events.consent)
                if child is None or not active_child_device(db,child,data["device_id"],now):
                    return 403,None
                if not self.enrollment.has_consent(db, data["device_id"], child, now):
                    return (401 if device_auth else 403),None
                return self._create(db,data,child,now)
        except (sqlite3.Error,ValueError,TypeError,KeyError):
            return 503,None

    def _create(self,db,data,child,now):
        old=row_for(db,data["request_id"])
        if old is not None:
            if not now-RETENTION_US<old[7]<=now or not matches_creation(old,data,child,self.key):
                return 409,None
            return 200,public_view(db,old,self.key,now)
        if db.execute("SELECT 1 FROM audit_entry WHERE audit_id=?",("request:"+data["request_id"],)).fetchone():
            return 409,None
        count=db.execute("""SELECT count(*) FROM child_request WHERE child_id=?
            AND status='pending' AND requested_at>?""",(child,now-RETENTION_US)).fetchone()[0]
        if count>=MAX_PENDING:
            return 429,None
        subject=seal_subject(self.key,data,child)
        db.execute("INSERT INTO child_request VALUES (?,?,?,?,?,'pending',NULL,?,NULL)",
                   (data["request_id"],child,data["device_id"],data["kind"],subject,now))
        record_transition(self.events,db,data["request_id"],child,data["device_id"],"unlock_request",now)
        row=row_for(db,data["request_id"])
        result=public_view(db,row,self.key,now)
        owner = db.execute("SELECT parent_id FROM child WHERE id=?", (child,)).fetchone()
        db.commit()
        if self.on_created and owner:
            self.on_created(owner[0])
        return 200,result

    def list(self,role,credential,page=1,*,html=False):
        if not valid_page(page):
            return 400,None
        try:
            with closing(self.events._connect()) as db:
                db.execute("BEGIN")
                now=self.clock()
                if role=="device":
                    row = self.events.device_identity(db, credential, now)
                    identity=row[0] if row else None
                elif role == "child":
                    identity = child_identity(db, credential, now, self.events.consent)
                elif role == "parent":
                    identity = parent_identity(db, credential, now)
                else:
                    return 403, None
                if identity is None:
                    return (401 if role=="device" else 403),None
                values,truncated=recent(db,self.key,role,identity,now,MAX_LIST,page,
                                        html_policies=self.editor.policies if html and self.editor else None)
                devices=devices_for_child(db,identity,now) if role=="child" else []
                model={"requests":values,"devices":devices,"truncated":truncated,"page":page,"server_time_utc":now}
                if html and role in ("parent", "child"):
                    names = names_for_parent if role == "parent" else names_for_child
                    model["device_names"] = names(db, self.enrollment.fields, identity)
                if role=="device":
                    model.update(device_id=row[0],child_id=row[1])
                return 200,model
        except (sqlite3.Error,ValueError,TypeError,KeyError):
            return 503,None

    def decide(self,session,csrf,ident,data,source,*,picked=None):
        if not valid_command_id(ident) or not valid_decision(data):
            return 400,None
        if not valid_session_csrf(self.enrollment,session,csrf):
            return 403,None
        try:
            source=str(ip_address(source))
            with closing(self.events._connect()) as db:
                db.execute("BEGIN IMMEDIATE")
                now=self.clock()
                parent=parent_identity(db,session,now)
                row=row_for(db,ident)
                if not owned_request(db,row,parent,now):
                    return 403,None
                if row[5]!="pending":
                    before=decision_value(row,self.key)
                    if (before is None or before["decision"] != data["decision"]
                            or before["expected_version"] != data["expected_version"]
                            or (before["effect"] or {}).get("minutes", 15) != data.get("minutes", 15)):
                        return 409,None
                    return 200,public_view(db,row,self.key,now)
                if picked and picked[0] != row[2]:
                    return 409,None
                return self._decide(db,row,parent,data,source,now,picked)
        except DecisionConflict:
            return 409,None
        except (sqlite3.Error,ValueError,TypeError,KeyError):
            return 503,None

    def _decide(self,db,row,parent,data,source,now,picked):
        effect=None
        if data["decision"]=="grant":
            subject=subject_value(row,self.key)
            effect=grant(db,self,row,subject,parent,source,now,data["expected_version"],
                         picked[1] if picked else None, data.get("minutes", 15))
            record_transition(self.events,db,row[0],row[1],row[2],"override_granted",now,
                              subject["value"] if subject is not None and (subject["type"]=="app"
                              or subject["value"] in self.events.domains) else None)
        response={"decision":data["decision"],"expected_version":data["expected_version"],"effect":effect}
        encrypted=seal_json(response,self.key,request_aad(*row[:3],"response"))
        status="granted" if data["decision"]=="grant" else "denied"
        db.execute("UPDATE child_request SET status=?,response=?,decided_at=? WHERE id=? AND status='pending'",
                   (status,encrypted,now,row[0]))
        stored = subject_value(row, self.key)
        if stored and stored.pop("sha256", None):
            sealed = seal_json(stored, self.key, request_aad(*row[:3], "subject"))
            db.execute("UPDATE child_request SET safe_subject=? WHERE id=?", (sealed, row[0]))
        audit(db,self.key,self.enrollment.fields,row,parent,source,now,response)
        value=public_view(db,row_for(db,row[0]),self.key,now)
        targets = ()
        if effect and effect["type"] == "policy" and self.editor.signals is not None:
            layers = self.editor.layers
            targets = layers.devices(db, parent, row[1], now) if layers.active(db, parent, row[1]) else (row[2],)
        db.commit()
        for target in targets:
            self.editor.signals.publish(target)
        return 200,value
