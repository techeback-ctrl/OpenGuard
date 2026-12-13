"""Core-only read of fresh authorized audit data; no local history cache."""
import http.client
import ssl

from agent.sync.credentials import require_view_token, view_request
from shared.audit import PAGE_SIZE,valid_entry,valid_page
from shared.commands import timestamp
from shared.events import RETENTION_US
from shared.pinned_https import InvalidResponse,RemoteRejected

UNAVAILABLE={"status":"unavailable","audit":None}
MODEL_FIELDS={"child_id","device_id","page","next_page","entries","server_time_utc"}


def valid_model(model,scope,page):
    if (not isinstance(model,dict) or set(model)!=MODEL_FIELDS
            or model["child_id"]!=scope.child or model["device_id"]!=scope.device
            or not valid_page(model["page"]) or model["page"]!=page or not timestamp(model["server_time_utc"])
            or not isinstance(model["entries"],list) or len(model["entries"])>PAGE_SIZE):
        return False
    rows=model["entries"]
    nxt=model["next_page"]
    if nxt is not None and (not rows or not valid_page(nxt) or nxt!=page+len(rows)):
        return False
    now=model["server_time_utc"]
    if not all(valid_entry(row,scope.child,scope.device) and
               now-RETENTION_US<row["timestamp"]<=now for row in rows):
        return False
    keys=[(row["timestamp"],row["audit_id"]) for row in rows]
    return len(set(keys))==len(keys) and keys==sorted(keys,reverse=True)


class ChildAuditSource:
    def __init__(self,transport,credentials,scope):
        self.transport,self.credentials,self.scope=transport,credentials,scope
        self.last_success=None

    def read(self,page):
        if not valid_page(page):
            return UNAVAILABLE.copy()
        try:
            token = self.credentials()
            model = view_request(self.transport, self.credentials, token, "/device/audit/"+str(page))
            if (not valid_model(model,self.scope,page)
                    or self.last_success is not None and model["server_time_utc"]<self.last_success):
                raise InvalidResponse("invalid audit scope or freshness")
            require_view_token(self.credentials, token)
            self.last_success=model["server_time_utc"]
            return {"status":"online","audit":model}
        except RemoteRejected as error:
            return {**UNAVAILABLE,"status":"large_entry" if error.status==413 else "unavailable"}
        except (ssl.SSLError,InvalidResponse,ValueError,TypeError,KeyError,OSError,http.client.HTTPException):
            return UNAVAILABLE.copy()
