"""Regression for the disposable SCM quota startup and cleanup contract."""
import threading
from pathlib import Path

import pytest

from tools.scm_lab import host


def configuration(cleanup=True):
    return {"marker": host.LIVE_MARKER, "cleanup": cleanup, "network": {"quota_lab": True}}


def private(path):
    path.mkdir()
    return path


def test_constructor_failure_removes_owned_state(tmp_path, monkeypatch):
    monkeypatch.setattr(host, "private_directory", private)
    checked = []
    monkeypatch.setattr(host, "verify_private", lambda path, owner, **kw: checked.append((path, owner, kw)))
    def failed(root, state, config):
        (state / "partial.dpapi").write_bytes(b"synthetic")
        raise RuntimeError("injected construction failure")
    monkeypatch.setattr(host, "live_runtime", failed)
    with pytest.raises(RuntimeError, match="injected construction failure"):
        host.FixtureRuntime(tmp_path, configuration())
    assert not (tmp_path / "service-state").exists(), "RED: failed startup leaked protected state"
    assert checked == [(tmp_path / "service-state", host.SYSTEM, {"directory": True})]


def test_constructor_failure_retains_explicit_restart_state(tmp_path, monkeypatch):
    monkeypatch.setattr(host, "private_directory", private)
    def failed(root, state, config):
        raise RuntimeError("injected restart failure")
    monkeypatch.setattr(host, "live_runtime", failed)
    with pytest.raises(RuntimeError, match="injected restart failure"):
        host.FixtureRuntime(tmp_path, configuration(False))
    assert (tmp_path / "service-state").is_dir()


def test_readiness_is_published_only_after_runtime_listeners(tmp_path):
    ready = threading.Event()
    receipt = tmp_path / "quota-ready"
    gate = host.FixtureReady(ready, receipt)
    assert not ready.is_set() and not receipt.exists()
    gate.set()
    assert ready.is_set() and receipt.read_text(encoding="ascii") == "ready"


def test_cleanup_does_not_delete_unverified_directory(tmp_path, monkeypatch):
    root = tmp_path / "fixture"
    root.mkdir()
    state = private(root / "service-state")
    fixture = host.FixtureRuntime.__new__(host.FixtureRuntime)
    fixture.config = configuration()
    fixture.state = state
    def reject(*args, **kwargs):
        raise ValueError("unexpected storage owner")
    monkeypatch.setattr(host, "verify_private", reject)
    with pytest.raises(ValueError, match="unexpected storage owner"):
        fixture.cleanup()
    assert state.is_dir()


def test_cleanup_clears_readiness_and_preserves_restart_state(tmp_path, monkeypatch):
    root = tmp_path / "fixture"
    root.mkdir()
    state = private(root / "service-state")
    receipt = tmp_path / "quota-ready"
    receipt.write_text("ready", encoding="ascii")
    fixture = host.FixtureRuntime.__new__(host.FixtureRuntime)
    fixture.config = configuration(False)
    fixture.state = state
    fixture.cleanup()
    assert not receipt.exists()
    assert state.is_dir()
