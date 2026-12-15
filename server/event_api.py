"""Bounded authenticated event state and ingest routes; no raw payload logs."""
from fastapi import Request
from starlette.concurrency import run_in_threadpool

from server.device_api import bearer, read_object
from server.enrollment_api import reply


def register_events(app, events):
    @app.get("/events/state")
    async def state(request: Request):
        if request.url.scheme != "https" or request.url.query:
            return reply(status=403)
        token = bearer(request)
        if token is None:
            return reply(status=401)
        status, result = await run_in_threadpool(events.state, token)
        return reply(result, status)

    @app.post("/events")
    async def ingest(request: Request):
        if request.url.scheme != "https" or request.url.query:
            return reply(status=403)
        token = bearer(request)
        if token is None:
            return reply(status=401)
        data = await read_object(request, limit=65536)
        status, result = await run_in_threadpool(events.ingest, token, data)
        return reply(result, status)
