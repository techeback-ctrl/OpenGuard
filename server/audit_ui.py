"""Escaped F4 history page and scoped read-only APIs; no browser storage."""
import json
from datetime import timezone
from string import Template

from fastapi import Request
from fastapi.responses import HTMLResponse

from server.device_api import bearer
from server.enrollment_api import reply
from server.report_ui import HEADERS,safe
from server.report_views import ROOT,esc,date_time
from shared.events import RETENTION_US
from shared.audit import valid_page

LABELS={"policy":"Thay đổi chính sách","command":"Lệnh từ xa đã tạo",
        "profile":"Tạo hồ sơ trẻ",
        "request":"Phản hồi yêu cầu","deletion":"Yêu cầu xóa dữ liệu",
        "revocation":"Thu hồi thiết bị"}


def values(value):
    return esc(json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True))


def policy_reason(row):
    if "approved_appeal" not in row:
        return ""
    old, new = row["old_values"], row["new_values"]
    changed = [rule[key] for group, key in (("app_rules", "name"), ("domain_rules", "domain"))
               for rule in new[group] if rule["action"] == "allow" and rule not in old[group]]
    subject = esc(changed[0]) if len(changed) == 1 else "Xem thay đổi bên dưới"
    return (f'<p><strong>v{old["version"]} → v{new["version"]} · Duyệt báo chặn nhầm</strong>'
            f' · {subject}</p><p class="identifier">Mã yêu cầu: {esc(row["approved_appeal"])}</p>')


def card(row):
    scope=row["target_scope"]
    return (f'<article class="panel"><h2>{LABELS[row["kind"]]}</h2>'
            f'{policy_reason(row)}'
            f'<p>Người thay đổi: {esc(row["actor"])} · {esc(date_time(row["timestamp"],timezone.utc))}</p>'
            f'<p class="identifier">Hồ sơ {esc(scope["child_id"])} · Thiết bị {esc(scope["device_id"] or "Tất cả")}</p>'
            f'<p>IP nguồn: {esc(row["source_ip"])}</p><details><summary>Giá trị cũ</summary>'
            f'<pre>{values(row["old_values"])}</pre></details><details open><summary>Giá trị mới</summary>'
            f'<pre>{values(row["new_values"])}</pre></details></article>')


def page_html(model,role):
    child=esc(model["child_id"])
    route="/ui/parent/"+child+"/audit/" if role=="parent" else "/ui/child/audit/"
    home="/ui/parent/"+child+"/reports/day" if role=="parent" else "/ui/child/reports/day"
    entries="".join(card(row) for row in model["entries"]) or "<p>Chưa có thay đổi trong thời hạn lưu.</p>"
    next_page=model["next_page"]
    next_link=f'<a href="{route}{next_page}">Xem mục cũ hơn</a>' if next_page else ""
    return Template((ROOT/"templates"/"audit.html").read_text(encoding="utf-8")).substitute(
        home=home,entries=entries,first=route+"1",next_link=next_link,
        expiry_ms=min(15000,max(0,(min((row["timestamp"] for row in model["entries"]),default=model["server_time_utc"]+RETENTION_US)+RETENTION_US-model["server_time_utc"])//1000-1000)),
        updated=esc(date_time(model["server_time_utc"],timezone.utc)))


def read_response(request,service,role,page,child=None,html=False):
    if not safe(request):
        return reply(status=403)
    if not isinstance(page,str) or not page.isascii() or not page.isdecimal() or len(page)>5 or page.startswith("0"):
        return reply(status=400)
    page=int(page)
    if not valid_page(page):
        return reply(status=400)
    credential=bearer(request) if role=="device" else request.cookies.get("session")
    code,value=service.read(role,credential,page,child,html=html)
    if code==200 and html:
        return HTMLResponse(page_html(value,role),headers=HEADERS)
    return reply(value,code)


def register_audit(app,service):
    @app.get("/parent/{child_id}/audit/{page}")
    async def parent(request: Request,child_id: str,page: str):
        return read_response(request,service,"parent",page,child_id)

    @app.get("/child/audit/{page}")
    async def child(request: Request,page: str):
        return read_response(request,service,"child",page)

    @app.get("/device/audit/{page}")
    async def device(request: Request,page: str):
        return read_response(request,service,"device",page)

    @app.get("/ui/parent/{child_id}/audit/{page}")
    async def parent_page(request: Request,child_id: str,page: str):
        return read_response(request,service,"parent",page,child_id,True)

    @app.get("/ui/child/audit/{page}")
    async def child_page(request: Request,page: str):
        return read_response(request,service,"child",page,html=True)
