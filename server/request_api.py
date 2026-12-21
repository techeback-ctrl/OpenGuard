"""Authenticated HTTPS API adapters for structured child requests."""
from fastapi import Request
from starlette.concurrency import run_in_threadpool

from server.auth_forms import same_origin
from server.auth_ui import valid_session_csrf
from server.device_api import bearer,read_object
from server.enrollment_api import reply
from server.report_ui import safe
from server.request_notices import RequestNotices, valid_seen
from shared.requests import valid_page


def session(request):
    return request.cookies.get("session")


def csrf(request):
    values=request.headers.getlist("x-csrf-token")
    return values[0] if len(values)==1 else None


def read_listing(request,service,role,page=1):
    if not safe(request):
        return reply(status=403)
    if not valid_page(page):
        return reply(status=400)
    credential=bearer(request) if role=="device" else session(request)
    code,value=service.list(role,credential,page)
    return reply(value,code)

def register_requests(app,service):
    register_child_routes(app,service)
    register_parent_routes(app,service)
    register_device_routes(app,service)
    register_notices(app,service)


def register_notices(app, service):
    notices = RequestNotices(service)

    def authorized(request):
        return safe(request) and valid_session_csrf(service.enrollment, session(request), csrf(request))

    @app.get("/parent/requests/notifications")
    async def dashboard_notices(request: Request):
        if not authorized(request):
            return reply(status=403)
        counts = request.headers.getlist("x-wait-unread")
        if counts:
            count = counts[0]
            if len(counts) != 1 or len(count) > 10 or not count.isascii() or not count.isdecimal():
                return reply(status=400)
            code, value = await notices.wait(session(request), int(count), request.is_disconnected)
            return reply(value, code)
        code, value = await run_in_threadpool(notices.snapshot, session(request))
        return reply(value, code)

    @app.post("/parent/requests/notifications/seen")
    async def seen(request: Request):
        if not authorized(request) or not same_origin(request):
            return reply(status=403)
        data = await read_object(request)
        if not valid_seen(data):
            return reply(status=400)
        code, value = await run_in_threadpool(notices.snapshot, session(request), data["request_ids"])
        return reply(value, code)


def register_child_routes(app,service):
    @app.get("/child/requests")
    async def listing(request: Request):
        return read_listing(request,service,"child")

    @app.get("/child/requests/page/{page}")
    async def history(request: Request,page: int):
        return read_listing(request,service,"child",page)

    @app.post("/child/requests")
    async def create(request: Request):
        if not safe(request):
            return reply(status=403)
        code,value=service.create(await read_object(request),session=session(request),csrf=csrf(request))
        return reply(value,code)


def register_parent_routes(app,service):
    @app.get("/parent/requests")
    async def listing(request: Request):
        return read_listing(request,service,"parent")

    @app.get("/parent/requests/page/{page}")
    async def history(request: Request,page: int):
        return read_listing(request,service,"parent",page)

    @app.post("/parent/requests/{request_id}/decision")
    async def decide(request: Request,request_id: str):
        if not safe(request):
            return reply(status=403)
        data = await read_object(request)
        # SQLite may wait for a writer or fsync. Keep the transaction intact in
        # one worker, never block the ASGI event loop or retry an uncertain write.
        code,value = await run_in_threadpool(
            service.decide, session(request), csrf(request), request_id, data,
            request.client.host if request.client else None)
        return reply(value,code)


def register_device_routes(app,service):
    @app.get("/device/requests")
    async def listing(request: Request):
        return read_listing(request,service,"device")

    @app.get("/device/requests/page/{page}")
    async def history(request: Request,page: int):
        return read_listing(request,service,"device",page)

    @app.post("/device/requests")
    async def create(request: Request):
        if not safe(request):
            return reply(status=403)
        code,value=service.create(await read_object(request),token=bearer(request),device_auth=True)
        return reply(value,code)
