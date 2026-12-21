"""Enrollment HTTP adapters; credentials are never echoed on errors."""
import time
from threading import Lock

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

from server.device_names import Unavailable, update
from shared.commands import unique_pairs
from shared.policy import valid_id


class AttemptLimit:
    """Bounded per-process lab limiter; no IP or attempt history persisted."""
    def __init__(self):
        self.lock, self.window, self.count = Lock(), 0, 0

    def allow(self):
        with self.lock:
            window = int(time.monotonic() // 60)
            if window != self.window:
                self.window, self.count = window, 0
            self.count += 1
            return self.count <= 60


def reply(value=None, status=200):
    return JSONResponse(value if value is not None else {"error": "request rejected"},
                        status_code=status, headers={"Cache-Control": "no-store"})


async def body(request, allowed, required):
    try:
        raw = bytearray()
        async for chunk in request.stream():
            if len(raw) + len(chunk) > 4096:
                return None
            raw.extend(chunk)
        import json
        data = json.loads(raw, object_pairs_hook=unique_pairs)
    except (ValueError, UnicodeError, RecursionError):
        return None
    if not isinstance(data, dict) or not required <= data.keys() <= allowed:
        return None
    if any(not isinstance(v, (str, bool)) or isinstance(v, str) and len(v) > 256
           for v in data.values()):
        return None
    return data


def parent_session(request, enrollment):
    from server.auth_ui import valid_session_csrf

    session = request.cookies.get("session")
    tokens = request.headers.getlist("x-csrf-token")
    origins = request.headers.getlist("origin")
    if (request.url.scheme != "https" or request.url.query or len(tokens) != 1
            or origins and origins != [str(request.base_url).rstrip("/")]
            or not valid_session_csrf(enrollment, session, tokens[0])):
        return None
    return session


def register_device_names(app, enrollment):
    async def change(request, action, key):
        session = parent_session(request, enrollment)
        if not session:
            return reply(status=403)
        fields = {key} if action == "cancel" else {key, "name"}
        data = await body(request, fields, fields)
        if not data:
            return reply(status=400)
        code, result = await run_in_threadpool(update, enrollment, session, action, data[key], data.get("name"))
        return reply(result, code)

    @app.post("/parent/devices")
    async def add_device(request: Request):
        return await change(request, "create", "child_id")

    @app.post("/parent/devices/rename")
    async def rename_device(request: Request):
        return await change(request, "rename", "device_id")

    @app.post("/parent/devices/cancel")
    async def cancel_pending(request: Request):
        return await change(request, "cancel", "registration_id")


def register_pairing_code(app, enrollment):
    @app.post("/enroll/code")
    async def issue(request: Request):
        session = parent_session(request, enrollment)
        if not session:
            return reply(status=403)
        fields = {"child_id", "registration_id", "consent_confirmation"}
        data = await body(request, fields, fields)
        if not data or not valid_id(data["child_id"]) or not valid_id(data["registration_id"]):
            return reply(status=400)
        try:
            value = await run_in_threadpool(enrollment.issue, session, request.headers["x-csrf-token"],
                                            data["child_id"], data["consent_confirmation"], data["registration_id"])
        except Unavailable:
            return reply(status=409)
        return reply(value, 200 if value else 403)


def register_enrollment(app, enrollment, auth):
    register_device_names(app, enrollment)
    register_pairing_code(app, enrollment)
    limiter = AttemptLimit()

    @app.post("/enroll")
    async def enroll(request: Request):
        if request.url.scheme!="https" or request.url.query:
            return reply(status=403)
        if not limiter.allow():
            return reply(status=429)
        fields = {"pairing_code", "device_fingerprint"}
        data = await body(request, fields, fields)
        if not data:
            return reply(status=400)
        value = enrollment.enroll(data["pairing_code"], data["device_fingerprint"])
        return reply(value, 200 if value else 403)

    @app.post("/auth/device/refresh")
    async def refresh(request: Request):
        if request.url.scheme!="https" or request.url.query:
            return reply(status=403)
        data = await body(request, {"refresh_token", "device_id"}, {"refresh_token"})
        if not data or not isinstance(data["refresh_token"], str):
            return reply(status=400)
        if "device_id" in data and not isinstance(data["device_id"], str):
            return reply(status=400)
        value = auth.refresh(data["refresh_token"], data.get("device_id"))
        return reply(value, 200 if value else 401)
