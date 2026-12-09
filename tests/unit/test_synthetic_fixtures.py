"""Fixture integrity tests only; not product behavior or Windows acceptance."""
import ipaddress
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def cases():
    return json.loads((ROOT / "fixtures" / "scenarios.json").read_text(encoding="utf-8"))


def test_synthetic_actors(cases):
    assert cases["dataset"] == "synthetic-v1"
    assert cases["actors"] == ["parent-demo", "child-demo", "device-demo"]


def test_loopback_only(cases):
    assert cases["network"]["addresses"]
    assert all(ipaddress.ip_address(ip).is_loopback for ip in cases["network"]["addresses"])


def test_dns_cases_are_reserved_and_disjoint(cases):
    allow = set(cases["network"]["allow_domains"])
    deny = set(cases["network"]["deny_domains"])
    assert allow and deny and not allow & deny
    assert all(name.endswith(".test") for name in allow | deny)
    assert cases["network"]["emergency_domain"] in allow


def test_clock_inputs_match_approved_design(cases):
    assert cases["clock"] == {"grace_seconds": 60, "idle_seconds": 300,
                              "policy_cache_seconds": 259200, "command_ttl_seconds": 300,
                              "retention_days": 90, "timezone": "Asia/Ho_Chi_Minh"}


def test_privacy_markers_are_synthetic(cases):
    markers = cases["privacy_canaries"]
    assert len(markers) == len(set(markers)) == 4
    assert all(marker.startswith("OGK_SYNTHETIC_") for marker in markers)


def test_no_active_enforcement_or_egress(cases):
    assert cases["lab"] == {"active_enforcement": False, "external_network": False,
                            "real_child_data": False, "emergency_calls": False}
