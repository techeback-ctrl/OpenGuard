"""Native same-origin child web handoff and explicit session revocation."""
from string import Template

from fastapi import Request
from fastapi.responses import HTMLResponse,RedirectResponse

from server.auth_forms import new_challenge,valid_challenge,read_form,same_origin,CHALLENGE_SECONDS
from server.auth_ui import COOKIE,valid_session_csrf
from server.device_api import bearer,read_object
from server.enrollment_api import reply
from server.report_ui import HEADERS,safe
from server.report_views import ROOT,esc
from server.session import SESSION_SECONDS

FORM_HEADERS={**HEADERS,"Referrer-Policy":"same-origin"}


def login_page(auth,status=200,message=""):
    challenge,csrf=new_challenge(auth)
    template=Template((ROOT/"templates"/"child_login.html").read_text(encoding="utf-8"))
    response=HTMLResponse(template.substitute(csrf=esc(csrf),message=esc(message)),
                          status_code=status,headers=FORM_HEADERS)
    response.set_cookie("ogk_child_login",challenge,max_age=CHALLENGE_SECONDS,
                        secure=True,httponly=True,samesite="lax",path="/auth/child/redeem")
    if status==429:
        response.headers["Retry-After"]="60"
    return response


def session_page(child,csrf,parent=False):
    path="/ui/parent/"+esc(child)+"/child-sessions" if parent else "/auth/child/logout"
    title="Thu hồi phiên web của trẻ" if parent else "Phiên web của em"
    home="/ui/parent" if parent else "/ui/child/reports/day"
    confirmation=('<label><input type="checkbox" name="confirmation" value="yes" required>'
                  ' Xác nhận thu hồi tất cả phiên web và mã chưa sử dụng của hồ sơ này.</label>') if parent else ""
    template=Template((ROOT/"templates"/"child_session.html").read_text(encoding="utf-8"))
    return HTMLResponse(template.substitute(title=title,child=esc(child),csrf=esc(csrf),action=path,
                        home=home,confirmation=confirmation,label="Thu hồi phiên" if parent else "Đăng xuất"),
                        headers=FORM_HEADERS)


def register_child_web(app,auth):
    @app.post("/auth/child/ticket")
    async def ticket(request: Request):
        if not safe(request):
            return reply(status=403)
        code,value=auth.issue(bearer(request),await read_object(request))
        return reply(value,code)

    @app.get("/ui/child/login")
    async def page(request: Request):
        if not safe(request):
            return reply(status=403)
        return login_page(auth)

    @app.post("/auth/child/redeem")
    async def redeem(request: Request):
        if not same_origin(request):
            return reply(status=403)
        form=await read_form(request,{"ticket","csrf"})
        if form is None or not valid_challenge(auth,request.cookies.get("ogk_child_login"),form["csrf"]):
            return reply(status=403)
        code,token=auth.redeem(form["ticket"],request.cookies.get("session"),
                               request.client.host if request.client else None)
        if code!=200:
            message="Hãy đăng xuất hoặc dùng hồ sơ trình duyệt riêng." if code==409 else "Mã không hợp lệ hoặc hết hạn."
            return login_page(auth,code,message)
        response=RedirectResponse("/ui/child/reports/day",status_code=303,headers=HEADERS)
        response.set_cookie("session",token,max_age=SESSION_SECONDS,**COOKIE)
        response.delete_cookie("ogk_child_login",path="/auth/child/redeem",secure=True,httponly=True,samesite="lax")
        return response

    register_session_actions(app,auth)


def register_session_actions(app,auth):
    @app.get("/ui/child/session")
    async def child_page(request: Request):
        if not safe(request):
            return reply(status=403)
        session=request.cookies.get("session")
        child=auth.child(session)
        return session_page(child,auth.enrollment.csrf(session)) if child else reply(status=403)

    @app.post("/auth/child/logout")
    async def logout(request: Request):
        if not same_origin(request):
            return reply(status=403)
        form=await read_form(request,{"csrf"})
        session=request.cookies.get("session")
        if form is None or not valid_session_csrf(auth.enrollment,session,form["csrf"]) or not auth.logout(session):
            return reply(status=403)
        response=RedirectResponse("/ui/child/login",status_code=303,headers=HEADERS)
        response.delete_cookie("session",**COOKIE)
        return response

    @app.get("/ui/parent/{child_id}/child-sessions")
    async def parent_page(request: Request,child_id: str):
        session=request.cookies.get("session")
        if not safe(request) or not auth.owner(session,child_id):
            return reply(status=403)
        return session_page(child_id,auth.enrollment.csrf(session),True)

    @app.post("/ui/parent/{child_id}/child-sessions")
    async def revoke(request: Request,child_id: str):
        if not same_origin(request):
            return reply(status=403)
        session=request.cookies.get("session")
        form=await read_form(request,{"csrf","confirmation"})
        if (form is None or form["confirmation"]!="yes"
                or not valid_session_csrf(auth.enrollment,session,form["csrf"])
                or not auth.owner(session,child_id,revoke=True)):
            return reply(status=403)
        return RedirectResponse("/ui/parent",status_code=303,headers=HEADERS)
