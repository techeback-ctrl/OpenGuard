"""Narrow parent-approved effects inside the request's existing transaction."""
import uuid

from server.audit_store import append_audit
from server.device_auth import managed_target
from server.parent_policy import draft_value
from shared.domain_categories import matches
from shared.policy_crypto import seal_json
from server.request_views import request_aad

SAFETY=("school.test","emergency.test","ogk-server.test","ogk-status.test")


class DecisionConflict(Exception):
    pass


def change_app(rules,subject,verified=None):
    selected = [r for r in rules if r["name"].casefold()==subject]
    if verified is not None:
        from shared.app_picker import valid_identity
        if (selected or len(rules) >= 256 or not valid_identity(verified)
                or verified["name"].casefold() != subject
                or any(r["sha256"] == verified["sha256"] for r in rules)):
            raise DecisionConflict
        return [*rules, {**verified, "action": "allow"}]
    if len(selected)!=1 or selected[0]["action"]!="block":
        raise DecisionConflict
    hashed = selected[0]["sha256"]
    if sum(r["sha256"]==hashed for r in rules)!=1:
        raise DecisionConflict
    return [{**r,"action":"allow"} if r["sha256"]==hashed else r for r in rules]


def change_domain(rules,subject):
    if any(matches(subject,name) for name in SAFETY):
        raise DecisionConflict
    matching = [r for r in rules if matches(subject, r["domain"], r["include_subdomains"])]
    if not matching and len(rules) < 256:
        return [*rules, {"domain": subject, "include_subdomains": False, "action": "allow"}]
    if len(matching) != 1:
        raise DecisionConflict
    selected = matching[0]
    if selected["action"] != "block" or selected["domain"] != subject or selected["include_subdomains"]:
        raise DecisionConflict
    return [{**r,"action":"allow"} if r is selected else r for r in rules]


def publish_grant(db,editor,row,subject,parent,source,now,version,verified=None):
    child,device=row[1:3]
    old=editor.policies.read_revision(db,device,child,version)
    if old is None or version>=2**63-1:
        raise DecisionConflict
    data={k:old[k] for k in ("quota","schedule","app_rules","domain_rules")}
    if subject["type"]=="app":
        digest = subject.get("sha256")
        if digest:
            if verified is not None:
                raise DecisionConflict
            named = [rule for rule in data["app_rules"] if rule["name"].casefold() == subject["value"]]
            if not named:
                verified = {"name": subject["value"], "sha256": digest}
            elif len(named) != 1 or named[0]["sha256"] != digest:
                raise DecisionConflict
        data["app_rules"]=change_app(data["app_rules"],subject["value"],verified)
    else:
        data["domain_rules"]=change_domain(data["domain_rules"],subject["value"])
    if editor.layers.active(db, parent, child):
        editor.layers.grant(db, parent, child, data, source, now, (device, row[0]))
        return {"type": "policy", "version": version+1}
    new=draft_value(device,child,version+1,data)
    saved=editor.policies.store_revision(db,new)
    new["safety_constraints"]=saved["safety_constraints"]
    editor._audit(db,parent,child,device,now,source,old,new,appeal=row[0])
    if editor.delivery is not None:
        editor.delivery.published(db, device, version+1, now)
    return {"type":"policy","version":version+1}


def time_grant(db, service, device, parent, child, source, now, minutes):
    from shared.commands import local_day

    # Preserve the ordered ADD15 wire protocol and its per-command receipts.
    first = now - (minutes // 15 - 1)
    if minutes not in (15, 30, 60) or local_day(first) != local_day(now):
        raise DecisionConflict
    ids = []
    for issued in range(first, now + 1):
        cid = str(uuid.uuid4())
        code, _ = service.commands.enqueue(db, cid, device, "add15", parent, child, source, issued)
        if code != 202:
            raise DecisionConflict
        ids.append(cid)
    effect = {"type": "add15", "command_id": ids[-1]}
    if minutes != 15:
        effect.update(minutes=minutes, prior_ids=ids[:-1])
    return effect


def grant(db,service,row,subject,parent,source,now,expected,verified=None,minutes=15):
    child,device,kind=row[1:4]
    scope = managed_target(db, parent, device, now, service.enrollment.has_consent)
    if scope is None or scope[0]!=child:
        raise DecisionConflict
    if verified is not None and (not subject or subject["type"] != "app"):
        raise DecisionConflict
    if kind=="extra_time":
        if expected is not None:
            raise DecisionConflict
        return time_grant(db, service, device, parent, child, source, now, minutes)
    if expected is None or scope[1]!=expected:
        raise DecisionConflict
    return publish_grant(db,service.editor,row,subject,parent,source,now,expected,verified)


def audit(db,key,fields,row,parent,source,now,response):
    ident="request:"+row[0]
    old={"status":"pending","kind":row[3]}
    new={"status":"granted" if response["decision"]=="grant" else "denied",
         "kind":row[3],"response":response}
    encrypted=tuple(seal_json(value,key,request_aad(*row[:3],"audit-"+part))
                    for value,part in zip((source,old,new),("ip","old","new")))
    append_audit(db, fields, ident, parent, row[1], row[2], now, encrypted)
