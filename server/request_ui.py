"""Native same-origin request forms backed by the exact JSON API state machine."""
from fastapi import Request
from fastapi.responses import HTMLResponse,RedirectResponse
from starlette.concurrency import run_in_threadpool

from server.auth_forms import read_form,same_origin
from server.enrollment_api import reply
from server.report_ui import HEADERS,safe
from server.request_pages import render
from shared.request_domains import normalize_input
from shared.requests import valid_page

FORM_HEADERS={**HEADERS,"Referrer-Policy":"same-origin"}


def page(service,role,session,status=200,message="",position=1):
    code,value=service.list(role,session,position,html=True)
    if code!=200:
        return reply(status=code)
    return HTMLResponse(render(value,role,service.enrollment.csrf(session),message),
                        status_code=status,headers=FORM_HEADERS)


def result(service,role,session,code):
    if code==200:
        return RedirectResponse("/ui/"+role+"/requests",status_code=303,headers=FORM_HEADERS)
    if code==403:
        return reply(status=403)
    message={400:"Yêu cầu không hợp lệ. Kiểm tra tên ứng dụng hoặc tên miền.",
             409:"Yêu cầu hoặc chính sách đã thay đổi, quy tắc không khớp chính xác hoặc thiết bị không còn hợp lệ. Hãy xem lại.",
             429:"Đã có quá nhiều yêu cầu chờ duyệt."}.get(code,"Chưa xác minh được kết quả. Kiểm tra danh sách trước khi gửi lại.")
    return page(service,role,session,code,message)


def history_page(request,service,role,position=1):
    if not safe(request):
        return reply(status=403)
    if not valid_page(position):
        return reply(status=400)
    return page(service,role,request.cookies.get("session"),position=position)

def register_request_ui(app,service):
    @app.get("/ui/child/requests")
    async def child_page(request: Request):
        return history_page(request,service,"child")

    @app.get("/ui/child/requests/page/{position}")
    async def child_history(request: Request,position: int):
        return history_page(request,service,"child",position)

    @app.get("/ui/parent/requests")
    async def parent_page(request: Request):
        return history_page(request,service,"parent")

    @app.get("/ui/parent/requests/page/{position}")
    async def parent_history(request: Request,position: int):
        return history_page(request,service,"parent",position)

    from server.appeal_picker import register_appeal_picker
    register_appeal_picker(app, service, FORM_HEADERS, result)
    register_request_forms(app,service)


def register_request_forms(app,service):
    @app.post("/ui/child/requests/create")
    async def create(request: Request):
        if not same_origin(request):
            return reply(status=403)
        session=request.cookies.get("session")
        form=await read_form(request,{"csrf","request_id","device_id","kind","subject_type","subject"})
        if form is None:
            return reply(status=400)
        csrf=form.pop("csrf")
        for field in ("subject_type","subject"):
            form[field]=form[field] or None
        if form["subject"] is not None:
            form["subject"]=normalize_input(form["subject"])
        code,_=service.create(form,session=session,csrf=csrf)
        return result(service,"child",session,code)

    @app.post("/ui/parent/requests/{request_id}/decision")
    async def decide(request: Request,request_id: str):
        if not same_origin(request):
            return reply(status=403)
        session=request.cookies.get("session")
        form=await read_form(request,{"csrf","decision","expected_version","confirmation"}, optional={"minutes", "appeal"})
        if form is None or form["confirmation"]!="yes":
            return reply(status=400)
        raw=form["expected_version"]
        if raw and (not raw.isascii() or not raw.isdecimal() or len(raw)>19):
            return reply(status=400)
        data={"decision":form["decision"],"expected_version":int(raw) if raw else None}
        if "minutes" in form:
            if form["minutes"] not in ("15", "30", "60"):
                return reply(status=400)
            data["minutes"] = int(form["minutes"])
        code,_ = await run_in_threadpool(
            service.decide, session, form["csrf"], request_id, data,
            request.client.host if request.client else None)
        return await run_in_threadpool(decision_result, service, session, code, form)


def decision_result(service, session, code, form):
    if code == 409 and form["decision"] == "grant" and form.get("appeal") == "app":
        return page(service, "parent", session, 409,
                    "Chưa thể duyệt. Hãy kiểm tra lại chính sách và thiết bị. Nếu ứng dụng chưa được xác minh, "
                    "chọn Giữ chặn cho yêu cầu cũ rồi nhờ trẻ mở lại ứng dụng và gửi yêu cầu từ thông báo mới.")
    return result(service, "parent", session, code)
