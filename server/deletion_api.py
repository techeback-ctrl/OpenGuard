"""HTTPS-only deletion and fresh activity report endpoints."""
from fastapi import Request
from starlette.concurrency import run_in_threadpool

from server.device_api import bearer, read_object
from server.enrollment_api import reply
from server.report_details import ReportDetails
from server.report_api import register_parent_trends, register_report_details
from server.report_ui import register_report_ui


def safe(request):
    return request.url.scheme == "https" and not request.url.query


def register_deletions(app, deletions, reports):
    @app.post("/children/{child_id}/delete-data")
    async def issue(request: Request, child_id: str):
        if not safe(request):
            return reply(status=403)
        data = await read_object(request)
        status, value = await run_in_threadpool(deletions.issue,request.cookies.get("session"),
                                        request.headers.get("x-csrf-token"), child_id, data,
                                        request.client.host if request.client else None)
        return reply(value, status)

    @app.get("/deletions/{receipt_id}")
    async def status(request: Request, receipt_id: str):
        if not safe(request):
            return reply(status=403)
        code, value = await run_in_threadpool(deletions.status, request.cookies.get("session"), receipt_id)
        return reply(value, code)

    @app.post("/deletion/ack")
    async def ack(request: Request):
        if not safe(request):
            return reply(status=403)
        token = bearer(request)
        if token is None:
            return reply(status=401)
        data = await read_object(request)
        code, value = await run_in_threadpool(deletions.acknowledge, token, data)
        return reply(value, code)

    register_reports(app, reports)
    details = ReportDetails(reports.events)
    register_report_details(app, details)
    register_parent_trends(app, reports.events, deletions.enrollment)
    register_report_ui(app, details, deletions)


def register_reports(app, reports):
    @app.get("/children/{child_id}/activity-summary")
    async def parent_summary(request: Request, child_id: str):
        if not safe(request):
            return reply(status=403)
        code, value = await run_in_threadpool(reports.parent, request.cookies.get("session"), child_id)
        return reply(value, code)

    @app.get("/events/report")
    async def device_summary(request: Request):
        if not safe(request):
            return reply(status=403)
        code, value = await run_in_threadpool(reports.device, bearer(request))
        return reply(value, code)
