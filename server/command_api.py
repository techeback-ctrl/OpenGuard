"""Parent command submission/status, with session, CSRF and ownership checks."""
from fastapi import Request

from server.device_api import read_object
from server.enrollment_api import reply
from server.command_dashboard import register_command_dashboard


def register_command_api(app, commands):
    @app.post("/commands")
    async def issue(request: Request):
        if request.url.scheme != "https" or request.url.query:
            return reply(status=403)
        value = await read_object(request)
        source = request.client.host if request.client else None
        status, result = commands.issue(request.cookies.get("session"),
                                        request.headers.get("x-csrf-token"), value, source)
        return reply(result, status)

    @app.get("/commands/{command_id}")
    async def status(request: Request, command_id: str):
        if request.url.scheme != "https" or request.url.query:
            return reply(status=403)
        code, result = commands.status(request.cookies.get("session"), command_id)
        return reply(result, code)

    register_command_dashboard(app,commands)
