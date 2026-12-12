"""Scoped encrypted request rows and honest read-only effect status."""
import hmac

from shared.events import RETENTION_US
from shared.policy import canonical
from shared.policy_crypto import open_json,seal_json

SELECT = """SELECT r.id,r.child_id,r.device_id,r.kind,r.safe_subject,
            r.status,r.response,r.requested_at,r.decided_at,d.policy_version
            FROM child_request r JOIN device d ON d.device_id=r.device_id AND d.child_id=r.child_id"""


def request_aad(ident,child,device,purpose):
    return b"OGK-CHILD-REQUEST-V1\0"+canonical([ident,child,device,purpose])


def row_for(db,ident):
    return db.execute(SELECT+" WHERE r.id=?",(ident,)).fetchone()


def subject_value(row,key):
    return None if row[4] is None else open_json(row[4],key,request_aad(*row[:3],"subject"))


def decision_value(row,key):
    return None if row[6] is None else open_json(row[6],key,request_aad(*row[:3],"response"))


def effect_view(db,response,version,now):
    if response is None or response["effect"] is None:
        return None
    effect = dict(response["effect"])
    if effect["type"]=="policy":
        effect["status"] = "published" if version==effect["version"] else "superseded"
    elif effect["type"]=="add15":
        row = db.execute("SELECT status,expires_at FROM remote_command WHERE command_id=?",
                         (effect["command_id"],)).fetchone()
        effect["status"] = "unavailable" if row is None else (
            "expired" if row[0]=="queued" and row[1]<=now else row[0])
        effect["mode"] = "synthetic"
    return effect


def public_view(db,row,key,now):
    response = decision_value(row,key)
    subject = subject_value(row,key)
    return {"request_id":row[0],"child_id":row[1],"device_id":row[2],"kind":row[3],
            "subject_type":None if subject is None else subject["type"],
            "subject":None if subject is None else subject["value"],
            "status":row[5],"response":None if response is None else response["decision"],
            "requested_at":row[7],"decided_at":row[8],"current_version":row[9],
            "effect":effect_view(db,response,row[9],now)}


def seal_subject(key,data,child):
    if data["kind"]=="extra_time":
        return None
    return seal_json({"type":data["subject_type"],"value":data["subject"]},key,
                     request_aad(data["request_id"],child,data["device_id"],"subject"))


def matches_creation(row,data,child,key):
    subject = subject_value(row,key)
    return (row[1:4]==(child,data["device_id"],data["kind"])
            and subject==(None if data["kind"]=="extra_time" else
                         {"type":data["subject_type"],"value":data["subject"]}))


def recent(db,key,role,identity,now,limit):
    scope = "r.child_id=?" if role=="child" else "r.child_id IN (SELECT id FROM child WHERE parent_id=?)"
    if role=="device":
        scope = "r.device_id=?"
    rows = db.execute(SELECT+" WHERE "+scope+""" AND r.requested_at>? AND r.requested_at<=?
        ORDER BY (r.status='pending') DESC,r.requested_at DESC,r.id LIMIT ?""",
                      (identity,now-RETENTION_US,now,limit+1)).fetchall()
    return [public_view(db,row,key,now) for row in rows[:limit]],len(rows)>limit


def request_key(events):
    return hmac.digest(events.mac,b"OGK-CHILD-REQUEST-ENCRYPTION-V1","sha256")
