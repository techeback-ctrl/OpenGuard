"""T057/T065 and T016/T027. A new Server process must not double-count a lost ACK."""
import json
import secrets
import threading
import uuid
from contextlib import closing

import pytest

from agent.sync.event_sync import EventSync
from agent.sync.managed import ManagedEventSync
from server.app import create_app
from server.auth import provision_parent
from server.db import connect
from server.events import Events
from shared.events import RETENTION_US, receipt_for
from shared.pinned_https import RemoteRejected
from test_enrollment import lab as base_lab, SESSION
from test_offline_sync import (DOMAINS, SERVER_KEY, batch, counts, earlier_device, event, lab,
                               publish_initial, queue, wire)
from test_parent_auth import LOGIN, PASSWORD, request
from test_requests import decide, payload
from test_server_runtime import initialize, onboard, paired, running, secrets_env
from tls_fixture import tls_endpoint
from tools.lab_tls import generate

OTHER_KEY = b"z" * 32


def service(lab, key=SERVER_KEY):
    return Events(lab[0], key, DOMAINS, consent=lab[1].has_consent)


def reopen(lab, key):
    return create_app(db_path=lab[0], enrollment_key=lab[1].key, consent_cipher=lab[1].cipher,
                      event_storage_key=key, event_domains=DOMAINS, policy_keys=lambda _: b"p"*32,
                      policy_storage_key=b"s"*32, command_storage_key=b"m"*32)


def snapshot(lab):
    tables = ("activity_event", "event_key_receipt", "event_batch_receipt", "event_batch_detail",
              "child_request", "remote_command", "audit_entry")
    with closing(connect(lab[0])) as db:
        return [db.execute("SELECT * FROM " + t + " ORDER BY rowid").fetchall() for t in tables]


@pytest.mark.parametrize("kind,subject", [
    ("domain_query", "school.test"), ("blocked_domain", "school.test"),
    ("app_start", "test.exe"), ("app_stop", "test.exe"), ("blocked_app", "test.exe"),
    ("locked", None), ("quota_warning", None),
])
def test_wrong_server_key_never_acknowledges_old_or_new_batch(lab, earlier_device, kind, subject):
    device = earlier_device
    token, now = device["access_token"], lab[1].clock()
    duration = 1 if kind == "app_stop" else None
    row = event(device, now, kind, subject, duration)
    original = batch([row], [now - 2_000_000 if duration else now])
    assert service(lab).ingest(token, original) == (200, receipt_for(original))
    before = snapshot(lab)
    wrong = service(lab, OTHER_KEY)
    retry = wrong.ingest(token, original)
    assert counts(lab) == (1, 1, 1)
    assert retry == (503, None)
    assert wrong.ingest(token, batch([event(device, now)])) == (503, None)
    assert snapshot(lab) == before
    assert service(lab).ingest(token, original) == (200, receipt_for(original))
    assert snapshot(lab) == before


def test_https_commit_lost_ack_wrong_key_then_restore(lab, earlier_device, tmp_path):
    device = earlier_device
    root = generate(tmp_path / "certs")
    token, outbox = device["access_token"], queue(tmp_path, device)
    with tls_endpoint(lab[2], root) as endpoint:
        transport = wire(endpoint, tmp_path)
        assert EventSync(transport, outbox).tick(token) == "empty"
        ts = outbox.estimated_now()
        assert outbox.enqueue(str(uuid.uuid4()), event(device, ts), ts)
        pending = outbox.prepare()
        # Drop the response before it can reach Outbox.confirm.
        transport.request("/events", token, pending)
    assert counts(lab) == (1, 1, 1)
    before = snapshot(lab)
    restarted = queue(tmp_path, device)
    with tls_endpoint(reopen(lab, OTHER_KEY), root) as endpoint:
        stop = threading.Event()
        worker = ManagedEventSync(wire(endpoint, tmp_path), restarted)
        # A second credentials lookup would mean the worker retried instead of stopping.
        assert worker.run(stop, iter([token]).__next__) == "rejected"
        assert stop.is_set()
        assert restarted.count() == 1 and restarted.prepare() == pending
        assert snapshot(lab) == before
    with tls_endpoint(reopen(lab, SERVER_KEY), root) as endpoint:
        recovered = queue(tmp_path, device)
        assert EventSync(wire(endpoint, tmp_path), recovered).tick(token) == "accepted"
    assert recovered.count() == 0 and snapshot(lab) == before


def test_changed_aad_prevents_new_write_without_false_success(lab, earlier_device):
    device = earlier_device
    svc, token = service(lab), device["access_token"]
    original = batch([event(device, svc.clock())])
    assert svc.ingest(token, original)[0] == 200
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE activity_event SET ts=ts-1")
    before = snapshot(lab)
    assert svc.ingest(token, original) == (503, None)
    assert svc.ingest(token, batch([event(device, svc.clock())])) == (503, None)
    assert snapshot(lab) == before


def test_missing_subjectless_proof_never_uses_another_device(lab, earlier_device):
    svc, first = service(lab), earlier_device
    issuer = lab[1]
    code = issuer.issue(SESSION, issuer.csrf(SESSION), first["child_id"], True)["pairing_code"]
    other = publish_initial(lab, issuer.enroll(code, "b"*64))
    now = svc.clock()
    for device in (first, other):
        data = batch([event(device, now, "locked", None)])
        assert svc.ingest(device["access_token"], data)[0] == 200
    with closing(connect(lab[0])) as db:
        db.execute("DELETE FROM event_key_receipt WHERE device_id=?", (first["device_id"],))
    assert svc.ingest(first["access_token"], batch([event(first, now)])) == (503, None)
    assert svc.ingest(other["access_token"], batch([event(other, now)]))[0] == 200


def test_wrong_key_cannot_create_request_or_commit_grant(lab, earlier_device, tmp_path):
    device, root = earlier_device, generate(tmp_path / "certs")
    original = payload(device)
    with tls_endpoint(reopen(lab, SERVER_KEY), root) as endpoint:
        assert wire(endpoint, tmp_path).request("/device/requests", device["access_token"],
                                                original)["status"] == "pending"
    assert counts(lab) == (1, 0, 1)
    before = snapshot(lab)
    with tls_endpoint(reopen(lab, OTHER_KEY), root) as endpoint:
        assert decide(lab, endpoint, original["request_id"])[0] == 503
        assert snapshot(lab) == before
        with pytest.raises(RemoteRejected) as rejected:
            wire(endpoint, tmp_path).request("/device/requests", device["access_token"], payload(device))
        assert rejected.value.status == 503 and snapshot(lab) == before
    with tls_endpoint(reopen(lab, SERVER_KEY), root) as endpoint:
        assert decide(lab, endpoint, original["request_id"])[0] == 200
    assert counts(lab) == (2, 0, 2)


def test_no_key_check_against_expired_or_deleted_history(lab, earlier_device):
    device, token = earlier_device, earlier_device["access_token"]
    svc = service(lab)
    now = svc.clock()
    svc.clock = lambda: now
    assert svc.ingest(token, batch([event(device, now - RETENTION_US + 1)]))[0] == 200
    wrong = service(lab, OTHER_KEY)
    wrong.clock = lambda: now + 1
    assert wrong.ingest(token, batch([event(device, wrong.clock())]))[0] == 200
    assert counts(lab) == (1, 1, 1)
    generation, cutoff = wrong.advance_deletion(device["child_id"])
    svc.clock = lambda: cutoff + 1
    assert counts(lab) == (0, 0, 0)
    assert svc.ingest(token, batch([event(device, svc.clock())], generation=generation))[0] == 200
    assert counts(lab) == (1, 1, 1)


@pytest.mark.parametrize("change", ["consent", "generation", "interval", "device"])
def test_rejected_upload_never_opens_previous_subject(lab, earlier_device, monkeypatch, change):
    svc, device = service(lab), earlier_device
    token, now = device["access_token"], svc.clock()
    data = batch([event(device, now)])
    assert svc.ingest(token, data)[0] == 200

    def unexpected(*args):
        pytest.fail("scope and time must be checked before opening a subject")

    monkeypatch.setattr("server.events.open_json", unexpected)
    if change == "consent":
        with closing(connect(lab[0])) as db:
            db.execute("DELETE FROM enrollment_binding")
    elif change == "generation":
        data["deletion_generation"] += 1
    elif change == "interval":
        data = batch([event(device, now - RETENTION_US)])
    else:
        data["events"][0]["device_id"] = str(uuid.uuid4())
    status = {"consent": 401, "generation": 409, "interval": 422, "device": 400}[change]
    assert svc.ingest(token, data) == (status, None)
    assert counts(lab) == (1, 1, 1)


@pytest.mark.parametrize("change", ["future", "removed", "modified"])
def test_inconsistent_retained_evidence_blocks_writes(lab, earlier_device, change):
    svc, device = service(lab), earlier_device
    token, now = device["access_token"], svc.clock()
    svc.clock = lambda: now
    data = batch([event(device, now)])
    assert svc.ingest(token, data)[0] == 200
    with closing(connect(lab[0])) as db:
        if change == "future":
            svc.clock = lambda: now - 1
        elif change == "removed":
            db.execute("DELETE FROM activity_event")
        else:
            db.execute("UPDATE activity_event SET subject=zeroblob(40)")
    before = snapshot(lab)
    assert svc.ingest(token, batch([event(device, now - 1)])) == (503, None)
    assert snapshot(lab) == before


def test_latest_event_only_and_same_time_distinct_ids(lab, earlier_device, monkeypatch):
    from shared.policy_crypto import open_json

    svc, device = service(lab), earlier_device
    token, now = device["access_token"], svc.clock()
    data = batch([event(device, now)] * 64)
    assert svc.ingest(token, data)[0] == 200
    checks = []

    def counted(*args):
        checks.append(True)
        return open_json(*args)

    monkeypatch.setattr("server.events.open_json", counted)
    assert svc.ingest(token, data)[0] == 200
    assert checks == [True] and counts(lab) == (64, 1, 64)
    another = batch([event(device, now, "locked", None)] * 2)
    assert svc.ingest(token, another)[0] == 200
    assert svc.ingest(token, another)[0] == 200
    assert len(checks) == 2 and counts(lab) == (66, 2, 66)


def test_key_proof_does_not_open_a_future_row(lab, earlier_device, monkeypatch):
    svc, device = service(lab), earlier_device
    token, now = device["access_token"], svc.clock()
    recent = event(device, now - 2, "locked", None)
    assert svc.ingest(token, batch([recent, event(device, now)]))[0] == 200
    svc.clock = lambda: now - 1

    def unexpected(*args):
        pytest.fail("a future subject must not be opened")

    monkeypatch.setattr("server.events.open_json", unexpected)
    data = batch([event(device, now - 1, "quota_warning", None)])
    wrong = service(lab, OTHER_KEY)
    wrong.clock = svc.clock
    assert wrong.ingest(token, data) == (503, None)
    assert svc.ingest(token, data) == (200, receipt_for(data))
    assert counts(lab) == (3, 2, 3)


def test_cli_restart_with_one_wrong_environment_key_and_restore(tmp_path):
    generate(tmp_path / "certs")
    keys = secrets_env()
    assert initialize(tmp_path, keys).returncode == 0
    provision_parent(tmp_path / "family.db", bytes.fromhex(keys["OGK_PARENT_AUTH_KEY"]), LOGIN, PASSWORD)
    with running(tmp_path, keys) as endpoint:
        child, headers = onboard(endpoint)
        client = paired(endpoint, tmp_path, headers, child)
        token = client()
        policy = client.transport.request("/policy", token)
        state = client.transport.request("/events/state", token)
        device = dict(client.scope(), policy_id=policy["policy_id"])
        data = batch([event(device, state["server_time_utc"])])
        assert client.transport.request("/events", token, data) == receipt_for(data)
    changed = {**keys, "OGK_EVENT_STORAGE_KEY": secrets.token_hex(32)}
    with running(tmp_path, changed) as endpoint:
        with pytest.raises(RemoteRejected) as error:
            wire(endpoint, tmp_path).request("/events", token, data)
        assert error.value.status == 503
    with running(tmp_path, keys) as endpoint:
        restored = wire(endpoint, tmp_path)
        assert restored.request("/events", token, data) == receipt_for(data)
        own = restored.request("/events/report/week", token)
        route = f"/children/{child}/reports/week"
        parent = json.loads(request(endpoint, route, headers={"Cookie": headers["Cookie"]})[2])
        assert own["domain_query_count"] == parent["domain_query_count"] == 1
