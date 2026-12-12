"""HTTPS, bounded strict JSON and parent-scoped policy endpoints."""
from fastapi import Request

from server.device_api import read_object
from server.enrollment_api import reply
from server.report_ui import safe


def register_parent_policy(app,editor):
    @app.get("/parent/devices/{device_id}/policy")
    async def read(request: Request,device_id: str):
        if not safe(request):
            return reply(status=403)
        code,value = editor.read(request.cookies.get("session"),device_id)
        return reply(value,code)

    @app.post("/parent/devices/{device_id}/policy")
    async def write(request: Request,device_id: str):
        if not safe(request):
            return reply(status=403)
        headers = request.headers.getlist("x-csrf-token")
        csrf = headers[0] if len(headers)==1 else None
        data = await read_object(request,limit=120000)
        code,value = editor.write(request.cookies.get("session"),csrf,device_id,data,
                                  request.client.host if request.client else None)
        return reply(value,code)
