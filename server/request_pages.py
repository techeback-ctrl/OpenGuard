"""Escaped server-rendered request forms and status; no client-side authority."""
from string import Template
from uuid import uuid4
from datetime import timezone

from server.workspace import rail
from server.report_views import ROOT,esc,date_time
from shared.requests import UNVERIFIED_GRANT, EXTRA_CTA, DOMAIN_CTA, MAX_PAGE

STATUS={"pending":"Đang chờ phụ huynh","granted":"Đã chấp thuận","denied":"Đã từ chối"}
EFFECT={"queued":"Chờ thiết bị xác nhận","applied":"Thiết bị đã xác nhận cộng giờ",
        "rejected":"Ứng dụng đã từ chối lệnh","expired":"Lệnh hết hạn","unavailable":UNVERIFIED_GRANT,
        "published":"Đã xuất bản chính sách. Chưa xác nhận áp dụng","superseded":"Chính sách đã được thay thế bởi phiên bản mới"}


def hidden(name,value):
    return f'<input type="hidden" name="{esc(name)}" value="{esc(value)}">'


def child_form(devices,csrf,kind,names=None):
    names = names or {}
    options="".join(f'<option value="{esc(d)}">{esc(names.get(d, d))}</option>' for d in devices)
    if not options:
        return '<p>Em chưa có thiết bị đang được quản lý.</p>'
    fields=hidden("csrf",csrf)+hidden("request_id",uuid4())+hidden("kind",kind)
    fields+=f'<label>Thiết bị<select name="device_id" required>{options}</select></label>'
    if kind=="extra_time":
        fields+=hidden("subject_type","")+hidden("subject","")
        label=EXTRA_CTA
        fields+='<p>Bố mẹ có thể chọn cộng 15 phút, 30 phút hoặc 60 phút.</p>'
    else:
        fields+=('<label>Loại<select name="subject_type" required><option value="domain">Tên miền</option>'
                 '<option value="app">Ứng dụng</option></select></label>'
                 '<label>Tên miền đăng ký hoặc tên ứng dụng .exe<input name="subject" maxlength="253" pattern="[A-Za-z0-9.\\-]+" required '
                 'autocomplete="off" placeholder="example.com.vn"></label>')
        label=DOMAIN_CTA
    return (f'<section class="panel"><h2>{label}</h2><form method="post" action="/ui/child/requests/create" '
            f'data-kind="{kind}">{fields}<button type="submit">{label}</button></form></section>')


def parent_actions(row,csrf):
    ident=esc(row["request_id"])
    forms=[]
    for action,label in (("grant","Chấp thuận"),("deny","Từ chối")):
        if action == "grant" and row.get("needs_resubmission"):
            continue
        if row.get("subject_type") == "app":
            label = "Cho phép ứng dụng" if action == "grant" else "Giữ chặn"
        version=row["current_version"] if action=="grant" and row["kind"]=="mistaken_block" else ""
        fields=hidden("csrf",csrf)+hidden("decision",action)+hidden("expected_version",version)
        if row.get("subject_type") == "app" and action == "grant":
            fields += hidden("appeal", "app")
        text="Xác nhận quyết định này"
        if action=="grant" and row["kind"]=="extra_time":
            fields += ('<label>Thời gian cấp thêm<select name="minutes" required>'
                       '<option value="15">15 phút</option><option value="30">30 phút</option>'
                       '<option value="60">60 phút</option></select></label>')
            text="Cộng thời gian dùng chung hôm nay cho thiết bị này"
        if action=="grant" and row["kind"]=="mistaken_block":
            text = (f'Duyệt báo chặn nhầm · v{version} → v{version + 1}. '
                    f'Cho phép {row["subject"]} kể cả khi hết giờ. Giữ nguyên các quy tắc khác.')
        elif action == "deny" and row.get("subject_type") == "app":
            text="Từ chối yêu cầu và giữ nguyên chính sách hiện tại."
        forms.append(f'<form method="post" action="/ui/parent/requests/{ident}/decision" data-decision="{action}">'
                     f'{fields}<label><input type="checkbox" name="confirmation" value="yes" required> {esc(text)}</label>'
                     f'<button type="submit">{label}</button></form>')
    return '<div class="two request-actions">'+"".join(forms)+"</div>"


def request_card(row,parent,csrf,names=None):
    names = names or {}
    title="Xin thêm giờ" if row["kind"]=="extra_time" else "Báo chặn nhầm · "+row["subject"]
    effect=row["effect"]
    status=EFFECT.get(effect["status"],"Chưa xác minh") if effect else "Chưa có tác động"
    label = STATUS[row["status"]]
    if row.get("needs_resubmission"):
        label = "Cần gửi lại từ thiết bị"
        status = ("Thiết bị chưa xác minh được tệp. Chọn Giữ chặn để đóng yêu cầu cũ, "
                  "sau đó nhờ trẻ mở lại ứng dụng và gửi yêu cầu từ thông báo chặn."
                  if parent else "Nhờ bố mẹ đóng yêu cầu cũ, sau đó mở lại ứng dụng và gửi từ thông báo chặn.")
    if effect and effect["type"] == "add15":
        title += f' · Đã duyệt {effect.get("minutes", 15)} phút'
    if effect and effect["type"]=="policy":
        status+=f' · Phiên bản v{effect["version"]} · Duyệt báo chặn nhầm'
    created=date_time(row["requested_at"],timezone.utc)
    decided=date_time(row["decided_at"],timezone.utc) if row["decided_at"] is not None else "Chưa quyết định"
    buttons=parent_actions(row,csrf) if parent and row["status"]=="pending" else ""
    return (f'<article class="panel request-card" id="request-{esc(row["request_id"])}" data-request-id="{esc(row["request_id"])}" '
            f'data-status="{esc(row["status"])}" data-effect="{esc(effect["status"] if effect else "none")}">'
            f'<h2>{esc(title)}</h2><p class="status">{esc(label)}</p>'
            f'<p class="identifier">Hồ sơ {esc(row["child_id"])} · Thiết bị {esc(names.get(row["device_id"], row["device_id"]))}</p>'
            f'<p>{esc(status)}</p><p class="muted">Gửi: {esc(created)} · Phản hồi: {esc(decided)}</p>{buttons}</article>')


def history_links(model,role):
    page=model["page"]
    route="/ui/"+role+"/requests"
    links=[f'<a href="{route}">Mới nhất</a>']
    if page>1:
        links.append(f'<a href="{route}/page/{page-1}">Trang trước</a>')
    if model["truncated"] and page<MAX_PAGE:
        links.append(f'<a href="{route}/page/{page+1}">Trang sau</a>')
    return f'<p>Trang {page} · tối đa 100 yêu cầu mỗi trang · 90 ngày</p><nav>'+" · ".join(links)+"</nav>"


def render(model,role,csrf,message=""):
    parent=role=="parent"
    home="/ui/parent" if parent else "/ui/child/reports/day"
    title="Yêu cầu của trẻ" if parent else "Yêu cầu của em"
    names = model.get("device_names", {})
    forms="" if parent else "".join(child_form(model["devices"],csrf,kind,names)
                                    for kind in ("extra_time","mistaken_block"))
    rows="".join(request_card(row,parent,csrf,names) for row in model["requests"]) or "<p>Chưa có yêu cầu.</p>"
    warning=history_links(model,role)
    notices = (ROOT/"templates"/"dashboard_notices.html").read_text(encoding="utf-8") if parent else ""
    return Template((ROOT/"templates"/"requests.html").read_text(encoding="utf-8")).substitute(
        workspace_class="parent-workspace" if parent else "", rail=rail("requests") if parent else "",
        workspace_css='<link rel="stylesheet" href="/ui/dashboard-assets/workspace.css">' if parent else "",
        notifications=notices, parent_csrf=esc(csrf) if parent else "", session_check=esc(csrf),
        title=title,home=home,role="Phụ huynh" if parent else "Góc của em",forms=forms,
        rows=rows,warning=warning,updated=esc(date_time(model["server_time_utc"],timezone.utc)),message=esc(message),
        route="/ui/"+role+"/requests")
