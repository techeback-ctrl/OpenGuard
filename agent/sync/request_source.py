"""Service-side pinned request channel; device credential never leaves core."""
import http.client
import sqlite3
import ssl

from agent.sync.request_retry import INPUT_FIELDS
from shared.commands import timestamp, valid_command_id
from shared.events import RETENTION_US
from shared.pinned_https import InvalidResponse,RemoteRejected
from shared.requests import MAX_LIST,valid_create,valid_page

UNAVAILABLE={"status":"unavailable","requests":[],"last_success":None}
SUBMIT_UNAVAILABLE={"status":"uncertain","request":None}
ROW_FIELDS={"request_id","child_id","device_id","kind","subject_type","subject",
            "status","response","requested_at","decided_at","current_version","effect"}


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
    value=row["effect"]
    if not isinstance(value,dict):
        return False
    if row["kind"]=="extra_time":
        if "minutes" in value:
            if type(value["minutes"]) is not int or value["minutes"] not in (30, 60):
                return False
            value = {k: v for k, v in value.items() if k != "minutes"}
        return (set(value)=={"type","command_id","status","mode"} and value["type"]=="add15"
                and valid_command_id(value["command_id"]) and value["mode"]=="synthetic"
                and value["status"] in ("queued","applied","rejected","expired","unavailable"))
    return (set(value)=={"type","version","status"} and value["type"]=="policy"
            and timestamp(value["version"]) and value["status"] in ("published","superseded"))


REQUEST_ERRORS = (ssl.SSLError, InvalidResponse, ValueError, TypeError, KeyError,
                  sqlite3.Error, OSError, http.client.HTTPException)


def retry_id(value):
    return isinstance(value, dict) and set(value) == {"request_id"} and valid_command_id(value["request_id"])


class ChildRequestSource:
    def __init__(self, transport, credentials, outbox, *, durable=False):
        self.transport, self.credentials, self.scope = transport, credentials, outbox
        self.cache = outbox.request_retry if durable else None
        self.last_success = None
        self.app_digest = None

    def _require_current(self, token):
        if self.cache is not None and (token is None or not self.credentials.current(token)):
            raise InvalidResponse("request identity unavailable")

    def _list(self, token, expected_id=None, page=1):
        self._require_current(token)
        route = "/device/requests" if page == 1 else f"/device/requests/page/{page}"
        value = self.transport.request(route, token)
        self._require_current(token)
        if not isinstance(value, dict):
            raise InvalidResponse("invalid request list")
        rows, now = value.get("requests"), value.get("server_time_utc")
        if (value.get("device_id") != self.scope.device or value.get("child_id") != self.scope.child
                or not valid_page(value.get("page", 1)) or value.get("page", 1) != page or type(value.get("truncated")) is not bool
                or not timestamp(now) or self.last_success is not None and now < self.last_success
                or not isinstance(rows, list) or len(rows) > MAX_LIST
                or not all(valid_row(row, self.scope, now) for row in rows)
                or len({row["request_id"] for row in rows}) != len(rows)):
            raise InvalidResponse("request scope invalid")
        view = {"status": "online", "requests": rows, "last_success": now,
                "page": page, "truncated": value["truncated"]}
        receipt = None
        if self.cache is not None:
            view["retry"], receipt = self.cache.resolve(rows, now, expected_id)
            self._require_current(token)
        self.last_success = now
        return view, receipt

    def read(self, page=1):
        if not valid_page(page):
            return UNAVAILABLE.copy()
        token = None
        try:
            token = self.credentials()
            return self._list(token, page=page)[0]
        except RemoteRejected as error:
            self._reject(token, error)
        except REQUEST_ERRORS:
            pass
        return {**UNAVAILABLE, "last_success": self.last_success}

    def _reject(self, token, error):
        if self.cache is not None and error.status in (401, 403):
            self.credentials.reject(token)

    def _retry(self, token, ident):
        view, receipt = self._list(token, ident)
        if receipt is not None and receipt["request_id"] == ident:
            return {"status": "accepted", "request": receipt}
        original = view["retry"]
        if original is None or original["request_id"] != ident:
            return {"status": "stale", "request": None}
        return self._post(token, original)

    def _post(self, token, original):
        self._require_current(token)
        data = {**original, "device_id": self.scope.device}
        try:
            digest = self.app_digest(data["subject"]) if self.app_digest and data["subject_type"] == "app" else None
            body = dict(data, app_sha256=digest) if digest else data
            row = self.transport.request("/device/requests", token, body)
        except RemoteRejected as error:
            if self.cache is not None and error.status in (400, 409):
                self._require_current(token)
                self.cache.finish(original)
            raise
        self._require_current(token)
        if not valid_row(row, self.scope) or any(row[k] != data[k] for k in data):
            raise InvalidResponse("request receipt invalid")
        if self.cache is not None:
            self.cache.finish(original, requested_at=row["requested_at"])
            self._require_current(token)
        return {"status": "accepted", "request": row}

    def submit(self, value):
        retry = self.cache is not None and retry_id(value)
        if not retry and (not isinstance(value, dict) or set(value) != INPUT_FIELDS
                          or not valid_create({**value, "device_id": self.scope.device}, self.scope.domains)):
            return {"status": "invalid", "request": None}
        token = None
        try:
            token = self.credentials()
            self._require_current(token)
            if retry:
                return self._retry(token, value["request_id"])
            original = value.copy()
            if self.cache is not None and not self.cache.stage(original):
                return {"status": "busy", "request": None}
            return self._post(token, original)
        except RemoteRejected as error:
            self._reject(token, error)
            status = "rejected" if error.status in (400, 401, 403, 409, 429) else "uncertain"
            return {"status": status, "request": None}
        except REQUEST_ERRORS:
            return SUBMIT_UNAVAILABLE.copy()
