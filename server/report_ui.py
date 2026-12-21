"""Authorized report pages and local assets, with actual deletion service fallback."""
from urllib.parse import parse_qsl

from fastapi import Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from server.enrollment_api import reply
from server.report_views import ROOT, report_page, parent_index

HEADERS = {"Cache-Control":"no-store", "Referrer-Policy":"no-referrer",
           "X-Content-Type-Options":"nosniff", "X-Frame-Options":"DENY",
           "Content-Security-Policy":"default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"}


def safe(request):
    return request.url.scheme == "https" and not request.url.query


async def form_data(request):
    if request.headers.get("content-type","").split(";")[0].strip() != "application/x-www-form-urlencoded":
        return None
    raw = bytearray()
    try:
        async for chunk in request.stream():
            if len(raw)+len(chunk)>2048:
                return None
            raw.extend(chunk)
        pairs = parse_qsl(raw.decode("ascii"), keep_blank_values=True, strict_parsing=True,
                          max_num_fields=4, errors="strict")
        result = dict(pairs)
        if len(pairs)!=4 or set(result)!={"csrf","confirmation","idempotency_key","expected_generation"}:
            return None
        return result
    except (ValueError, UnicodeError):
        return None


def register_report_assets(app):
    @app.get("/ui/assets/{name}")
    async def asset(request: Request, name: str):
        media = {"reports.css": "text/css", "reports.js": "application/javascript",
                 "audit.js": "application/javascript", "report_tabs.js": "application/javascript",
                 "report_web.js": "application/javascript", "live_views.js": "application/javascript"}.get(name)
        if not safe(request) or media is None:
            return reply(status=404)
        return Response((ROOT/"static"/name).read_text(encoding="utf-8"),
                        media_type=media, headers=HEADERS)


def register_report_ui(app, details, deletions):
    register_parent_index(app,details)

    def parent_response(request, child_id, period, device_id=None):
        if not safe(request):
            return reply(status=403)
        session = request.cookies.get("session")
        code, data = details.parent(session, child_id, period, device_id, include_receipt=device_id is None,
                                    browser_fields=deletions.enrollment.fields)
        if code != 200:
            return reply(status=code)
        csrf = deletions.enrollment.csrf(session) if device_id is None else None
        html = report_page(data, parent=True, csrf=csrf,
                           requests_enabled=getattr(app.state, "child_requests_enabled", False),
                           audit_enabled=getattr(app.state, "audit_enabled", False))
        return HTMLResponse(html, headers=HEADERS)

    @app.get("/ui/parent/{child_id}/reports/{period}")
    async def parent_page(request: Request, child_id: str, period: str):
        return parent_response(request, child_id, period)

    @app.get("/ui/parent/{child_id}/devices/{device_id}/reports/{period}")
    async def device_page(request: Request, child_id: str, device_id: str, period: str):
        return parent_response(request, child_id, period, device_id)

    @app.get("/ui/child/reports/{period}")
    async def child_page(request: Request, period: str):
        if not safe(request):
            return reply(status=403)
        code, data = details.child(request.cookies.get("session"),period,include_web=True)
        if code != 200:
            return reply(status=code)
        return HTMLResponse(report_page(data,parent=False,requests_enabled=getattr(app.state,"child_requests_enabled",False),audit_enabled=getattr(app.state,"audit_enabled",False)),headers=HEADERS)

    register_delete_form(app,deletions)
    register_report_assets(app)


def register_delete_form(app,deletions):
    @app.post("/ui/parent/{child_id}/reports/{period}/delete")
    async def delete(request: Request, child_id: str, period: str):
        if not safe(request) or period not in ("day","week"):
            return reply(status=403)
        form = await form_data(request)
        if form is None or form["confirmation"]!="yes":
            return reply(status=400)
        raw=form["expected_generation"]
        if not raw.isascii() or not raw.isdecimal() or len(raw)>19:
            return reply(status=400)
        data = {"confirmation":True,"idempotency_key":form["idempotency_key"],"expected_generation":int(raw)}
        code,_ = deletions.issue(request.cookies.get("session"),form["csrf"],child_id,data,
                                 request.client.host if request.client else None)
        if code != 200:
            return reply(status=code)
        return RedirectResponse("/ui/parent/"+child_id+"/reports/"+period,status_code=303,headers=HEADERS)

def register_parent_index(app,details):
    @app.get("/ui/parent/reports")
    async def index(request: Request):
        if not safe(request):
            return reply(status=403)
        code,children = details.children(request.cookies.get("session"))
        if code != 200:
            return reply(status=code)
        return HTMLResponse(parent_index(children),headers=HEADERS)
