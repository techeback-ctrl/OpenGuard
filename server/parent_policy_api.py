"""HTTPS, bounded strict JSON and parent-scoped policy endpoints."""
from fastapi import Request
from fastapi.responses import HTMLResponse
from string import Template
from server.app_picker import register_app_picker
from server.report_views import ROOT,esc

from server.device_api import read_object
from server.enrollment_api import reply
from server.report_ui import safe,HEADERS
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


    @app.get("/ui/parent/devices/{device_id}/policy")
    async def page(request: Request,device_id: str):
        if not safe(request):
            return reply(status=403)
        session = request.cookies.get("session")
        code,_ = editor.read(session,device_id)
        if code!=200:
            return reply(status=code)
        html = Template((ROOT/"templates"/"policy_editor.html").read_text(encoding="utf-8"))
        return HTMLResponse(html.substitute(device=esc(device_id), csrf=esc(editor.enrollment.csrf(session)),
                                            nt6_items=built_in_nt6_items()), headers=HEADERS)
