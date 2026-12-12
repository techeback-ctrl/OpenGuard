"""T056/T064: actual pinned WSS with synthetic device effects and SQLite receipts."""
import http.client
import json
import time
import uuid
from contextlib import closing

import pytest
from websockets.exceptions import ConnectionClosed

from agent.sync.command_journal import CommandJournal, synthetic_restricted
from agent.sync.commands import CommandClient
from server.app import create_app
from server.commands import Commands
from server.db import connect
from server.device_auth import digest
from shared.commands import RETENTION_US, TTL_US
from test_enrollment import lab as base_lab, endpoint, enrolled, issue, enroll, post, SESSION
from tools.lab_tls import certificate_pin

KEY = b"q"*32
LOCAL = b"j"*32


@pytest.fixture
def lab(base_lab):
    path, svc, _ = base_lab
    app = create_app(db_path=path, enrollment_key=svc.key, consent_cipher=svc.cipher,
                     command_storage_key=KEY)
    return path, svc, app


def payload(tokens, kind="add15", cid=None):
    return {"command_id": cid or str(uuid.uuid4()), "device_id": tokens["device_id"], "kind": kind}


def submit(lab, endpoint, data, session=SESSION, csrf=None):
    return post(endpoint, "/commands", data, {"Cookie": "session=" + session,
                "X-CSRF-Token": lab[1].csrf(session) if csrf is None else csrf})


def status(endpoint, cid, session=SESSION):
    port, ctx = endpoint
    conn = http.client.HTTPSConnection("localhost", port, context=ctx, timeout=5)
    try:
        conn.request("GET", "/commands/" + cid, headers={"Cookie": "session=" + session})
        response = conn.getresponse()
        assert response.getheader("Cache-Control") == "no-store"
        return response.status, json.loads(response.read())
    finally:
        conn.close()


def make_client(tokens, endpoint, tmp_path):
    journal = CommandJournal(tmp_path / "command.db", tokens["device_id"],
                             tokens["child_id"], LOCAL, synthetic=True)
    root = tmp_path / "certs"
    client = CommandClient(f"wss://localhost:{endpoint[0]}/commands",
                           root / "ca.pem", certificate_pin(root).hex(), journal)
    return client, journal


def test_heartbeat_previews_queue_without_delivery_or_cross_device_leak(lab, endpoint, tmp_path):
    from test_heartbeat import heartbeat
    from test_agent_credentials import wire
    from agent.sync.heartbeat import Heartbeat
    from test_heartbeat import payload as beat
    first = enrolled(lab, endpoint)
    _, code = issue(lab, endpoint)
    status_code, second = post(endpoint, "/enroll", {"pairing_code": code["pairing_code"],
                                                     "device_fingerprint": "b"*64})
    assert status_code == 200
    commands = [submit(lab, endpoint, payload(first, kind))[1] for kind in ("lock", "unlock")]
    expected = [{k: row[k] for k in ("command_id", "kind", "expires_at")} for row in commands]
    result = Heartbeat(wire(endpoint, tmp_path)).tick(first["access_token"], beat(first))
    assert result["pending_commands"] == expected
    assert heartbeat(endpoint, first)[1]["pending_commands"] == expected
    assert heartbeat(endpoint, second)[1]["pending_commands"] == []
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM command_offer").fetchone() == (0,)
        assert db.execute("SELECT count(*) FROM remote_command WHERE status='queued'").fetchone() == (2,)
    client, journal = make_client(first, endpoint, tmp_path)
    assert not journal.state()["manual_locked"]
    with client.session(first["access_token"]) as channel:
        receipt = channel.receive(eligible=True, timeout=5)
        assert receipt["command_id"] == expected[0]["command_id"] and receipt["manual_locked"]
        channel.ack(receipt)
        assert heartbeat(endpoint, first)[1]["pending_commands"] == expected[1:]
        channel.ack(channel.receive(eligible=True, timeout=5))
    assert heartbeat(endpoint, first)[1]["pending_commands"] == []


def test_heartbeat_omits_expired_future_and_unverified_command(lab, endpoint):
    from server.devices import Devices
    from test_heartbeat import payload as beat
    tokens = enrolled(lab, endpoint)
    _, queued = submit(lab, endpoint, payload(tokens, "lock"))
    stamp = queued["issued_at"]
    for when, size in ((stamp-1, 0), (stamp, 1), (queued["expires_at"], 0)):
        svc = Devices(lab[0], clock=lambda: when, fields=lab[1].fields, consent=lab[1].has_consent)
        code, model = svc.heartbeat(tokens["access_token"], beat(tokens))
        assert code == 200 and len(model["pending_commands"]) == size
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET last_seen=NULL")
        db.execute("UPDATE audit_entry SET actor=zeroblob(45)")
    svc = Devices(lab[0], clock=lambda: stamp, fields=lab[1].fields, consent=lab[1].has_consent)
    assert svc.heartbeat(tokens["access_token"], beat(tokens))[1]["pending_commands"] == []


def test_preview_limit_never_truncates_the_actual_command_queue(lab, endpoint):
    from test_heartbeat import heartbeat
    tokens = enrolled(lab, endpoint)
    queued = [payload(tokens, "lock") for _ in range(33)]
    for data in queued:
        assert submit(lab, endpoint, data)[0] == 202
    preview = heartbeat(endpoint, tokens)[1]["pending_commands"]
    assert [entry["command_id"] for entry in preview] == [row["command_id"] for row in queued[:32]]
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM remote_command WHERE status='queued'").fetchone() == (33,)
        assert db.execute("SELECT count(*) FROM command_offer").fetchone() == (0,)
        db.execute("UPDATE child SET parent_id='p2' WHERE id=?", (tokens["child_id"],))
    assert heartbeat(endpoint, tokens) == (401, {"error": "request rejected"})


def test_reconnect_drops_expired_receipt_before_wss_resume(lab, endpoint, tmp_path):
    tokens = enrolled(lab, endpoint)
    client, journal = make_client(tokens, endpoint, tmp_path)
    old = time.time_ns()//1000 - RETENTION_US - 1_000_000
    stale = {**payload(tokens, "lock"), "issued_at": old, "expires_at": old+TTL_US}
    journal.apply(stale, old, eligible=True)
    assert len(journal.pending()) == 1
    with client.session(tokens["access_token"]) as channel:
        assert journal.pending() == [] and journal.state()["manual_locked"]
        assert submit(lab, endpoint, payload(tokens, "unlock"))[0] == 202
        receipt = channel.receive(eligible=True, timeout=5)
        assert receipt["status"] == "applied" and not receipt["manual_locked"]
        channel.ack(receipt)


def test_live_lock_unlock_add15_and_latency(lab, endpoint, tmp_path):
    tokens = enrolled(lab, endpoint)
    client, journal = make_client(tokens, endpoint, tmp_path)
    with client.session(tokens["access_token"]) as channel:
        for kind in ("lock", "unlock", "add15"):
            start = time.monotonic()
            data = payload(tokens, kind)
            code, queued = submit(lab, endpoint, data)
            assert code == 202 and queued["status"] == "queued"
            receipt = channel.receive(eligible=True, timeout=5)
            assert receipt and receipt["status"] == "applied" and receipt["mode"] == "synthetic"
            channel.ack(receipt)
            code, final = status(endpoint, data["command_id"])
            assert code == 200 and final["receipt"] == receipt
            assert time.monotonic() - start < 5
            assert receipt["manual_locked"] == (kind == "lock")
    state = journal.state()
    assert state["bonus_sec"] == 900 and not state["manual_locked"]
    assert synthetic_restricted(state, schedule_allowed=False, quota_allowed=True, group_allowed=True)
    assert synthetic_restricted(state, schedule_allowed=True, quota_allowed=True, group_allowed=False)
    assert not synthetic_restricted(state, schedule_allowed=False, quota_allowed=False,
                                    group_allowed=False, nt6=True)
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM audit_entry").fetchone()[0] == 3
        assert db.execute("SELECT count(*) FROM activity_event").fetchone()[0] == 0


def test_parent_scope_csrf_and_idempotent_submission(lab, endpoint):
    tokens = enrolled(lab, endpoint)
    data = payload(tokens)
    for session, csrf in [(SESSION, "bad"), ("admin-session", None), ("unknown", None)]:
        assert submit(lab, endpoint, data, session, csrf)[0] == 403
    assert submit(lab, endpoint, {**data, "device_id": "other"})[0] == 403
    assert submit(lab, endpoint, {**data, "kind": "shell"})[0] == 400
    assert submit(lab, endpoint, {**data, "extra": "forbidden"})[0] == 400
    assert submit(lab, endpoint, data)[0] == 202
    assert submit(lab, endpoint, data)[0] == 200
    assert submit(lab, endpoint, {**data, "kind": "lock"})[0] == 409
    assert status(endpoint, data["command_id"], "admin-session")[0] == 403
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM remote_command").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM audit_entry").fetchone()[0] == 1


def test_sealed_issuer_cannot_move_between_commands_or_owners(lab, endpoint, tmp_path):
    device = enrolled(lab, endpoint)
    token, did = device["access_token"], device["device_id"]
    svc = Commands(lab[0], lab[1], KEY)
    first, second = payload(device), payload(device)
    assert submit(lab, endpoint, first)[0] == submit(lab, endpoint, second)[0] == 202
    command = svc.offer(token)[1]["command"]
    assert command["command_id"] == first["command_id"]
    journal = CommandJournal(tmp_path / "sealed.db", did, device["child_id"], LOCAL, synthetic=True)
    receipt = journal.apply(command, svc.clock(), eligible=True)
    with closing(connect(lab[0])) as db:
        actors = db.execute("SELECT actor FROM audit_entry ORDER BY timestamp").fetchall()
        assert all(isinstance(row[0], bytes) for row in actors)
        assert actors[0] != actors[1]
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("new-owner"), "p2", svc.clock() + 10**12))
        db.execute("UPDATE child SET parent_id='p2' WHERE id=?", (device["child_id"],))
        for session in (SESSION, "new-owner"):
            assert svc.status(session, command["command_id"])[0] == 403
        assert svc.recent("new-owner", did)[1]["commands"] == []
        assert submit(lab, endpoint, first, session="new-owner")[0] == 403
        assert svc.offer(token) == (401, None)
        assert svc.acknowledge(token, receipt) == 401
        db.execute("UPDATE child SET parent_id='p1' WHERE id=?", (device["child_id"],))
        db.execute("UPDATE audit_entry SET actor=? WHERE audit_id=?", (actors[1][0], first["command_id"]))
        assert svc.status(SESSION, first["command_id"])[0] == 403
        assert svc.acknowledge(token, receipt) == 403
        assert submit(lab, endpoint, first)[0] == 409
        assert db.execute("SELECT count(*) FROM remote_command WHERE ack IS NOT NULL").fetchone() == (0,)


def test_disconnect_after_local_commit_then_reconnect(lab, endpoint, tmp_path):
    tokens = enrolled(lab, endpoint)
    data = payload(tokens)
    assert submit(lab, endpoint, data)[0] == 202
    client, journal = make_client(tokens, endpoint, tmp_path)
    with client.session(tokens["access_token"]) as channel:
        receipt = channel.receive(eligible=True, timeout=5)
        assert receipt and receipt["added_sec"] == 900
        # Simulated network loss after durable local effect, before ACK.
    assert status(endpoint, data["command_id"])[1]["status"] == "queued"
    assert len(journal.pending()) == 1
    restarted, journal = make_client(tokens, endpoint, tmp_path)
    with restarted.session(tokens["access_token"]) as channel:
        assert journal.pending() == []
        assert channel.receive(eligible=True, timeout=0.5) is None
    assert journal.state()["bonus_sec"] == 900
    assert status(endpoint, data["command_id"])[1]["receipt"] == receipt


def test_disconnect_after_server_commit_before_confirmation(lab, endpoint, tmp_path):
    tokens = enrolled(lab, endpoint)
    data = payload(tokens)
    assert submit(lab, endpoint, data)[0] == 202
    client, journal = make_client(tokens, endpoint, tmp_path)
    with client.session(tokens["access_token"]) as channel:
        receipt = channel.receive(eligible=True, timeout=5)
        channel.ws.send(json.dumps({"type": "ack", "receipt": receipt}))
        # Deliberately do not read server confirmation or update local pending state.
        deadline = time.monotonic() + 3
        while status(endpoint, data["command_id"])[1]["status"] != "applied":
            assert time.monotonic() < deadline
            time.sleep(0.02)
    assert len(journal.pending()) == 1
    with client.session(tokens["access_token"]) as channel:
        assert journal.pending() == []
        assert channel.receive(eligible=True, timeout=0.5) is None
    assert journal.state()["bonus_sec"] == 900


def test_live_revocation_closes_channel(lab, endpoint, tmp_path):
    tokens = enrolled(lab, endpoint)
    client, journal = make_client(tokens, endpoint, tmp_path)
    with client.session(tokens["access_token"]) as channel:
        with closing(connect(lab[0])) as db:
            db.execute("UPDATE device_credential SET revoked_at=0")
        with pytest.raises(ConnectionClosed):
            channel.receive(eligible=True, timeout=3)
    assert journal.state()["bonus_sec"] == 0


def test_expiry_and_late_durable_receipt(lab, endpoint, tmp_path):
    tokens = enrolled(lab, endpoint)
    now = [lab[1].clock()]
    svc = Commands(lab[0], lab[1], KEY, lambda: now[0])
    auth = tokens["access_token"]
    journal = CommandJournal(tmp_path / "late.db", tokens["device_id"], tokens["child_id"],
                             LOCAL, synthetic=True)
    data = payload(tokens)
    assert svc.issue(SESSION, lab[1].csrf(SESSION), data, "127.0.0.1")[0] == 202
    offer = svc.offer(auth)[1]["command"]
    receipt = journal.apply(offer, now[0], eligible=True)
    now[0] += TTL_US
    assert svc.offer(auth) == (200, None)
    assert svc.status(SESSION, data["command_id"])[1]["status"] == "expired"
    assert svc.acknowledge(auth, receipt) == 200
    assert svc.acknowledge(auth, receipt) == 200
    assert svc.status(SESSION, data["command_id"])[1]["receipt"] == receipt
    assert journal.state()["bonus_sec"] == 900


def test_expired_never_offered_and_cross_device_ack(lab, endpoint):
    first = enrolled(lab, endpoint)
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("other-session"), "p2", lab[1].clock() + 10**12))
    code, issued = issue(lab, endpoint, "p2-child", session="other-session")
    assert code == 200
    code, second = enroll(endpoint, issued["pairing_code"])
    assert code == 200
    now = [lab[1].clock()]
    svc = Commands(lab[0], lab[1], KEY, lambda: now[0])
    data = payload(first)
    assert svc.issue(SESSION, lab[1].csrf(SESSION), data, "127.0.0.1")[0] == 202
    ack = {**{k: data[k] for k in ("command_id", "device_id")},
           "status": "applied", "applied_at": now[0], "manual_locked": False,
           "added_sec": 900, "mode": "synthetic"}
    assert svc.acknowledge(second["access_token"], ack) == 403
    assert svc.acknowledge(first["access_token"], ack) == 409
    assert svc.offer(second["access_token"]) == (200, None)
    assert submit(lab, endpoint, payload(first), session="other-session")[0] == 403
    assert status(endpoint, data["command_id"], session="other-session")[0] == 403
    now[0] += TTL_US
    assert svc.offer(first["access_token"]) == (200, None)
    assert svc.status(SESSION, data["command_id"])[1]["status"] == "expired"
    assert svc.acknowledge(first["access_token"], ack) == 409

def test_server_add15_expiry_is_capped_at_quota_midnight(lab, endpoint):
    tokens = enrolled(lab, endpoint)
    day_us, offset = 86400*1_000_000, 7*3600*1_000_000
    now = lab[1].clock()
    boundary = ((now+offset)//day_us+1)*day_us-offset
    svc = Commands(lab[0], lab[1], KEY, lambda: boundary-1_000_000)
    data = payload(tokens)
    code, result = svc.issue(SESSION, lab[1].csrf(SESSION), data, "127.0.0.1")
    assert code == 202 and result["expires_at"] == boundary


def test_rejected_effect_is_reported_not_applied(lab, endpoint, tmp_path):
    tokens = enrolled(lab, endpoint)
    data = payload(tokens, "lock")
    assert submit(lab, endpoint, data)[0] == 202
    client, journal = make_client(tokens, endpoint, tmp_path)
    with client.session(tokens["access_token"]) as channel:
        receipt = channel.receive(eligible=False, timeout=5)
        assert receipt and receipt["status"] == "rejected"
        channel.ack(receipt)
    code, result = status(endpoint, data["command_id"])
    assert code == 200 and result["status"] == "rejected"
    assert not journal.state()["manual_locked"]
