"""Local Windows smoke check. Only its own Tk window and ephemeral loopback sockets."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from dnslib import RCODE

from agent.policy.app_controller import AppController
from agent.sync.heartbeat import Heartbeat
from agent.sync.policy_sync import PolicySync, SyncCycle
from agent.time.native_runtime import NativeQuota
from agent.time.runtime import QuotaRuntime
from test_app_rules import APP
from test_dns_service import DnsService, Resolver, ask, assert_closed, listening, running_dns
from test_native_quota import signal
from test_quota_engine import Clock, make


def sample(quota, clock, visible=True):
    quota.observe(signal(clock.tick * 1000, visible=visible))


def check_dns(endpoint, restricted):
    for tcp in (False, True):
        assert ask(endpoint, "school.test", tcp=tcp).header.rcode == RCODE.NOERROR
        expected = RCODE.REFUSED if restricted else RCODE.NOERROR
        assert ask(endpoint, "ordinary.test", tcp=tcp).header.rcode == expected


def exercise(window, quota, clock, endpoint):
    import win32gui

    hwnd = window.winfo_id()
    controller = AppController(quota.application_decision, synthetic=True)
    target = SimpleNamespace(identity=APP, running=lambda: bool(win32gui.IsWindow(hwnd)),
                             request_close=lambda: window.destroy() is None)
    assert target.running() and win32gui.IsWindowVisible(hwnd)
    for second in (0, 1, 2, 3, 62, 63):
        clock.tick = second * 1_000_000
        sample(quota, clock)
        view = quota.tick()
        print(second, view["mode"], view["grace_sec"], flush=True)
        assert view["mode"] == ("allowed" if second < 3 else "grace" if second < 63 else "restricted")
        check_dns(endpoint, second == 63)
        if second < 63:
            assert controller.reconcile(APP, target).state == "not_restricted" and target.running()
        window.update()
    clock.tick += 10000
    sample(quota, clock, False)
    clock.tick += 10000
    sample(quota, clock)
    assert quota.domain_state().mode == "safe_stop"
    assert controller.reconcile(APP, target).state == "not_restricted" and target.running()
    assert quota.tick()["reason"] == "quota_exhausted"
    check_dns(endpoint, True)
    assert controller.reconcile(APP, target).state == "closed" and not target.running()
    assert controller.admission(APP).state == "launch_denied"


def run():
    import tkinter as tk

    clock = Clock()
    with TemporaryDirectory() as folder, listening(Resolver().handle) as upstream:
        engine = make(Path(folder), clock, weekday=3)
        wire = object()
        runtime = QuotaRuntime(engine, SyncCycle(Heartbeat(wire), PolicySync(wire, engine.cache)))
        quota = NativeQuota(runtime, 1, clock=lambda: clock.tick * 1000, active=lambda _: True)
        dns = DnsService(upstream, quota.domain_state, synthetic=True)
        with running_dns(dns) as (endpoint, errors):
            window = tk.Tk()
            window.title("OpenGuard Kids - Lab")
            tk.Label(window, text="Kiểm thử hết giờ · Chỉ đóng cửa sổ mẫu này", padx=24, pady=24).pack()
            window.update()
            try:
                exercise(window, quota, clock, endpoint)
            finally:
                try:
                    window.destroy()
                except tk.TclError:
                    pass
        assert_closed(endpoint)
        assert not errors
        print("PASS: owned HWND closed, policy denies relaunch, UDP/TCP filtering and cleanup")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    run()
