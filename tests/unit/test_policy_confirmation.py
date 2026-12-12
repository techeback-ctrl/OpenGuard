"""A second edit while fetching must not turn a cached policy into an authorization."""
import pytest

from agent.sync.heartbeat import Heartbeat
from agent.sync.policy_sync import PolicySync, SyncCycle
from agent.time.runtime import QuotaRuntime
from shared.pinned_https import RemoteRejected
from shared.policy import sign_policy
from test_quota_engine import ACTIVE, BASE, SECOND, SIGN, Clock, make, policy


class Peer:
    def __init__(self, clock, fault):
        self.clock, self.fault, self.calls = clock, fault, []

    def request(self, route, token, payload=None):
        self.calls.append((route, payload and payload["policy_version"]))
        if route == "/policy":
            self.clock.advance(4)
            if self.fault == "backwards":
                self.clock.tick = -SECOND
            device = "other" if self.fault == "scope" else "device"
            key = b"wrong".ljust(32, b"x") if self.fault == "signature" else SIGN
            return sign_policy(policy(device, version=3, weekday=0), key)
        assert route == "/heartbeat" and len(self.calls) <= 3
        if len(self.calls) == 1:
            return {"server_time_utc": BASE, "latest_policy_version": 2, "pending_commands": []}
        self.clock.advance(2)
        if self.fault == "timeout":
            raise TimeoutError
        if self.fault == "revoked":
            raise RemoteRejected(401)
        version = {"another_edit": 4, "stale": 2}.get(self.fault, 3)
        stamp = BASE - 1 if self.fault == "time" else BASE + self.clock.tick
        return {"server_time_utc": stamp, "latest_policy_version": version, "pending_commands": []}


def compose(tmp_path, fault=None):
    clock = Clock()
    engine = make(tmp_path, clock)
    peer = Peer(clock, fault)
    heartbeat = Heartbeat(peer, lambda: clock.tick / SECOND)
    cycle = SyncCycle(heartbeat, PolicySync(peer, engine.cache))
    return clock, peer, QuotaRuntime(engine, cycle)


def test_confirmation_uses_final_authenticated_time_and_preserves_next_due(tmp_path):
    clock, peer, runtime = compose(tmp_path)
    assert runtime.observe(ACTIVE)["used_sec"] == 1
    assert runtime.synchronize("test", ACTIVE, "2026-12-07")
    assert runtime.engine.clock.anchor == (BASE + 6*SECOND, 6*SECOND*1000, 3)
    assert runtime.observe(ACTIVE)["restricted"]
    assert runtime.engine.store.snapshot()["used_sec"] == 1
    assert peer.calls == [("/heartbeat", 1), ("/policy", None), ("/heartbeat", 3)]
    assert runtime.cycle.heartbeat.next_due == 60
    clock.advance(53)
    assert runtime.synchronize("test", ACTIVE, "2026-12-07")
    assert len(peer.calls) == 3


@pytest.mark.parametrize("fault", ["revoked", "timeout", "another_edit", "stale", "time",
                                   "signature", "scope", "backwards"])
def test_failed_reconfirmation_never_grants_authority(tmp_path, fault):
    _, peer, runtime = compose(tmp_path, fault)
    assert not runtime.synchronize("test", ACTIVE, "2026-12-07")
    assert runtime.engine.clock.anchor is None
    assert not runtime.eligible(ACTIVE)
    view = runtime.observe(ACTIVE)
    assert view["mode"] == "safe_stop" and not view["restricted"] and not view["collection"]
    assert runtime.cycle.policy_state == "rejected"
    invalid = fault in ("signature", "scope")
    assert len(peer.calls) == (2 if invalid or fault == "backwards" else 3)
    assert runtime.engine.cache.current()["version"] == (1 if invalid else 3)
    if fault == "revoked":
        assert runtime.cycle.heartbeat.state == "unauthorized"


def test_session_ended_during_second_heartbeat_stays_stopped(tmp_path, monkeypatch):
    _, peer, runtime = compose(tmp_path)
    request = peer.request

    def end_session(route, token, payload=None):
        if route == "/heartbeat" and payload["policy_version"] == 3:
            runtime.invalidate("session_ended")
        return request(route, token, payload)

    monkeypatch.setattr(peer, "request", end_session)
    assert not runtime.synchronize("test", ACTIVE, "2026-12-07")
    assert len(peer.calls) == 3
    assert runtime.engine.clock.read() is None
    assert not runtime.eligible(ACTIVE)


def test_monotonic_regression_while_waiting_for_second_response(tmp_path, monkeypatch):
    clock, peer, runtime = compose(tmp_path)
    request = peer.request

    def backwards(route, token, payload=None):
        result = request(route, token, payload)
        if route == "/heartbeat" and payload["policy_version"] == 3:
            clock.tick = 3*SECOND
        return result

    monkeypatch.setattr(peer, "request", backwards)
    assert not runtime.synchronize("test", ACTIVE, "2026-12-07")
    assert runtime.cycle.heartbeat.state == "untrusted"
    assert runtime.engine.clock.read() is None
