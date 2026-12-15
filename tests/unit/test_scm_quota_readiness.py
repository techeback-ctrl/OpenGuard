"""Regression for the disposable SCM quota startup and cleanup contract."""
import threading
from contextlib import nullcontext
from types import SimpleNamespace

import pytest

from agent.service import scm
from tools.scm_lab import host, quota_runtime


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
    receipt = root / "quota-ready"
    receipt.write_text("ready", encoding="ascii")
    unrelated = tmp_path / "quota-ready"
    unrelated.write_text("unrelated", encoding="ascii")
    fixture = host.FixtureRuntime.__new__(host.FixtureRuntime)
    fixture.config = configuration(False)
    fixture.state = state
    fixture.cleanup()
    assert not receipt.exists()
    assert unrelated.read_text(encoding="ascii") == "unrelated"
    assert state.is_dir()


def test_policy_confirmation_precedes_listeners(tmp_path, monkeypatch):
    root = tmp_path / "fixture"
    root.mkdir()
    fixture = host.FixtureRuntime.__new__(host.FixtureRuntime)
    fixture.config = configuration(False)
    fixture.state = private(root / "service-state")
    events = []
    quota = object()

    def confirm(actual, network, stop):
        assert actual is quota and network is fixture.config["network"]
        assert not stop.is_set()
        events.append("policy")
        return True

    def run(stop, ready):
        assert events == ["policy"], "RED: listeners started before authenticated policy"
        assert not (root / "quota-ready").exists()
        ready.set()
        assert (root / "quota-ready").read_text(encoding="ascii") == "ready"
        events.append("listeners")
        return "stopped"

    monkeypatch.setattr(host, "confirm_startup", confirm, raising=False)
    fixture.runtime = SimpleNamespace(quota=quota, run=run)
    ready = threading.Event()
    assert fixture.run(threading.Event(), ready) == "stopped"
    assert events == ["policy", "listeners"] and ready.is_set()
    assert not (root / "quota-ready").exists()
    assert fixture.state.is_dir()


def test_rejected_startup_never_opens_listeners(tmp_path, monkeypatch):
    root = tmp_path / "fixture"
    root.mkdir()
    fixture = host.FixtureRuntime.__new__(host.FixtureRuntime)
    fixture.config = configuration(False)
    fixture.state = private(root / "service-state")
    fixture.runtime = SimpleNamespace(
        quota=object(), run=lambda *_: pytest.fail("unverified policy opened listeners"))
    monkeypatch.setattr(host, "confirm_startup", lambda *_: False)
    ready = threading.Event()
    with pytest.raises(RuntimeError, match="authenticated SCM quota startup"):
        fixture.run(threading.Event(), ready)
    assert not ready.is_set() and not (root / "quota-ready").exists()
    assert (root / "quota-failure").read_text(encoding="ascii") == "policy"


@pytest.mark.parametrize("first, expected", [
    ("offline", True), ("unauthorized", False), ("untrusted", False), ("rejected", False),
])
def test_startup_rechecks_only_unavailable_transport(first, expected):
    heartbeat = SimpleNamespace(state=first)
    cycle = SimpleNamespace(heartbeat=heartbeat,
                            policy_state="rejected" if first == "rejected" else "unavailable")
    engine = SimpleNamespace(clock=SimpleNamespace(read=lambda: (100, 1)),
                             cache=SimpleNamespace(current=lambda: {"version": 1}))
    calls = []

    def synchronize(token, sample, day, *, reconnect_guard):
        assert token == "synthetic" and reconnect_guard()
        assert not sample.managed and not sample.active and not sample.visible
        calls.append(day)
        return len(calls) == 2

    quota = SimpleNamespace(runtime=SimpleNamespace(
        synchronize=synchronize, engine=engine, cycle=cycle))
    network = {"token": "synthetic", "policy_version": 1}
    assert quota_runtime.confirm_startup(quota, network, threading.Event()) is expected
    assert len(calls) == (2 if expected else 1)


@pytest.mark.parametrize("stamp, policy", [(None, {"version": 1}), ((100, 2), {"version": 1}),
                                            ((100, 1), {"version": 2}), ((100, 1), None)])
def test_startup_requires_matching_verified_clock_and_policy(stamp, policy):
    engine = SimpleNamespace(clock=SimpleNamespace(read=lambda: stamp),
                             cache=SimpleNamespace(current=lambda: policy))
    quota = SimpleNamespace(runtime=SimpleNamespace(
        synchronize=lambda *args, **kwargs: True, engine=engine))
    assert not quota_runtime.confirm_startup(
        quota, {"token": "synthetic", "policy_version": 1}, threading.Event())


def test_stop_during_factory_cleans_without_starting_workers(monkeypatch):
    events = []
    service = SimpleNamespace(stop=threading.Event(), ready=threading.Event(), runtime=None)
    runtime = SimpleNamespace(run=lambda *_: pytest.fail("stopped service started"))
    monkeypatch.setattr(scm, "own_created_objects", nullcontext)

    def factory():
        service.stop.set()
        return runtime

    scm._run_service(service, factory, None, abort_start=lambda value: events.append(value))
    assert events == [runtime] and service.runtime is None and not service.ready.is_set()
