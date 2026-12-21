"""Clock and presence logic with deterministic fake network, no sleeps."""
import pytest
import uuid

from agent.sync.heartbeat import Heartbeat
from server.devices import OFFLINE_US, presence
from shared.pinned_https import InvalidResponse, RemoteRejected


class FakeTransport:
    def __init__(self):
        self.calls = 0
        self.result = {"server_time_utc": 1000000000, "latest_policy_version": 3, "pending_commands": []}

    def request(self, route, token, payload):
        self.calls += 1
        assert route == "/heartbeat"
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


def test_old_server_accepts_legacy_heartbeat_only_after_400():
    from unittest.mock import Mock
    transport = Mock()
    reply = FakeTransport().result
    transport.request.side_effect = [RemoteRejected(400), reply]
    client = Heartbeat(transport)
    assert client.tick("token", {"remaining_sec": 180, "policy_version": 3}) == reply
    assert transport.request.call_args.args[-1] == {"policy_version": 3}


def test_schedule_and_time_anchor():
    clock = [10]
    wire = FakeTransport()
    client = Heartbeat(wire, lambda: clock[0])
    assert client.tick("token", {}) == wire.result
    clock[0] = 69.999
    assert client.tick("token", {}) is None
    assert wire.calls == 1
    clock[0] = 70
    assert client.estimated_server_time() == 1060000000
    assert client.tick("token", {}) == wire.result
    clock[0] = 300
    assert client.tick("token", {}) == wire.result
    assert wire.calls == 3
    assert client.tick("token", {}) is None


@pytest.mark.parametrize("failure,state", [
    (OSError(), "offline"), (RemoteRejected(401), "unauthorized"),
    (RemoteRejected(403), "unauthorized"), (RemoteRejected(500), "offline"),
    (InvalidResponse(), "untrusted"), ({"bad": True}, "untrusted"),
])
def test_failure_invalidates_time_anchor(failure, state):
    clock = [0]
    wire = FakeTransport()
    client = Heartbeat(wire, lambda: clock[0])
    client.tick("token", {})
    wire.result = failure
    clock[0] = 60
    assert client.tick("token", {}) is None
    assert client.state == state
    assert client.estimated_server_time() is None


def test_reject_regressed_server_time():
    clock = [0]
    wire = FakeTransport()
    client = Heartbeat(wire, lambda: clock[0])
    client.tick("token", {})
    clock[0] = 60
    wire.result = {"server_time_utc": 999, "latest_policy_version": 3, "pending_commands": []}
    assert client.tick("token", {}) is None
    assert client.state == "untrusted"
    assert client.estimated_server_time() is None


@pytest.mark.parametrize("last,now,status,result", [
    (None, 100, "active", "offline"), (100, 100, "active", "online"),
    (100, 100+OFFLINE_US-1, "active", "online"),
    (100, 100+OFFLINE_US, "active", "offline"),
    (100, 99, "active", "offline"), (100, 100, "revoked", "revoked"),
])
def test_presence(last, now, status, result):
    assert presence(last, now, status) == result

@pytest.mark.parametrize("token", [None, "", "invalid token"])
def test_missing_or_invalid_token_does_not_send(token):
    wire = FakeTransport()
    client = Heartbeat(wire, lambda: 0)
    assert client.tick(token, {}) is None
    assert client.state == "unauthorized"
    assert wire.calls == 0


def test_failure_clears_advertised_version():
    clock = [0]
    wire = FakeTransport()
    client = Heartbeat(wire, lambda: clock[0])
    client.tick("token", {})
    wire.result = RemoteRejected(401)
    clock[0] = 60
    assert client.tick("token", {}) is None
    assert client.latest_policy_version is None


def test_monotonic_regression_invalidates_anchor():
    clock = [100]
    wire = FakeTransport()
    client = Heartbeat(wire, lambda: clock[0])
    client.tick("token", {})
    clock[0] = 99
    assert client.tick("token", {}) is None
    assert client.state == "untrusted"
    assert client.estimated_server_time() is None
    assert client.latest_policy_version is None


def summary(now):
    return {"command_id": str(uuid.uuid4()), "kind": "add15", "expires_at": now+1}


def test_heartbeat_accepts_bounded_summaries_without_a_command_executor():
    wire = FakeTransport()
    wire.result["pending_commands"] = [summary(wire.result["server_time_utc"]) for _ in range(32)]
    client = Heartbeat(wire, lambda: 0)
    assert client.tick("token", {}) == wire.result
    assert client.state == "online" and client.latest_policy_version == 3


@pytest.mark.parametrize("case", ["missing", "duplicate", "extra", "invalid_id", "unknown", "expired",
                                  "too_late", "bool", "oversized", "wrong_type"])
def test_invalid_heartbeat_summary_cannot_confirm_policy(case):
    wire = FakeTransport()
    now = wire.result["server_time_utc"]
    item = summary(now)
    cases = {"duplicate": [item, item], "extra": [dict(item, payload="forbidden")],
             "invalid_id": [dict(item, command_id="invalid")], "unknown": [dict(item, kind="unknown")],
             "expired": [dict(item, expires_at=now)], "too_late": [dict(item, expires_at=now+300000001)],
             "bool": [dict(item, expires_at=True)], "oversized": [summary(now) for _ in range(33)],
             "wrong_type": None}
    if case == "missing":
        wire.result.pop("pending_commands", None)
    else:
        wire.result["pending_commands"] = cases[case]
    client = Heartbeat(wire, lambda: 0)
    assert client.tick("token", {}) is None
    assert client.state == "untrusted" and client.anchor is None

