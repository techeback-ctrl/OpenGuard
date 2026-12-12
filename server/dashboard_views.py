"""Escaped HTML for actual authorized inventory."""
from string import Template
from datetime import datetime,timezone

from server.report_views import ROOT,esc

PRESENCE = {"online":"Trực tuyến","offline":"Ngoại tuyến","revoked":"Đã thu hồi"}


def last_seen(value):
    return "Chưa có heartbeat" if value is None else datetime.fromtimestamp(
        value/1_000_000,timezone.utc).strftime("%d/%m/%Y %H:%M:%S UTC")


def device_row(device,policy_enabled,commands_enabled):
    ident = esc(device["device_id"])
    status = device["presence"]
    policy = f'<p><a href="/ui/parent/devices/{ident}/policy">Chỉnh sửa chính sách</a></p>' if policy_enabled and status!="revoked" else ""
    remote = f'<p><a href="/ui/parent/devices/{ident}/commands">Điều khiển từ xa</a></p>' if commands_enabled and status!="revoked" else ""
    return (f'<article class="device" data-device="{ident}"><div><strong>Thiết bị Windows</strong>'
            f'<p class="identifier">{ident}</p></div>'
            f'<span class="status {esc(status)}">{PRESENCE[status]}</span>'
            f'<p>Policy đã xuất bản: <b>{device["published_version"]}</b></p>'
            f'<p class="muted">{esc(last_seen(device["last_seen"]))}</p>'
            '<p class="muted">Heartbeat không xác nhận policy đã áp dụng hoặc quota còn lại.</p>'+policy+remote+'</article>')


def child_card(child,reports,policy_enabled,commands_enabled,audit_enabled=False):
    ident = esc(child["child_id"])
    devices = "".join(device_row(d,policy_enabled,commands_enabled) for d in child["devices"]) or '<p>Chưa có thiết bị ghép nối.</p>'
    report = f'<a href="/ui/parent/{ident}/reports/day">Báo cáo ngày / tuần</a>' if reports else ""
    if reports:
        report+=f'<a href="/ui/parent/{ident}/child-sessions">Phiên web của trẻ</a>'
    if audit_enabled:
        report+=f'<a href="/ui/parent/{ident}/audit/1">Lịch sử thay đổi</a>'
    return (f'<section class="panel"><h2>Hồ sơ {ident}</h2><div class="toolbar">{report}'
            f'<button type="button" data-pair-child="{ident}" disabled>Tạo mã ghép nối</button></div>'
            f'<div class="devices">{devices}</div></section>')


def dashboard_page(model,csrf,reports,policy_enabled=False,commands_enabled=False,auth_enabled=False,requests_enabled=False,audit_enabled=False):
    children = model["children"]
    devices = [d for child in children for d in child["devices"]]
    return Template((ROOT/"templates"/"dashboard.html").read_text(encoding="utf-8")).substitute(
        requests_link='<a href="/ui/parent/requests">Yêu cầu của trẻ</a>' if requests_enabled else "",
        csrf=esc(csrf),account_actions=account_actions(csrf) if auth_enabled else "",child_count=len(children),device_count=len(devices),
        online_count=sum(d["presence"]=="online" for d in devices),
        children="".join(child_card(c,reports,policy_enabled,commands_enabled,audit_enabled) for c in children) or "<p>Chưa có hồ sơ trẻ.</p>")


def account_actions(csrf):
    token = esc(csrf)
    return ('<div class="account-actions"><form method="post" action="/auth/logout">'
            f'<input type="hidden" name="csrf" value="{token}"><button>Đăng xuất</button></form>'
            '<form method="post" action="/auth/logout-all">'
            f'<input type="hidden" name="csrf" value="{token}">'
            '<button>Đăng xuất tất cả phiên</button></form></div>')
