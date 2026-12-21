"""Verify an unlisted app through the managed device before approving an appeal."""
from contextlib import closing

from fastapi import Request
from fastapi.responses import HTMLResponse
from starlette.concurrency import run_in_threadpool

from server.auth_forms import read_form, same_origin
from server.auth_ui import valid_session_csrf
from server.commands import parent_identity
from server.enrollment_api import reply
from server.report_views import esc
from server.request_pages import hidden
from server.request_views import row_for, subject_value
from server.requests import owned_request
from shared.commands import valid_command_id


def target(service, session, ident, version):
    with closing(service.events._connect()) as db:
        db.execute("BEGIN")
        now = service.clock()
        parent = parent_identity(db, session, now)
        item = row_for(db, ident)
        if not owned_request(db, item, parent, now):
            return None
        if item[5] != "pending" or item[3] != "mistaken_block" or item[9] != version:
            return None
        subject = subject_value(item, service.key)
        if subject["type"] != "app" or not service.editor.can_pick_application(session, item[2]):
            return None
        policy = service.editor.policies.read_revision(db, item[2], item[1], version)
        if not policy or any(r["name"].casefold() == subject["value"] for r in policy["app_rules"]):
            return None
        return item[2], subject["value"]


def selection(ident, name, version, csrf, apps):
    options = "".join(f'<option value="{esc(a["id"])}">{esc(a["label"])}</option>' for a in apps)
    return (f'<!doctype html><html lang="vi"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Xác minh ứng dụng | OpenGuard Kids</title>'
            '<link rel="stylesheet" href="/ui/dashboard-assets/dashboard.css">'
            '<main><a href="/ui/parent/requests">Quay lại danh sách yêu cầu</a>'
            f'<h1>Duyệt báo chặn nhầm · {esc(name)}</h1>'
            f'<form class="panel" method="post" action="/ui/parent/requests/{esc(ident)}/approve-app">'
            f'{hidden("csrf", csrf)}{hidden("expected_version", version)}'
            '<label>Ứng dụng trên thiết bị<select required name="choice_id">'
            f'<option value="">Chọn ứng dụng</option>{options}</select></label>'
            '<p>Thiết bị sẽ xác minh tên tệp và mã SHA-256 của ứng dụng được chọn.</p>'
            '<label><input type="checkbox" name="confirmation" value="yes" required>'
            f' Cho phép {esc(name)} kể cả khi hết giờ. Giữ nguyên các quy tắc khác.</label>'
            f'<button type="submit">Duyệt và xuất bản v{version + 1}</button></form></main></html>')


async def authorized_form(request, service, ident, confirm):
    if not same_origin(request) or not valid_command_id(ident):
        return None
    keys = {"csrf", "expected_version"}
    if confirm:
        keys.update(("choice_id", "confirmation"))
    form = await read_form(request, keys)
    session = request.cookies.get("session")
    if not form or not valid_session_csrf(service.enrollment, session, form["csrf"]):
        return None
    if confirm and (form["confirmation"] != "yes" or not valid_command_id(form["choice_id"])):
        return None
    raw = form["expected_version"]
    if not raw.isascii() or not raw.isdecimal() or len(raw) > 19:
        return None
    return form, session, int(raw)


def register_appeal_picker(app, service, headers, result):
    async def handle(request, ident, confirm):
        parsed = await authorized_form(request, service, ident, confirm)
        if not parsed:
            return reply(status=403)
        form, session, version = parsed
        scope = await run_in_threadpool(target, service, session, ident, version)
        if not scope:
            return await run_in_threadpool(result, service, "parent", session, 409)
        code, value = await service.editor.picker.request(scope[0], form.get("choice_id"))
        if code != 200 or scope != await run_in_threadpool(target, service, session, ident, version):
            return await run_in_threadpool(result, service, "parent", session, 409)
        if not confirm:
            if not value["apps"]:
                return await run_in_threadpool(result, service, "parent", session, 409)
            body = selection(ident, scope[1], version, form["csrf"], value["apps"])
            return HTMLResponse(body, headers=headers)
        data = {"decision": "grant", "expected_version": version}
        code, _ = await run_in_threadpool(service.decide, session, form["csrf"], ident, data,
                                         request.client.host if request.client else None,
                                         picked=(scope[0], value["app"]))
        return await run_in_threadpool(result, service, "parent", session, code)

    @app.post("/ui/parent/requests/{ident}/choose-app")
    async def choose(request: Request, ident: str):
        return await handle(request, ident, False)

    @app.post("/ui/parent/requests/{ident}/approve-app")
    async def approve(request: Request, ident: str):
        return await handle(request, ident, True)
