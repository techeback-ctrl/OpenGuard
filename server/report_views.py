"""Escaped, same-origin HTML rendering of actual authorized report data."""
from html import escape
from pathlib import Path
from string import Template
from uuid import uuid4
from zoneinfo import ZoneInfo

from server.workspace import rail
from server.device_names import fallback
from shared.reporting import from_us

ROOT = Path(__file__).parent


def esc(value):
    return escape(str(value), quote=True)


def duration(seconds):
    return f"{seconds//3600} giờ {(seconds%3600)//60} phút {seconds%60} giây"


def activity_duration(seconds):
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    parts = ((hours, "giờ"), (minutes, "phút"), (seconds, "giây"))
    return " ".join(f"{n} {unit}" for n, unit in parts if n) or "0 giây"


def countdown(seconds):
    if seconds is None:
        return "Không có dữ liệu lưu trữ"
    return f"{seconds//86400} ngày {duration(seconds%86400)}"


def date_time(value, zone):
    return from_us(value, zone).strftime("%d/%m/%Y %H:%M:%S %Z")


def expiry_markup(value, zone):
    if value is None:
        return "<p>Chưa có dữ liệu</p>"
    return (f'<time id="expiry" datetime="{esc(from_us(value,zone).isoformat())}">'
            f'{esc(date_time(value,zone))}</time>')


def table(rows, field, heading, formatter=str):
    if not rows:
        return '<p class="muted">Chưa có dữ liệu trong kỳ này.</p>'
    cells = "".join(f"<tr><td>{esc(row['subject'])}</td><td>{esc(formatter(row[field]))}</td></tr>"
                    for row in rows)
    return f'<table><thead><tr><th scope="col">Tên</th><th scope="col">{esc(heading)}</th></tr></thead><tbody>{cells}</tbody></table>'


def daily_chart(days):
    app_max = max(1, *(d["app_duration_sec"] for d in days))
    dns_max = max(1, *(d["domain_query_count"] for d in days))
    blocks = []
    for d in days:
        app, dns = d["app_duration_sec"], d["domain_query_count"]
        blocks.append(f'<div class="chart-row"><strong>{esc(d["date"])}</strong>'
                      f'<div>Ứng dụng: {esc(activity_duration(app))}<meter min="0" max="{app_max}" value="{app}" aria-label="Thời lượng ứng dụng"></meter></div>'
                      f'<div>DNS: {dns}<meter min="0" max="{dns_max}" value="{dns}" aria-label="Số truy vấn DNS"></meter></div>'
                      f'<div>Chặn: {d["blocked_count"]}</div></div>')
    return "".join(blocks)


def receipt_markup(deletion, zone,generation=0, names=None):
    if deletion is None:
        return '<p>Biên nhận cũ đã hết hạn hoặc không còn sẵn có.</p>' if generation else '<p>Chưa có yêu cầu xóa dữ liệu.</p>'
    confirmed = deletion["server_status"] == "confirmed"
    label = "Đã xác nhận toàn bộ thiết bị" if confirmed else "Máy chủ đã xóa · Còn chờ thiết bị xác nhận"
    names = names or {}
    rows = "".join(f'<tr><td>{esc(names.get(d["device_id"], fallback(d["device_id"])))}</td>'
                   f'<td>{esc("Đã thu hồi" if d["device_status"]=="revoked" else "Đã ghép nối")}</td>'
                   f'<td>{esc(date_time(d["ack_at"],zone) if d["ack_at"] is not None else "Chờ thiết bị xác nhận")}</td></tr>'
                   for d in deletion["devices"])
    return (f'<div id="deletion-receipt" data-status="{esc(deletion["server_status"])}">'
            f'<p class="status-tag{"" if confirmed else " pending"}">{label}</p>'
            f'<p>Generation {deletion["generation"]} · Mốc xóa {esc(date_time(deletion["deleted_through"],zone))}</p>'
            f'<table><thead><tr><th scope="col">Thiết bị</th><th scope="col">Trạng thái ghép nối</th>'
            f'<th scope="col">Xác nhận xóa</th></tr></thead><tbody>{rows}</tbody></table></div>')


def controls(data, csrf, path, zone):
    child = esc(data["child_id"])
    return (f'<section class="panel danger"><h2>Xóa toàn bộ dữ liệu hoạt động của trẻ</h2>'
            f'<p>Không xóa tài khoản, chính sách hoặc hạn mức. Thiết bị ngoại tuyến cần xác nhận khi kết nối lại.</p>'
            f'{receipt_markup(data["deletion"],zone,data["generation"],data.get("browser_scope",{}).get("names"))}'
            f'<form id="delete-form" method="post" action="{esc(path)}/delete" data-api="/children/{child}/delete-data">'
            f'<input type="hidden" name="csrf" value="{esc(csrf)}">'
            f'<input type="hidden" name="idempotency_key" value="{uuid4()}">'
            f'<input type="hidden" name="expected_generation" value="{data["generation"]}">'
            f'<label><input type="checkbox" name="confirmation" value="yes" required> Tôi xác nhận xóa toàn bộ dữ liệu hoạt động hiện tại của trẻ này.</label>'
            f'<button type="submit">Xóa dữ liệu</button></form></section>')


def nav(base, period, parent):
    links = []
    for p, label in (("day", "Hôm nay"), ("week", "Tuần này")):
        current = ' aria-current="page"' if p == period else ""
        tab = f' data-report-tab="{p}"' if parent else ""
        links.append(f'<a href="{esc(base)}/{p}"{current}{tab}>{label}</a>')
    return "".join(links)


def parent_report_base(child, device=None):
    suffix = "" if device is None else "/devices/" + device
    return "/ui/parent/" + child + suffix + "/reports"


def report_scope(data, parent):
    if not parent:
        return ("/ui/child/reports", "Hôm nay em đã dùng gì?",
                "Em đang xem hoạt động trên tất cả các máy. Dữ liệu chưa gửi sẽ được cập nhật sau.", "")
    child, device = data["child_id"], data["device_id"]
    base = parent_report_base(child, device)
    scope = data.get("browser_scope", {})
    alias = esc(scope.get("alias") or ("Hồ sơ " + child))
    title = "Báo cáo của trẻ" if device is None else "Báo cáo thiết bị"
    if device is None:
        return base, title, alias + " · Tất cả thiết bị", device_scope_picker(data)
    total = parent_report_base(child) + "/" + data["period"]
    link = f'<a class="all-devices" href="{esc(total)}">Xem tất cả thiết bị</a>'
    name = scope.get("names", {}).get(device, fallback(device))
    description = f'{alias} · <bdi>{esc(name)}</bdi>'
    identifier = f'<details class="device-id"><summary>Mã thiết bị</summary><p>{esc(device)}</p></details>'
    return base, title, description, identifier + device_scope_picker(data) + link


def device_scope_picker(data):
    scope = data.get("browser_scope", {})
    devices = scope.get("devices", [])
    if not devices:
        return ""
    total = parent_report_base(data["child_id"])
    names = scope.get("names", {})
    items = [(None, "Tất cả thiết bị")] + [(d, names.get(d, fallback(d))) for d in devices]
    options = []
    for device, label in items:
        base = total if device is None else parent_report_base(data["child_id"], device)
        selected = " selected" if device == data["device_id"] else ""
        options.append(f'<option value="{esc(base)}/"{selected}>{esc(label)}</option>')
    return '<label class="report-device">Thiết bị<select data-report-device>' + "".join(options) + "</select></label>"


def web_table(rows, zone):
    body = []
    for row in rows:
        allowed, blocked = row["allowed"], row["blocked"]
        element = (f'<tr data-web-row data-allowed="{allowed}" data-blocked="{blocked}">'
                   f'<th scope="row"><bdi>{esc(row["subject"])}</bdi>'
                   f'<small>{esc(date_time(row["last_seen"], zone))}</small></th>'
                   f'<td class="web-allowed">{allowed}</td><td class="web-blocked">{blocked}</td></tr>')
        body.append(element)
    return ('<table class="web-table"><thead><tr><th scope="col">Tên miền · lần ghi nhận cuối</th>'
            '<th scope="col">Được phép</th><th scope="col">Bị chặn</th></tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table>')


def related_links(data, parent, requests_enabled, audit_enabled):
    role = "parent" if parent else "child"
    links = []
    if requests_enabled:
        tab = ' data-report-tab="requests"' if parent else ""
        links.append(f'<a href="/ui/{role}/requests"{tab}>Yêu cầu &amp; phản hồi</a>')
    if not parent:
        links.append('<a href="/ui/child/session">Phiên web / Đăng xuất</a>')
    if audit_enabled:
        route = f'/ui/parent/{esc(data["child_id"])}/audit/1' if parent else "/ui/child/audit/1"
        tab = ' data-report-tab="audit"' if parent else ""
        links.append(f'<a href="{route}"{tab}>Lịch sử thay đổi</a>')
    return "".join(links)


def report_page(data, *, parent, csrf=None, requests_enabled=False, audit_enabled=False):
    zone = ZoneInfo(data["timezone"])
    base, title, description, all_devices = report_scope(data, parent)
    total = data["device_id"] is None
    path = base + "/" + data["period"]
    remaining = data["remaining_seconds"]
    values = {"rail": rail("reports", device=data["device_id"], report=path,
                          requests=requests_enabled, policy=audit_enabled) if parent else "",
              "workspace_class": "parent-workspace report-page" if parent else "",
              "request_link": related_links(data, parent, requests_enabled, audit_enabled),
              "home": "/ui/parent" if parent else esc(path), "role": "Phụ huynh" if parent else "Góc của em",
              "script": "report_tabs.js" if parent else "reports.js",
              "nav_label": "Chế độ báo cáo" if parent else "Kỳ báo cáo",
              "nav_data": " data-report-tabs" if parent else "",
              "page_title": title, "description": description, "all_devices": all_devices,
              "duration_note": ("Cộng thời gian trên mọi máy, kể cả khi dùng cùng lúc."
                                if total else "Chỉ tính ứng dụng đang được sử dụng."),
              "tabs": nav(base, data["period"], parent), "freshness": esc(date_time(data["server_time_utc"],zone)),
              "app_seconds": data["app_duration_sec"], "app_duration": activity_duration(data["app_duration_sec"]),
              "dns_count": data["domain_query_count"], "blocked_app_count": data["blocked_app_count"],
              "blocked_domain_count": data["blocked_domain_count"], "daily": daily_chart(data["days"]),
              "apps": table(data["top_apps"],"duration_sec","Thời lượng",activity_duration),
              "workspace_css": '<link rel="stylesheet" href="/ui/dashboard-assets/workspace.css">' if parent else "",
              "web": web_table(data.get("web_rows", []), zone),
              "web_empty": "" if not data.get("web_rows") else " hidden",
              "blocked_apps": table(data["blocked_apps"],"blocked_count","Số lần chặn"),
              "expiry": expiry_markup(data["next_expiry_utc"],zone), "remaining": "" if remaining is None else remaining,
              "countdown": countdown(remaining), "parent_controls": controls(data,csrf,path,zone) if parent and total else "",
              "scope": "Tất cả thiết bị của trẻ" if total else "Chỉ thiết bị đã chọn", "timezone": esc(data["timezone"])}
    return Template((ROOT/"templates"/"reports.html").read_text(encoding="utf-8")).substitute(values)


def parent_index(children):
    links = "".join(f'<li><a href="/ui/parent/{esc(child)}/reports/day">Hồ sơ {esc(child)}</a></li>'
                    for child in children)
    body = f"<ul>{links}</ul>" if links else "<p>Chưa có hồ sơ trẻ được liên kết.</p>"
    return Template((ROOT/"templates"/"report_index.html").read_text(encoding="utf-8")).substitute(children=body)
