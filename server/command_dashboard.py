"""Same-origin read model and browser command controls for owned devices."""
from string import Template

from fastapi import Request
from fastapi.responses import HTMLResponse

from server.enrollment_api import reply
from server.device_names import page_names, fallback
from server.report_ui import HEADERS,safe
from server.workspace import rail
from server.report_views import ROOT,esc


def register_command_dashboard(app,commands):
    @app.get("/parent/devices/{device_id}/commands")
    async def history(request: Request,device_id: str):
        if not safe(request):
            return reply(status=403)
        code,value = commands.recent(request.cookies.get("session"),device_id)
        return reply(value,code)

    @app.get("/ui/parent/devices/{device_id}/commands")
    async def page(request: Request,device_id: str):
        if not safe(request):
            return reply(status=403)
        session = request.cookies.get("session")
        code,_ = commands.recent(session,device_id)
        if code!=200:
            return reply(status=code)
        template = Template((ROOT/"templates"/"command_dashboard.html").read_text(encoding="utf-8"))
        nav = rail("overview", device=device_id, requests=getattr(app.state, "child_requests_enabled", False),
                   policy=hasattr(app.state, "policy_delivery"), reports=hasattr(app.state, "child_web"))
        name = page_names(commands.enrollment, session).get(device_id, fallback(device_id))
        return HTMLResponse(template.substitute(device=esc(device_id), device_name=esc(name), rail=nav,
                            csrf=esc(commands.enrollment.csrf(session))),headers=HEADERS)
