"""Q2 / Q4. Authenticate the existing enrollment before accepting any offline batch."""
import secrets
import uuid
from contextlib import closing

import pytest

from agent.sync.event_sync import EventSync
from server.app import create_app
from server.consent_crypto import ConsentCipher
from server.db import connect
from server.device_auth import DeviceAuth
from server.enrollment import CODE_US
from server.events import Events
from shared.pinned_https import PinnedHTTPS, RemoteRejected
from test_enrollment import lab as base_lab, endpoint, post, enrolled
from test_offline_sync import lab, device, batch, event, counts, wire, queue, SERVER_KEY, DOMAINS
from tls_fixture import tls_endpoint
from tools.lab_tls import generate, certificate_pin

REFRESH = "/auth/device/refresh"


def refresh_data(device):
    return {k: device[k] for k in ("device_id", "refresh_token")}


def rejected(call, *args):
    with pytest.raises(RemoteRejected) as exc:
        call(*args)
    assert exc.value.status == 401


def queued(device, endpoint, tmp_path):
    outbox = queue(tmp_path, device)
    assert EventSync(wire(endpoint, tmp_path), outbox).tick(device["access_token"]) == "empty"
    now = outbox.estimated_now()
    outbox.enqueue(str(uuid.uuid4()), event(device, now), now)
    return outbox


def test_wrong_key_reconnect_keeps_queue_and_credential(lab, device, endpoint, tmp_path):
    token = device["access_token"]
    outbox = queued(device, endpoint, tmp_path)
    app = create_app(db_path=lab[0], enrollment_key=lab[1].key, consent_cipher=ConsentCipher(b"x"*32),
                     event_storage_key=SERVER_KEY, event_domains=DOMAINS)
    root = generate(tmp_path/"replacement")
    routes = []
    with tls_endpoint(app, root) as other:
        transport = PinnedHTTPS(f"https://localhost:{other[0]}", root/"ca.pem", certificate_pin(root).hex())

        class Observe:
            def request(self, route, *args):
                routes.append(route)
                return transport.request(route, *args)

        assert EventSync(Observe(), outbox).tick(token) == "unauthorized"
        assert routes == ["/events/state"]
        rejected(transport.request, "/events", token, outbox.prepare())
        rejected(transport.enrollment, REFRESH, refresh_data(device))
    assert counts(lab) == (0, 0, 0) and outbox.count() == 1
    correct = wire(endpoint, tmp_path)
    rotated = correct.enrollment(REFRESH, refresh_data(device))
    assert EventSync(correct, outbox).tick(rotated["access_token"]) == "accepted"
    assert counts(lab) == (1, 1, 1) and outbox.count() == 0


def test_owner_change_between_state_and_post(lab, device, endpoint, tmp_path):
    token, transport = device["access_token"], wire(endpoint, tmp_path)
    outbox = queued(device, endpoint, tmp_path)

    class ChangeOwner:
        def request(self, route, *args):
            response = transport.request(route, *args)
            if route == "/events/state":
                with closing(connect(lab[0])) as db:
                    db.execute("UPDATE child SET parent_id='p2' WHERE id='p1-child'")
            return response

    assert EventSync(ChangeOwner(), outbox).tick(token) == "unauthorized"
    assert outbox.count() == 1 and counts(lab) == (0, 0, 0)


def replace_receipt(lab, device, change):
    # Insert a synthetic record to model damaged storage without disabling immutability triggers.
    with closing(connect(lab[0])) as db:
        now = lab[1].clock()
        key = secrets.token_bytes(32)
        signed = {"actor": "p1", "target": device["child_id"],
                  "timestamp": now, "scope": "device_enrollment"}
        signed.update(change if isinstance(change, dict) else {})
        context = [] if change == "malformed" else signed
        saved = lab[1].cipher.seal(context, bytes(32) if change == "swapped" else key)
        consumed = now + CODE_US - 1 if change == "future" else now
        expiry = now + CODE_US + int(change == "expiry")
        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT INTO enrollment VALUES (?,'p1',?,?,?)", (key, expiry, consumed, saved))
        if change != "duplicate":
            db.execute("DELETE FROM enrollment_binding WHERE device_id=?", (device["device_id"],))
        db.execute("INSERT INTO enrollment_binding VALUES (?, ?, NULL, ?)",
                   (key, device["child_id"], device["device_id"]))
        db.commit()


@pytest.mark.parametrize("change", [
    "duplicate", "swapped", "malformed", "future", "expiry", {"actor": "p2"},
    {"target": "p2-child"}, {"scope": "other"}, {"timestamp": True}, {"extra": "ignored"},
])
def test_bad_receipt_denies_state_retry_and_rotation(lab, device, endpoint, tmp_path, change):
    transport, token = wire(endpoint, tmp_path), device["access_token"]
    saved = batch([event(device, lab[1].clock())])
    assert transport.request("/events", token, saved)["accepted_count"] == 1
    replace_receipt(lab, device, change)
    rejected(transport.request, "/events/state", token)
    rejected(transport.request, "/events", token, saved)
    status, body = post(endpoint, REFRESH, refresh_data(device))
    assert status == 401
    assert body == {"error": "request rejected"}
    assert counts(lab) == (1, 1, 1)


@pytest.mark.parametrize("sql", [
    "DELETE FROM enrollment_binding",
    "UPDATE enrollment_binding SET pending_consent=zeroblob(29)",
    "UPDATE enrollment_binding SET child_id='p2-child'",
    "UPDATE child SET parent_id='admin' WHERE id='p1-child'",
])
def test_ineligible_binding(lab, device, endpoint, tmp_path, sql):
    with closing(connect(lab[0])) as db:
        db.execute(sql)
    transport = wire(endpoint, tmp_path)
    rejected(transport.enrollment, REFRESH, refresh_data(device))
    rejected(transport.request, "/events/state", device["access_token"])


def test_only_authenticated_scope_is_decrypted(lab, endpoint, device, tmp_path, monkeypatch):
    cipher, observed = lab[1].cipher, []
    real = cipher.open

    def observe(*args):
        observed.append(True)
        return real(*args)

    other = enrolled(lab, endpoint)
    transport = wire(endpoint, tmp_path)
    monkeypatch.setattr(cipher, "open", observe)
    rejected(transport.request, "/events/state", "unknown")
    rejected(transport.enrollment, REFRESH, {**refresh_data(device), "device_id": other["device_id"]})
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device_credential SET revoked_at=0 WHERE device_id=?", (device["device_id"],))
    rejected(transport.request, "/events/state", device["access_token"])
    rejected(transport.enrollment, REFRESH, refresh_data(device))
    assert observed == []
    assert transport.request("/events/state", other["access_token"])["device_id"] == other["device_id"]
    assert observed == [True]


def test_no_verifier_is_not_consent(lab, device):
    events = Events(lab[0], SERVER_KEY, DOMAINS)
    assert events.state(device["access_token"])[0] == 401
    assert events.ingest(device["access_token"], batch([event(device, events.clock())]))[0] == 401
    assert DeviceAuth(lab[0]).refresh(device["refresh_token"]) is None
    assert counts(lab) == (0, 0, 0)


def test_consumed_consent_survives_code_expiry(lab, endpoint, tmp_path):
    from test_enrollment import SESSION, FINGERPRINT
    svc = lab[1]
    earlier = svc.clock() - CODE_US - 1
    svc.clock = lambda: earlier
    issued = svc.issue(SESSION, svc.csrf(SESSION), "p1-child", True)
    tokens = svc.enroll(issued["pairing_code"], FINGERPRINT)
    transport = wire(endpoint, tmp_path)
    state = transport.request("/events/state", tokens["access_token"])
    assert state["server_time_utc"] > issued["expires_at"]
    assert transport.enrollment(REFRESH, refresh_data(tokens))["device_id"] == tokens["device_id"]
