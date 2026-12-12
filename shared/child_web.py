"""Bounded one-use web handoff contract; no reusable device credential."""
import re
from urllib.parse import urlsplit

TICKET_SECONDS=120
TICKET=re.compile(r"[A-Za-z0-9_-]{43}")
UNAVAILABLE={"status":"unavailable","ticket":None,"expires_in":None,"login_url":None}


def valid_ticket(value):
    return isinstance(value,str) and TICKET.fullmatch(value) is not None


def valid_issue(value):
    return (isinstance(value,dict) and set(value)=={"ticket","expires_in"}
            and valid_ticket(value["ticket"]) and type(value["expires_in"]) is int
            and value["expires_in"]==TICKET_SECONDS)


def valid_view(value):
    if not isinstance(value,dict) or set(value)!=set(UNAVAILABLE):
        return False
    if value["status"]=="unavailable":
        return value==UNAVAILABLE
    if value["status"]!="online" or not valid_issue({k:value[k] for k in ("ticket","expires_in")}):
        return False
    try:
        target=urlsplit(value["login_url"])
        return (target.scheme=="https" and target.hostname in ("localhost","127.0.0.1")
                and target.port is not None and 1<=target.port<=65535
                and target.username is None and target.password is None
                and target.path=="/ui/child/login" and not target.query and not target.fragment)
    except (TypeError,ValueError,AttributeError):
        return False
