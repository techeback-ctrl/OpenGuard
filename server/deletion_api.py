"""HTTPS-only deletion and fresh activity report endpoints."""
from fastapi import Request

from server.device_api import bearer, read_object
from server.enrollment_api import reply
from server.report_details import ReportDetails
from server.report_api import register_report_details
from server.report_ui import register_report_ui


def safe(request):
    return request.url.scheme == "https" and not request.url.query


def register_deletions(app, deletions, reports):
    @app.post("/children/{child_id}/delete-data")
    async def issue(request: Request, child_id: str):
        if not safe(request):
            return reply(status=403)
        data = await read_object(request)
        status, value = deletions.issue(request.cookies.get("session"),
                                        request.headers.get("x-csrf-token"), child_id, data,
                                        request.client.host if request.client else None)
        return reply(value, status)

    @app.get("/deletions/{receipt_id}")
    async def status(request: Request, receipt_id: str):
        if not safe(request):
            return reply(status=403)
        code, value = deletions.status(request.cookies.get("session"), receipt_id)
        return reply(value, code)

    @app.post("/deletion/ack")
    async def ack(request: Request):
        if not safe(request):
            return reply(status=403)
        token = bearer(request)
        if token is None:
            return reply(status=401)
        code, value = deletions.acknowledge(token, await read_object(request))
        return reply(value, code)

    register_reports(app, reports)
    details = ReportDetails(reports.events)
    register_report_details(app, details)
    register_report_ui(app, details, deletions)


def register_reports(app, reports):
    @app.get("/children/{child_id}/activity-summary")
    async def parent_summary(request: Request, child_id: str):
        if not safe(request):
            return reply(status=403)
        code, value = reports.parent(request.cookies.get("session"), child_id)
        return reply(value, code)

    @app.get("/events/report")
    async def device_summary(request: Request):
        if not safe(request):
            return reply(status=403)
        code, value = reports.device(bearer(request))
        return reply(value, code)
