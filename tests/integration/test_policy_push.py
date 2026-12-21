"""Real pinned loopback WSS/HTTPS, synthetic device and visible quota samples."""
import json
import threading
import time
from contextlib import closing, contextmanager

import pytest
from websockets.exceptions import ConnectionClosed, InvalidStatus

from agent.policy.verify import PolicyCache
from agent.sync.command_journal import CommandJournal
from agent.sync.heartbeat import Heartbeat
from agent.sync.policy_sync import PolicySync, SyncCycle
from agent.sync.policy_push import PolicyPush
from agent.time.managed_quota import ManagedQuota
from agent.time.quota import QuotaEngine
from agent.time.runtime import QuotaRuntime
from test_dashboard_policy import SIGN, draft, lab, path, publish
from test_enrollment import SESSION, endpoint, enrolled, lab as base_lab
from test_propagation import transport
from test_report_ui import read_page
from shared.pinned_wss import open_policy_wss
from server.db import connect
from shared.commands import RETENTION_US


def delivery(endpoint, device, session=SESSION):
    code, _, body = read_page(endpoint, path(device) + "/sync", session)
    assert code == 200
    return json.loads(body)


def test_publication_is_not_an_ack(lab, endpoint):
    device = enrolled(lab, endpoint)
    assert publish(lab, endpoint, device, draft())[0] == 201
    assert delivery(endpoint, device)["state"] == "offline"
    for session in ("admin-session", "invalid"):
        assert read_page(endpoint, path(device) + "/sync", session)[0] == 403


def test_revocation_retention_and_ack_scope(lab, endpoint):
    device = enrolled(lab, endpoint)
    assert publish(lab, endpoint, device, draft())[0] == 201
    receipts = lab[2].state.policy_delivery
    scope = device["device_id"], device["child_id"]
    token = device["access_token"]
    assert receipts.record(token, ("foreign", scope[1]), 1, "applied") == "denied"
    assert receipts.record(token, scope, 1, "applied") == "confirmed"
    with closing(connect(lab[0])) as db:
        now = db.execute("SELECT received_us FROM policy_delivery").fetchone()[0]
        receipts.cleanup(now=now + RETENTION_US)
        assert db.execute("SELECT count(*) FROM policy_delivery").fetchone()[0] == 0
        assert publish(lab, endpoint, device, draft(1))[0] == 201
        db.execute("UPDATE device SET status='revoked' WHERE device_id=?", (scope[0],))
        assert db.execute("SELECT count(*) FROM policy_delivery").fetchone()[0] == 0
    assert receipts.record(token, scope, 2, "applied") == "denied"
    assert read_page(endpoint, path(device)+"/sync")[0] == 403


def quota_for(tmp_path, device, wire):
    scope = device["device_id"], device["child_id"]
    cache = PolicyCache(tmp_path / "policy.db", *scope, SIGN, b"a"*32)
    journal = CommandJournal(tmp_path / "commands.db", *scope, b"b"*32, synthetic=True)
    engine = QuotaEngine(journal, cache, synthetic=True, initialize=True)
    cycle = SyncCycle(Heartbeat(wire), PolicySync(wire, cache))
    return ManagedQuota(QuotaRuntime(engine, cycle), 1, active=lambda _: True)


def observe(quota):
    quota.observe(dict(visible=True, locked=False, foreground=False, idle_sec=300,
                       sampled_ns=time.monotonic_ns()))
    return quota.tick()


def test_push_updates_countdown_before_next_heartbeat(lab, endpoint, tmp_path):
    device = enrolled(lab, endpoint)
    token = device["access_token"]
    wire = transport(endpoint, tmp_path)
    wire.host = "127.0.0.1"
    quota = quota_for(tmp_path, device, wire)
    assert publish(lab, endpoint, device, draft())[0] == 201
    observe(quota)
    quota.network(token)
    first = observe(quota)
    due = quota.runtime.cycle.heartbeat.next_due
    client = PolicyPush(wire, quota)
    stop = threading.Event()
    with client.connect(token) as ws, sampling(quota, stop):
        current = lambda: not stop.is_set()
        client.receive(ws, token, current, stop)
        assert delivery(endpoint, device)["state"] == "applied"
        new = dict(draft(1), quota={"weekday_sec": 4500, "weekend_sec": 4500})
        assert publish(lab, endpoint, device, new)[0] == 201
        assert delivery(endpoint, device)["state"] == "pending"
        client.receive(ws, token, current, stop)
        state = delivery(endpoint, device)
        assert state["state"] == "applied" and state["version"] == 2
        assert quota.status()["remaining_sec"] == 4500 - first["used_sec"]
        assert quota.runtime.cycle.heartbeat.next_due == due
        assert state["delay_ms"] >= 0


@contextmanager
def sampling(quota, stop):
    observe(quota)
    sampler = threading.Thread(target=sample_until_stopped, args=(quota, stop))
    sampler.start()
    try:
        yield
    finally:
        stop.set()
        sampler.join(3)


def sample_until_stopped(quota, stop):
    while not stop.wait(.1):
        observe(quota)


def send_ack(ws, version, result="applied"):
    ws.send(json.dumps({"type": "policy_ack", "version": version, "result": result}))
    return json.loads(ws.recv(timeout=4))["outcome"]


def test_reconnect_superseded_failed_and_duplicate_ack(lab, endpoint, tmp_path):
    device = enrolled(lab, endpoint)
    token = device["access_token"]
    wire = transport(endpoint, tmp_path)
    uri = f"wss://127.0.0.1:{endpoint[0]}/policy-updates"
    assert publish(lab, endpoint, device, draft())[0] == 201
    with open_policy_wss(uri, wire.cafile, wire.pin, token) as ws:
        assert json.loads(ws.recv(timeout=4))["version"] == 1
        assert publish(lab, endpoint, device, draft(1))[0] == 201
        assert send_ack(ws, 1) == "superseded"
        assert json.loads(ws.recv(timeout=4))["version"] == 2
        assert send_ack(ws, 2, "failed") == "confirmed"
        assert delivery(endpoint, device)["state"] == "failed"
    with open_policy_wss(uri, wire.cafile, wire.pin, token) as ws:
        assert json.loads(ws.recv(timeout=4))["version"] == 2
        ws.send(json.dumps({"type":"policy_ack", "version":2, "result":"applied"}))
        # Disconnect without reading the server receipt.
    with open_policy_wss(uri, wire.cafile, wire.pin, token) as ws:
        assert json.loads(ws.recv(timeout=4))["version"] == 2
        assert send_ack(ws, 2) == "confirmed"
        saved = delivery(endpoint, device)
        assert saved["state"] == "applied"
    with open_policy_wss(uri, wire.cafile, wire.pin, token) as ws:
        assert json.loads(ws.recv(timeout=4))["version"] == 2
        assert send_ack(ws, 2, "failed") == "confirmed"
        assert delivery(endpoint, device) == saved


def test_unauthorized_and_mismatched_ack(lab, endpoint, tmp_path):
    device = enrolled(lab, endpoint)
    wire = transport(endpoint, tmp_path)
    uri = f"wss://127.0.0.1:{endpoint[0]}/policy-updates"
    with pytest.raises(InvalidStatus):
        open_policy_wss(uri, wire.cafile, wire.pin, "invalid")
    assert publish(lab, endpoint, device, draft())[0] == 201
    with open_policy_wss(uri, wire.cafile, wire.pin, device["access_token"]) as ws:
        assert json.loads(ws.recv(timeout=4))["version"] == 1
        with pytest.raises(ConnectionClosed):
            send_ack(ws, True)
    assert delivery(endpoint, device)["state"] != "applied"


class Access:
    def __init__(self, token):
        self.token = token

    def __call__(self):
        return self.token

    def current(self, token):
        return self.token == token


def test_live_worker_first_policy_and_rapid_edits(lab, endpoint, tmp_path):
    device = enrolled(lab, endpoint)
    wire = transport(endpoint, tmp_path)
    wire.host = "127.0.0.1"
    quota = quota_for(tmp_path, device, wire)
    stop = threading.Event()
    worker = threading.Thread(target=PolicyPush(wire, quota).run,
                              args=(stop, Access(device["access_token"])), daemon=True)
    with sampling(quota, stop):
        worker.start()
        assert publish(lab, endpoint, device, draft())[0] == 201
        first = wait_applied(endpoint, device, 1)
        assert publish(lab, endpoint, device, draft(1))[0] == 201
        assert publish(lab, endpoint, device, dict(draft(2), schedule="0"*336))[0] == 201
        latest = wait_applied(endpoint, device, 3)
        assert quota.status()["reason"] == "schedule"
        assert quota.domain_state().version == 3
        print("publish-to-ACK milliseconds", first["delay_ms"], latest["delay_ms"])
    worker.join(6)
    assert not worker.is_alive()


def test_rejected_signed_download_cannot_ack_success(lab, endpoint, tmp_path, monkeypatch):
    device = enrolled(lab, endpoint)
    token = device["access_token"]
    wire = transport(endpoint, tmp_path)
    wire.host = "127.0.0.1"
    request = wire.request

    def corrupted(route, *args):
        response = request(route, *args)
        if route == "/policy":
            response["quota"]["weekday_sec"] += 1
        return response

    monkeypatch.setattr(wire, "request", corrupted)
    quota = quota_for(tmp_path, device, wire)
    client = PolicyPush(wire, quota)
    stop = threading.Event()
    assert publish(lab, endpoint, device, draft())[0] == 201
    with client.connect(token) as ws, sampling(quota, stop):
        client.receive(ws, token, lambda: True, stop)
        assert quota.applied_version() is None
        assert quota.runtime.engine.cache.current() is None
        state = delivery(endpoint, device)
        assert state["state"] == "failed"
        assert state["ack_ms"] is None and state["delay_ms"] is None


def wait_applied(endpoint, device, version):
    deadline = time.monotonic()+12
    while time.monotonic() < deadline:
        result = delivery(endpoint, device)
        assert result["version"] == version
        if result["state"] == "applied":
            return result
        time.sleep(.1)
    pytest.fail("no policy ACK")
