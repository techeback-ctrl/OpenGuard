"""Same-origin parent form for stopping one owned device."""
from fastapi import Request
from fastapi.responses import RedirectResponse
from starlette.concurrency import run_in_threadpool

from server.auth_forms import read_form, same_origin
from server.auth_ui import valid_session_csrf
from server.enrollment_api import reply
from server.report_ui import HEADERS


def register_device_revocation(app, service):
    @app.post("/parent/devices/{device_id}/revoke")
    async def revoke(request: Request, device_id: str):
        if not same_origin(request) or not request.client:
            return reply(status=403)
        form = await read_form(request, {"csrf", "confirmation"})
        if form is None or form["confirmation"] != "revoke":
            return reply(status=400)
        session = request.cookies.get("session")
        if not valid_session_csrf(service.enrollment, session, form["csrf"]):
            return reply(status=403)
        status = await run_in_threadpool(service.revoke, session, device_id, request.client.host)
        if status == 303:
            return RedirectResponse("/ui/parent", status_code=303, headers=HEADERS)
        return reply(status=status)
