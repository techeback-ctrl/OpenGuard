"""T012/T013/T023/T024: real HTTPS password login and opaque parent session."""
import http.client
import re
from contextlib import closing
from http.cookies import SimpleCookie
from urllib.parse import urlencode

import pytest

from server.app import create_app
from server.db import connect
from server.device_auth import digest
from test_enrollment import lab as base_lab,endpoint

AUTH_KEY = b"h"*32
LOGIN = "parent-fixture"
PASSWORD = "synthetic password 2026"


@pytest.fixture
def lab(base_lab):
    path,svc,_ = base_lab
    app = create_app(db_path=path,enrollment_key=svc.key,consent_cipher=svc.cipher,
                     parent_auth_key=AUTH_KEY)
    from server.auth import provision_parent
    parent = provision_parent(path,AUTH_KEY,LOGIN,PASSWORD)
    return path,svc,app,parent


def request(endpoint,path,*,method="GET",cookies=None,form=None,origin=True,headers=None):
    port,ctx = endpoint
    wire = http.client.HTTPSConnection("localhost",port,context=ctx,timeout=10)
    values = dict(headers or {})
    if cookies:
        values["Cookie"] = "; ".join(k+"="+v for k,v in cookies.items())
    if form is not None:
        values["Content-Type"] = "application/x-www-form-urlencoded"
    if origin and method=="POST":
        values.setdefault("Origin",f"https://localhost:{port}")
    try:
        wire.request(method,path,urlencode(form) if form is not None else None,values)
        response = wire.getresponse()
        body = response.read().decode()
        assert response.getheader("Cache-Control")=="no-store"
        result = SimpleCookie()
        for k,v in response.getheaders():
            if k.lower()=="set-cookie":
                result.load(v)
        return response.status,dict(response.getheaders()),body,result
    finally:
        wire.close()


def field(body,name):
    return re.search('name="'+name+'" value="([^"]+)"',body).group(1)


def attempt(endpoint,login=LOGIN,password=PASSWORD,*,csrf=True,origin=True,cookies=None,headers=None):
    code,_,page,nonce = request(endpoint,"/ui/login")
    assert code==200
    token = field(page,"csrf")
    return request(endpoint,"/auth/login",method="POST",
                   cookies={"ogk_login":nonce["ogk_login"].value,**(cookies or {})},
                   form={"identifier":login,"password":password,"csrf":token if csrf else "wrong"},
                   origin=origin,headers=headers)


def login(endpoint,**kwargs):
    status,headers,_,cookies = attempt(endpoint,**kwargs)
    assert status==303 and headers["location"]=="/ui/parent"
    return cookies["session"]


def test_password_login_dashboard_and_logout(lab,endpoint):
    session = login(endpoint)
    assert session["httponly"] and session["secure"] and session["samesite"].lower()=="lax"
    assert session["path"]=="/" and int(session["max-age"])==43200
    cookies = {"session":session.value}
    code,_,page,_ = request(endpoint,"/ui/parent",cookies=cookies)
    assert code==200 and "Thiết bị của gia đình" in page
    csrf = field(page,"csrf")
    assert request(endpoint,"/auth/logout",method="POST",cookies=cookies,
                   form={"csrf":"bad"})[0]==403
    assert request(endpoint,"/ui/parent",cookies=cookies)[0]==200
    code,headers,_,cleared = request(endpoint,"/auth/logout",method="POST",
                                     cookies=cookies,form={"csrf":csrf})
    assert code==303 and headers["location"]=="/ui/login" and cleared["session"]["max-age"]=="0"
    assert request(endpoint,"/parent/dashboard",cookies=cookies)[0]==403
    with closing(connect(lab[0])) as db:
        row = db.execute("SELECT parent_id,revoked_at FROM session WHERE session_id_digest=?",
                         (digest(session.value),)).fetchone()
        assert row[0]==lab[3] and row[1] is not None


def test_lock_after_five_and_exact_expiry(lab,endpoint):
    auth = lab[2].state.parent_auth
    clock = [auth.clock()]
    auth.clock = lambda:clock[0]
    for _ in range(5):
        assert attempt(endpoint,password="wrong password")[0]==401
    with closing(connect(lab[0])) as db:
        until = db.execute("SELECT lock_until FROM parent WHERE id=?",(lab[3],)).fetchone()[0]
    assert until==clock[0]+900_000_000
    assert attempt(endpoint)[0]==401
    clock[0]=until-1
    assert attempt(endpoint)[0]==401
    clock[0]=until
    assert login(endpoint).value


def test_csrf_origin_unknown_and_session_rotation(lab,endpoint):
    assert attempt(endpoint,csrf=False)[0]==403
    assert attempt(endpoint,origin=False)[0]==403
    assert attempt(endpoint,headers={"Origin":"https://foreign.test"})[0]==403
    assert attempt(endpoint,login="unknown-user")[0]==401
    first=login(endpoint)
    second=login(endpoint,cookies={"session":first.value})
    assert first.value!=second.value
    assert request(endpoint,"/parent/dashboard",cookies={"session":first.value})[0]==403
    assert request(endpoint,"/parent/dashboard",cookies={"session":second.value})[0]==200


def test_session_expiry_and_revoke_all(lab,endpoint):
    first,second=login(endpoint),login(endpoint)
    cookies={"session":second.value}
    page=request(endpoint,"/ui/parent",cookies=cookies)[2]
    assert request(endpoint,"/auth/logout-all",method="POST",cookies=cookies,
                   form={"csrf":field(page,"csrf")})[0]==303
    for token in (first.value,second.value):
        assert request(endpoint,"/parent/dashboard",cookies={"session":token})[0]==403
    third=login(endpoint)
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE session SET expires_at=0 WHERE session_id_digest=?",(digest(third.value),))
    assert request(endpoint,"/parent/dashboard",cookies={"session":third.value})[0]==403


def test_ip_rate_limit_ignores_untrusted_forwarding(lab,endpoint):
    for index in range(20):
        assert attempt(endpoint,login="unknown-user",
                       headers={"X-Forwarded-For":f"192.0.2.{index+1}"})[0]==401
    assert attempt(endpoint,headers={"X-Forwarded-For":"192.0.2.250"})[0]==429
