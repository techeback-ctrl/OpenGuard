"""Opt-in 63 second Windows test, using only sockets and a window created here."""
import socket
import threading
import time
import tkinter as tk
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from dnslib import RCODE

from agent.policy.app_controller import AppController, OwnedApplications
from agent.policy.web_sessions import OwnedWebSessions
from test_app_rules import APP
from windows_visibility_smoke import (Clock, Heartbeat, NativeQuota, PolicySync, QuotaRuntime,
                                      SyncCycle, DnsService, Resolver, ask, listening, make,
                                      running_dns, sample)


def exercise(window, label, quota, clock, endpoint, stream, player=None):
    import win32gui

    controller = AppController(quota.application_decision, synthetic=True)
    apps = OwnedApplications(controller)
    hwnd = window.winfo_id()
    target = SimpleNamespace(identity=APP, running=lambda: bool(win32gui.IsWindow(hwnd)),
                             request_close=lambda: window.destroy() is None)
    assert target.running() and win32gui.IsWindowVisible(hwnd)
    start = time.monotonic()
    first_grace = None
    with apps.watch(APP, target) as entry:
        while time.monotonic() - start < 69:
            clock.tick = int((time.monotonic() - start) * 1_000_000)
            sample(quota, clock)
            view = quota.tick()
            if player is not None:
                check_player(player, view, clock)
            if view["mode"] == "grace" and first_grace is None:
                first_grace = time.monotonic()
                print("Grace", view["grace_sec"], flush=True)
                assert view["grace_sec"] == 60
            apps.poll(lambda: True)
            if entry.outcome:
                assert view["mode"] == "restricted" and entry.outcome.state == "closed"
                break
            if clock.tick < 63_000_000:
                assert target.running() and stream.fileno() >= 0
            label.configure(text=f"Thử nghiệm cửa sổ mẫu · Còn {view['remaining_sec']} giây"
                                 f" · Ân hạn {view['grace_sec']} giây")
            window.update()
            time.sleep(0.15)
    assert first_grace and not target.running()
    print("Elapsed since grace", round(time.monotonic() - first_grace, 3), flush=True)
    assert 63 <= clock.tick / 1_000_000 < 65
    assert controller.admission(APP).state == "launch_denied"
    verify_end(quota, endpoint, stream)


def verify_end(quota, endpoint, stream):
    for _ in range(12):
        if stream.fileno() == -1:
            break
        time.sleep(0.05)
    assert stream.fileno() == -1
    for tcp in (False, True):
        for name in ("www.youtube.com", "video.googlevideo.com", "uni.edu.fake.test",
                     "school.edu", "portal.uni.edu.vn", "school.test"):
            expected = RCODE.NOERROR if name in ("school.edu", "portal.uni.edu.vn", "school.test") else RCODE.REFUSED
            assert ask(endpoint, name, tcp=tcp).header.rcode == expected, name
    assert quota.status()["restricted"]


def check_player(player, view, clock):
    if not player.running() and clock.tick < 1_000_000:
        assert player.start()
    if view["mode"] != "restricted":
        assert player.poll() == "unchanged" and player.running()
        if clock.tick > 20_000_000:
            assert len(player.windows()) == 1
        return
    assert player.windows()
    print("Edge visible at lock", clock.tick / 1_000_000, flush=True)
    assert player.poll() == "closed" and not player.running()
    assert not type(player)(player.state).start()
    print("Edge process exited and Lab relaunch denied", flush=True)


def run(folder, *, edge=False):
    clock = Clock()
    engine = make(folder, clock, weekday=3)
    wire = object()
    runtime = QuotaRuntime(engine, SyncCycle(Heartbeat(wire), PolicySync(wire, engine.cache)))
    quota = NativeQuota(runtime, 1, clock=lambda: clock.tick * 1000, active=lambda _: True)
    sessions = OwnedWebSessions(quota.domain_state)
    stop = threading.Event()
    worker = threading.Thread(target=sessions.run, args=(stop,))
    window = tk.Tk()
    window.title("OpenGuard Kids · Safe Lock Lab")
    label = tk.Label(window, text="Kiểm thử 63 giây · Không thay đổi mạng Windows", padx=30, pady=28)
    label.pack()
    window.update()
    worker.start()
    try:
        with listening(Resolver().handle) as upstream:
            dns = DnsService(upstream, quota.domain_state, synthetic=True)
            stream, peer = socket.socketpair()
            with stream, peer, sessions.watch("www.youtube.com", stream), running_dns(dns) as (endpoint, errors):
                peer.sendall(b"lab")
                assert stream.recv(3) == b"lab"
                from agent.policy.edge_lab import EdgeLabPlayer
                player = EdgeLabPlayer(quota.domain_state) if edge else None
                try:
                    exercise(window, label, quota, clock, endpoint, stream, player)
                finally:
                    if player and player.running():
                        player.request_close()
                assert not errors and worker.is_alive()
    finally:
        stop.set()
        worker.join(5)
        try:
            window.destroy()
        except tk.TclError:
            pass


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    with TemporaryDirectory() as root:
        run(Path(root))
    print("PASS: real elapsed grace, owned HWND, owned stream, loopback DNS")
