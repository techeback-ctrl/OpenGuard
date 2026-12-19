"""NT3 real registered-domain and complete scoped request history over HTTPS."""
import json
from contextlib import closing
from types import SimpleNamespace

from server.db import connect
from server.request_views import request_key, request_aad, seal_subject
from server.events import Events
from shared.policy_crypto import seal_json
from test_requests import lab, device, payload, create, decide, one, DOMAINS
from test_enrollment import lab as base_lab, endpoint, SESSION
from test_report_ui import CHILD_SESSION, read_page
from test_dashboard_policy import draft, publish


def test_registered_domain_grant_keeps_activity_inventory(lab,endpoint,device,tmp_path):
    from agent.sync.request_source import ChildRequestSource
    from test_offline_sync import wire
    version=draft(1)
    version["domain_rules"]=[{"domain":"example.com.vn","include_subdomains":False,"action":"block"}]
    assert publish(lab,endpoint,device,version)[0]==201
    data=payload(device,"mistaken_block","domain","example.com.vn")
    scope=SimpleNamespace(device=device["device_id"],child=device["child_id"],domains=DOMAINS)
    source=ChildRequestSource(wire(endpoint,tmp_path),lambda:device["access_token"],scope)
    ident=data["request_id"]
    assert source.submit({k:v for k,v in data.items() if k!="device_id"})["status"]=="accepted"
    assert one(endpoint,"parent",SESSION,ident)["subject"]=="example.com.vn"
    assert decide(lab,endpoint,ident,version=2)[0]==200
    row=source.read()["requests"][0]
    assert row["response"]=="grant" and row["effect"]["status"]=="published"
    with closing(connect(lab[0])) as db:
        assert b"example.com.vn" not in db.execute("SELECT safe_subject FROM child_request").fetchone()[0]
        assert db.execute("SELECT subject FROM activity_event WHERE type='override_granted'").fetchone()==(None,)


def seed_history(lab,device):
    key=request_key(Events(lab[0],b"v"*32,DOMAINS))
    now=lab[1].clock()-1000
    ids=[]
    with closing(connect(lab[0])) as db:
        for index in range(103):
            data=payload(device)
            ident,child,dev=data["request_id"],device["child_id"],device["device_id"]
            ids.append(ident)
            stamp=now-index-1
            response=seal_json({"decision":"deny","expected_version":None,"effect":None},key,
                               request_aad(ident,child,dev,"response"))
            db.execute("INSERT INTO child_request VALUES (?,?,?,?,?,'denied',?,?,?)",
                       (ident,child,dev,"extra_time",seal_subject(key,data,child),response,stamp,now))
        db.commit()
    return ids


def test_more_than_100_history_rows_can_be_seen_on_all_surfaces(lab,endpoint,device,tmp_path):
    from agent.sync.request_source import ChildRequestSource
    from test_offline_sync import wire
    ids=seed_history(lab,device)
    for role,session in (("child",CHILD_SESSION),("parent",SESSION)):
        all_ids=[]
        for page in (1,2):
            code,_,raw=read_page(endpoint,f"/{role}/requests/page/{page}",session)
            model=json.loads(raw)
            assert code==200 and model["page"]==page and model["truncated"]==(page==1)
            all_ids.extend(r["request_id"] for r in model["requests"])
        assert all_ids==ids
        code,_,html=read_page(endpoint,f"/ui/{role}/requests/page/2",session)
        assert code==200 and "Trang 2" in html and ids[-1] in html and ids[0] not in html
    scope=SimpleNamespace(device=device["device_id"],child=device["child_id"],domains=DOMAINS)
    source=ChildRequestSource(wire(endpoint,tmp_path),lambda:device["access_token"],scope)
    first,second=source.read(),source.read(2)
    assert first["truncated"] and not second["truncated"]
    assert [r["request_id"] for r in first["requests"]+second["requests"]]==ids
    assert source.read(0)["status"]=="unavailable"
    assert read_page(endpoint,"/parent/requests/page/2","unknown")[0]==403
    assert read_page(endpoint,"/parent/requests?page=2",SESSION)[0]==403
    assert read_page(endpoint,"/parent/requests/page/0",SESSION)[0]==400


def test_decision_between_pages_preserves_scoped_history(lab,endpoint,device,tmp_path):
    from agent.sync.request_source import ChildRequestSource
    from test_offline_sync import wire
    ids=seed_history(lab,device)
    with closing(connect(lab[0])) as db:
        db.executemany("UPDATE child_request SET status='pending',response=NULL,decided_at=NULL WHERE id=?",
                       [(ident,) for ident in ids[-3:]])
        db.commit()
    scope=SimpleNamespace(device=device["device_id"],child=device["child_id"],domains=DOMAINS)
    source=ChildRequestSource(wire(endpoint,tmp_path),lambda:device["access_token"],scope)

    def web(role,session,page):
        code,_,raw=read_page(endpoint,f"/{role}/requests/page/{page}",session)
        assert code==200
        return json.loads(raw)

    readers=[lambda p: web("parent",SESSION,p),lambda p: web("child",CHILD_SESSION,p),source.read]
    first=[read(1) for read in readers]
    assert decide(lab,endpoint,ids[-1],"deny")[0]==200
    for initial,read in zip(first,readers):
        second=read(2)
        assert initial["truncated"] and not second["truncated"]
        combined=[row["request_id"] for row in initial["requests"]+second["requests"]]
        assert len(combined)==len(set(combined))==103, "decision caused duplicated or missing history"
        assert combined==ids
        assert next(row for row in second["requests"] if row["request_id"]==ids[-1])["status"]=="denied"
