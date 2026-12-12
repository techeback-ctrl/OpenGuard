"""Service-side pinned request channel; device credential never leaves core."""
import http.client
import ssl

from shared.commands import timestamp
from shared.events import RETENTION_US
from shared.pinned_https import InvalidResponse,RemoteRejected
from shared.requests import MAX_LIST,valid_create

UNAVAILABLE={"status":"unavailable","requests":[],"last_success":None}
SUBMIT_UNAVAILABLE={"status":"uncertain","request":None}
ROW_FIELDS={"request_id","child_id","device_id","kind","subject_type","subject",
            "status","response","requested_at","decided_at","current_version","effect"}
INPUT_FIELDS={"request_id","kind","subject_type","subject"}


def valid_row(row,scope,now=None):
    if not isinstance(row,dict) or set(row)!=ROW_FIELDS or row["child_id"]!=scope.child:
        return False
    data={k:row[k] for k in INPUT_FIELDS|{"device_id"}}
    if data["device_id"]!=scope.device or not valid_create(data,scope.domains):
        return False
    if not timestamp(row["requested_at"]) or not timestamp(row["current_version"]):
        return False
    if now is not None and not now-RETENTION_US<row["requested_at"]<=now:
        return False
    status=row["status"]
    if status=="pending":
        return row["response"] is None and row["decided_at"] is None and row["effect"] is None
    if not timestamp(row["decided_at"]) or row["decided_at"]<row["requested_at"]:
        return False
    if now is not None and row["decided_at"]>now:
        return False
    if status=="denied":
        return row["response"]=="deny" and row["effect"] is None
    return status=="granted" and row["response"]=="grant" and valid_effect(row)


def valid_effect(row):
    from shared.commands import valid_command_id

    value=row["effect"]
    if not isinstance(value,dict):
        return False
    if row["kind"]=="extra_time":
        return (set(value)=={"type","command_id","status","mode"} and value["type"]=="add15"
                and valid_command_id(value["command_id"]) and value["mode"]=="synthetic"
                and value["status"] in ("queued","applied","rejected","expired","unavailable"))
    return (set(value)=={"type","version","status"} and value["type"]=="policy"
            and timestamp(value["version"]) and value["status"] in ("published","superseded"))


class ChildRequestSource:
    def __init__(self,transport,credentials,outbox):
        self.transport,self.credentials,self.scope=transport,credentials,outbox
        self.last_success=None

    def read(self):
        try:
            value=self.transport.request("/device/requests",self.credentials())
            rows,now=value.get("requests"),value.get("server_time_utc")
            if (value.get("device_id")!=self.scope.device or value.get("child_id")!=self.scope.child
                    or not timestamp(now) or self.last_success is not None and now<self.last_success
                    or not isinstance(rows,list) or len(rows)>MAX_LIST
                    or not all(valid_row(row,self.scope,now) for row in rows)):
                raise InvalidResponse("request scope invalid")
            self.last_success=now
            return {"status":"online","requests":rows,"last_success":now}
        except (RemoteRejected,ssl.SSLError,InvalidResponse,ValueError,TypeError,KeyError,OSError,http.client.HTTPException):
            return {**UNAVAILABLE,"last_success":self.last_success}

    def submit(self,value):
        if not isinstance(value,dict) or set(value)!=INPUT_FIELDS:
            return {"status":"invalid","request":None}
        data={**value,"device_id":self.scope.device}
        if not valid_create(data,self.scope.domains):
            return {"status":"invalid","request":None}
        try:
            row=self.transport.request("/device/requests",self.credentials(),data)
            if not valid_row(row,self.scope) or any(row[k]!=data[k] for k in data):
                raise InvalidResponse("request receipt invalid")
            return {"status":"accepted","request":row}
        except RemoteRejected as error:
            return {"status":"rejected" if error.status in (400,401,403,409,429) else "uncertain","request":None}
        except (ssl.SSLError,InvalidResponse,ValueError,TypeError,KeyError,OSError,http.client.HTTPException):
            return SUBMIT_UNAVAILABLE.copy()
