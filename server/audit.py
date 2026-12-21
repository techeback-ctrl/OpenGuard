"""Fresh, scoped audit reads. Decrypt existing F4 records only after authorization."""
import hmac
import sqlite3
from contextlib import closing

from server.commands import parent_identity,aad as command_aad
from server.deletion import owns_child,aad as deletion_aad
from server.child_web_state import child_identity
from server.device_revocation import revocation_aad, revocation_key
from server.parent_policy import audit_aad
from server.profiles import profile_aad, profile_key
from server.request_views import request_aad,request_key
from shared.commands import valid_command_id
from shared.audit import PAGE_SIZE,valid_entry,valid_page,MAX_PAGE
from shared.events import RETENTION_US
from server.device_names import names_for_child, names_for_parent
from shared.policy import canonical,valid_id
from shared.policy_crypto import open_json

WIRE_LIMIT=120000


class AuditHistory:
    def __init__(self,events,policy_key,command_key,private_fields):
        self.events=events
        self.private_fields = private_fields
        self.keys={"policy":policy_key,"command":command_key,"request":request_key(events),
                   "profile":profile_key(events),
                   "deletion":hmac.digest(events.mac,b"OGK-DELETION-AUDIT-V1","sha256"),
                   "revocation":revocation_key(events)}

    def decode(self,row,*,html=False):
        ident,actor,child,device,ts,ip,old,new=row
        actor = self.private_fields.open_actor(ident, child, device, ts, actor)
        kind,binding=bindings(ident,child,device)
        fields=tuple(open_json(value,self.keys[kind],binding(purpose))
                     for value,purpose in zip((ip,old,new),("ip","old","new")))
        result={"audit_id":ident,"kind":kind,"actor":actor,"timestamp":ts,"source_ip":fields[0],
                "target_scope":{"child_id":child,"device_id":device},
                "old_values":fields[1],"new_values":fields[2]}
        appeal = None
        if kind == "policy" and isinstance(fields[2], dict) and "approved_appeal" in fields[2]:
            appeal = fields[2].pop("approved_appeal")
            if not valid_command_id(appeal) or fields[1] is None:
                raise ValueError("invalid policy approval")
        if not valid_entry(result,child):
            raise ValueError("invalid audit values")
        if html and appeal:
            result["approved_appeal"] = appeal
        return result

    def read(self,role,credential,page,child=None,*,html=False):
        if not valid_page(page) or role=="parent" and not valid_id(child):
            return 400,None
        try:
            with closing(self.events._connect()) as db:
                db.execute("BEGIN")
                now=self.events.clock()
                scope = authorize(db, role, credential, child, now, self.events)
                if scope is None:
                    return (401 if role=="device" else 403),None
                code, model = self._page(db,*scope,page,now,role=="device",html=html and role in ("child","parent"))
                if code == 200 and html and role in ("parent", "child"):
                    model["device_names"] = names_for_child(db, self.private_fields, scope[0])
                return code, model
        except (ValueError,TypeError,KeyError,sqlite3.Error,OverflowError):
            return 503,None

    def policy_history(self, session, device, page):
        if not valid_page(page) or not valid_id(device):
            return 400, None
        try:
            with closing(self.events._connect()) as db:
                db.execute("BEGIN")
                now = self.events.clock()
                parent = parent_identity(db, session, now)
                row = db.execute("""SELECT d.child_id FROM device d JOIN child c ON c.id=d.child_id
                    WHERE d.device_id=? AND c.parent_id=?""", (device, parent)).fetchone()
                if row is None:
                    return 403, None
                code, model = self._page(db, row[0], device, page, now, False, policy_only=True, html=True)
                if code == 200:
                    model["device_names"] = names_for_parent(db, self.private_fields, parent, row[0])
                return code, model
        except (ValueError, TypeError, KeyError, sqlite3.Error, OverflowError):
            return 503, None

    def _page(self,db,child,device,page,now,bounded,*,html=False,policy_only=False):
        rows=db.execute("""SELECT audit_id,actor,child_id,device_id,timestamp,source_ip,old_values,new_values
            FROM audit_entry WHERE child_id=? AND timestamp>? AND timestamp<=?
            AND (? IS NULL OR device_id=? OR device_id IS NULL)
            AND (NOT ? OR (device_id=? AND audit_id LIKE 'policy-%'))
            ORDER BY timestamp DESC,audit_id DESC LIMIT ? OFFSET ?""",
            (child,now-RETENTION_US,now,device,device,policy_only,device,PAGE_SIZE+1,page-1)).fetchall()
        model={"child_id":child,"device_id":device,"page":page,"next_page":None,
               "entries":[],"server_time_utc":now}
        for row in rows[:PAGE_SIZE]:
            entry=self.decode(row,html=html)
            if bounded and len(canonical([*model["entries"],entry]))>WIRE_LIMIT:
                if not model["entries"]:
                    return 413,None
                break
            model["entries"].append(entry)
        count=len(model["entries"])
        if count<len(rows) and page+count<=MAX_PAGE:
            model["next_page"]=page+count
        return 200,model


def bindings(ident,child,device):
    if ident.startswith("profile:"):
        return "profile",lambda part:profile_aad(ident,child,part)
    if ident.startswith("policy-"):
        return "policy",lambda part:audit_aad(ident,part.encode("ascii"))
    if ident.startswith("request:"):
        return "request",lambda part:request_aad(ident[8:],child,device,"audit-"+part)
    if ident.startswith("deletion:"):
        return "deletion",lambda part:deletion_aad(ident[9:],part.encode("ascii"))
    if ident.startswith("revocation:"):
        return "revocation",lambda part:revocation_aad(ident,child,device,part)
    return "command",lambda part:command_aad(ident,part.encode("ascii"))


def authorize(db, role, credential, child, now, events):
    if role=="parent":
        return (child,None) if owns_child(db,parent_identity(db,credential,now),child) else None
    if role=="child":
        own = child_identity(db, credential, now, events.consent)
        return (own,None) if own else None
    if role=="device":
        own = events.device_identity(db, credential, now)
        return (own[1],own[0]) if own else None
    return None
