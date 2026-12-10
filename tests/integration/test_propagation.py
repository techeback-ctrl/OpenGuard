"""T067 synthetic HTTPS propagation: actual heartbeat, policy and encrypted cache."""
from contextlib import closing

import pytest

from agent.policy.verify import PolicyCache
from agent.sync.heartbeat import Heartbeat
from agent.sync.policy_sync import PolicySync, SyncCycle
from server.app import create_app
from server.db import connect
from server.device_auth import digest
from server.policy import Policies
from shared.pinned_https import PinnedHTTPS, RemoteRejected
from tools.lab_tls import certificate_pin
from test_enrollment import lab as base_lab, endpoint, enrolled, issue, enroll

STORAGE = b"s"*32
AGENT_STORAGE = b"a"*32


@pytest.fixture
def keys():
    return {}


@pytest.fixture
def lab(base_lab, keys):
    path, svc, _ = base_lab
    app = create_app(db_path=path, enrollment_key=svc.key, consent_cipher=svc.cipher,
                     policy_keys=keys.get, policy_storage_key=STORAGE)
    return path, svc, app


def candidate(tokens, version):
    return {"policy_id": tokens["device_id"] + "-" + str(version), "version": version,
            "scope": {"device_id": tokens["device_id"], "child_id": tokens["child_id"]},
            "quota": {"weekday_sec": 3600, "weekend_sec": 7200}, "schedule": "1"*336,
            "app_rules": [], "domain_rules": [], "safety_constraints": {"nt6_required": True}}


def transport(endpoint, tmp_path):
    root = tmp_path / "certs"
    return PinnedHTTPS(f"https://localhost:{endpoint[0]}", root / "ca.pem",
                       certificate_pin(root).hex())


def test_heartbeat_propagates_revision_on_next_tick(lab, endpoint, keys, tmp_path):
    tokens = enrolled(lab, endpoint)
    device, child = tokens["device_id"], tokens["child_id"]
    keys[device] = b"p"*32
    store = Policies(lab[0], keys.get, STORAGE)
    path = tmp_path / "cache.db"
    wire = transport(endpoint, tmp_path)
    clock = [0]
    hb = Heartbeat(wire, lambda: clock[0])
    cache = PolicyCache(path, device, child, keys[device], AGENT_STORAGE)
    cycle = SyncCycle(hb, PolicySync(wire, cache))
    payload = {"status": "online", "quota_period": "2026-12-10", "quota_used_sec": 30}
    assert cycle.tick(tokens["access_token"], payload)["latest_policy_version"] == 0
    assert cache.current() is None
    store.publish(candidate(tokens, 1))
    clock[0] = 59.999
    assert cycle.tick(tokens["access_token"], payload) is None
    clock[0] = 60
    assert cycle.tick(tokens["access_token"], payload)["latest_policy_version"] == 1
    assert cycle.policy_state == "updated"
    assert cache.current() == candidate(tokens, 1)
    store.publish(candidate(tokens, 2))
    clock[0] = 120
    assert cycle.tick(tokens["access_token"], payload)["latest_policy_version"] == 2
    assert cache.current() == candidate(tokens, 2)
    restarted = PolicyCache(path, device, child, keys[device], AGENT_STORAGE)
    assert restarted.current()["version"] == 2
    with pytest.raises(ValueError):
        store.publish(candidate(tokens, 1))


def test_policy_scope_and_revocation(lab, endpoint, keys, tmp_path):
    first = enrolled(lab, endpoint)
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("p2-session"), "p2", lab[1].clock() + 10**12))
    status, code = issue(lab, endpoint, child="p2-child", session="p2-session")
    assert status == 200
    status, second = enroll(endpoint, code["pairing_code"])
    assert status == 200
    keys[first["device_id"]] = b"p"*32
    keys[second["device_id"]] = b"q"*32
    store = Policies(lab[0], keys.get, STORAGE)
    store.publish(candidate(first, 1))
    store.publish(candidate(second, 3))
    wire = transport(endpoint, tmp_path)
    one = wire.request("/policy", first["access_token"])
    two = wire.request("/policy", second["access_token"])
    assert one["scope"] == candidate(first, 1)["scope"]
    assert two["scope"] == candidate(second, 3)["scope"]
    foreign = PolicyCache(tmp_path / "foreign.db", first["device_id"], first["child_id"],
                          keys[first["device_id"]], AGENT_STORAGE)
    with pytest.raises(ValueError):
        foreign.accept(two)
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device_credential SET revoked_at=0 WHERE device_id=?",
                   (first["device_id"],))
    with pytest.raises(RemoteRejected) as error:
        wire.request("/policy", first["access_token"])
    assert error.value.status == 401
    assert wire.request("/policy", second["access_token"])["version"] == 3


def test_corrupted_policy_storage_fails_closed(lab, endpoint, keys, tmp_path):
    tokens = enrolled(lab, endpoint)
    keys[tokens["device_id"]] = b"p"*32
    store = Policies(lab[0], keys.get, STORAGE)
    store.publish(candidate(tokens, 1))
    with closing(connect(lab[0])) as db:
        db.execute("DROP TRIGGER policy_revision_immutable")
        db.execute("UPDATE policy_version SET integrity_marker=?", (bytes(32),))
    with pytest.raises(RemoteRejected) as error:
        transport(endpoint, tmp_path).request("/policy", tokens["access_token"])
    assert error.value.status == 503
