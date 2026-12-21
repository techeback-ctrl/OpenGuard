"""Single serialized enrollment/rotation owner; access token stays in memory."""
from contextlib import contextmanager
import errno
import hashlib
import http.client
import re
import socket
import sqlite3
import ssl
import time
from threading import RLock

from shared.commands import valid_command_id as valid_device_id
from shared.pinned_https import InvalidResponse,RemoteRejected
from shared.pairing import valid_pairing_code
from shared.policy import valid_id

TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
REFRESH_EARLY=120
RETRY_SECONDS=10
FIELDS={"device_id","child_id","refresh_token"}
NETWORK_ERRORS = {errno.ENETDOWN, errno.ENETUNREACH, errno.ENETRESET, errno.EHOSTUNREACH,
                  errno.ECONNREFUSED, errno.ECONNRESET, errno.ECONNABORTED, errno.ETIMEDOUT}


def require_view_token(credentials, token):
    """Product views must retain the same live token. Legacy static Lab callers have no rotation."""
    if isinstance(credentials, Credentials) and not credentials.current(token):
        raise InvalidResponse("device view no longer authorized")


def view_request(transport, credentials, token, route, data=None):
    require_view_token(credentials, token)
    try:
        reply = (transport.request(route, token) if data is None
                 else transport.request(route, token, data))
    except RemoteRejected as error:
        if isinstance(credentials, Credentials) and error.status in (401, 403):
            credentials.reject(token)
        else:
            require_view_token(credentials, token)
        raise
    require_view_token(credentials, token)
    return reply


def valid_record(value):
    return (isinstance(value,dict) and set(value)==FIELDS
            and valid_device_id(value["device_id"]) and valid_id(value["child_id"])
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
    def __init__(self,transport,vault,clock=time.monotonic,*,before_pair=None):
        self.transport,self.vault,self.clock=transport,vault,clock
        self._before_pair=before_pair
        self.lock=RLock()
        self._retired = None
        self.record=vault.read()
        if self.record is not None and not valid_record(self.record):
            raise ValueError("invalid protected credential record")
        self.token=None
        self._interrupted = self._on_loss = None
        self.due,self.retry,self.last_tick=0,0,None
        self.state="unpaired" if self.record is None else "paired"

    def pairing_after_rejection(self):
        """Called only after the old runtime has fully stopped."""
        with self.lock:
            if self.state != "reauthorize" or self.token or not self.record:
                raise ValueError("rejected binding required")
            waiting = Credentials(self.transport, self.vault, self.clock, before_pair=self._before_pair)
            if waiting.record != self.record:
                raise ValueError("credential writer conflict")
            waiting._retired, waiting.record = self.record, None
            waiting.state = "unpaired"
            return waiting

    def status(self):
        with self.lock:
            return {"state":self.state,"paired":self.record is not None,
                    "device_id":self.record["device_id"] if self.record else None}

    def scope(self):
        with self.lock:
            return {k:self.record[k] for k in ("device_id","child_id")} if self.record else None

    @contextmanager
    def watch_trust(self, on_loss):
        """Single policy worker. Report trust loss even during an in-flight heartbeat."""
        with self.lock:
            if self._on_loss is not None or not callable(on_loss):
                raise ValueError("one credential trust observer required")
            self._on_loss = on_loss
        try:
            yield
        finally:
            with self.lock:
                self._on_loss = None

    def policy_access(self, device, child):
        with self.lock:
            if self.scope() != {"device_id": device, "child_id": child}:
                return None, False
            token = self()
            return token, self.state == "offline" and self._interrupted is not None

    def _lose_trust(self):
        self._interrupted = None
        if self._on_loss is not None:
            self._on_loss()

    def _fail(self,state,started,*,transport_loss=False):
        if transport_loss and self.token is not None and self.record is not None:
            self._interrupted = hashlib.sha256(self.token.encode("ascii")).digest()
        self.token=None
        self.state=state
        self.retry=started+RETRY_SECONDS
        if not transport_loss or self._interrupted is None:
            self._lose_trust()

    def _exchange(self,route,data,started):
        old=self.record
        try:
            value=self.transport.enrollment(route,data)
        except RemoteRejected as error:
            state=("reauthorize" if old else "unpaired") if error.status in (400,401,403) else "offline"
            return self._fail(state,started)
        except (ssl.SSLError,InvalidResponse,ValueError,TypeError,KeyError):
            return self._fail("untrusted",started)
        except OSError as error:
            # Opening a missing or inaccessible trust file can also raise OSError.
            loss = isinstance(error, (ConnectionError, TimeoutError, socket.gaierror))
            return self._fail("offline", started, transport_loss=loss or error.errno in NETWORK_ERRORS)
        except http.client.HTTPException:
            return self._fail("untrusted",started)
        try:
            record=reply_record(value,old)
            if self._retired is not None:
                self.vault.replace_revoked(self._retired, record)
                self._retired = None
            else:
                self.vault.save(old,record)
            self.record=record
            self.token=value["access_token"]
            self._interrupted = None
            self.due=started+900-REFRESH_EARLY
            self.state="connected"
        except (OSError,InvalidResponse,ValueError,TypeError,KeyError,sqlite3.Error):
            self._fail("untrusted",started)

    def pair(self,code,consent):
        with self.lock:
            if self.record is not None or consent is not True or not valid_pairing_code(code):
                return self.status()
            now=self.clock()
            if now<self.retry:
                return self.status()
            if self._before_pair is not None:
                try:
                    self._before_pair()
                except ValueError:
                    self.state="untrusted"
                    return self.status()
            self._exchange("/enroll",{"pairing_code":code,"device_fingerprint":self.vault.fingerprint},now)
            return self.status()

    def current(self, token):
        """Read-only offer guard. Never wait for rotation or start I/O inside the journal."""
        if not self.lock.acquire(blocking=False):
            return False
        try:
            return (self.state == "connected" and self.token is not None and token == self.token
                    and self.last_tick is not None and self.last_tick <= self.clock() < self.due)
        finally:
            self.lock.release()

    def reject(self,token):
        with self.lock:
            if not isinstance(token,str) or not TOKEN.fullmatch(token):
                return
            if token==self.token or hashlib.sha256(token.encode("ascii")).digest()==self._interrupted:
                self.token=None
                self.due=0
                self.state="paired"
                self._lose_trust()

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
