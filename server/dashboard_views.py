"""Escaped HTML for actual authorized inventory."""
from string import Template
from datetime import datetime,timezone,timedelta
from uuid import uuid4

from server.report_views import ROOT, esc, parent_report_base
from server.workspace import rail
from server.device_names import fallback

PRESENCE = {"online":"Trực tuyến","offline":"Ngoại tuyến","revoked":"Đã thu hồi"}


def last_seen(value):
    return "Chưa nhận được tín hiệu từ thiết bị" if value is None else "Tín hiệu gần nhất lúc " + datetime.fromtimestamp(
        value/1_000_000,timezone(timedelta(hours=7))).strftime("%d/%m/%Y %H:%M:%S UTC+7")


def revocation_form(ident, csrf):
    return ('<details class="revoke"><summary>Thu hồi thiết bị</summary>'
            f'<form method="post" action="/parent/devices/{ident}/revoke" autocomplete="off">'
            f'<input type="hidden" name="csrf" value="{esc(csrf)}">'
            '<p>Máy chủ sẽ từ chối quyền truy cập của thiết bị này. Muốn quản lý lại, bạn cần ghép nối mới.</p>'
            '<p>Máy ngoại tuyến có thể dùng chính sách đã lưu tối đa 72 giờ từ lần xác nhận gần nhất. '
            'Thu hồi không xóa dữ liệu và không gỡ ứng dụng.</p>'
            '<label><input type="checkbox" name="confirmation" value="revoke" required> '
            'Tôi đã kiểm tra đúng thiết bị.</label>'
            '<button type="submit">Xác nhận thu hồi</button></form></details>')


def balance_text(device):
    seconds = device.get("remaining_sec")
    if device["presence"] == "revoked":
        return "Đã thu hồi"
    if seconds is None:
        return "Ngoại tuyến" if device["presence"] == "offline" else "Chờ thiết bị xác nhận"
    hours, rest = divmod(seconds, 3600)
    return f"{hours:02d}:{rest//60:02d}:{rest%60:02d}"


def balance_row(device):
    attrs = ""
    if device.get("balance_until_us") is not None:
        attrs = (f' data-seconds="{device["remaining_sec"]}" data-counting="{int(device["balance_running"])}"'
                 f' data-seen-ms="{device["last_seen"] // 1000}" data-until-ms="{device["balance_until_us"] // 1000}"')
    return (f'<p data-quota>Còn lại hôm nay: <strong{attrs} data-device-balance>{esc(balance_text(device))}</strong>'
            '<small data-balance-note></small></p>')


def device_title(device, ident):
    name = esc(device.get("name") or fallback(device["device_id"]))
    action = "Đặt tên" if device.get("unnamed") else "Đổi tên"
    return (f'<div class="device-heading"><strong data-device-name>{name}</strong>'
            f'<button type="button" class="secondary" data-rename-device disabled>{action}</button></div>'
            f'<details class="device-id"><summary>Mã thiết bị</summary><p class="identifier">{ident}</p></details>')


def pending_device(ident, name):
    action = '<button type="button" data-resume-pair disabled>Tạo mã ghép nối</button>' if name else ""
    return (f'<article class="device pending-device" data-registration="{esc(ident)}">'
            f'<div class="workspace-row"><strong data-device-name>{esc(name or "Không đọc được tên")}</strong>'
            '<span class="status waiting">Chờ ghép nối</span></div>'
            f'<div class="toolbar">{action}'
            '<button type="button" class="secondary" data-cancel-device disabled>Hủy thêm thiết bị</button>'
            '</div></article>')


def device_row(device,policy_enabled,commands_enabled,csrf=None,report_child=None):
    ident = esc(device["device_id"])
    report = ""
    if report_child is not None:
        path = parent_report_base(report_child, device["device_id"])
        report = f'<p><a data-route="reports" href="{esc(path)}/day">Báo cáo máy này</a></p>'
    status = device["presence"]
    policy = f'<p><a data-route="policy" href="/ui/parent/devices/{ident}/policy">Chỉnh sửa chính sách</a></p>' if policy_enabled and status!="revoked" else ""
    remote = f'<p><a data-route="commands" href="/ui/parent/devices/{ident}/commands">Điều khiển từ xa</a></p>' if commands_enabled and status!="revoked" else ""
    revoke = revocation_form(ident, csrf) if csrf and status != "revoked" else ""
    if status == "revoked":
        revoke = '<p class="muted">Máy chủ đã thu hồi quyền. Trạng thái này chưa xác nhận máy đã dừng hoặc xóa dữ liệu.</p>'
    unnamed = " data-unnamed" if device.get("unnamed") else ""
    seen = "" if device["last_seen"] is None else device["last_seen"] // 1000
    return (f'<article class="device" data-device="{ident}"{unnamed}><div class="workspace-row device-top">'
            f'<div data-device-title>{device_title(device, ident)}</div>'
            f'<span class="status {esc(status)}" data-device-presence>{PRESENCE[status]}</span></div>'
            f'<p>Chính sách đã xuất bản: <b data-device-version>{device["published_version"]}</b></p>'
            f'<p class="muted" data-device-seen data-last-seen="{seen}">{esc(last_seen(device["last_seen"]))}</p>'
            f'{balance_row(device)}'
            '<div data-device-actions>'+report+policy+remote+revoke+'</div></article>')


def rename_form(ident, csrf):
    return (f'<details class="rename"><summary>Đổi tên hồ sơ</summary>'
            f'<form method="post" action="/parent/children/{ident}/rename" autocomplete="off">'
            f'<input type="hidden" name="csrf" value="{esc(csrf)}">'
            '<label>Biệt danh mới<input name="alias" required maxlength="40"></label>'
            '<button type="submit">Lưu tên</button></form></details>')


def device_list(child, scope, policy_enabled, commands_enabled, csrf):
    active, revoked = [], []
    for device in child["devices"]:
        group = revoked if device["presence"] == "revoked" else active
        group.append(device_row(device, policy_enabled, commands_enabled, csrf, scope))
    pending = "".join(pending_device(*row) for row in child.get("pending", []))
    hidden = "" if revoked else " hidden"
    return (f'<div class="pending-devices">{pending}</div><div class="devices active-devices">{"".join(active)}</div>'
            '<p class="empty-devices muted">Chưa có thiết bị đang được quản lý.</p>'
            f'<details class="revoked-group"{hidden}><summary>Thiết bị đã thu hồi ({len(revoked)})</summary>'
            f'<div class="devices revoked-devices">{"".join(revoked)}</div></details>')


def child_card(child,reports,policy_enabled,commands_enabled,audit_enabled=False,csrf=""):
    ident = esc(child["child_id"])
    scope = child["child_id"] if reports else None
    devices = device_list(child, scope, policy_enabled, commands_enabled, csrf)
    report = f'<a data-route="profile-report" href="/ui/parent/{ident}/reports/day">Báo cáo ngày / tuần</a>' if reports else ""
    if reports:
        report+=f'<a href="/ui/parent/{ident}/child-sessions">Phiên web của trẻ</a>'
    if audit_enabled:
        report+=f'<a data-route="audit" href="/ui/parent/{ident}/audit/1">Lịch sử thay đổi</a>'
    title = f'<h2>Hồ sơ {ident}</h2>'
    if "alias" in child:
        title = f'<h2 data-profile-label>{esc(child["alias"])}</h2><details class="device-id"><summary>Mã hồ sơ</summary><p class="identifier">{ident}</p></details>'
    edit = rename_form(ident, csrf) if csrf else ""
    return (f'<section class="panel" data-dashboard-child="{ident}">'
            f'<div class="workspace-row"><div>{title}</div><span class="status" data-selected hidden>Đang xem</span></div>'
            f'{edit}<div class="toolbar"><button type="button" data-pair-child="{ident}" disabled>＋ Thêm thiết bị</button>'
            f'<button class="secondary" type="button" data-open-child>Xem chi tiết</button>'
            f'{report}</div>{devices}</section>')


def profile_form(csrf):
    template = Template((ROOT/"templates"/"profile_form.html").read_text(encoding="utf-8"))
    return template.substitute(csrf=esc(csrf), creation_id=uuid4())


def dashboard_page(model,csrf,reports,policy_enabled=False,commands_enabled=False,auth_enabled=False,
                   requests_enabled=False,audit_enabled=False,profiles_enabled=False):
    children = model["children"]
    devices = [d for child in children for d in child["devices"]]
    revoke_csrf = csrf if profiles_enabled else None
    notifications = (ROOT/"templates"/"dashboard_notices.html").read_text(encoding="utf-8") if requests_enabled else ""
    return Template((ROOT/"templates"/"dashboard.html").read_text(encoding="utf-8")).substitute(
        server_ms=model["server_time_utc"] // 1000,
        profile_form=profile_form(csrf) if profiles_enabled else "",
        notifications=notifications, rail=rail("overview", policy=policy_enabled, requests=requests_enabled, reports=reports),
        csrf=esc(csrf),account_actions=account_actions(csrf) if auth_enabled else "",child_count=len(children),device_count=len(devices),
        online_count=sum(d["presence"]=="online" for d in devices),
        children="".join(child_card(c,reports,policy_enabled,commands_enabled,audit_enabled,revoke_csrf)
                         for c in children) or "<p>Chưa có hồ sơ trẻ.</p>")


def account_actions(csrf):
    token = esc(csrf)
    return ('<details class="account-menu"><summary>Tài khoản</summary><div class="account-actions"><form method="post" action="/auth/logout">'
            f'<input type="hidden" name="csrf" value="{token}"><button>Đăng xuất</button></form>'
            '<form method="post" action="/auth/logout-all">'
            f'<input type="hidden" name="csrf" value="{token}">'
            '<button>Đăng xuất tất cả phiên</button></form></div></details>')
