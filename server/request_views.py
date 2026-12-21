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


def grant_status(db, ident, device, decided_at, now):
    row = db.execute("""SELECT r.status,r.expires_at,o.offered_at
        FROM remote_command r LEFT JOIN command_offer o ON o.command_id=r.command_id
        WHERE r.command_id=? AND r.device_id=? AND r.kind='add15' AND r.issued_at=?
        AND r.issued_at>? AND r.issued_at<=?""",
        (ident, device, decided_at, now-RETENTION_US, now)).fetchone()
    if row is None:
        return "unavailable"
    status, expires, offered = row
    if status == "expired" or (status == "queued" and expires <= now):
        # A delivery may have committed locally before the ACK was lost.
        return "expired" if offered is None else "unavailable"
    if status in ("applied", "rejected") and offered is None:
        return "unavailable"
    return status


def effect_view(db,response,row,now):
    if response is None or response["effect"] is None:
        return None
    effect = dict(response["effect"])
    if effect["type"]=="policy":
        effect["status"] = "published" if row[9]==effect["version"] else "superseded"
    elif effect["type"]=="add15":
        ids = [*effect.pop("prior_ids", []), effect["command_id"]]
        states = {grant_status(db, cid, row[2], row[8]-offset, now)
                  for offset, cid in enumerate(reversed(ids))}
        if len(states) == 1:
            effect["status"] = states.pop()
        elif states == {"queued", "applied"}:
            effect["status"] = "queued"
        else:
            effect["status"] = "unavailable"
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
            "effect":effect_view(db,response,row,now)}


def seal_subject(key,data,child):
    if data["kind"]=="extra_time":
        return None
    subject = {"type": data["subject_type"], "value": data["subject"]}
    if "app_sha256" in data:
        subject["sha256"] = data["app_sha256"]
    return seal_json(subject,key,
                     request_aad(data["request_id"],child,data["device_id"],"subject"))


def matches_creation(row,data,child,key):
    subject = subject_value(row,key)
    if subject and "sha256" in subject:
        digest = subject.pop("sha256")
        if data.get("app_sha256", digest) != digest:
            return False
    elif "app_sha256" in data and row[5] == "pending":
        return False
    return (row[1:4]==(child,data["device_id"],data["kind"])
            and subject==(None if data["kind"]=="extra_time" else
                         {"type":data["subject_type"],"value":data["subject"]}))


def mark_missing_identity(db, key, rows, views, policies):
    # Only enrich scoped HTML. Never expose stored hashes or change the API receipt.
    rules = {}
    for row, view in zip(rows, views):
        if view["status"] != "pending" or view["subject_type"] != "app":
            continue
        if subject_value(row, key).get("sha256"):
            continue
        scope = (view["device_id"], view["child_id"], view["current_version"])
        if scope not in rules:
            policy = policies.read_revision(db, *scope) if scope[2] else None
            rules[scope] = {r["name"].casefold() for r in (policy or {}).get("app_rules", [])}
        if view["subject"].casefold() not in rules[scope]:
            view["needs_resubmission"] = True


def recent(db,key,role,identity,now,limit,page=1,*,html_policies=None):
    scope = "r.child_id=?" if role=="child" else "r.child_id IN (SELECT id FROM child WHERE parent_id=?)"
    if role=="device":
        scope = "r.device_id=?"
    # Decisions change status, not history order; keep page boundaries stable.
    rows = db.execute(SELECT+" WHERE "+scope+""" AND r.requested_at>? AND r.requested_at<=?
        ORDER BY r.requested_at DESC,r.id LIMIT ? OFFSET ?""",
                      (identity,now-RETENTION_US,now,limit+1,(page-1)*limit)).fetchall()
    views = [public_view(db,row,key,now) for row in rows[:limit]]
    if html_policies is not None and role in ("parent", "child"):
        mark_missing_identity(db, key, rows, views, html_policies)
    return views, len(rows)>limit


def request_key(events):
    return hmac.digest(events.mac,b"OGK-CHILD-REQUEST-ENCRYPTION-V1","sha256")
