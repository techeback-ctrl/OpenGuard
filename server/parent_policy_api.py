"""HTTPS, bounded strict JSON and parent-scoped policy endpoints."""
from fastapi import Request
from fastapi.responses import HTMLResponse
from starlette.concurrency import run_in_threadpool
from string import Template
from server.app_picker import register_app_picker
from server.auth_forms import same_origin
from server.auth_ui import valid_session_csrf
from server.policy_channel import register_policy_channel
from server.report_views import ROOT,esc

from server.device_api import read_object
from server.enrollment_api import reply
from server.report_ui import safe,HEADERS
from server.workspace import rail
from shared.nt6 import REVIEWED_HOSTS


def built_in_nt6_items():
    labels = {"school": "Cổng trường", "child_help": "Thông tin 111", "rescue_info": "Thông tin cứu hộ"}
    return "".join(
        f'<li data-nt6-host="{esc(host)}">{labels[entry["category"]]} · {esc(host)}'
        '<span data-nt6-published hidden></span></li>'
        for host, entry in sorted(REVIEWED_HOSTS.items())
    )


def register_parent_policy(app,editor):
    register_app_picker(app, editor)
    signals = editor.signals = register_policy_channel(app, editor)
    app.state.policy_delivery = editor.delivery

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
        code,value = await run_in_threadpool(editor.write, request.cookies.get("session"), csrf,
                                             device_id, data, request.client.host if request.client else None)
        if code == 201:
            signals.publish(device_id)
        return reply(value,code)

    from server.family_policy import register_layers
    register_layers(app, editor)
    register_editor_pages(app, editor)


def register_editor_pages(app, editor):
    @app.post("/ui/parent/devices/{device_id}/policy/preview")
    async def preview(request: Request, device_id: str):
        session = request.cookies.get("session")
        tokens = request.headers.getlist("x-csrf-token")
        if not same_origin(request) or len(tokens) != 1 or not valid_session_csrf(editor.enrollment, session, tokens[0]):
            return reply(status=403)
        data = await read_object(request, limit=120000)
        code, value = await run_in_threadpool(editor.preview, session, device_id, data)
        return reply(value, code)

    @app.get("/ui/parent/devices/{device_id}/policy")
    async def page(request: Request,device_id: str):
        if not safe(request):
            return reply(status=403)
        session = request.cookies.get("session")
        from server.family_policy import transaction
        code, family = await run_in_threadpool(transaction, editor, session, "family")
        if code != 200:
            return reply(status=code)
        selected = next((d for d in family["devices"] if d["id"] == device_id), None)
        if selected is None:
            return reply(status=403)
        return editor_html(app, editor, session, selected["profile"], selected)

    @app.get("/ui/parent/policies/{target}")
    async def scope_page(request: Request, target: str):
        from server.family_policy import transaction
        if not safe(request):
            return reply(status=403)
        session = request.cookies.get("session")
        code, model = await run_in_threadpool(transaction, editor, session, target)
        if code != 200:
            return reply(status=code)
        selected = model["devices"][0] if model["devices"] else None
        return editor_html(app, editor, session, target, selected)


def editor_html(app, editor, session, target, selected):
    device_id = selected["id"] if selected else ""
    initial_machine = (f'<option value="{esc(device_id)}">{esc(selected["child"])} · {esc(selected["name"])}</option>'
                       if selected else "")
    html = Template((ROOT/"templates"/"policy_editor.html").read_text(encoding="utf-8"))
    notices = ""
    if getattr(app.state, "child_requests_enabled", False):
        notices = (ROOT/"templates"/"dashboard_notices.html").read_text(encoding="utf-8")
    history = (f'<a id="device-history" class="workspace-button" href="/ui/parent/devices/{esc(device_id)}/policy/history/1">Lịch sử máy</a>'
               if device_id and getattr(app.state, "audit_enabled", False) else "")
    rendered = html.substitute(device=esc(device_id), target=esc(target), csrf=esc(editor.enrollment.csrf(session)),
                               initial_machine=initial_machine, nt6_items=built_in_nt6_items(),
                               notifications=notices, history=history,
                               rail=rail("policy", device=device_id, reports=hasattr(app.state, "child_web")))
    return HTMLResponse(rendered, headers=HEADERS)
