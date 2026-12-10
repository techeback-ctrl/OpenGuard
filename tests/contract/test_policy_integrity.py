"""T068 contract tests: authentication, exact scope, revision and restart."""
from copy import deepcopy

import pytest

from shared.policy import sign_policy, verify_policy
from agent.policy.verify import PolicyCache

KEY = b"s"*32
CACHE_KEY = b"e"*32
DEVICE = "synthetic-device"
CHILD = "synthetic-child"


def candidate(version=1, device=DEVICE, child=CHILD):
    return {"policy_id": f"policy-{version}", "version": version,
            "scope": {"device_id": device, "child_id": child},
            "quota": {"weekday_sec": 3600, "weekend_sec": 7200},
            "schedule": "1"*336, "app_rules": [], "domain_rules": [],
            "safety_constraints": {"nt6_required": True}}


def test_hmac_tamper_and_scope():
    signed = sign_policy(candidate(), KEY)
    assert verify_policy(signed, KEY, DEVICE, CHILD) == candidate()
    for field, value in [("version", 2), ("schedule", "0"*336),
                         ("quota", {"weekday_sec": 0, "weekend_sec": 7200})]:
        tampered = deepcopy(signed)
        tampered[field] = value
        with pytest.raises(ValueError):
            verify_policy(tampered, KEY, DEVICE, CHILD)
    with pytest.raises(ValueError):
        verify_policy(signed, b"x"*32, DEVICE, CHILD)
    with pytest.raises(ValueError):
        verify_policy(signed, KEY, "other", CHILD)
    with pytest.raises(ValueError):
        verify_policy(signed, KEY, DEVICE, "other")


@pytest.mark.parametrize("change", [
    {"version": True}, {"version": 0}, {"schedule": "1"*335},
    {"quota": {"weekday_sec": -1, "weekend_sec": 3600}},
    {"safety_constraints": {"nt6_required": False}}, {"unknown": 1},
    {"app_rules": [{"name": "app", "sha256": "wrong", "action": "block"}]},
    {"domain_rules": [{"domain": "https://example.test/path", "include_subdomains": True, "action": "block"}]},
])
def test_policy_rejects_invalid_fields(change):
    with pytest.raises(ValueError):
        sign_policy({**candidate(), **change}, KEY)


def test_cache_rollback_and_restart(tmp_path):
    path = tmp_path / "cache.db"
    cache = PolicyCache(path, DEVICE, CHILD, KEY, CACHE_KEY)
    one, two = [sign_policy(candidate(v), KEY) for v in (1, 2)]
    assert cache.accept(one)
    assert not cache.accept(one)
    assert cache.accept(two)
    restarted = PolicyCache(path, DEVICE, CHILD, KEY, CACHE_KEY)
    assert restarted.current()["version"] == 2
    with pytest.raises(ValueError):
        restarted.accept(one)
    conflict = candidate(2)
    conflict["schedule"] = "0"*336
    with pytest.raises(ValueError):
        restarted.accept(sign_policy(conflict, KEY))
    assert restarted.current()["version"] == 2
    assert b'"weekday_sec"' not in path.read_bytes()
