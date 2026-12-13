"""Bounded JSON and authenticated device routes; no payload logging."""
import json

from fastapi import Request

from server.enrollment_api import reply


def bearer(request):
    headers = request.headers.getlist("authorization")
    if len(headers) != 1:
        return None
    scheme, _, token = headers[0].partition(" ")
    return token if scheme.lower() == "bearer" and token and token.isascii() and len(token) <= 256 else None


def unique_object(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError("duplicate JSON field")
        data[key] = value
    return data


async def read_object(request, limit=4096):
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
        return None
    raw = bytearray()
    try:
        async for chunk in request.stream():
            if len(raw) + len(chunk) > limit:
                return None
            raw.extend(chunk)
        data = json.loads(raw, object_pairs_hook=unique_object)
        return data if isinstance(data, dict) else None
    except (ValueError, UnicodeError, RecursionError):
        return None


def register_devices(app, devices):
    @app.post("/heartbeat")
    async def heartbeat(request: Request):
        if request.url.scheme != "https":
            return reply(status=403)
        token = bearer(request)
        if token is None:
            return reply(status=401)
        data = await read_object(request)
        status, value = devices.heartbeat(token, data)
        return reply(value, status)

def register_policy(app, policies, *, provision_keys=False):
    @app.get("/policy")
    async def policy(request: Request):
        if request.url.scheme != "https":
            return reply(status=403)
        if request.url.query:
            return reply(status=400)
        token = bearer(request)
        if token is None:
            return reply(status=401)
        status, value = policies.latest(token)
        return reply(value, status)

    if provision_keys is True:
        @app.get("/device/policy-key")
        async def device_policy_key(request: Request):
            # Not a browser/session or arbitrary target lookup. No key in URL.
            if request.url.scheme != "https":
                return reply(status=403)
            if (request.url.query or request.headers.get("cookie") is not None
                    or request.headers.get("origin") is not None
                    or request.headers.get("transfer-encoding") is not None
                    or request.headers.get("content-length", "0") != "0"):
                return reply(status=400)
            token = bearer(request)
            if token is None:
                return reply(status=401)
            status, value = policies.provision_key(token)
            return reply(value, status)
