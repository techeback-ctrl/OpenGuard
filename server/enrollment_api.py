"""Enrollment HTTP adapters; credentials are never echoed on errors."""
import time
from threading import Lock

from fastapi import Request
from fastapi.responses import JSONResponse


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
            raw.extend(chunk)
            if len(raw) > 4096:
                return None
        import json
        data = json.loads(raw)
    except (ValueError, UnicodeError):
        return None
    if not isinstance(data, dict) or not required <= data.keys() <= allowed:
        return None
    if any(not isinstance(v, (str, bool)) or isinstance(v, str) and len(v) > 256
           for v in data.values()):
        return None
    return data


def register_enrollment(app, enrollment, auth):
    limiter = AttemptLimit()

    @app.post("/enroll/code")
    async def issue(request: Request):
        if request.url.scheme != "https" or request.url.query:
            return reply(status=403)
        data = await body(request, {"child_id", "consent_confirmation"},
                          {"child_id", "consent_confirmation"})
        if not data or not isinstance(data["child_id"], str):
            return reply(status=400)
        value = enrollment.issue(request.cookies.get("session"),
                                 request.headers.get("x-csrf-token"),
                                 data["child_id"], data["consent_confirmation"])
        return reply(value, 200 if value else 403)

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
