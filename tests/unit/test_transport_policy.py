"""Synthetic lock and TLS policy tests; no sockets or real certificates."""
import hashlib
import ssl
from unittest.mock import Mock

import pytest

from shared import transport_policy as policy
from tools import check_dependency_lock as check
from test_dependency_lock import fixture, line, make_wheel, target, write_lock


@pytest.mark.parametrize("profile", ["server", "agent"])
def test_transport_requires_explicit_websocket_root(tmp_path, profile):
    lock, folder, _ = fixture(tmp_path, profile)
    result = check.evaluate(profile, lock, folder, target(profile), transport=True)
    assert result["issues"] == ["required_root_missing"]


@pytest.mark.parametrize("profile", ["server", "agent"])
def test_transport_closure_preserves_historical_mode(tmp_path, profile):
    lock, folder, paths = fixture(tmp_path, profile)
    paths["websockets"] = make_wheel(folder, "websockets", "17.4")
    write_lock(lock, [line(p, n, "17.4" if n == "websockets" else "1.0")
                      for n, p in paths.items()], profile=profile)
    assert check.evaluate(profile, lock, folder, target(profile))["issues"] == ["unreachable_pin"]
    result = check.evaluate(profile, lock, folder, target(profile), transport=True)
    assert result["status"] == "PASS" and result["native_acceptance"] == "NOT RUN"


def test_transport_rejects_affected_websockets(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    paths["websockets"] = make_wheel(folder, "websockets", "17.3")
    write_lock(lock, [line(p, n, "17.3" if n == "websockets" else "1.0") for n, p in paths.items()])
    result = check.evaluate("server", lock, folder, target(), transport=True)
    assert result["issues"] == ["known_advisory:GHSA-6m5v-9gmr-5665"]


def test_context_enforces_ca_hostname_and_tls_minimum(monkeypatch):
    context = Mock()
    create = Mock(return_value=context)
    monkeypatch.setattr(policy.ssl, "create_default_context", create)
    assert policy.client_context("lab-ca.pem") is context
    create.assert_called_once_with(ssl.Purpose.SERVER_AUTH, cafile="lab-ca.pem")
    assert context.minimum_version == ssl.TLSVersion.TLSv1_2
    assert context.check_hostname is True
    assert context.verify_mode == ssl.CERT_REQUIRED


def test_pin_matches_exact_der():
    digest = hashlib.sha256(b"synthetic DER").hexdigest()
    assert policy.verify_peer_pin(b"synthetic DER", digest) is None


@pytest.mark.parametrize("der,pin", [(None, "a" * 64), (b"other", "a" * 64),
    (b"data", "not-a-digest"), (b"data", None), (b"", "a" * 64)])
def test_invalid_or_wrong_pin_fails_closed(der, pin):
    with pytest.raises(ssl.SSLCertVerificationError):
        policy.verify_peer_pin(der, pin)
