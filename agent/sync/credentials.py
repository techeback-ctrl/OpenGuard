"""Single serialized enrollment/rotation owner; access token stays in memory."""
import http.client
import re
import sqlite3
import ssl
import time
from threading import RLock

from shared.pinned_https import InvalidResponse,RemoteRejected
from shared.policy import valid_id

PAIR = re.compile(r"[23456789ABCDEFGHJKLMNPQRSTUVWXYZ]{8}")
TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
REFRESH_EARLY=120
RETRY_SECONDS=10
FIELDS={"device_id","child_id","refresh_token"}


def valid_record(value):
    return (isinstance(value,dict) and set(value)==FIELDS
            and valid_id(value["device_id"]) and valid_id(value["child_id"])
            and isinstance(value["refresh_token"],str) and TOKEN.fullmatch(value["refresh_token"]) is not None)


def reply_record(value,old):
    fields={"device_id","access_token","refresh_token","expires_in"}
    if old is None:
        fields.add("child_id")
    if not isinstance(value,dict) or set(value)!=fields or value["expires_in"]!=900:
        raise InvalidResponse("invalid credential response")
    record={"device_id":value["device_id"],"child_id":value["child_id"] if old is None else old["child_id"],
            "refresh_token":value["refresh_token"]}
    if (not valid_record(record) or not isinstance(value["access_token"],str)
            or not TOKEN.fullmatch(value["access_token"]) or value["access_token"]==value["refresh_token"]
            or old is not None and (record["device_id"]!=old["device_id"] or record["refresh_token"]==old["refresh_token"])):
        raise InvalidResponse("credential scope or format rejected")
    return record


class Credentials:
    def __init__(self,transport,vault,clock=time.monotonic):
        self.transport,self.vault,self.clock=transport,vault,clock
        self.lock=RLock()
        self.record=vault.read()
        if self.record is not None and not valid_record(self.record):
            raise ValueError("invalid protected credential record")
        self.token=None
        self.due,self.retry,self.last_tick=0,0,None
        self.state="unpaired" if self.record is None else "paired"

    def status(self):
        with self.lock:
            return {"state":self.state,"paired":self.record is not None,
                    "device_id":self.record["device_id"] if self.record else None}

    def scope(self):
        with self.lock:
            return {k:self.record[k] for k in ("device_id","child_id")} if self.record else None

    def _fail(self,state,started):
        self.token=None
        self.state=state
        self.retry=started+RETRY_SECONDS

    def _exchange(self,route,data,started):
        old=self.record
        try:
            value=self.transport.enrollment(route,data)
            record=reply_record(value,old)
            self.vault.save(old,record)
            self.record=record
            self.token=value["access_token"]
            self.due=started+900-REFRESH_EARLY
            self.state="connected"
        except RemoteRejected as error:
            state=("reauthorize" if old else "unpaired") if error.status in (400,401,403) else "offline"
            self._fail(state,started)
        except (ssl.SSLError,InvalidResponse,ValueError,TypeError,KeyError,sqlite3.Error):
            self._fail("untrusted",started)
        except (OSError,http.client.HTTPException):
            self._fail("offline",started)

    def pair(self,code,consent):
        with self.lock:
            if self.record is not None or consent is not True or not isinstance(code,str) or not PAIR.fullmatch(code):
                return self.status()
            now=self.clock()
            if now<self.retry:
                return self.status()
            self._exchange("/enroll",{"pairing_code":code,"device_fingerprint":self.vault.fingerprint},now)
            return self.status()

    def reject(self,token):
        with self.lock:
            if token==self.token:
                self.token=None
                self.due=0

    def __call__(self):
        with self.lock:
            now=self.clock()
            if self.last_tick is not None and now<self.last_tick:
                self._fail("untrusted",now)
            self.last_tick=now
            if self.record is None or self.state in ("reauthorize","untrusted"):
                return None
            if self.token and now<self.due:
                return self.token
            if now<self.retry:
                return None
            self._exchange("/auth/device/refresh",
                           {"device_id":self.record["device_id"],"refresh_token":self.record["refresh_token"]},now)
            return self.token
