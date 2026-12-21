"""Read-only F4 contract for authenticated history; exact existing field types."""
from ipaddress import ip_address

from shared.commands import timestamp,valid_command_id,KINDS
from shared.policy import valid_id,validate_policy
from shared.requests import valid_decision

PAGE_SIZE=10
MAX_PAGE=10000
FIELDS={"audit_id","kind","actor","timestamp","source_ip","target_scope","old_values","new_values"}


def valid_page(page):
    return type(page) is int and 1<=page<=MAX_PAGE


def valid_window(model, page):
    """The next position follows the actual rows returned, including byte-limited pages."""
    rows, target = model["entries"], model["next_page"]
    return (valid_page(page) and valid_page(model["page"]) and model["page"] == page
            and isinstance(rows, list) and len(rows) <= PAGE_SIZE
            and (target is None or (len(rows) > 0 and valid_page(target) and target == page + len(rows))))


def policy_values(old,new,scope):
    validate_policy(new)
    if new["scope"]!=scope:
        return False
    if old is None:
        return new["version"]==1
    validate_policy(old)
    return old["scope"]==scope and new["version"]==old["version"]+1


def request_values(old,new):
    if (not isinstance(old,dict) or set(old)!={"status","kind"} or old["status"]!="pending"
            or old["kind"] not in ("extra_time","mistaken_block")
            or not isinstance(new,dict) or set(new)!={"status","kind","response"}
            or new["kind"]!=old["kind"]):
        return False
    response=new["response"]
    if not isinstance(response,dict) or set(response)!={"decision","expected_version","effect"}:
        return False
    if not valid_decision({k:response[k] for k in ("decision","expected_version")}):
        return False
    effect=response["effect"]
    if response["decision"]=="deny":
        return new["status"]=="denied" and effect is None
    if new["status"]!="granted" or not isinstance(effect,dict):
        return False
    if old["kind"]=="extra_time":
        if set(effect) == {"type", "command_id", "minutes", "prior_ids"}:
            ids, minutes = effect["prior_ids"], effect["minutes"]
            if (type(minutes) is not int or minutes not in (30, 60) or not isinstance(ids, list)
                    or len(ids) != minutes//15-1 or not all(valid_command_id(cid) for cid in ids)
                    or len(set(ids)) != len(ids) or effect["command_id"] in ids):
                return False
        elif set(effect) != {"type", "command_id"}:
            return False
        return (effect["type"]=="add15"
                and valid_command_id(effect["command_id"]) and response["expected_version"] is None)
    return (set(effect)=={"type","version"} and effect["type"]=="policy"
            and timestamp(effect["version"]) and type(response["expected_version"]) is int
            and effect["version"]==response["expected_version"]+1)


def deletion_values(old,new):
    if any(not isinstance(v,dict) or set(v)!={"generation","deleted_through"} for v in (old,new)):
        return False
    before,after=old["deleted_through"],new["deleted_through"]
    return (timestamp(old["generation"]) and timestamp(new["generation"])
            and new["generation"]==old["generation"]+1 and timestamp(after)
            and ((old["generation"]==0 and before is None)
                 or (timestamp(before) and before<=after)))


def valid_entry(row,child,device=None):
    try:
        return _valid_entry(row,child,device)
    except (ValueError,TypeError,KeyError,AttributeError,RecursionError):
        return False


def _valid_entry(row,child,device):
    if not isinstance(row,dict) or set(row)!=FIELDS:
        return False
    scope=row["target_scope"]
    if (not valid_id(row["actor"]) or not timestamp(row["timestamp"])
            or not isinstance(scope,dict) or set(scope)!={"child_id","device_id"}
            or scope["child_id"]!=child or not valid_id(child)
            or (scope["device_id"] is not None and not valid_id(scope["device_id"]))
            or (device is not None and scope["device_id"] not in (None,device))
            or not isinstance(row["source_ip"],str) or str(ip_address(row["source_ip"]))!=row["source_ip"]):
        return False
    ident,kind,old,new=row["audit_id"],row["kind"],row["old_values"],row["new_values"]
    if not isinstance(ident,str):
        return False
    if kind=="profile":
        return (scope["device_id"] is None and ident.startswith("profile:")
                and valid_command_id(ident[8:]) and old is None and new=={"status":"created"})
    if kind=="policy":
        return (scope["device_id"] is not None and ident.startswith("policy-")
                and valid_command_id(ident[7:]) and policy_values(old,new,scope))
    if kind=="command":
        return (scope["device_id"] is not None and valid_command_id(ident)
                and old=={"status":"not_created"} and isinstance(new,dict)
                and set(new)=={"status","kind"} and new["status"]=="queued" and new["kind"] in KINDS)
    if kind=="request":
        return (scope["device_id"] is not None and ident.startswith("request:")
                and valid_command_id(ident[8:]) and request_values(old,new))
    if kind=="deletion":
        return (scope["device_id"] is None and ident.startswith("deletion:")
                and valid_command_id(ident[9:]) and deletion_values(old,new))
    return (kind=="revocation" and scope["device_id"] is not None
            and ident.startswith("revocation:") and valid_command_id(ident[11:])
            and old=={"status":"active"} and new=={"status":"revoked"})
