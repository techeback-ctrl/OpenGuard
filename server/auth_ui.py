"""Parent login and logout via native same-origin HTTPS forms."""
import hmac
from string import Template

from fastapi import Request
from fastapi.responses import HTMLResponse,RedirectResponse
from starlette.concurrency import run_in_threadpool

from server.auth_forms import CHALLENGE_SECONDS,new_challenge,read_form,same_origin,valid_challenge
from server.enrollment_api import reply
from server.report_ui import HEADERS,safe
from server.report_views import ROOT,esc
from server.workspace import icon
from server.session import SESSION_SECONDS,revoke_parent_session

COOKIE = {"secure":True,"httponly":True,"samesite":"lax","path":"/"}


def login_page(auth,status=200,message=""):
    challenge,csrf = new_challenge(auth)
    template = Template((ROOT/"templates"/"login.html").read_text(encoding="utf-8"))
    response = HTMLResponse(template.substitute(csrf=esc(csrf), message=esc(message), shield=icon("brand")),
                            status_code=status,headers={**HEADERS,"Referrer-Policy":"same-origin"})
    response.set_cookie("ogk_login",challenge,max_age=CHALLENGE_SECONDS,
                        secure=True,httponly=True,samesite="lax",path="/auth/login")
    if status==429:
        response.headers["Retry-After"]="60"
    return response


def logged_in(token):
    response = RedirectResponse("/ui/parent",status_code=303,headers=HEADERS)
    response.set_cookie("session",token,max_age=SESSION_SECONDS,**COOKIE)
    response.delete_cookie("ogk_login",path="/auth/login",secure=True,httponly=True,samesite="lax")
    return response


def valid_session_csrf(enrollment,session,csrf):
    return (isinstance(session,str) and 0<len(session)<=256 and session.isascii()
            and isinstance(csrf,str) and csrf.isascii() and len(csrf)==64
            and hmac.compare_digest(enrollment.csrf(session),csrf))


def register_parent_auth(app,auth,enrollment):
    @app.get("/ui/login")
    async def page(request: Request):
        if not safe(request):
            return reply(status=403)
        return login_page(auth)

    @app.post("/auth/login")
    async def login(request: Request):
        if not same_origin(request):
            return reply(status=403)
        form = await read_form(request,{"identifier","password","csrf"})
        if form is None or not valid_challenge(auth,request.cookies.get("ogk_login"),form["csrf"]):
            return reply(status=403)
        source = request.client.host if request.client else None
        code,token = await run_in_threadpool(auth.authenticate,form["identifier"],form["password"],
                                           source,request.cookies.get("session"))
        if code==200:
            return logged_in(token)
        message = "Quá nhiều yêu cầu. Vui lòng thử lại sau." if code==429 else "Không thể đăng nhập. Kiểm tra thông tin hoặc thử lại sau."
        return login_page(auth,code,message)

    register_logout(app,auth,enrollment)


def register_logout(app,auth,enrollment):
    async def revoke(request,all_sessions):
        if not same_origin(request):
            return reply(status=403)
        form = await read_form(request,{"csrf"})
        session = request.cookies.get("session")
        if form is None or not valid_session_csrf(enrollment,session,form["csrf"]):
            return reply(status=403)
        if not await run_in_threadpool(revoke_parent_session,auth.path,session,
                                      all_sessions=all_sessions,clock=auth.clock):
            return reply(status=403)
        response = RedirectResponse("/ui/login",status_code=303,headers=HEADERS)
        response.delete_cookie("session",**COOKIE)
        return response

    @app.post("/auth/logout")
    async def logout(request: Request):
        return await revoke(request,False)

    @app.post("/auth/logout-all")
    async def logout_all(request: Request):
        return await revoke(request,True)
