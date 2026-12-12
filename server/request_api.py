"""Authenticated HTTPS API adapters for structured child requests."""
from fastapi import Request

from server.device_api import bearer,read_object
from server.enrollment_api import reply
from server.report_ui import safe


def session(request):
    return request.cookies.get("session")


def csrf(request):
    values=request.headers.getlist("x-csrf-token")
    return values[0] if len(values)==1 else None


def register_requests(app,service):
    register_child_routes(app,service)
    register_parent_routes(app,service)
    register_device_routes(app,service)


def register_child_routes(app,service):
    @app.get("/child/requests")
    async def listing(request: Request):
        if not safe(request):
            return reply(status=403)
        code,value=service.list("child",session(request))
        return reply(value,code)

    @app.post("/child/requests")
    async def create(request: Request):
        if not safe(request):
            return reply(status=403)
        code,value=service.create(await read_object(request),session=session(request),csrf=csrf(request))
        return reply(value,code)


def register_parent_routes(app,service):
    @app.get("/parent/requests")
    async def listing(request: Request):
        if not safe(request):
            return reply(status=403)
        code,value=service.list("parent",session(request))
        return reply(value,code)

    @app.post("/parent/requests/{request_id}/decision")
    async def decide(request: Request,request_id: str):
        if not safe(request):
            return reply(status=403)
        code,value=service.decide(session(request),csrf(request),request_id,await read_object(request),
                                  request.client.host if request.client else None)
        return reply(value,code)


def register_device_routes(app,service):
    @app.get("/device/requests")
    async def listing(request: Request):
        if not safe(request):
            return reply(status=403)
        code,value=service.list("device",bearer(request))
        return reply(value,code)

    @app.post("/device/requests")
    async def create(request: Request):
        if not safe(request):
            return reply(status=403)
        code,value=service.create(await read_object(request),token=bearer(request),device_auth=True)
        return reply(value,code)
