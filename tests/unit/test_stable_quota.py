"""Intermittent heartbeat and IPC latency must never grant time or hide lost trust."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import Mock

import pytest

from agent.service.ipc import service_pipe
from agent.time.clock import MAX_AGE
from agent.time.native_runtime import NativeQuota
from agent.time.quota import safe_stop
from agent.time.runtime import QuotaRuntime
from agent.tray.quota import QuotaPanel
from agent.tray.scm_client import ScmQuotaClient
from agent.tray.setup import SetupPanel
from test_native_quota import Heartbeat, PolicySync, SyncCycle, signal
from test_quota_engine import BASE, SECOND, Clock, make


def session(tmp_path, **rules):
    c = Clock()
    engine = make(tmp_path, c, **rules)
    peer = Mock()
    heartbeat = Heartbeat(peer, clock=lambda: c.tick/SECOND)
    runtime = QuotaRuntime(engine, SyncCycle(heartbeat, PolicySync(peer, engine.cache)))
    native = NativeQuota(runtime, 1, clock=lambda: c.tick*1000, active=lambda _: True)
    native.observe(signal(0))
    peer.request.return_value = dict(server_time_utc=BASE, latest_policy_version=1, pending_commands=[])
    native.network("fixture")
    return c, native, peer


def panel():
    ui = QuotaPanel.__new__(QuotaPanel)
    ui.timer, ui.status, ui.warning = Mock(), Mock(), Mock()
    ui.guard, ui.update_guard_notice, ui.on_notice = Mock(), Mock(), Mock()
    return ui


def label(widget):
    return widget.configure.call_args.kwargs["text"]


def test_gap_keeps_only_digits_then_resumes_from_core(tmp_path, monkeypatch):
    c, native, _ = session(tmp_path)
    ui = panel()
    monkeypatch.setattr("agent.tray.quota.time.monotonic", lambda: c.tick/SECOND)
    ui.show(native.tick())
    assert label(ui.timer) == "02:59"
    c.tick = SECOND
    native.tick()
    c.tick += 10_000
    ui.show(native.observe(signal(c.tick*1000)))
    assert ui.view == safe_stop("time_or_visibility_unavailable")
    assert not native.status()["collection"] and ui.update_guard_notice.call_count == 2
    assert label(ui.timer) == "02:59" and "xác minh" in label(ui.status)
    c.tick = 1_200_000
    ui.show(native.tick())
    assert label(ui.timer) == "02:58" and ui.view["used_sec"] == 2


@pytest.mark.parametrize("reason", ["stale", "ipc_unavailable", "observation_unavailable"])
def test_brief_display_never_renews_itself_or_repeats_alerts(reason, monkeypatch):
    ui = panel()
    now = [1.]
    monkeypatch.setattr("agent.tray.quota.time.monotonic", lambda: now[0])
    limited = dict(safe_stop("quota_exhausted"), mode="restricted", remaining_sec=0, restricted=True)
    ui.show(limited)
    now[0] = 1.25
    ui.show(safe_stop(reason))
    assert label(ui.timer) == "00:00"
    ui.show(limited)
    ui.on_notice.assert_called_once()
    for now[0] in (1.5, 2.2, 3.2):
        ui.show(safe_stop(reason))
        assert label(ui.timer) == "00:00"
    now[0] = 3.25
    ui.show(safe_stop(reason))
    assert label(ui.timer) == "--:--" and "tạm dừng" in label(ui.status)


@pytest.mark.parametrize("loss", [safe_stop("policy_confirmation_failed"), safe_stop("session_inactive"),
                                   safe_stop("time_or_visibility_unavailable", True), safe_stop("power_transition")])
def test_hard_stop_discards_digits_immediately(loss):
    ui = panel()
    ui.show(dict(safe_stop("quota_available"), mode="allowed", remaining_sec=12))
    ui.show(loss)
    assert label(ui.timer) == "--:--"
    ui.show(safe_stop("stale"))
    assert label(ui.timer) == "--:--"


def test_latest_version_only_for_same_live_session_and_never_for_ack():
    ui = SetupPanel.__new__(SetupPanel)
    model = dict(state="connected", runtime="running", heartbeat="online", paired=True, device_id="A",
                 reason="quota_available", policy_version=3, dns_ready=True)
    empty = dict(model, policy_version=None)
    for missing, pid, when in [(empty, 22, 2), (dict(empty, device_id="B"), 11, 2),
                               (empty, 11, 3), (dict(empty, reason="policy_unconfirmed"), 11, 2)]:
        confirmed = ui.display_status(model, 11, 1)
        assert ui.display_status(empty, 11, 1.9) == confirmed
        assert empty["policy_version"] is None
        assert "--" in ui.display_status(missing, pid, when)[1]


def test_late_heartbeat_does_not_reset_elapsed_or_repeat_grace(tmp_path):
    c, native, peer = session(tmp_path, weekday=1)
    engine = native.runtime.engine
    assert native.tick()["used_sec"] == 1
    initial = engine.clock.anchor
    for tick in (59_950_000, 60_000_000):
        c.tick = tick
        native.observe(signal(c.tick*1000))
        if tick < 60*SECOND:
            assert native.tick()["mode"] == "grace"
    saved = engine.store.snapshot()
    peer.request.return_value["server_time_utc"] = BASE+59_900_000
    native.network("fixture")
    assert engine.clock.anchor == initial and engine.store.snapshot() == saved
    c.tick = 60_200_000
    native.observe(signal(c.tick*1000))
    assert native.tick()["grace_sec"] == 1
    c.tick = 61*SECOND
    native.observe(signal(c.tick*1000))
    assert native.tick()["mode"] == "restricted"
    assert engine.store.snapshot()["used_sec"] == 1
    c.tick = MAX_AGE
    assert engine.clock.read() is None


def test_small_latency_does_not_rewind_even_above_floor():
    c = Clock()
    clock = c.make()
    clock.confirm(BASE, 1)
    c.advance(60)
    clock.confirm(BASE+c.tick-100_000, 1, floor=BASE+59*SECOND, received_ns=c.tick*1000)
    assert clock.read() == (BASE+c.tick, 1)
    c.advance()
    clock.confirm(BASE+c.tick, 1, received_ns=c.tick*1000)
    assert clock.anchor == (BASE+c.tick, c.tick*1000, 1)


@pytest.mark.parametrize("lag,version", [(200_001, 1), (60*SECOND, 1), (100_000, 2)])
def test_no_exception_for_large_lag_replay_or_different_policy(lag, version):
    c = Clock()
    clock = c.make()
    clock.confirm(BASE, 1)
    c.advance(60)
    with pytest.raises(ValueError):
        clock.confirm(BASE+c.tick-lag, version, floor=BASE+c.tick-1, received_ns=c.tick*1000)
    assert clock.read() is None


@pytest.mark.parametrize("operation", ["app_status", "read_schedule"])
def test_policy_reader_does_not_hold_up_quota_observations(operation):
    entered, release = Event(), Event()
    paths = []
    name = "OpenGuardKidsLab-"+"a"*32
    base = service_pipe(name)

    def slow(*args):
        entered.set()
        assert release.wait(5)
        return "allow" if args else "1"*336

    def connect(path, pid, before_send):
        assert pid == 11 and before_send()
        paths.append(path)
        channel = Mock()
        channel.app_status.side_effect = channel.read_schedule.side_effect = slow
        channel.observe.return_value = safe_stop("fixture")
        return channel

    client = ScmQuotaClient(name, base, lookup=lambda _: 11, client=connect)
    with ThreadPoolExecutor(2) as pool:
        worker = pool.submit(getattr(client, operation), *(["test.exe"] if operation=="app_status" else []))
        try:
            assert entered.wait(2)
            assert pool.submit(client.observe, {}).result(1) == safe_stop("fixture")
            assert paths == [base+"-app-policy", base+"-quota"]
        finally:
            release.set()
        assert worker.result()


@pytest.mark.parametrize("route", ["dns", "app"])
@pytest.mark.parametrize("lost", [False, True])
def test_live_tick_never_waits_for_slow_policy_lookup(tmp_path, monkeypatch, route, lost):
    c, native, _ = session(tmp_path)
    assert native.tick()["used_sec"] == 1
    runtime = native.runtime
    entered, release = Event(), Event()
    original = runtime.engine.cache.current

    def delayed():
        value = original()
        if not entered.is_set():
            entered.set()
            assert release.wait(5)
        return value

    monkeypatch.setattr(runtime.engine.cache, "current", delayed)
    read = native.domain_state if route == "dns" else lambda: native.parent_application_decision("fixture.exe")
    with ThreadPoolExecutor(2) as pool:
        work = pool.submit(read)
        try:
            assert entered.wait(2)
            c.tick = 200_000
            assert native.observe(signal(c.tick*1000))["mode"] == "allowed"
            assert pool.submit(native.tick).result(1)["used_sec"] == 1
            if lost:
                runtime.invalidate("credential_unavailable")
        finally:
            release.set()
        assert work.result().mode == ("safe_stop" if lost else "allowed" if route == "dns" else "allow")
    assert runtime.engine.store.snapshot()["used_sec"] == 1


def test_repeated_jitter_preserves_entire_budget_grace_and_expiry(tmp_path):
    c, native, peer = session(tmp_path, weekday=180)
    ui = panel()
    ui.guard = None
    with native.runtime.sampling_session():
        for second in range(241):
            c.tick = second*SECOND
            if second:
                native.observe(signal(c.tick*1000))
            if second and second % 60 == 0:
                peer.request.return_value["server_time_utc"] = BASE+c.tick-100_000
                native.network("fixture")
            view = native.tick()
            ui.show(view)
            assert view["used_sec"] == min(second+1, 180)
            assert view["remaining_sec"] == max(179-second, 0)
            assert view["mode"] == ("allowed" if second < 180 else "grace" if second < 240 else "restricted")
            if 180 <= second < 240:
                assert view["grace_sec"] == 240-second
            assert label(ui.timer) != "--:--"
            c.tick += 950_000
            native.observe(signal(c.tick*1000))
            assert native.tick()["used_sec"] == view["used_sec"]
    assert peer.request.call_count == 5
    assert ui.timer.configure.call_count == 180
    assert ui.on_notice.call_count == 3  # 60 seconds remaining, grace, then restricted


def test_newer_sample_cannot_renew_expired_app_lease(tmp_path, monkeypatch):
    c, native, _ = session(tmp_path)
    native.tick()
    cache = native.runtime.engine.cache
    original = cache.current

    def boundary():
        monkeypatch.setattr(cache, "current", original)
        c.advance()
        native.observe(signal(c.tick*1000))
        native.tick()
        return original()

    monkeypatch.setattr(cache, "current", boundary)
    assert native.parent_application_decision("fixture.exe").mode == "safe_stop"
    assert native.parent_application_decision("fixture.exe").mode == "allow"


def test_version_display_never_changes_real_policy_confirmation(tmp_path):
    from agent.time.managed_quota import ManagedQuota

    c, source, _ = session(tmp_path)
    native = ManagedQuota(source.runtime, 1, clock=lambda: c.tick*1000, active=lambda _: True)
    c.tick = 980_000
    native.observe(signal(c.tick*1000))
    native.tick()
    assert native.applied_version() == 1
    c.tick = 1_010_000
    native.observe(signal(c.tick*1000))
    assert native.applied_version() is None
    c.tick = 1_180_000
    native.tick()
    assert native.applied_version() == 1


@pytest.mark.parametrize("route", ["session", "desktop", "both"])
def test_lock_keeps_every_unused_second_until_foreground_returns(tmp_path, route, monkeypatch):
    from sys import modules
    from types import SimpleNamespace
    from agent.service.runtime import ServiceRuntime
    from agent.service.scm import forward_control

    monkeypatch.setitem(modules, "win32service", SimpleNamespace(SERVICE_CONTROL_SESSIONCHANGE=14))
    c, native, peer = session(tmp_path)
    service = ServiceRuntime.__new__(ServiceRuntime)
    service.quota = native
    assert native.tick()["remaining_sec"] == 179
    saved = native.runtime.engine.store.snapshot()
    c.tick = 950_000
    if route != "desktop":
        forward_control(service, 14, 7, (1,))
    for second in range(1, 601):
        c.tick = second*SECOND
        # Even a delayed foreground report must not override a Windows lock.
        native.observe(signal(c.tick*1000, locked=route != "session"))
        if second % 60 == 0:
            peer.request.return_value["server_time_utc"] = BASE+c.tick
            native.network("fixture")
        assert native.tick()["mode"] == "safe_stop"
    assert native.runtime.engine.store.snapshot() == saved
    if route != "desktop":
        forward_control(service, 14, 8, (1,))
    assert native.tick()["mode"] == "safe_stop"
    c.tick += 100_000
    native.observe(signal(c.tick*1000, foreground=False))
    assert native.tick()["remaining_sec"] == 179
    c.tick += 200_000
    native.observe(signal(c.tick*1000))
    assert native.tick()["remaining_sec"] == 178
    assert native.tick()["used_sec"] == 2


def test_idle_at_five_minutes_then_return_never_backfills_unused_time(tmp_path):
    c, native, _ = session(tmp_path, weekday=900)
    with native.runtime.sampling_session():
        for second in range(600):
            c.tick = second*SECOND
            if second:
                native.observe(signal(c.tick*1000, idle_sec=min(second, 300)))
            assert native.tick()["used_sec"] == min(second+1, 300)
        c.advance()
        native.observe(signal(c.tick*1000))
        assert native.tick()["remaining_sec"] == 599
        assert native.tick()["used_sec"] == 301


def test_sleep_needs_new_trusted_time_and_does_not_consume_balance(tmp_path):
    c, native, peer = session(tmp_path)
    assert native.tick()["used_sec"] == 1
    native.power_event(4)
    c.advance(1800)
    native.power_event(18)
    c.tick += 100_000
    native.observe(signal(c.tick*1000))
    assert native.tick()["mode"] == "safe_stop"
    assert native.runtime.engine.store.snapshot()["used_sec"] == 1
    peer.request.return_value["server_time_utc"] = BASE+c.tick
    native.network("fixture")
    assert native.tick()["remaining_sec"] == 178
    assert native.tick()["used_sec"] == 2
