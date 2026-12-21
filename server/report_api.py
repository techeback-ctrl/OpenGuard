"""Detailed reports over existing authenticated scopes; no stored report cache."""
from fastapi import Request
from starlette.concurrency import run_in_threadpool

from server.auth_ui import valid_session_csrf
from server.device_api import bearer
from server.enrollment_api import reply
from server.family_reports import parent_trends


def register_parent_trends(app, events, enrollment):
    @app.get("/parent/reports/{period}")
    @app.get("/parent/reports/{period}/{child_id}")
    @app.get("/parent/reports/{period}/{child_id}/{device_id}")
    async def trends(request: Request, period: str, child_id: str = None, device_id: str = None):
        session = request.cookies.get("session")
        tokens = request.headers.getlist("x-csrf-token")
        if (request.url.scheme != "https" or request.url.query or len(tokens) != 1
                or not valid_session_csrf(enrollment, session, tokens[0])):
            return reply(status=403)
        status, value = await run_in_threadpool(parent_trends, events, session, period, child_id, device_id)
        return reply(value, status)


def register_report_details(app, details):
    @app.get("/children/{child_id}/reports/{period}")
    async def parent(request: Request, child_id: str, period: str):
        if request.url.scheme != "https" or request.url.query:
            return reply(status=403)
        status, value = await run_in_threadpool(details.parent, request.cookies.get("session"),child_id,period)
        return reply(value,status)

    @app.get("/children/{child_id}/reports/{period}/{device_id}")
    async def parent_device(request: Request, child_id: str, period: str, device_id: str):
        if request.url.scheme != "https" or request.url.query:
            return reply(status=403)
        status,value = await run_in_threadpool(details.parent, request.cookies.get("session"),child_id,period,device_id)
        return reply(value,status)

    @app.get("/child/reports/{period}")
    async def child(request: Request, period: str):
        if request.url.scheme != "https" or request.url.query:
            return reply(status=403)
        status,value = await run_in_threadpool(details.child, request.cookies.get("session"),period)
        return reply(value,status)

    @app.get("/events/report/{period}")
    async def device(request: Request, period: str):
        if request.url.scheme != "https" or request.url.query:
            return reply(status=403)
        status,value = await run_in_threadpool(details.device, bearer(request),period)
        return reply(value,status)
