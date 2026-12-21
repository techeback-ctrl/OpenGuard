"""Escaped HTML for actual authorized inventory."""
from string import Template
from datetime import datetime,timezone,timedelta
from uuid import uuid4

from server.report_views import ROOT, esc, parent_report_base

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
            'Tôi đã kiểm tra đúng mã thiết bị.</label>'
            '<button type="submit">Xác nhận thu hồi</button></form></details>')


def balance_text(device):
    seconds = device.get("remaining_sec")
    if device["presence"] == "revoked":
        return "Đã thu hồi"
    if seconds is None:
        return "Ngoại tuyến" if device["presence"] == "offline" else "Chờ thiết bị xác nhận"
    hours, rest = divmod(seconds, 3600)
    return f"{hours:02d}:{rest//60:02d}:{rest%60:02d} · theo tín hiệu gần nhất"


def device_row(device,policy_enabled,commands_enabled,csrf=None,report_child=None):
    ident = esc(device["device_id"])
    report = ""
    if report_child is not None:
        path = parent_report_base(report_child, device["device_id"])
        report = f'<p><a href="{esc(path)}/day">Báo cáo máy này</a></p>'
    status = device["presence"]
    policy = f'<p><a href="/ui/parent/devices/{ident}/policy">Chỉnh sửa chính sách</a></p>' if policy_enabled and status!="revoked" else ""
    remote = f'<p><a href="/ui/parent/devices/{ident}/commands">Điều khiển từ xa</a></p>' if commands_enabled and status!="revoked" else ""
    revoke = revocation_form(ident, csrf) if csrf and status != "revoked" else ""
    if status == "revoked":
        revoke = '<p class="muted">Máy chủ đã thu hồi quyền. Trạng thái này chưa xác nhận máy đã dừng hoặc xóa dữ liệu.</p>'
    return (f'<article class="device" data-device="{ident}"><div><strong>Thiết bị Windows</strong>'
            f'<p class="identifier">{ident}</p></div>'
            f'<span class="status {esc(status)}" data-device-presence>{PRESENCE[status]}</span>'
            f'<p>Chính sách đã xuất bản: <b data-device-version>{device["published_version"]}</b></p>'
            f'<p class="muted" data-device-seen>{esc(last_seen(device["last_seen"]))}</p>'
            f'<p>Còn lại hôm nay: <strong data-device-balance>{esc(balance_text(device))}</strong></p>'
            '<div data-device-actions>'+report+policy+remote+revoke+'</div></article>')


def child_card(child,reports,policy_enabled,commands_enabled,audit_enabled=False,csrf=""):
    ident = esc(child["child_id"])
    scope = child["child_id"] if reports else None
    devices = "".join(device_row(d, policy_enabled, commands_enabled, csrf, scope) for d in child["devices"])
    devices = devices or '<p>Chưa có thiết bị ghép nối.</p>'
    report = f'<a href="/ui/parent/{ident}/reports/day">Báo cáo ngày / tuần</a>' if reports else ""
    if reports:
        report+=f'<a href="/ui/parent/{ident}/child-sessions">Phiên web của trẻ</a>'
    if audit_enabled:
        report+=f'<a href="/ui/parent/{ident}/audit/1">Lịch sử thay đổi</a>'
    title = f'<h2>Hồ sơ {ident}</h2>'
    if "alias" in child:
        title = f'<h2 data-profile-label>{esc(child["alias"])}</h2><p class="identifier">Mã hồ sơ {ident}</p>'
    return (f'<section class="panel" data-dashboard-child="{ident}">{title}<div class="toolbar">{report}'
            f'<button type="button" data-pair-child="{ident}" disabled>Tạo mã ghép nối</button></div>'
            f'<div class="devices">{devices}</div></section>')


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
        profile_form=profile_form(csrf) if profiles_enabled else "",
        notifications=notifications,
        csrf=esc(csrf),account_actions=account_actions(csrf) if auth_enabled else "",child_count=len(children),device_count=len(devices),
        online_count=sum(d["presence"]=="online" for d in devices),
        children="".join(child_card(c,reports,policy_enabled,commands_enabled,audit_enabled,revoke_csrf)
                         for c in children) or "<p>Chưa có hồ sơ trẻ.</p>")


def account_actions(csrf):
    token = esc(csrf)
    return ('<div class="account-actions"><form method="post" action="/auth/logout">'
            f'<input type="hidden" name="csrf" value="{token}"><button>Đăng xuất</button></form>'
            '<form method="post" action="/auth/logout-all">'
            f'<input type="hidden" name="csrf" value="{token}">'
            '<button>Đăng xuất tất cả phiên</button></form></div>')
