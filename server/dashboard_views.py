"""Escaped HTML for actual authorized inventory."""
from string import Template
from datetime import datetime,timezone,timedelta
from uuid import uuid4

from server.report_views import ROOT, esc, parent_report_base
from server.workspace import icon, rail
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


def more_options(name, actions):
    return ('<details class="profile-more">'
            f'<summary aria-label="Tùy chọn {name}">{icon("more")}</summary>'
            f'<div class="profile-options"><strong data-menu-name>{name}</strong>{actions}</div></details>')


def device_title(name, paired=True):
    seen = '<small data-short-seen></small>' if paired else ''
    return (f'<div class="profile-machine" data-device-title>{icon("monitor")}'
            f'<div><strong data-device-name>{name}</strong>{seen}</div></div>')


def pending_device(ident, name):
    label = esc(name or "Không đọc được tên")
    action = (f'<button type="button" class="secondary" data-resume-pair disabled '
              f'aria-label="Tạo mã cho {label}">{icon("key")}Tạo mã</button>') if name else ""
    cancel = '<button type="button" class="secondary" data-cancel-device disabled>Hủy thêm thiết bị</button>'
    return (f'<article class="device pending-device" data-registration="{esc(ident)}">'
            f'{device_title(label, False)}<span class="status waiting">Chờ ghép nối</span>'
            f'{action}{more_options(label, cancel)}</article>')


def device_information(device, ident):
    action = "Đặt tên" if device.get("unnamed") else "Đổi tên"
    seen = "" if device["last_seen"] is None else device["last_seen"] // 1000
    return (f'<button type="button" class="secondary" data-rename-device disabled>{action}</button>'
            '<details class="device-id"><summary>Thông tin thiết bị</summary>'
            f'<p class="identifier">Mã thiết bị <bdi>{ident}</bdi></p>'
            f'<p>Chính sách đã xuất bản: <b data-device-version>{device["published_version"]}</b></p>'
            f'<p data-device-seen data-last-seen="{seen}">{esc(last_seen(device["last_seen"]))}</p>'
            f'{balance_row(device)}</details>')


def device_row(device,policy_enabled,commands_enabled,csrf=None,report_child=None):
    ident = esc(device["device_id"])
    name = esc(device.get("name") or fallback(device["device_id"]))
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
    actions = device_information(device, ident) + '<div data-device-actions>'+report+policy+remote+revoke+'</div>'
    return (f'<article class="device" data-device="{ident}"{unnamed}>{device_title(name)}'
            f'<span class="status {esc(status)}" data-device-presence>{PRESENCE[status]}</span>'
            f'<a data-profile-detail aria-label="Chi tiết {name}" href="#overview/{ident}">Chi tiết{icon("right")}</a>'
            f'{more_options(name, actions)}</article>')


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
            '<p class="empty-devices muted">Chưa có máy nào được ghép nối. Chọn “Thêm thiết bị” để đặt tên máy Windows.</p>'
            f'<details class="revoked-group"{hidden}><summary>Đã thu hồi ({len(revoked)})</summary>'
            f'<div class="devices revoked-devices">{"".join(revoked)}</div></details>')


def child_options(ident, name, reports, audit_enabled, csrf):
    report = f'<a data-route="profile-report" href="/ui/parent/{ident}/reports/day">Báo cáo ngày / tuần</a>' if reports else ""
    if reports:
        report+=f'<a href="/ui/parent/{ident}/child-sessions">Phiên web của trẻ</a>'
    if audit_enabled:
        report+=f'<a data-route="audit" href="/ui/parent/{ident}/audit/1">Lịch sử thay đổi</a>'
    edit = rename_form(ident, csrf) if csrf else ""
    info = ('<details class="device-id"><summary>Thông tin hồ sơ</summary>'
            f'<p class="identifier">Mã hồ sơ <bdi>{ident}</bdi></p></details>')
    detail = '<button class="secondary" type="button" data-open-child>Xem chi tiết</button>'
    return more_options(name, edit + info + detail + report)


def child_card(child,reports,policy_enabled,commands_enabled,audit_enabled=False,csrf=""):
    ident = esc(child["child_id"])
    scope = child["child_id"] if reports else None
    devices = device_list(child, scope, policy_enabled, commands_enabled, csrf)
    name = esc(child.get("alias", "Hồ sơ " + child["child_id"]))
    label = " data-profile-label" if "alias" in child else ""
    options = child_options(ident, name, reports, audit_enabled, csrf)
    return (f'<section class="panel" data-dashboard-child="{ident}" aria-labelledby="child-name-{ident}">'
            '<div class="profile-heading"><span class="avatar" aria-hidden="true"></span>'
            f'<div class="profile-title"><h2 id="child-name-{ident}"{label}>{name}</h2>'
            '<small data-profile-summary></small><span class="status" data-selected hidden>Đang xem</span></div>'
            f'<button type="button" class="secondary" data-pair-child="{ident}" disabled aria-label="Thêm thiết bị cho {name}">'
            f'{icon("plus")}Thêm thiết bị</button>{options}'
            f'<button type="button" class="secondary" data-profile-toggle aria-expanded="false" '
            f'aria-controls="child-machines-{ident}" aria-label="Thiết bị của {name}">{icon("down")}</button></div>'
            f'<div class="profile-machines" id="child-machines-{ident}" hidden>{devices}</div></section>')


def profile_form(csrf):
    template = Template((ROOT/"templates"/"profile_form.html").read_text(encoding="utf-8"))
    return template.substitute(csrf=esc(csrf), creation_id=uuid4())


def dashboard_page(model,csrf,reports,policy_enabled=False,commands_enabled=False,auth_enabled=False,
                   requests_enabled=False,audit_enabled=False,profiles_enabled=False):
    children = model["children"]
    devices = [d for child in children for d in child["devices"] if d["presence"] != "revoked"]
    revoke_csrf = csrf if profiles_enabled else None
    notifications = (ROOT/"templates"/"dashboard_notices.html").read_text(encoding="utf-8") if requests_enabled else ""
    return Template((ROOT/"templates"/"dashboard.html").read_text(encoding="utf-8")).substitute(
        server_ms=model["server_time_utc"] // 1000,
        trends=(ROOT/"templates"/"family_reports.html").read_text(encoding="utf-8") if reports else "",
        profile_form=profile_form(csrf) if profiles_enabled else "",
        notifications=notifications, requests_enabled="true" if requests_enabled else "false",
        rail=rail("overview", policy=policy_enabled, reports=reports),
        csrf=esc(csrf),account_actions=account_actions(csrf) if auth_enabled else "",child_count=len(children),device_count=len(devices),
        online_count=sum(d["presence"]=="online" for d in devices),
        pending_count=sum(len(c.get("pending", ())) for c in children),
        children="".join(child_card(c,reports,policy_enabled,commands_enabled,audit_enabled,revoke_csrf)
                         for c in children) or "<p>Chưa có hồ sơ trẻ.</p>")


def account_actions(csrf):
    token = esc(csrf)
    return ('<details class="account-menu"><summary>Tài khoản</summary><div class="account-actions"><form method="post" action="/auth/logout">'
            f'<input type="hidden" name="csrf" value="{token}"><button>Đăng xuất</button></form>'
            '<form method="post" action="/auth/logout-all">'
            f'<input type="hidden" name="csrf" value="{token}">'
            '<button>Đăng xuất tất cả phiên</button></form></div></details>')
