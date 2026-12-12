"""T057/T065: real pinned HTTPS, SQLite outbox and atomic retry receipts."""
import sqlite3
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from copy import deepcopy

import pytest

from agent.sync.event_sync import EventSync
from agent.sync.outbox import Outbox
from server.app import create_app
from server.db import connect
from server.events import Events, subject_aad
from server.policy import Policies
from shared.events import DAY_US, RETENTION_US, EVENT_TYPES, receipt_for
from shared.pinned_https import PinnedHTTPS, RemoteRejected
from shared.policy_crypto import open_json
from test_enrollment import lab as base_lab, endpoint, enrolled
from test_propagation import candidate
from tools.lab_tls import certificate_pin

SERVER_KEY = b"v"*32
LOCAL_KEY = b"o"*32
DOMAINS = ("school.test",)


@pytest.fixture
def lab(base_lab):
    path, svc, _ = base_lab
    app = create_app(db_path=path, enrollment_key=svc.key, consent_cipher=svc.cipher,
                     event_storage_key=SERVER_KEY, event_domains=DOMAINS)
    return path, svc, app


@pytest.fixture
def device(lab, endpoint):
    tokens = enrolled(lab, endpoint)
    return publish_initial(lab, tokens)


@pytest.fixture
def earlier_device(lab):
    """Pair before the retention tests' synthetic upload instant (wall time minus 2 s)."""
    from server.enrollment import Enrollment
    from test_enrollment import SESSION, FINGERPRINT

    service = lab[1]
    earlier = service.clock() - 5_000_000
    issuer = Enrollment(lab[0], service.key, service.cipher, lambda: earlier)
    code = issuer.issue(SESSION, issuer.csrf(SESSION), "p1-child", True)["pairing_code"]
    return publish_initial(lab, issuer.enroll(code, FINGERPRINT))


def publish_initial(lab, tokens):
    policy = candidate(tokens, 1)
    Policies(lab[0], lambda _: b"p"*32, b"s"*32).publish(policy)
    return {**tokens, "policy_id": policy["policy_id"]}


def event(device, ts, kind="domain_query", subject="school.test", duration=None):
    return {"ts": ts, "device_id": device["device_id"], "child_id": device["child_id"],
            "type": kind, "subject": subject, "duration_sec": duration,
            "policy_id": device["policy_id"]}


def batch(events, starts=None, generation=0, keys=None):
    return {"idempotency_key": str(uuid.uuid4()), "deletion_generation": generation,
            "events": events, "reconciliation_context": [
                {"event_key": k, "interval_start": s} for k,s in zip(
                    keys or [str(uuid.uuid4()) for _ in events],
                    starts or [e["ts"] for e in events]) ]}


def wire(endpoint, tmp_path):
    root = tmp_path / "certs"
    return PinnedHTTPS(f"https://localhost:{endpoint[0]}", root/"ca.pem", certificate_pin(root).hex())


def queue(tmp_path, device, **kwargs):
    return Outbox(tmp_path/"outbox.db", device["device_id"], device["child_id"],
                  LOCAL_KEY, DOMAINS, synthetic=True, **kwargs)


def counts(lab):
    with closing(connect(lab[0])) as db:
        return tuple(db.execute("SELECT count(*) FROM "+table).fetchone()[0]
                     for table in ("activity_event","event_batch_receipt","event_key_receipt"))


def test_authenticated_event_state(lab, endpoint, device, tmp_path):
    transport = wire(endpoint, tmp_path)
    state = transport.request("/events/state", device["access_token"])
    assert state["device_id"] == device["device_id"] and state["child_id"] == device["child_id"]
    assert state["current_generation"] == 0 and state["deleted_through"] is None


def test_offline_restart_and_lost_ack(lab, endpoint, device, tmp_path):
    token, transport = device["access_token"], wire(endpoint, tmp_path)
    outbox = queue(tmp_path, device)
    assert EventSync(transport, outbox).tick(token) == "empty"
    for kind, subject in [("app_start","notepad.exe"),("domain_query","school.test"),("locked",None)]:
        ts = outbox.estimated_now()
        key = str(uuid.uuid4())
        value = event(device, ts, kind, subject)
        assert outbox.enqueue(key, value, ts)
        assert not outbox.enqueue(key, value, ts)
    original = outbox.prepare()

    class LostReply:
        def request(self, route, credential, data=None):
            reply = transport.request(route, credential, data)
            if route == "/events":
                raise OSError("synthetic ACK loss")
            return reply

    assert EventSync(LostReply(), outbox).tick(token) == "offline"
    assert counts(lab) == (3,1,3) and outbox.count() == 3
    restarted = queue(tmp_path, device)
    with pytest.raises(ValueError):
        restarted.prepare()
    restarted.reconcile(transport.request("/events/state", token))
    assert restarted.prepare() == original
    assert EventSync(transport, restarted).tick(token) == "accepted"
    assert restarted.count() == 0 and counts(lab) == (3,1,3)
    assert EventSync(transport, restarted).tick(token) == "empty"
    with closing(connect(lab[0])) as db:
        row = db.execute("SELECT subject FROM activity_event WHERE type='domain_query'").fetchone()
        svc = Events(lab[0], SERVER_KEY, DOMAINS, consent=lab[1].has_consent)
        source = next(e for e in original["events"] if e["type"]=="domain_query")
        assert open_json(row[0], svc.key, subject_aad(source)) == "school.test"
        assert b"school.test" not in row[0]


def test_batch_limit_and_stable_event_identity(lab, endpoint, device, tmp_path):
    transport, token = wire(endpoint, tmp_path), device["access_token"]
    outbox = queue(tmp_path, device)
    sync = EventSync(transport, outbox)
    assert sync.tick(token) == "empty"
    ts = outbox.estimated_now()
    for _ in range(65):
        outbox.enqueue(str(uuid.uuid4()), event(device, ts), ts)
    assert len(outbox.prepare()["events"]) == 64
    assert sync.tick(token) == "accepted" and outbox.count() == 1
    assert sync.tick(token) == "accepted" and outbox.count() == 0
    assert counts(lab) == (65,2,65)


def test_dedup_conflicts_and_atomic_rollback(lab, device):
    svc = Events(lab[0], SERVER_KEY, DOMAINS, consent=lab[1].has_consent)
    token, now = device["access_token"], svc.clock()
    payload = batch([event(device, now)])
    assert svc.ingest(token, payload) == (200, receipt_for(payload))
    new_batch = {**payload, "idempotency_key": str(uuid.uuid4())}
    assert svc.ingest(token, new_batch)[0] == 200
    conflict = deepcopy(new_batch)
    conflict["events"][0]["type"] = "blocked_domain"
    assert svc.ingest(token, conflict)[0] == 409
    conflict["idempotency_key"] = str(uuid.uuid4())
    assert svc.ingest(token, conflict)[0] == 409
    assert counts(lab) == (1,2,1)
    failed = batch([event(device, now, "locked", None), event(device, now, "quota_warning", None)])
    with closing(connect(lab[0])) as db:
        db.execute("""CREATE TRIGGER fail_second BEFORE INSERT ON activity_event
                       WHEN NEW.type='quota_warning' BEGIN SELECT RAISE(ABORT,'synthetic fault'); END""")
    with pytest.raises(sqlite3.IntegrityError):
        svc.ingest(token, failed)
    assert counts(lab) == (1,2,1)
    with closing(connect(lab[0])) as db:
        db.execute("DROP TRIGGER fail_second")
    assert svc.ingest(token, failed)[0] == 200
    assert counts(lab) == (3,3,3)


def test_concurrent_batch_retry(lab, device):
    svc = Events(lab[0], SERVER_KEY, DOMAINS, consent=lab[1].has_consent)
    payload = batch([event(device, svc.clock())])
    with ThreadPoolExecutor(max_workers=8) as pool:
        replies = list(pool.map(lambda _: svc.ingest(device["access_token"], payload), range(8)))
    assert all(result == (200, receipt_for(payload)) for result in replies)
    assert counts(lab) == (1,1,1)


@pytest.mark.parametrize("change", [
    {"subject":"https://school.test/path"}, {"subject":"private.school.test"},
    {"subject":"school.test?x=y"}, {"duration_sec":1}, {"type":"keystroke"},
    {"extra":"canary"}, {"ts":True}, {"device_id":"wrong"}, {"child_id":"wrong"},
])
def test_invalid_activity_is_rejected(lab, device, change):
    svc = Events(lab[0], SERVER_KEY, DOMAINS, consent=lab[1].has_consent)
    data = event(device, svc.clock())
    payload = batch([{**data, **change}])
    assert svc.ingest(device["access_token"], payload)[0] == 400
    assert counts(lab) == (0,0,0)


def test_unknown_policy_revocation_and_wrong_pin(lab, endpoint, device, tmp_path):
    svc = Events(lab[0], SERVER_KEY, DOMAINS, consent=lab[1].has_consent)
    token = device["access_token"]
    payload = batch([{**event(device, svc.clock()),"policy_id":"unknown"}])
    assert svc.ingest(token, payload)[0] == 403
    root = tmp_path/"certs"
    bad = PinnedHTTPS(f"https://localhost:{endpoint[0]}", root/"ca.pem", "0"*64)
    assert EventSync(bad, queue(tmp_path, device)).tick(token) == "untrusted"
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device_credential SET revoked_at=0")
    assert EventSync(wire(endpoint,tmp_path), queue(tmp_path,device)).tick(token) == "unauthorized"
    assert svc.ingest(token, payload)[0] == 401


def test_delete_between_state_and_upload(lab, endpoint, device, tmp_path):
    token, transport = device["access_token"], wire(endpoint,tmp_path)
    outbox = queue(tmp_path,device)
    sync = EventSync(transport,outbox)
    assert sync.tick(token) == "empty"
    ts = outbox.estimated_now()
    outbox.enqueue(str(uuid.uuid4()), event(device,ts), ts)
    old = outbox.prepare()
    svc = Events(lab[0], SERVER_KEY, DOMAINS, consent=lab[1].has_consent)
    assert svc.ingest(token,old)[0] == 200

    class DeleteBeforeUpload:
        def request(self, route, credential, data=None):
            if route == "/events":
                svc.advance_deletion(device["child_id"])
            return transport.request(route,credential,data)

    assert EventSync(DeleteBeforeUpload(),outbox).tick(token) == "reconcile_required"
    assert counts(lab) == (0,0,0) and outbox.count() == 1
    assert sync.tick(token) == "empty" and outbox.count() == 0
    assert svc.ingest(token,old)[0] == 409


def test_cutoff_preserves_only_proven_post_cutoff(lab, device, tmp_path):
    now, mono = [lab[1].clock()], [0]
    svc = Events(lab[0], SERVER_KEY, DOMAINS, lambda: now[0], consent=lab[1].has_consent)
    token = device["access_token"]
    outbox = queue(tmp_path, device, clock=lambda:mono[0])
    outbox.reconcile(svc.state(token)[1])
    base = now[0]
    mono[0] = 5
    outbox.enqueue(str(uuid.uuid4()),event(device,base+5_000_000),base+5_000_000)
    now[0] = base+10_000_000
    gen, cutoff = svc.advance_deletion(device["child_id"])
    mono[0] = 20
    outbox.enqueue(str(uuid.uuid4()),event(device,cutoff),cutoff)
    crossing = event(device,base+20_000_000,"app_stop","notepad.exe",2)
    outbox.enqueue(str(uuid.uuid4()),crossing,base+9_000_000)
    later = event(device,base+20_000_000)
    key = str(uuid.uuid4())
    outbox.enqueue(key,later,base+20_000_000)
    now[0] = base+20_000_000
    assert svc.ingest(token,batch([crossing],[base+9_000_000],gen))[0] == 422
    assert outbox.reconcile(svc.state(token)[1]) == 3
    fresh = outbox.prepare()
    assert fresh["events"] == [later] and fresh["deletion_generation"] == gen
    assert fresh["reconciliation_context"][0]["event_key"] == key
    code, receipt = svc.ingest(token,fresh)
    assert code == 200
    outbox.confirm(receipt,fresh)
    assert counts(lab) == (1,1,1) and outbox.count() == 0


def test_retention_and_receipt_cleanup(lab, device):
    now = [lab[1].clock()]
    svc = Events(lab[0], SERVER_KEY, DOMAINS, lambda:now[0], consent=lab[1].has_consent)
    token = device["access_token"]
    for days, expected in [(91,422),(90,422),(89,200)]:
        old = event(device,now[0]-days*DAY_US)
        assert svc.ingest(token,batch([old]))[0] == expected
    assert counts(lab) == (1,1,1)
    now[0] += DAY_US
    svc.cleanup()
    assert counts(lab) == (0,0,0)

def test_rebatch_after_partial_expiry_does_not_duplicate_survivor(lab, device, tmp_path):
    now, mono = [lab[1].clock()], [0]
    svc = Events(lab[0], SERVER_KEY, DOMAINS, lambda: now[0], consent=lab[1].has_consent)
    token = device["access_token"]
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device_access SET expiry=?", (now[0]+100*DAY_US,))
        db.execute("UPDATE device_credential SET expiry=?", (now[0]+100*DAY_US,))
    outbox = queue(tmp_path, device, clock=lambda:mono[0])
    base = now[0]
    outbox.reconcile(svc.state(token)[1])
    first, second = [str(uuid.uuid4()) for _ in range(2)]
    outbox.enqueue(first,event(device,base),base)
    mono[0] = 1
    outbox.enqueue(second,event(device,base+1_000_000),base+1_000_000)
    original = outbox.prepare()
    now[0] = base+RETENTION_US-1
    assert svc.ingest(token,original)[0] == 200
    assert counts(lab) == (2,1,2)
    # Lost ACK; first event expires while the second is still retained.
    now[0] += 1
    assert outbox.reconcile(svc.state(token)[1]) == 1
    rebatch = outbox.prepare()
    assert rebatch["idempotency_key"] != original["idempotency_key"]
    assert [m["event_key"] for m in rebatch["reconciliation_context"]] == [second]
    code, receipt = svc.ingest(token,rebatch)
    assert code == 200
    outbox.confirm(receipt,rebatch)
    assert outbox.count() == 0 and counts(lab) == (1,1,1)


def test_authenticated_state_triggers_retention_cleanup(lab, device):
    now = [lab[1].clock()]
    svc = Events(lab[0], SERVER_KEY, DOMAINS, lambda:now[0], consent=lab[1].has_consent)
    token = device["access_token"]
    value = event(device,now[0]-RETENTION_US+1)
    assert svc.ingest(token,batch([value]))[0] == 200
    now[0] += 1
    assert svc.state(token)[0] == 200
    assert counts(lab) == (0,0,0)

