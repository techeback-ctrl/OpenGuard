"""Real parent policy API, signed Agent propagation, ownership and atomic audit."""
import json
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest

from agent.policy.verify import PolicyCache
from agent.sync.heartbeat import Heartbeat
from agent.sync.policy_sync import PolicySync,SyncCycle
from server.app import create_app
from server.db import connect
from server.device_auth import digest
from server.parent_policy import audit_aad
from shared.policy_crypto import open_json
from test_enrollment import lab as base_lab,endpoint,enrolled,post,SESSION,issue,enroll
from test_propagation import transport
from test_report_ui import read_page,child_session,CHILD_SESSION

SIGN = b"p"*32
STORAGE = b"s"*32


@pytest.fixture
def lab(base_lab):
    path,svc,_ = base_lab
    app = create_app(db_path=path,enrollment_key=svc.key,consent_cipher=svc.cipher,
                     policy_keys=lambda _:SIGN,policy_storage_key=STORAGE,
                     command_storage_key=b"m"*32,event_storage_key=b"v"*32,
                     event_domains=("school.test",))
    return path,svc,app


def path(device):
    return "/parent/devices/"+device["device_id"]+"/policy"


def draft(version=0):
    return {"expected_version":version,"quota":{"weekday_sec":1800,"weekend_sec":3600},
            "schedule":"1"*336,"app_rules":[{"name":"game.exe","sha256":"a"*64,"action":"block"}],
            "domain_rules":[{"domain":"game.test","include_subdomains":True,"action":"block"}]}


def publish(lab,endpoint,device,data,session=SESSION,csrf=None):
    return post(endpoint,path(device),data,{"Cookie":"session="+session,
                "X-CSRF-Token":lab[1].csrf(session) if csrf is None else csrf})


def view(endpoint,device,session=SESSION):
    code,_,body = read_page(endpoint,path(device),session)
    return code,json.loads(body)


def test_parent_policy_to_agent_and_atomic_audit(lab,endpoint,tmp_path):
    device = enrolled(lab,endpoint)
    assert view(endpoint,device)[1]["policy"] is None
    code,result = publish(lab,endpoint,device,draft())
    assert code==201 and result["version"]==1
    wire = transport(endpoint,tmp_path)
    cache = PolicyCache(tmp_path/"dashboard-cache.db",device["device_id"],device["child_id"],SIGN,b"a"*32)
    cycle = SyncCycle(Heartbeat(wire,lambda:0),PolicySync(wire,cache))
    payload = {"status":"online","quota_period":"2026-12-11","quota_used_sec":0}
    assert cycle.tick(device["access_token"],payload)["latest_policy_version"]==1
    assert cache.current()["quota"]==draft()["quota"]
    assert cache.current()["safety_constraints"]=={"nt6_required":True}
    assert view(endpoint,device)[1]==result
    assert publish(lab,endpoint,device,draft())[0]==409
    changed = {**draft(1),"quota":{"weekday_sec":2400,"weekend_sec":4800}}
    assert publish(lab,endpoint,device,changed)[0]==201
    with closing(connect(lab[0])) as db:
        rows = db.execute("""SELECT audit_id,actor,old_values,new_values,source_ip,timestamp
                             FROM audit_entry ORDER BY timestamp""").fetchall()
        assert len(rows)==2 and all(lab[1].fields.open_actor(
            row[0], device["child_id"], device["device_id"], row[5], row[1]) == "p1" for row in rows)
        aid,_,old,new,ip,_ = rows[-1]
        assert open_json(old,STORAGE,audit_aad(aid,b"old"))["version"]==1
        assert open_json(new,STORAGE,audit_aad(aid,b"new"))["quota"]==changed["quota"]
        assert open_json(ip,STORAGE,audit_aad(aid,b"ip"))=="127.0.0.1"
    assert "integrity_marker" not in result["policy"]


def test_policy_denies_foreign_child_admin_csrf_and_invalid(lab,endpoint):
    device = enrolled(lab,endpoint)
    child_session(lab,device)
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("other-parent"),"p2",lab[1].clock()+10**12))
    for session in ("other-parent","admin-session",CHILD_SESSION,"unknown"):
        assert view(endpoint,device,session)[0]==403
        assert publish(lab,endpoint,device,draft(),session)[0]==403
    assert publish(lab,endpoint,device,draft(),csrf="wrong")[0]==403
    for data in ({**draft(),"safety_constraints":{"nt6_required":False}},
                 {**draft(),"schedule":"1"*335},{**draft(),"expected_version":True},
                 {**draft(),"quota":{"weekday_sec":-1,"weekend_sec":0}}):
        assert publish(lab,endpoint,device,data)[0]==400
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM policy_version").fetchone()[0]==0
        assert db.execute("SELECT count(*) FROM audit_entry").fetchone()[0]==0
        db.execute("UPDATE session SET revoked_at=0 WHERE session_id_digest=?",(digest(SESSION),))
    assert publish(lab,endpoint,device,draft())[0]==403


def test_concurrent_policy_revision_and_audit(lab,endpoint):
    device = enrolled(lab,endpoint)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _:publish(lab,endpoint,device,draft())[0],range(2)))
    assert sorted(results)==[201,409]
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM audit_entry").fetchone()[0]==1
        assert db.execute("SELECT count(*) FROM policy_version").fetchone()[0]==1


def test_policy_write_rolls_back_if_audit_fails(lab,endpoint):
    device = enrolled(lab,endpoint)
    with closing(connect(lab[0])) as db:
        db.execute("CREATE TRIGGER test_abort_audit BEFORE INSERT ON audit_entry BEGIN SELECT RAISE(ABORT,'synthetic fault'); END")
    assert publish(lab,endpoint,device,draft())[0]==503
    assert view(endpoint,device)[1]["version"]==0
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM policy_version").fetchone()[0]==0
        assert db.execute("SELECT count(*) FROM audit_entry").fetchone()[0]==0
