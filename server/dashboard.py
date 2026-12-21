"""Read only parent-scoped current inventory, never child activity or secrets."""
from contextlib import closing

from server.commands import parent_identity
from server.db import connect
from server.device_auth import now_us
from server.device_names import MAX_DEVICES, directory
from server.devices import presence
from shared.policy import valid_id

MAX_CHILDREN = 100


class Dashboard:
    def __init__(self,enrollment,clock=now_us):
        self.enrollment,self.clock = enrollment,clock

    def active_parent(self, session):
        with closing(connect(self.enrollment.path)) as db:
            return parent_identity(db, session, self.clock()) is not None

    def snapshot(self,session,*,labels=False,device_names=False):
        with closing(connect(self.enrollment.path)) as db:
            db.execute("BEGIN")
            now = self.clock()
            parent = parent_identity(db,session,now)
            if parent is None:
                return 403,None
            children = db.execute("SELECT id FROM child WHERE parent_id=? ORDER BY id LIMIT ?",
                                  (parent,MAX_CHILDREN+1)).fetchall()
            devices = db.execute("""SELECT d.child_id,d.device_id,d.status,d.last_seen,
                    d.policy_version,k.revoked_at,k.expiry
                    FROM device d JOIN child c ON d.child_id=c.id
                    LEFT JOIN device_credential k ON k.device_id=d.device_id
                    WHERE c.parent_id=? ORDER BY d.child_id,d.device_id LIMIT ?""",
                                 (parent,MAX_DEVICES+1)).fetchall()
            if len(children)>MAX_CHILDREN or len(devices)>MAX_DEVICES:
                return 503,None
            code, model = self._view(children,devices,now)
            if code == 200 and labels:
                self._labels(db, parent, model)
            if code == 200 and device_names:
                self._devices(db, parent, model)
            return code, model

    def _devices(self, db, parent, model):
        names, pending, unnamed = directory(db, self.enrollment.fields, parent)
        for child in model["children"]:
            child["pending"] = pending.get(child["child_id"], [])
            for row in child["devices"]:
                device = row["device_id"]
                row["name"] = names[device]
                row["unnamed"] = device in unnamed

    def _labels(self, db, parent, model):
        owned = dict(db.execute("SELECT id,display_alias FROM child WHERE parent_id=?", (parent,)))
        for child in model["children"]:
            ident = child["child_id"]
            try:
                child["alias"] = self.enrollment.fields.open_alias(ident, parent, owned[ident])
            except ValueError:
                # Opaque historical fixture or failed authentication. Display only the scoped ID.
                continue

    def _view(self,children,devices,now):
        result = {child:{"child_id":child,"devices":[]} for child, in children if valid_id(child)}
        if len(result)!=len(children):
            return 503,None
        for child,device,status,seen,version,revoked,expiry in devices:
            if child not in result or not valid_id(device):
                return 503,None
            state = presence(seen,now,status)
            if revoked is not None or expiry is None or expiry<=now:
                state = "revoked" if status=="revoked" or revoked is not None else "offline"
            result[child]["devices"].append({"device_id":device,"presence":state,
                                             "last_seen":seen,"published_version":version})
        return 200,{"children":list(result.values()),"server_time_utc":now}
