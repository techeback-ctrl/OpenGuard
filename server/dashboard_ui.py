"""Parent dashboard entry and allowlisted same-origin assets."""
from fastapi import Request
from fastapi.responses import HTMLResponse,Response,RedirectResponse

from server.auth_ui import valid_session_csrf
from server.dashboard import Dashboard
from server.dashboard_views import dashboard_page
from server.enrollment_api import reply
from server.report_ui import HEADERS,safe
from server.report_views import ROOT


def register_dashboard_session(app, enrollment, dashboard):
    @app.head("/ui/parent")
    async def current(request: Request):
        session = request.cookies.get("session")
        tokens = request.headers.getlist("x-csrf-token")
        allowed = (safe(request) and len(tokens) == 1
                   and valid_session_csrf(enrollment, session, tokens[0])
                   and dashboard.active_parent(session))
        return Response(status_code=204 if allowed else 403, headers=HEADERS)


def register_dashboard(app,enrollment,*,reports_enabled=False,policy_enabled=False,commands_enabled=False,auth_enabled=False):
    dashboard = Dashboard(enrollment)
    register_dashboard_session(app, enrollment, dashboard)

    @app.get("/parent/dashboard")
    async def model(request: Request):
        if not safe(request):
            return reply(status=403)
        code,value = dashboard.snapshot(request.cookies.get("session"))
        return reply(value,code)

    @app.get("/ui/parent")
    async def page(request: Request):
        if not safe(request):
            return reply(status=403)
        session = request.cookies.get("session")
        tokens = request.headers.getlist("x-csrf-token")
        if tokens and (len(tokens) != 1 or not valid_session_csrf(enrollment, session, tokens[0])):
            return reply(status=403)
        profiles = getattr(app.state, "profiles_enabled", False)
        code,value = dashboard.snapshot(session, labels=profiles, device_names=True)
        if code!=200:
            if code==403 and auth_enabled:
                return RedirectResponse("/ui/login",status_code=303,headers=HEADERS)
            return reply(status=code)
        headers = {**HEADERS,"Referrer-Policy":"same-origin"} if auth_enabled else HEADERS
        if hasattr(app.state, "devices"):
            app.state.devices.attach_balances(value)
        html = dashboard_page(value, enrollment.csrf(session), reports_enabled, policy_enabled,
                              commands_enabled, auth_enabled, getattr(app.state, "child_requests_enabled", False),
                              getattr(app.state, "audit_enabled", False), profiles)
        return HTMLResponse(html, headers=headers)

    register_dashboard_assets(app)


def register_dashboard_assets(app):
    @app.get("/ui/dashboard-assets/{name}")
    async def asset(request: Request,name: str):
        media = {"device_setup.js":"application/javascript",
                 "dashboard.css":"text/css","dashboard.js":"application/javascript",
                 "policy_layers.js":"application/javascript","policy_fields.js":"application/javascript",
                 "policy_fields.css":"text/css",
                 "policy_editor.js":"application/javascript","policy_apps.js":"application/javascript",
                 "policy_delivery.js":"application/javascript",
                 "workspace.css":"text/css","workspace.js":"application/javascript",
                 "family.css":"text/css","family.js":"application/javascript",
                 "family_reports.css":"text/css","family_reports.js":"application/javascript",
                 "report_charts.js":"application/javascript",
                 "profiles.css":"text/css","profiles.js":"application/javascript",
                 "week.js":"application/javascript","policy_review.js":"application/javascript",
                 "command_dashboard.js":"application/javascript",
                 "requests.js":"application/javascript","dashboard_live.js":"application/javascript",
                 "dashboard_notices.js":"application/javascript"}.get(name)
        if not safe(request) or media is None:
            return reply(status=404)
        return Response((ROOT/"static"/name).read_text(encoding="utf-8"),media_type=media,headers=HEADERS)
