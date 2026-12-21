"""Authenticated, same-origin HTML forms for the family dashboard."""
from fastapi import Request
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.concurrency import run_in_threadpool

from server.auth_forms import read_form, same_origin
from server.auth_ui import valid_session_csrf
from server.enrollment_api import reply
from server.report_ui import HEADERS

ERRORS = {
    400: "Hãy nhập biệt danh gồm 1–40 ký tự, có ít nhất một chữ cái.",
    409: "Biểu mẫu đã được sử dụng hoặc tài khoản đã đạt giới hạn hồ sơ.",
    503: "Chưa thể lưu hồ sơ. Vui lòng kiểm tra lại trang quản lý trước khi thử lại.",
}


def register_profiles(app, service):
    app.state.profiles_enabled = True

    @app.post("/parent/children")
    async def create(request: Request):
        if not same_origin(request) or not request.client:
            return reply(status=403)
        form = await read_form(request, {"csrf", "alias", "age_band", "creation_id"})
        if form is None:
            return reply(status=400)
        session = request.cookies.get("session")
        if not valid_session_csrf(service.enrollment, session, form["csrf"]):
            return reply(status=403)
        status = await run_in_threadpool(service.create, session, form, request.client.host)
        return profile_response(status, "/ui/parent")

    @app.post("/parent/children/{child_id}/rename")
    async def rename(request: Request, child_id: str):
        if not same_origin(request):
            return reply(status=403)
        form = await read_form(request, {"csrf", "alias"})
        if form is None:
            return reply(status=400)
        session = request.cookies.get("session")
        if not valid_session_csrf(service.enrollment, session, form["csrf"]):
            return reply(status=403)
        status = await run_in_threadpool(service.rename, session, child_id, form["alias"])
        return profile_response(status, "/ui/parent#profiles")


def profile_response(status, location):
    if status == 303:
        return RedirectResponse(location, status_code=303, headers=HEADERS)
    if status not in ERRORS:
        return reply(status=status)
    html = ('<!doctype html><html lang="vi"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Chưa lưu được hồ sơ</title><link rel="stylesheet" href="/ui/dashboard-assets/dashboard.css">'
            f'<main><h1>Chưa lưu được hồ sơ</h1><p>{ERRORS[status]}</p>'
            '<a href="/ui/parent#profiles">Quay lại danh sách hồ sơ</a></main></html>')
    return HTMLResponse(html, status_code=status, headers=HEADERS)
