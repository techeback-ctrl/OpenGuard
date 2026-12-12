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
