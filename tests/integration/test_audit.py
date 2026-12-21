"""T077/T084: same authorized F4 data, encrypted at rest, expiry and IDOR."""
import json
from contextlib import closing

from server.db import connect
from server.events import Events
from server.device_auth import digest
from shared.events import RETENTION_US
from test_enrollment import lab as base_lab,endpoint,SESSION
from test_requests import lab,device,payload,create,decide,DOMAINS
from test_dashboard_policy import publish,draft
from test_report_ui import CHILD_SESSION,read_page
from test_offline_sync import wire


def get(endpoint,path,session=SESSION):
    status,headers,body=read_page(endpoint,path,session)
    assert headers["cache-control"]=="no-store"
    return status,json.loads(body)


def test_device_history_keeps_approved_policy_separate_from_other_audits(lab, endpoint, device):
    from test_enrollment import issue, post

    code, pairing = issue(lab, endpoint)
    assert code == 200
    code, sibling = post(endpoint, "/enroll", {"pairing_code": pairing["pairing_code"],
                                               "device_fingerprint": "b"*64})
    assert code == 200 and sibling["child_id"] == device["child_id"]
    assert publish(lab, endpoint, sibling, draft())[0] == 201
    data = payload(device, "mistaken_block", "app", "game.exe")
    assert create(lab, endpoint, data)[0] == 200
    assert decide(lab, endpoint, data["request_id"], version=1)[0] == 200
    route = f'/ui/parent/devices/{device["device_id"]}/policy/history/1'
    status, _, html = read_page(endpoint, route)
    assert status == 200 and html.count("data-policy-version=") == 2
    assert "v1 → v2" in html and data["request_id"] in html and "Duyệt báo chặn nhầm" in html
    assert "Phản hồi yêu cầu" not in html and sibling["device_id"] not in html
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("other-parent"), "p2", lab[1].clock() + 10**12))
    for session in (CHILD_SESSION, "other-parent", "admin-session", "unknown"):
        assert read_page(endpoint, route, session)[0] == 403


def test_audit_policy_request_and_device_parity(lab,endpoint,device,tmp_path):
    route="/parent/"+device["child_id"]+"/audit/1"
    update=draft(1)
    update["quota"]["weekday_sec"]=600
    assert publish(lab,endpoint,device,update)[0]==201
    data=payload(device)
    assert create(lab,endpoint,data)[0]==200
    assert decide(lab,endpoint,data["request_id"])[0]==200
    status,parent=get(endpoint,route)
    assert status==200
    child_status,child=get(endpoint,"/child/audit/1",CHILD_SESSION)
    assert child_status==200 and child["entries"]==parent["entries"]
    assert child["child_id"]==parent["child_id"] and child["next_page"]==parent["next_page"]
    rows=parent["entries"]
    assert len(rows)==4 and {row["kind"] for row in rows}=={"policy","request","command"}
    latest=next(row for row in rows if row["kind"]=="policy" and row["new_values"]["version"]==2)
    assert latest["old_values"]["quota"]["weekday_sec"]==1800
    assert latest["new_values"]["quota"]["weekday_sec"]==600
    assert latest["actor"]=="p1" and latest["source_ip"] in ("127.0.0.1","::1")
    assert latest["target_scope"]=={"child_id":device["child_id"],"device_id":device["device_id"]}
    transport=wire(endpoint,tmp_path)
    actual=transport.request("/device/audit/1",device["access_token"])
    assert actual["entries"]==rows
    assert get(endpoint,route,CHILD_SESSION)[0]==403
    assert get(endpoint,"/child/audit/1",SESSION)[0]==403
    assert get(endpoint,route,"admin-session")[0]==403
    assert get(endpoint,"/parent/p2-child/audit/1")[0]==403
    assert get(endpoint,route+"?secret=fixture")[0]==403
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",(digest("other-parent"),"p2",lab[1].clock()+10**12))
        raw=db.execute("SELECT source_ip,old_values,new_values FROM audit_entry").fetchall()
        assert all(b"127.0.0.1" not in value and b"weekday_sec" not in value for row in raw for value in row)
    assert get(endpoint,route,"other-parent")[0]==403
    status,_,body=read_page(endpoint,"/ui/child/audit/1",CHILD_SESSION)
    assert status==200 and "Lịch sử thay đổi" in body and "600" in body
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device_credential SET revoked_at=0 WHERE device_id=?",(device["device_id"],))
    from shared.pinned_https import RemoteRejected
    import pytest
    with pytest.raises(RemoteRejected) as error:
        transport.request("/device/audit/1",device["access_token"])
    assert error.value.status==401


def test_audit_retention_and_tamper(lab,endpoint,device):
    route="/parent/"+device["child_id"]+"/audit/1"
    with closing(connect(lab[0])) as db:
        stamp=db.execute("SELECT timestamp FROM audit_entry").fetchone()[0]
    events=Events(lab[0],b"v"*32,DOMAINS)
    events.cleanup(now=stamp+RETENTION_US-1)
    assert len(get(endpoint,route)[1]["entries"])==1
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE audit_entry SET new_values=?",(b"x"*40,))
    assert get(endpoint,route)[0]==503
    events.cleanup(now=stamp+RETENTION_US)
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM audit_entry").fetchone()==(0,)
    assert get(endpoint,route)[1]["entries"]==[]


def test_deletion_audit_scope_and_read_only(lab,endpoint,device,tmp_path):
    import uuid
    from test_enrollment import post
    from test_offline_sync import event,batch
    from test_dashboard_policy import view
    token=device["access_token"]
    transport=wire(endpoint,tmp_path)
    transport.request("/events",token,batch([event({**device,"policy_id":
        view(endpoint,device)[1]["policy"]["policy_id"]},
        lab[1].clock())]))
    route="/children/"+device["child_id"]+"/delete-data"
    headers={"Cookie":"session="+SESSION,"X-CSRF-Token":lab[1].csrf(SESSION)}
    code,_=post(endpoint,route,{"confirmation":True,"idempotency_key":str(uuid.uuid4()),"expected_generation":0},headers)
    assert code==200
    _,model=get(endpoint,"/child/audit/1",CHILD_SESSION)
    entry=next(row for row in model["entries"] if row["kind"]=="deletion")
    assert entry["old_values"]["generation"]==0 and entry["new_values"]["generation"]==1
    assert entry["target_scope"]["device_id"] is None
    assert any(row==entry for row in transport.request("/device/audit/1",token)["entries"])
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM activity_event").fetchone()==(0,)
    assert get(endpoint,"/child/audit/10001",CHILD_SESSION)[0]==400
    assert get(endpoint,"/child/audit/01",CHILD_SESSION)[0]==400
    assert get(endpoint,"/child/audit/canary",CHILD_SESSION)[0]==400
    assert read_page(endpoint,"/child/audit/1",CHILD_SESSION,"")[0] in (403,405)
