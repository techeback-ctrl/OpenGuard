"""T054/T062: scoped child request and atomic parent decision over actual HTTPS."""
import http.client
import json
import sqlite3
import threading
import time
import uuid
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest

from server.app import create_app
from server.db import connect
from server.device_auth import digest
from test_enrollment import lab as base_lab,endpoint,enrolled,issue,enroll,post,SESSION
from test_report_ui import child_session,CHILD_SESSION,read_page
from test_dashboard_policy import draft,publish
from test_commands import make_client

DOMAINS=("game.test","school.test")


@pytest.fixture
def lab(base_lab):
    path,svc,_=base_lab
    app=create_app(db_path=path,enrollment_key=svc.key,consent_cipher=svc.cipher,
                   policy_keys=lambda _:b"p"*32,policy_storage_key=b"s"*32,
                   command_storage_key=b"m"*32,event_storage_key=b"v"*32,event_domains=DOMAINS)
    return path,svc,app


@pytest.fixture
def device(lab,endpoint):
    value=enrolled(lab,endpoint)
    child_session(lab,value)
    value_draft=draft()
    value_draft["domain_rules"][0]["include_subdomains"]=False
    assert publish(lab,endpoint,value,value_draft)[0]==201
    return value


def payload(device,kind="extra_time",subject_type=None,subject=None):
    return {"request_id":str(uuid.uuid4()),"device_id":device["device_id"],"kind":kind,
            "subject_type":subject_type,"subject":subject}


def create(lab,endpoint,data,session=CHILD_SESSION,csrf=None):
    return post(endpoint,"/child/requests",data,{"Cookie":"session="+session,
                "X-CSRF-Token":lab[1].csrf(session) if csrf is None else csrf})


def decide(lab,endpoint,request_id,decision="grant",version=None,session=SESSION,csrf=None):
    return post(endpoint,"/parent/requests/"+request_id+"/decision",
                {"decision":decision,"expected_version":version},
                {"Cookie":"session="+session,"X-CSRF-Token":lab[1].csrf(session) if csrf is None else csrf})


def listing(endpoint,role,session):
    code,headers,body=read_page(endpoint,"/"+role+"/requests",session)
    assert headers["cache-control"]=="no-store"
    return code,json.loads(body)


def one(endpoint,role,session,ident):
    code,data=listing(endpoint,role,session)
    assert code==200
    return next(row for row in data["requests"] if row["request_id"]==ident)


def test_extra_time_approval_wss_once(lab,endpoint,device,tmp_path):
    data=payload(device)
    ident=data["request_id"]
    assert create(lab,endpoint,data)[0]==200
    assert create(lab,endpoint,data)[0]==200
    assert one(endpoint,"parent",SESSION,ident)["status"]=="pending"
    client,journal=make_client(device,endpoint,tmp_path)
    with client.session(device["access_token"]) as channel:
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(lambda _:decide(lab,endpoint,ident),range(2)))
        assert all(code==200 for code,_ in results)
        assert results[0][1]["response"]==results[1][1]["response"]
        effect=one(endpoint,"child",CHILD_SESSION,ident)["effect"]
        assert effect["status"]=="queued" and effect["type"]=="add15"
        receipt=channel.receive(eligible=True,timeout=5)
        assert receipt["status"]=="applied" and receipt["added_sec"]==900
        channel.ack(receipt)
        assert one(endpoint,"child",CHILD_SESSION,ident)["effect"]["status"]=="applied"
    assert journal.state()["bonus_sec"]==900
    assert decide(lab,endpoint,ident,"deny")[0]==409
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM child_request").fetchone()==(1,)
        assert db.execute("SELECT count(*) FROM remote_command").fetchone()==(1,)
        assert db.execute("SELECT count(*) FROM audit_entry WHERE audit_id LIKE 'request:%'").fetchone()==(1,)


@pytest.mark.parametrize("subject_type,subject",[("app","game.exe"),("domain","game.test")])
def test_mistaken_block_scoped_policy_revision(lab,endpoint,device,subject_type,subject):
    from server.policy import Policies
    data=payload(device,"mistaken_block",subject_type,subject)
    assert create(lab,endpoint,data)[0]==200
    ident=data["request_id"]
    assert decide(lab,endpoint,ident,version=0)[0]==409
    assert decide(lab,endpoint,ident,version=1)[0]==200
    assert decide(lab,endpoint,ident,version=1)[0]==200
    with closing(connect(lab[0])) as db:
        policies=Policies(lab[0],lambda _:b"p"*32,b"s"*32)
        before=policies.read_revision(db,device["device_id"],device["child_id"],1)
        after=policies.read_revision(db,device["device_id"],device["child_id"],2)
        assert db.execute("SELECT count(*) FROM policy_version").fetchone()==(2,)
        assert db.execute("SELECT count(*) FROM remote_command").fetchone()==(0,)
        assert after["safety_constraints"]==before["safety_constraints"]=={"nt6_required":True}
        assert after["quota"]==before["quota"] and after["schedule"]==before["schedule"]
        key="app_rules" if subject_type=="app" else "domain_rules"
        other="domain_rules" if subject_type=="app" else "app_rules"
        assert after[other]==before[other]
        assert after[key][0]["action"]=="allow"
    assert one(endpoint,"child",CHILD_SESSION,ident)["effect"]=={"type":"policy","version":2,"status":"published"}


def test_request_scope_validation_and_denial(lab,endpoint,device):
    data=payload(device)
    for session in (SESSION,"admin-session","unknown"):
        assert create(lab,endpoint,data,session)[0]==403
    assert create(lab,endpoint,data,csrf="bad")[0]==403
    assert create(lab,endpoint,{**data,"device_id":"foreign"})[0]==403
    for subject in ("https://game.test/private","sub.game.test","private.invalid"):
        assert create(lab,endpoint,payload(device,"mistaken_block","domain",subject))[0]==400
    assert create(lab,endpoint,{**data,"notes":"not allowed"})[0]==400
    assert create(lab,endpoint,data)[0]==200
    assert create(lab,endpoint,{**data,"kind":"mistaken_block","subject_type":"app","subject":"game.exe"})[0]==409
    for session in (CHILD_SESSION,"admin-session","unknown"):
        assert decide(lab,endpoint,data["request_id"],session=session)[0]==403
    assert decide(lab,endpoint,data["request_id"],csrf="bad")[0]==403
    assert decide(lab,endpoint,data["request_id"],"deny")[0]==200
    assert one(endpoint,"child",CHILD_SESSION,data["request_id"])["status"]=="denied"
    assert decide(lab,endpoint,data["request_id"])[0]==409
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM remote_command").fetchone()==(0,)


def test_atomic_request_approval_rollback(lab,endpoint,device):
    data=payload(device)
    assert create(lab,endpoint,data)[0]==200
    with closing(connect(lab[0])) as db:
        db.execute("CREATE TRIGGER reject_decision BEFORE UPDATE ON child_request BEGIN SELECT RAISE(ABORT,'fixture'); END")
    assert decide(lab,endpoint,data["request_id"])[0]==503
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT status FROM child_request").fetchone()==("pending",)
        assert db.execute("SELECT count(*) FROM remote_command").fetchone()==(0,)
        assert db.execute("SELECT count(*) FROM audit_entry WHERE audit_id LIKE 'request:%'").fetchone()==(0,)
        db.execute("DROP TRIGGER reject_decision")
    assert decide(lab,endpoint,data["request_id"])[0]==200


def test_pinned_device_request_and_revocation(lab,endpoint,device,tmp_path):
    from agent.sync.outbox import Outbox
    from agent.sync.request_source import ChildRequestSource
    from test_offline_sync import wire
    scope=Outbox(tmp_path/"request-outbox.db",device["device_id"],device["child_id"],b"o"*32,DOMAINS,synthetic=True)
    source=ChildRequestSource(wire(endpoint,tmp_path),lambda:device["access_token"],scope)
    assert source.read()["requests"]==[]
    data=payload(device)
    data.pop("device_id")
    assert source.submit(data)["status"]=="accepted"
    assert source.submit(data)["status"]=="accepted"
    assert source.read()["requests"][0]["request_id"]==data["request_id"]
    assert decide(lab,endpoint,data["request_id"],"deny")[0]==200
    assert source.read()["requests"][0]["status"]=="denied"
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET status='revoked' WHERE device_id=?",(device["device_id"],))
    assert source.read()["status"]=="unavailable" and source.read()["requests"]==[]
    assert source.submit(data)["status"]=="rejected"


def test_foreign_scope_revocation_and_no_broad_domain_override(lab,endpoint,device):
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("p2-session"),"p2",lab[1].clock()+10**12))
    code,issued=issue(lab,endpoint,"p2-child",session="p2-session")
    assert code==200
    code,other=post(endpoint,"/enroll",{"pairing_code":issued["pairing_code"],"device_fingerprint":"b"*64})
    assert code==200
    with closing(connect(lab[0])) as db:
        hashed=digest("p2-child-session")
        db.execute("INSERT INTO session VALUES (?,NULL,?,?,NULL)",(hashed,"p2-child",lab[1].clock()+10**12))
        db.execute("INSERT INTO child_web_binding VALUES (?,?,?,?)",(hashed,other["device_id"],"p2-child","p2"))
    broad=draft(1)
    assert publish(lab,endpoint,device,broad)[0]==201
    data=payload(device,"mistaken_block","domain","game.test")
    assert create(lab,endpoint,data,"p2-child-session")[0]==403
    assert create(lab,endpoint,data)[0]==200
    ident=data["request_id"]
    assert listing(endpoint,"parent","p2-session")[1]["requests"]==[]
    assert listing(endpoint,"child","p2-child-session")[1]["requests"]==[]
    assert decide(lab,endpoint,ident,version=2,session="p2-session")[0]==403
    assert decide(lab,endpoint,ident,version=2)[0]==409
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM policy_version").fetchone()==(2,)
        db.execute("UPDATE device SET status='revoked' WHERE device_id=?",(device["device_id"],))
    assert decide(lab,endpoint,ident,version=2)[0]==409
    assert create(lab,endpoint,payload(device))[0]==403
    assert decide(lab,endpoint,ident,"deny")[0]==200


def test_request_retention_boundary_and_encrypted_decision(lab,endpoint,device):
    from server.events import Events
    from server.request_views import request_key,request_aad
    from shared.events import RETENTION_US
    from shared.policy_crypto import open_json

    data=payload(device,"mistaken_block","app","game.exe")
    ident=data["request_id"]
    assert create(lab,endpoint,data)[0]==200
    assert decide(lab,endpoint,ident,"deny")[0]==200
    events=Events(lab[0],b"v"*32,DOMAINS)
    key=request_key(events)
    with closing(connect(lab[0])) as db:
        subject,response,stamp=db.execute("SELECT safe_subject,response,requested_at FROM child_request").fetchone()
        assert b"game.exe" not in subject and b"deny" not in response
        assert open_json(subject,key,request_aad(ident,device["child_id"],device["device_id"],"subject"))=={"type":"app","value":"game.exe"}
        audit=db.execute("SELECT new_values FROM audit_entry WHERE audit_id=?",("request:"+ident,)).fetchone()[0]
        assert open_json(audit,key,request_aad(ident,device["child_id"],device["device_id"],"audit-new"))["status"]=="denied"
    events.cleanup(now=stamp+RETENTION_US-1)
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM child_request").fetchone()==(1,)
    events.cleanup(now=stamp+RETENTION_US)
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM child_request").fetchone()==(0,)
    assert decide(lab,endpoint,ident,"deny")[0]==403
    # This test advances only retention time, not the HTTP fixture clock;
    # establish the child session again before testing the old request ID.
    child_session(lab,device)
    assert create(lab,endpoint,data)[0]==409


def test_policy_grant_rollback_and_preserve_scope(lab,endpoint,device):
    data=payload(device,"mistaken_block","app","game.exe")
    ident=data["request_id"]
    assert create(lab,endpoint,data)[0]==200
    with closing(connect(lab[0])) as db:
        db.execute("CREATE TRIGGER reject_request_audit BEFORE INSERT ON audit_entry WHEN NEW.audit_id LIKE 'request:%' BEGIN SELECT RAISE(ABORT,'fixture'); END")
    assert decide(lab,endpoint,ident,version=1)[0]==503
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM policy_version").fetchone()==(1,)
        assert db.execute("SELECT policy_version FROM device WHERE device_id=?",(device["device_id"],)).fetchone()==(1,)
        assert db.execute("SELECT status FROM child_request").fetchone()==("pending",)
        assert db.execute("SELECT count(*) FROM audit_entry").fetchone()==(1,)


def assert_effect(endpoint, tmp_path, device, ident, expected):
    from types import SimpleNamespace
    from agent.sync.request_source import ChildRequestSource
    from agent.tray.requests import request_text
    from test_offline_sync import wire

    scope = SimpleNamespace(device=device["device_id"], child=device["child_id"], domains=DOMAINS)
    source = ChildRequestSource(wire(endpoint, tmp_path), lambda:device["access_token"], scope)
    device_view = source.read()
    assert device_view["status"] == "online"
    row, = device_view["requests"]
    assert row["request_id"] == ident and row["status"] == "granted"
    assert row["effect"]["status"] == expected
    for role, session in (("child", CHILD_SESSION), ("parent", SESSION)):
        assert one(endpoint, role, session, ident)["effect"] == row["effect"]
        code, _, page = read_page(endpoint, f"/ui/{role}/requests", session)
        assert code == 200 and f'data-effect="{expected}"' in page
        if expected == "unavailable":
            assert "Lệnh hết hạn" not in page and "Không gửi lại" in page
            assert "Không gửi lại" in request_text(device_view)


def test_grant_offered_without_ack_remains_uncertain_until_reconciled(lab, endpoint, device, tmp_path):
    from server.commands import Commands
    from server.events import Events
    from server.requests import Requests

    data = payload(device)
    ident = data["request_id"]
    assert create(lab, endpoint, data)[0] == 200
    assert decide(lab, endpoint, ident)[0] == 200
    client, journal = make_client(device, endpoint, tmp_path)
    with client.session(device["access_token"]) as channel:
        ack = channel.receive(eligible=True, timeout=5)
        assert ack["added_sec"] == 900
    assert len(journal.pending()) == 1
    assert_effect(endpoint, tmp_path, device, ident, "queued")
    with closing(connect(lab[0])) as db:
        expires, = db.execute("SELECT expires_at FROM remote_command").fetchone()
    commands = Commands(lab[0], lab[1], b"m"*32, lambda: expires)
    events = Events(lab[0], b"v"*32, DOMAINS)
    service = Requests(events, lab[1], commands, None, clock=lambda: expires)
    assert service.list("parent", SESSION)[1]["requests"][0]["effect"]["status"] == "unavailable"
    assert commands.status(SESSION, ack["command_id"])[1]["delivery_uncertain"]
    assert_effect(endpoint, tmp_path, device, ident, "unavailable")
    assert decide(lab, endpoint, ident)[1]["effect"]["status"] == "unavailable"
    with client.session(device["access_token"]):
        assert journal.pending() == []
    assert_effect(endpoint, tmp_path, device, ident, "applied")
    assert journal.state()["bonus_sec"] == 900
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM remote_command").fetchone() == (1,)
        db.execute("DELETE FROM command_offer")
    assert_effect(endpoint, tmp_path, device, ident, "unavailable")


def test_grant_expired_without_an_offer_is_not_uncertain(lab, endpoint, device, tmp_path):
    from server.commands import Commands

    data = payload(device)
    assert create(lab, endpoint, data)[0] == 200
    assert decide(lab, endpoint, data["request_id"])[0] == 200
    with closing(connect(lab[0])) as db:
        cid, expires = db.execute("SELECT command_id,expires_at FROM remote_command").fetchone()
    queue = Commands(lab[0], lab[1], b"m"*32, lambda: expires)
    assert not queue.status(SESSION, cid)[1]["delivery_uncertain"]
    assert_effect(endpoint, tmp_path, device, data["request_id"], "expired")


@pytest.mark.parametrize("change", ["kind", "issued_at", "device"])
def test_unrelated_command_cannot_supply_a_grant_status(lab, endpoint, device, tmp_path, change):
    data = payload(device)
    assert create(lab, endpoint, data)[0] == 200
    started = time.monotonic()
    try:
        assert decide(lab, endpoint, data["request_id"])[0] == 200
    except TimeoutError:
        pytest.fail(f"parent decision HTTPS outcome unconfirmed after {time.monotonic()-started:.3f}s",
                    pytrace=False)
    finally:
        print(f"Synthetic parent decision HTTPS elapsed: {time.monotonic()-started:.3f}s", flush=True)
    _, code = issue(lab, endpoint)
    _, other = enroll(endpoint, code["pairing_code"])
    with closing(connect(lab[0])) as db:
        if change == "kind":
            db.execute("UPDATE remote_command SET kind='lock'")
        elif change == "device":
            db.execute("UPDATE remote_command SET device_id=?", (other["device_id"],))
        else:
            db.execute("UPDATE remote_command SET issued_at=issued_at-1,expires_at=expires_at-1")
    assert_effect(endpoint, tmp_path, device, data["request_id"], "unavailable")

def paused_decision_wire(lab, endpoint, ident, surface):
    """Longer budget for explicit injected pause only; ordinary post() stays at 5s."""
    port, context = endpoint
    headers = {"Cookie": "session="+SESSION}
    csrf = lab[1].csrf(SESSION)
    if surface == "json":
        route = "/parent/requests/"+ident+"/decision"
        headers.update({"Content-Type": "application/json", "X-CSRF-Token": csrf})
        body = json.dumps({"decision": "grant", "expected_version": None})
    else:
        route = "/ui/parent/requests/"+ident+"/decision"
        headers.update({"Content-Type": "application/x-www-form-urlencoded",
                        "Origin": f"https://localhost:{port}"})
        body = urlencode({"decision": "grant", "expected_version": "", "csrf": csrf,
                          "confirmation": "yes"})
    with closing(http.client.HTTPSConnection("localhost", port, context=context, timeout=25)) as conn:
        conn.request("POST", route, body, headers)
        reply = conn.getresponse()
        assert reply.getheader("Cache-Control") == "no-store"
        reply.read()
        return reply.status


def decision_snapshot(path, ident):
    # A separate read-only SQLite connection sees only committed rows during the pause.
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True, timeout=2)) as db:
        status, = db.execute("SELECT status FROM child_request WHERE id=?", (ident,)).fetchone()
        commands, = db.execute("SELECT count(*) FROM remote_command").fetchone()
        audits, = db.execute("SELECT count(*) FROM audit_entry WHERE audit_id=?", ("request:"+ident,)).fetchone()
        grants, = db.execute("SELECT count(*) FROM activity_event WHERE type='override_granted'").fetchone()
        return status, commands, audits, grants


@pytest.mark.parametrize("surface", ["json", "form"])
def test_parent_decision_does_not_block_tls_health_or_publish_early(lab, endpoint, device, monkeypatch, surface):
    from server.requests import Requests

    ident = payload(device)
    assert create(lab, endpoint, ident)[0] == 200
    request_id = ident["request_id"]
    entered, release = threading.Event(), threading.Event()
    original = Requests._decide

    def paused(self, db, *args):
        assert db.in_transaction
        entered.set()
        if not release.wait(20):
            raise RuntimeError("controlled transaction pause expired")
        return original(self, db, *args)

    monkeypatch.setattr(Requests, "_decide", paused)
    with ThreadPoolExecutor(max_workers=1) as worker:
        decision = worker.submit(paused_decision_wire, lab, endpoint, request_id, surface)
        try:
            assert entered.wait(8), "decision transaction was not entered"
            try:
                code, _, body = read_page(endpoint, "/health")
            except TimeoutError:
                pytest.fail("RED: decision blocked independent TLS health before commit", pytrace=False)
            assert code == 200 and json.loads(body) == {"status": "ok"}
            assert not decision.done(), "decision response returned before release"
            assert decision_snapshot(lab[0], request_id) == ("pending", 0, 0, 0)
        finally:
            release.set()
        assert decision.result(timeout=15) == (200 if surface == "json" else 303)
    assert decision_snapshot(lab[0], request_id) == ("granted", 1, 1, 1)
    # Same request can be reconciled after an uncertain response, not granted twice.
    assert decide(lab, endpoint, request_id)[0] == 200
    assert decision_snapshot(lab[0], request_id) == ("granted", 1, 1, 1)


@pytest.mark.parametrize("kind,name", [("domain", "game.test"), ("app", "game.exe")])
def test_approval_history_links_exact_request_to_policy(lab, endpoint, device, kind, name):
    data = payload(device, "mistaken_block", kind, name)
    ident = data["request_id"]
    assert create(lab, endpoint, data)[0] == 200
    assert decide(lab, endpoint, ident, version=1)[0] == 200
    assert decide(lab, endpoint, ident, version=1)[0] == 200
    path = "/ui/parent/" + device["child_id"] + "/audit/1"
    code, _, body = read_page(endpoint, path, SESSION)
    assert code == 200
    page = body.decode() if isinstance(body, bytes) else body
    assert page.count("Duyệt báo chặn nhầm") == 1
    code, _, raw = read_page(endpoint, "/parent/" + device["child_id"] + "/audit/1", SESSION)
    assert code == 200
    entries = json.loads(raw)["entries"]
    assert all("approved_appeal" not in entry["new_values"] for entry in entries)
    assert any(entry["audit_id"] == "request:" + ident and
               entry["new_values"]["response"]["effect"] == {"type": "policy", "version": 2}
               for entry in entries)
    assert "v1 → v2" in page and ident in page and name in page
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT version,result FROM policy_delivery").fetchall() == [(2, "pending")]
        assert db.execute("SELECT count(*) FROM policy_version").fetchone() == (2,)


def test_approved_missing_domain_appends_exact_allow(lab, endpoint, device):
    from server.policy import Policies
    data = payload(device, "mistaken_block", "domain", "example.org")
    assert create(lab, endpoint, data)[0] == 200
    code, _, form = read_page(endpoint, "/ui/parent/requests", SESSION)
    assert code == 200
    assert "v1 → v2" in (form.decode() if isinstance(form, bytes) else form)
    assert decide(lab, endpoint, data["request_id"], version=1)[0] == 200
    with closing(connect(lab[0])) as db:
        policies = Policies(lab[0], lambda _: b"p"*32, b"s"*32)
        before, after = [policies.read_revision(db, device["device_id"], device["child_id"], v)
                         for v in (1, 2)]
    assert after["domain_rules"] == before["domain_rules"] + [
        {"domain": "example.org", "include_subdomains": False, "action": "allow"}]
    assert all(before[k] == after[k] for k in ("app_rules", "quota", "schedule", "scope"))
