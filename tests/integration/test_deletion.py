"""T075/T082: real HTTPS deletion, per-device durable ACK and anti-resurrection."""
import http.client
import json
import sqlite3
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest

from agent.sync.event_sync import EventSync
from agent.sync.outbox import Outbox
from server.db import connect
from server.deletion import Deletions
from server.device_auth import digest
from server.events import Events
from server.policy import Policies
from server.reports import Reports
from shared.deletion import deletion_ack
from shared.events import DAY_US, RETENTION_US
from test_offline_sync import lab, device, event, batch, wire, counts, DOMAINS, SERVER_KEY, LOCAL_KEY
from test_enrollment import lab as base_lab, endpoint, post, SESSION, enrolled
from test_propagation import candidate


def request_id():
    return str(uuid.uuid4())


def submit(lab, endpoint, child, rid=None, session=SESSION, csrf=None, confirm=True):
    with closing(connect(lab[0])) as db:
        from server.retention import deletion_state
        generation=deletion_state(db,child)[0]
    if rid:
        code,old=status(endpoint,rid,session)
        if code==200:
            generation=old["generation"]-1
    data = {"confirmation": confirm, "idempotency_key": rid or request_id(),"expected_generation":generation}
    headers = {"Cookie": "session="+session,
               "X-CSRF-Token": lab[1].csrf(session) if csrf is None else csrf}
    return post(endpoint, "/children/"+child+"/delete-data", data, headers)


def get(endpoint, path, session=SESSION):
    port, ctx = endpoint
    conn = http.client.HTTPSConnection("localhost", port, context=ctx, timeout=5)
    try:
        conn.request("GET", path, headers={"Cookie":"session="+session})
        result = conn.getresponse()
        assert result.getheader("Cache-Control") == "no-store"
        return result.status, json.loads(result.read())
    finally:
        conn.close()


def status(endpoint, rid, session=SESSION):
    return get(endpoint, "/deletions/"+rid, session)


def report(endpoint, child, session=SESSION):
    return get(endpoint, "/children/"+child+"/activity-summary", session)


def service(lab, clock=None):
    events = Events(lab[0], SERVER_KEY, DOMAINS, clock or lab[1].clock, consent=lab[1].has_consent)
    return Deletions(events, lab[1], events.clock)


def local(tmp_path, device, name):
    return Outbox(tmp_path/name, device["device_id"], device["child_id"],
                  LOCAL_KEY, DOMAINS, synthetic=True)


def add(outbox, device):
    ts = outbox.estimated_now()
    assert ts is not None
    outbox.enqueue(request_id(), event(device, ts), ts)


def second_device(lab, endpoint):
    tokens = enrolled(lab, endpoint)
    policy = candidate(tokens, 1)
    Policies(lab[0], lambda _: b"p"*32, b"s"*32).publish(policy)
    return {**tokens, "policy_id": policy["policy_id"]}


def test_parent_delete_initial_receipt(lab, endpoint, device):
    code, value = submit(lab, endpoint, device["child_id"])
    assert code == 200
    assert value["generation"] == 1 and value["server_status"] == "agent_pending"
    assert value["devices"] == [{"device_id":device["device_id"],"status":"pending",
                                 "ack_at":None,"device_status":"active"}]


@pytest.mark.parametrize("session,csrf,confirm,expected", [
    (SESSION,"bad",True,403),
    ("admin-session",None,True,403),("unknown",None,True,403),
    ("child-session",None,True,403),(SESSION,None,False,400),
    (SESSION,None,1,400),
])
def test_delete_requires_parent_csrf_confirmation(lab, endpoint, device, session, csrf, confirm, expected):
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,NULL,?,?,NULL)",
                   (digest("child-session"),device["child_id"],lab[1].clock()+10**12))
    assert submit(lab,endpoint,device["child_id"],session=session,csrf=csrf,confirm=confirm)[0] == expected
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM deletion_receipt").fetchone()[0] == 0


def test_scope_and_idempotent_request(lab, endpoint, device):
    rid, child = request_id(),device["child_id"]
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("other-session"),"p2",lab[1].clock()+10**12))
    assert submit(lab,endpoint,child,session="other-session")[0] == 403
    code, value = submit(lab,endpoint,child,rid)
    assert code == 200
    assert submit(lab,endpoint,child,rid) == (200,value)
    assert status(endpoint,rid,"other-session")[0] == 403
    assert report(endpoint,child,"other-session")[0] == 403
    assert submit(lab,endpoint,"p2-child",rid,"other-session")[0] == 409
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM audit_entry").fetchone()[0] == 1
        row = db.execute("SELECT source_ip,old_values,new_values FROM audit_entry").fetchone()
        assert all(isinstance(x,bytes) and len(x)>=29 for x in row)
        assert all(b"127.0.0.1" not in x and b"generation" not in x for x in row)


def test_two_devices_offline_lost_ack_and_reports(lab, endpoint, device, tmp_path):
    second = second_device(lab,endpoint)
    a,b = local(tmp_path,device,"a.db"),local(tmp_path,second,"b.db")
    transport = wire(endpoint,tmp_path)
    ta,tb = device["access_token"],second["access_token"]
    sa,sb = EventSync(transport,a),EventSync(transport,b)
    assert sa.tick(ta)==sb.tick(tb)=="empty"
    add(a,device)
    assert sa.tick(ta)=="accepted"
    add(a,device)
    add(b,second)
    old_batch = b.prepare()
    child,rid = device["child_id"],request_id()
    assert report(endpoint,child)[1]["event_count"]==1
    code,value = submit(lab,endpoint,child,rid)
    assert code==200 and len(value["devices"])==2 and value["server_status"]=="agent_pending"
    assert counts(lab)==(0,0,0)
    assert report(endpoint,child)[1]["event_count"]==0

    class LostReply:
        def request(self,route,token,data=None):
            result=transport.request(route,token,data)
            if route=="/deletion/ack":
                raise OSError("synthetic ACK loss")
            return result

    assert EventSync(LostReply(),a).tick(ta)=="offline"
    assert a.count()==0 and b.count()==1
    pending=status(endpoint,rid)[1]
    assert pending["server_status"]=="agent_pending"
    assert sum(x["status"]=="confirmed" for x in pending["devices"])==1
    restarted=local(tmp_path,device,"a.db")
    assert EventSync(transport,restarted).tick(ta)=="empty"
    assert status(endpoint,rid)[1]==pending
    assert sb.tick(tb)=="empty" and b.count()==0
    final=status(endpoint,rid)[1]
    assert final["server_status"]=="confirmed" and all(x["ack_at"] is not None for x in final["devices"])
    assert service(lab).events.ingest(tb,old_batch)[0]==409


def test_upload_requires_ack_and_new_data_survives(lab, endpoint, device, tmp_path):
    token,child=device["access_token"],device["child_id"]
    transport=wire(endpoint,tmp_path)
    outbox=local(tmp_path,device,"data.db")
    sync=EventSync(transport,outbox)
    assert sync.tick(token)=="empty"
    add(outbox,device)
    rid=request_id()
    code,value=submit(lab,endpoint,child,rid)
    assert code==200
    state=transport.request("/events/state",token)
    assert outbox.reconcile(state)==1
    add(outbox,device)
    payload=outbox.prepare()
    assert service(lab).events.ingest(token,payload)[0]==409
    assert sync.tick(token)=="accepted"
    assert status(endpoint,rid)[1]["server_status"]=="confirmed"
    parent=report(endpoint,child)[1]
    child_view=transport.request("/events/report",token)
    assert parent["event_count"]==child_view["event_count"]==1
    assert parent["next_expiry_utc"]==child_view["next_expiry_utc"]


def test_multiple_generations_ack_latest_and_reject_stale(lab, endpoint, device, tmp_path):
    transport=wire(endpoint,tmp_path)
    token,child=device["access_token"],device["child_id"]
    ids=[request_id(),request_id()]
    first=submit(lab,endpoint,child,ids[0])[1]
    stale=deletion_ack(transport.request("/events/state",token))
    second=submit(lab,endpoint,child,ids[1])[1]
    assert second["generation"]==first["generation"]+1
    assert second["deleted_through"]>=first["deleted_through"]
    svc=service(lab)
    assert svc.acknowledge(token,stale)[0]==409
    assert svc.acknowledge(token,{**stale,"generation":True})[0]==400
    assert EventSync(transport,local(tmp_path,device,"latest.db")).tick(token)=="empty"
    assert all(status(endpoint,rid)[1]["server_status"]=="confirmed" for rid in ids)


def test_revoked_device_never_false_complete(lab, endpoint, device):
    rid,child=request_id(),device["child_id"]
    code,value=submit(lab,endpoint,child,rid)
    assert code==200
    svc=service(lab)
    ack=deletion_ack(svc.events.state(device["access_token"])[1])
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET status='revoked'")
    assert svc.acknowledge(device["access_token"],ack)[0]==401
    result=status(endpoint,rid)[1]
    assert result["server_status"]=="agent_pending"
    assert result["devices"][0]["device_status"]=="revoked"
    assert result["devices"][0]["ack_at"] is None


def test_cross_device_and_cutoff_ack_rejected(lab, endpoint, device):
    second=second_device(lab,endpoint)
    child=device["child_id"]
    assert submit(lab,endpoint,child)[0]==200
    svc=service(lab)
    ack=deletion_ack(svc.events.state(device["access_token"])[1])
    assert svc.acknowledge(second["access_token"],ack)[0]==403
    assert svc.acknowledge(device["access_token"],{**ack,"deleted_through":ack["deleted_through"]+1})[0]==409
    assert svc.acknowledge(device["access_token"],{**ack,"local_commit_status":"pending"})[0]==400


def test_delete_transaction_rolls_back_on_audit_failure(lab, device):
    svc=service(lab)
    token,child=device["access_token"],device["child_id"]
    assert svc.events.ingest(token,batch([event(device,svc.clock())]))[0]==200
    rid=request_id()
    args=(SESSION,lab[1].csrf(SESSION),child,{"confirmation":True,"idempotency_key":rid,"expected_generation":0},"127.0.0.1")
    with closing(connect(lab[0])) as db:
        db.execute("""CREATE TRIGGER fail_delete_audit BEFORE INSERT ON audit_entry
          WHEN NEW.audit_id LIKE 'deletion:%' BEGIN SELECT RAISE(ABORT,'synthetic fault'); END""")
    with pytest.raises(sqlite3.IntegrityError):
        svc.issue(*args)
    assert counts(lab)==(1,1,1)
    assert svc.events.state(token)[1]["current_generation"]==0
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM deletion_receipt").fetchone()[0]==0
        db.execute("DROP TRIGGER fail_delete_audit")
    assert svc.issue(*args)[0]==200 and counts(lab)==(0,0,0)


def test_concurrent_parent_retry_same_generation(lab, device):
    svc=service(lab)
    data={"confirmation":True,"idempotency_key":request_id(),"expected_generation":0}
    args=(SESSION,lab[1].csrf(SESSION),device["child_id"],data,"127.0.0.1")
    with ThreadPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(lambda _:svc.issue(*args),range(8)))
    assert all(x==results[0] for x in results)
    assert results[0][0]==200 and results[0][1]["generation"]==1


def test_expiry_countdown_filters_without_cleanup(lab, device):
    now=[lab[1].clock()]
    svc=service(lab,lambda:now[0])
    reports=Reports(svc.events)
    token,child=device["access_token"],device["child_id"]
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device_access SET expiry=?", (now[0]+2*DAY_US,))
    assert svc.events.ingest(token,batch([event(device,now[0]-89*DAY_US)]))[0]==200
    code,before=reports.parent(SESSION,child)
    assert code==200 and before["remaining_seconds"]==86400
    assert reports.device(token)==(200,before)
    now[0]+=DAY_US
    assert reports.parent(SESSION,child)[1]["event_count"]==0
    assert reports.device(token)[1]["next_expiry_utc"] is None
    assert counts(lab)==(1,1,1)
    svc.events.cleanup()
    assert counts(lab)==(0,0,0)

def test_unicode_csrf_fails_closed(lab, device):
    svc=service(lab)
    data={"confirmation":True,"idempotency_key":request_id(),"expected_generation":0}
    assert svc.issue(SESSION,"\u2603",device["child_id"],data,"127.0.0.1")[0]==403

def test_local_delete_failure_never_acks(lab, endpoint, device, tmp_path):
    token,child=device["access_token"],device["child_id"]
    transport=wire(endpoint,tmp_path)
    outbox=local(tmp_path,device,"fault.db")
    sync=EventSync(transport,outbox)
    assert sync.tick(token)=="empty"
    add(outbox,device)
    old=outbox.prepare()
    rid=request_id()
    assert submit(lab,endpoint,child,rid)[0]==200
    with closing(sqlite3.connect(outbox.path,isolation_level=None)) as db:
        db.execute("""CREATE TRIGGER fail_purge BEFORE DELETE ON outbox_event
          BEGIN SELECT RAISE(ABORT,'synthetic local delete fault'); END""")
    assert sync.tick(token)=="storage_error"
    assert outbox.count()==1 and outbox.prepare()==old
    assert status(endpoint,rid)[1]["server_status"]=="agent_pending"
    with closing(sqlite3.connect(outbox.path,isolation_level=None)) as db:
        db.execute("DROP TRIGGER fail_purge")
    assert sync.tick(token)=="empty" and outbox.count()==0
    assert status(endpoint,rid)[1]["server_status"]=="confirmed"


def test_old_agent_snapshot_cannot_repopulate_server(lab, endpoint, device, tmp_path):
    token,child=device["access_token"],device["child_id"]
    transport=wire(endpoint,tmp_path)
    outbox=local(tmp_path,device,"original.db")
    sync=EventSync(transport,outbox)
    assert sync.tick(token)=="empty"
    add(outbox,device)
    old=outbox.prepare()
    # Disposable fixture, not a product backup/restore capability.
    with closing(sqlite3.connect(outbox.path)) as original:
        with closing(sqlite3.connect(tmp_path/"stale.db")) as stale:
            original.backup(stale)
    rid=request_id()
    assert submit(lab,endpoint,child,rid)[0]==200
    assert sync.tick(token)=="empty"
    assert status(endpoint,rid)[1]["server_status"]=="confirmed"
    restored=local(tmp_path,device,"stale.db")
    assert restored.count()==1
    with pytest.raises(ValueError):
        restored.prepare()
    assert service(lab).events.ingest(token,old)[0]==409
    assert EventSync(transport,restored).tick(token)=="empty"
    assert restored.count()==0 and counts(lab)==(0,0,0)
    assert report(endpoint,child)[1]["event_count"]==0


def test_no_device_scope_can_confirm_immediately(lab, endpoint):
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("other-session"),"p2",lab[1].clock()+10**12))
    code,value=submit(lab,endpoint,"p2-child",session="other-session")
    assert code==200 and value["devices"]==[]
    assert value["server_status"]=="confirmed" and value["confirmed_at"] is not None


def test_delete_preserves_other_child_and_policy(lab, endpoint, device):
    from test_enrollment import issue, enroll

    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("other-session"),"p2",lab[1].clock()+10**12))
    code,issued=issue(lab,endpoint,"p2-child",session="other-session")
    assert code==200
    code,tokens=enroll(endpoint,issued["pairing_code"])
    assert code==200
    policy=candidate(tokens,1)
    Policies(lab[0],lambda _:b"q"*32,b"s"*32).publish(policy)
    other={**tokens,"policy_id":policy["policy_id"]}
    svc=service(lab)
    for value in (device,other):
        assert svc.events.ingest(value["access_token"],batch([event(value,svc.clock())]))[0]==200
    assert submit(lab,endpoint,device["child_id"])[0]==200
    assert report(endpoint,device["child_id"])[1]["event_count"]==0
    assert report(endpoint,other["child_id"],"other-session")[1]["event_count"]==1
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM policy_version").fetchone()[0]==2
        assert db.execute("SELECT count(*) FROM device").fetchone()[0]==2

def test_real_delete_upload_race_never_resurrects(lab, device):
    svc=service(lab)
    token,child=device["access_token"],device["child_id"]
    data=batch([event(device,svc.clock())])
    args=(SESSION,lab[1].csrf(SESSION),child,
          {"confirmation":True,"idempotency_key":request_id(),"expected_generation":0},"127.0.0.1")
    with ThreadPoolExecutor(max_workers=2) as pool:
        upload=pool.submit(svc.events.ingest,token,data)
        deletion=pool.submit(svc.issue,*args)
        assert upload.result()[0] in (200,409)
        assert deletion.result()[0]==200
    assert counts(lab)==(0,0,0)
    assert svc.events.ingest(token,data)[0]==409
    assert Reports(svc.events).parent(SESSION,child)[1]["event_count"]==0


def test_new_enrollment_does_not_falsely_confirm_existing_target(lab, endpoint, device, tmp_path):
    rid,child=request_id(),device["child_id"]
    assert submit(lab,endpoint,child,rid)[0]==200
    other=second_device(lab,endpoint)
    transport=wire(endpoint,tmp_path)
    outbox=local(tmp_path,other,"new.db")
    sync=EventSync(transport,outbox)
    assert sync.tick(other["access_token"])=="empty"
    add(outbox,other)
    assert sync.tick(other["access_token"])=="accepted"
    result=status(endpoint,rid)[1]
    assert result["server_status"]=="agent_pending" and len(result["devices"])==1
    assert result["devices"][0]["device_id"]==device["device_id"]
    assert result["devices"][0]["ack_at"] is None

