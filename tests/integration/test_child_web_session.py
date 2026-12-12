"""Actual HTTPS Agent-authorized, one-use child browser handoff."""
from contextlib import closing

from server.db import connect
from server.device_auth import digest
from test_enrollment import lab as base_lab,endpoint,post,SESSION
from test_requests import lab,device
from test_parent_auth import request,field


def issue_ticket(endpoint,device,consent=True):
    return post(endpoint,"/auth/child/ticket",{"consent":consent},
                {"Authorization":"Bearer "+device["access_token"]})


def redeem(endpoint,ticket,previous=None,origin=True):
    code,_,page,nonce=request(endpoint,"/ui/child/login")
    assert code==200
    cookies={"ogk_child_login":nonce["ogk_child_login"].value}
    if previous:
        cookies["session"]=previous
    return request(endpoint,"/auth/child/redeem",method="POST",cookies=cookies,
                   form={"ticket":ticket,"csrf":field(page,"csrf")},origin=origin)


def test_agent_ticket_login_logout_and_parent_boundary(lab,endpoint,device):
    assert issue_ticket(endpoint,device,False)[0]==400
    code,issued=issue_ticket(endpoint,device)
    assert code==200 and issued["expires_in"]==120
    assert redeem(endpoint,issued["ticket"],origin=False)[0]==403
    assert redeem(endpoint,issued["ticket"],previous=SESSION)[0]==409
    code,headers,_,cookies=redeem(endpoint,issued["ticket"])
    assert code==303 and headers["location"]=="/ui/child/reports/day"
    session=cookies["session"]
    assert session["secure"] and session["httponly"] and session["samesite"].lower()=="lax"
    assert session["max-age"]=="43200"
    assert redeem(endpoint,issued["ticket"])[0]==403
    auth={"session":session.value}
    assert request(endpoint,"/ui/child/reports/day",cookies=auth)[0]==200
    assert request(endpoint,"/child/requests",cookies=auth)[0]==200
    assert request(endpoint,"/child/audit/1",cookies=auth)[0]==200
    assert request(endpoint,"/parent/dashboard",cookies=auth)[0]==403
    assert request(endpoint,"/auth/child/logout",method="POST",cookies=auth,form={"csrf":"bad"})[0]==403
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT parent_id,child_id FROM session WHERE session_id_digest=?",(digest(session.value),)).fetchone()==(None,device["child_id"])
    assert request(endpoint,"/auth/child/logout",method="POST",cookies=auth,form={"csrf":lab[1].csrf(session.value)})[0]==303
    assert request(endpoint,"/child/requests",cookies=auth)[0]==403
    assert request(endpoint,"/parent/dashboard",cookies={"session":SESSION})[0]==200


def test_agent_ticket_expiry_and_device_revocation(lab,endpoint,device):
    code,value=issue_ticket(endpoint,device)
    assert code==200
    auth=lab[2].state.child_web
    now=[auth.clock()]
    auth.clock=lambda:now[0]
    now[0]+=120_000_000
    assert redeem(endpoint,value["ticket"])[0]==403
    now[0]-=120_000_000
    code,value=issue_ticket(endpoint,device)
    assert code==200
    code,_,_,cookies=redeem(endpoint,value["ticket"])
    assert code==303
    session={"session":cookies["session"].value}
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET status='revoked' WHERE device_id=?",(device["device_id"],))
    assert request(endpoint,"/child/requests",cookies=session)[0]==403
    assert request(endpoint,"/child/audit/1",cookies=session)[0]==403
    assert issue_ticket(endpoint,device)[0]==401


def test_ticket_rotation_concurrent_redeem_and_parent_revocation(lab,endpoint,device):
    from concurrent.futures import ThreadPoolExecutor

    _,first=issue_ticket(endpoint,device)
    _,replacement=issue_ticket(endpoint,device)
    assert redeem(endpoint,first["ticket"])[0]==403
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda _:redeem(endpoint,replacement["ticket"]),range(2)))
    assert sorted(result[0] for result in results)==[303,403]
    session=next(result[3]["session"].value for result in results if result[0]==303)
    _,next_ticket=issue_ticket(endpoint,device)
    code,_,_,cookies=redeem(endpoint,next_ticket["ticket"],previous=session)
    assert code==303
    new=cookies["session"].value
    assert request(endpoint,"/child/requests",cookies={"session":session})[0]==403
    assert request(endpoint,"/child/requests",cookies={"session":new})[0]==200
    _,outstanding=issue_ticket(endpoint,device)
    path="/ui/parent/"+device["child_id"]+"/child-sessions"
    parent={"session":SESSION}
    assert request(endpoint,path,cookies=parent)[0]==200
    assert request(endpoint,path,method="POST",cookies=parent,
                   form={"csrf":"wrong","confirmation":"yes"})[0]==403
    assert request(endpoint,"/ui/parent/p2-child/child-sessions",cookies=parent)[0]==403
    assert request(endpoint,path,method="POST",cookies={"session":new},
                   form={"csrf":lab[1].csrf(new),"confirmation":"yes"})[0]==403
    assert request(endpoint,path,method="POST",cookies=parent,
                   form={"csrf":lab[1].csrf(SESSION),"confirmation":"yes"})[0]==303
    assert request(endpoint,"/child/audit/1",cookies={"session":new})[0]==403
    assert redeem(endpoint,outstanding["ticket"])[0]==403


def test_session_expiry_binding_and_cleanup(lab,endpoint,device):
    from server.events import Events
    from test_requests import DOMAINS

    _,issued=issue_ticket(endpoint,device)
    code,_,_,cookies=redeem(endpoint,issued["ticket"])
    assert code==303
    token=cookies["session"].value
    auth={"session":token}
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM child_web_ticket").fetchone()==(0,)
        assert db.execute("SELECT device_id,child_id,parent_id FROM child_web_binding WHERE session_digest=?",
                          (digest(token),)).fetchone()==(device["device_id"],device["child_id"],"p1")
        # No web route can create a child session without its device binding.
        db.execute("INSERT INTO session VALUES (?,NULL,?,?,NULL)",
                   (digest("unbound-fixture"),device["child_id"],lab[1].clock()+10**9))
        db.execute("UPDATE session SET expires_at=? WHERE session_id_digest=?",(lab[1].clock(),digest(token)))
    assert request(endpoint,"/child/requests",cookies={"session":"unbound-fixture"})[0]==403
    assert request(endpoint,"/child/requests",cookies=auth)[0]==403
    Events(lab[0],b"v"*32,DOMAINS).cleanup()
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT 1 FROM session WHERE session_id_digest=?",(digest(token),)).fetchone() is None
        assert db.execute("SELECT 1 FROM child_web_binding WHERE session_digest=?",(digest(token),)).fetchone() is None
