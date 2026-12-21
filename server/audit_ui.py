"""Escaped F4 history page and scoped read-only APIs; no browser storage."""
import json
from datetime import timezone
from string import Template
from zoneinfo import ZoneInfo

from fastapi import Request
from fastapi.responses import HTMLResponse

from server.workspace import rail
from server.device_api import bearer
from server.device_names import fallback
from server.enrollment_api import reply
from server.policy_changes import changes, diff_table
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


def card(row, names):
    scope=row["target_scope"]
    device = scope["device_id"]
    label = names.get(device, fallback(device)) if device else "Tất cả"
    summary = ""
    if row["kind"] == "policy":
        old, new = row["old_values"], row["new_values"]
        summary = diff_table(changes(old, new), old["version"] if old else None, new["version"])
    return (f'<article class="panel"><h2>{LABELS[row["kind"]]}</h2>'
            f'{policy_reason(row)}'
            f'<p>Người thay đổi: {esc(row["actor"])} · {esc(date_time(row["timestamp"],timezone.utc))}</p>'
            f'<p class="identifier">Hồ sơ {esc(scope["child_id"])} · Thiết bị {esc(label)}</p>'
            f'<p>IP nguồn: {esc(row["source_ip"])}</p>{summary}<details><summary>Giá trị cũ</summary>'
            f'<pre>{values(row["old_values"])}</pre></details><details open><summary>Giá trị mới</summary>'
            f'<pre>{values(row["new_values"])}</pre></details></article>')


def refresh_ms(model):
    now = model["server_time_utc"]
    oldest = min((row["timestamp"] for row in model["entries"]), default=now)
    return min(15000, max(0, (oldest + RETENTION_US - now) // 1000 - 1000))


def page_html(model,role):
    child=esc(model["child_id"])
    route="/ui/parent/"+child+"/audit/" if role=="parent" else "/ui/child/audit/"
    home="/ui/parent/"+child+"/reports/day" if role=="parent" else "/ui/child/reports/day"
    entries="".join(card(row, model.get("device_names", {})) for row in model["entries"]) or "<p>Chưa có thay đổi trong thời hạn lưu.</p>"
    next_page=model["next_page"]
    next_link=f'<a href="{route}{next_page}">Xem mục cũ hơn</a>' if next_page else ""
    return Template((ROOT/"templates"/"audit.html").read_text(encoding="utf-8")).substitute(
        home=home,entries=entries,first=route+"1",next_link=next_link,
        expiry_ms=refresh_ms(model),
        updated=esc(date_time(model["server_time_utc"],timezone.utc)))


def page_number(page):
    if not isinstance(page,str) or not page.isascii() or not page.isdecimal() or len(page)>5 or page.startswith("0"):
        return None
    number = int(page)
    return number if valid_page(number) else None


def read_response(request,service,role,page,child=None,html=False):
    if not safe(request):
        return reply(status=403)
    page = page_number(page)
    if page is None:
        return reply(status=400)
    credential=bearer(request) if role=="device" else request.cookies.get("session")
    code,value=service.read(role,credential,page,child,html=html)
    if code==200 and html:
        return HTMLResponse(page_html(value,role),headers=HEADERS)
    return reply(value,code)


def history_entry(row, receipt, *, selected):
    old, new = row["old_values"], row["new_values"]
    version = new["version"]
    previous = old["version"] if old is not None else None
    title = f"v{previous} → v{version}" if previous is not None else f"v{version} · Thiết lập ban đầu"
    zone = ZoneInfo("Asia/Ho_Chi_Minh")
    stamp = esc(date_time(row["timestamp"], zone))
    confirmed = "Đã xuất bản"
    if receipt and receipt["version"] == version:
        confirmed = {"applied": "Thiết bị đã xác nhận", "offline": "Ngoại tuyến · Chờ áp dụng",
                     "pending": "Chờ thiết bị áp dụng", "failed": "Thiết bị báo chưa áp dụng"}.get(receipt["state"], confirmed)
    if receipt and receipt["version"] == version and receipt["ack_ms"] is not None:
        confirmed += " · " + date_time(receipt["ack_ms"] * 1000, zone)
    detail = diff_table(changes(old, new), previous, version)
    visibility = "" if selected else " hidden"
    html = (f'<article class="panel" id="v{version}" data-policy-version="{version}"{visibility}>'
            f'<div class="workspace-row"><h2>{title}</h2><span class="status">{esc(confirmed)}</span></div>'
            f'<p class="muted">Xuất bản {stamp} · Người thay đổi <bdi>{esc(row["actor"])}</bdi></p>'
            f'{policy_reason(row)}{detail}</article>')
    marker = ' aria-current="true"' if selected else ""
    choice = (f'<a class="workspace-button" href="#v{version}"{marker}>'
              f'<strong>v{version}</strong><small>{stamp}</small></a>')
    return choice, html


def policy_history_html(model, receipt):
    device = esc(model["device_id"])
    name = model.get("device_names", {}).get(model["device_id"], fallback(model["device_id"]))
    editor = f"/ui/parent/devices/{device}/policy"
    route = editor + "/history/"
    parts = [history_entry(row, receipt, selected=index == 0) for index, row in enumerate(model["entries"])]
    pages = f'<a href="{route}{model["next_page"]}">Phiên bản cũ hơn</a>' if model["next_page"] else ""
    template = Template((ROOT / "templates" / "policy_history.html").read_text(encoding="utf-8"))
    return template.substitute(
        rail=rail("policy", device=model["device_id"]), device=device, device_name=esc(name), editor=editor, newest=route + "1", pages=pages,
        choices="".join(choice for choice, _ in parts), expiry_ms=refresh_ms(model),
        entries="".join(entry for _, entry in parts)
        or '<p class="panel">Chưa có thay đổi chính sách trong thời hạn lưu 90 ngày.</p>',
    )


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

    @app.get("/ui/parent/devices/{device_id}/policy/history/{page}")
    async def device_history(request: Request, device_id: str, page: str):
        if not safe(request):
            return reply(status=403)
        number = page_number(page)
        if number is None:
            return reply(status=400)
        session = request.cookies.get("session")
        code, model = service.policy_history(session, device_id, number)
        if code != 200:
            return reply(status=code)
        receipt = app.state.policy_delivery.status(session, device_id)[1]
        return HTMLResponse(policy_history_html(model, receipt), headers=HEADERS)
