"""Fault injection at the Status UI boundary. No real shell, input or foreground."""
import ctypes
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from agent.tray import notification as ui


class Desktop:
    def __init__(self):
        self.now, self.taskbar, self.target = 0., 40, 41
        self.bounds = (960, 960, 1000, 1000)
        self.bar = (0, 940, 1600, 1024)
        self.visible, self.result, self.added, self.register = True, 0, 0, True
        self.lookups, self.owners = [], []

    def rect(self, identifier, result):
        ident = identifier._obj
        self.lookups.append((ident.cbSize, ident.hWnd, ident.uID, bytes(ident.guidItem)))
        area = result._obj
        area.left, area.top, area.right, area.bottom = self.bounds
        return self.result

    def owner(self, xy):
        self.owners.append(xy)
        return self.target

    def notify(self, op, fields):
        if op == 0:
            self.added += 1
            return self.register
        if op == 1:
            return self.result == 0


@pytest.fixture
def desktop(monkeypatch):
    state = Desktop()
    monkeypatch.setattr(ui, "create_icon", lambda: 372)
    guidll = Mock()
    guidll.Shell_NotifyIconGetRect.side_effect = state.rect
    monkeypatch.setattr(ctypes, "windll", SimpleNamespace(shell32=guidll), raising=False)
    api = Mock()
    gui = Mock(NIM_ADD=0, NIM_MODIFY=1, NIM_DELETE=2, NIF_ICON=2, NIF_MESSAGE=1, NIF_TIP=4)
    gui.PumpWaitingMessages.return_value = 0
    gui.RegisterWindowMessage.return_value = 88
    gui.CreateWindow.return_value = 71
    gui.FindWindow.side_effect = lambda *_: state.taskbar
    gui.Shell_NotifyIcon.side_effect = state.notify
    gui.GetWindowRect.side_effect = lambda _: state.bar
    gui.IsWindowVisible.side_effect = lambda _: state.visible
    gui.WindowFromPoint.side_effect = state.owner
    gui.IsChild.side_effect = lambda parent, window: parent == 40 and window == 41
    con = SimpleNamespace(WM_USER=1024, IDI_APPLICATION=32512, WM_LBUTTONUP=514,
                          WM_LBUTTONDBLCLK=515, WM_RBUTTONUP=517)
    for name, value in (("win32api", api), ("win32gui", gui), ("win32con", con)):
        monkeypatch.setitem(sys.modules, name, value)
    monkeypatch.setattr(ui, "time", SimpleNamespace(monotonic=lambda: state.now,
                                                   monotonic_ns=lambda: int(state.now*10**9)))
    state.gui = gui
    return state


def signal(stamp=0):
    return dict(visible=True, locked=False, foreground=True, idle_sec=4, sampled_ns=stamp)


def test_resident_tray_accepts_overflow_and_recovers_after_explorer_restart(desktop):
    desktop.target = 99
    icon = ui.NotificationIcon(resident=True)
    assert icon.visible()
    desktop.result = -1
    assert not icon.visible()
    desktop.now = 5
    assert not icon.poll() and icon.stopped
    desktop.result = 0
    icon._message(icon.hwnd, icon.restart, 0, 0)
    assert not icon.poll()
    desktop.now += 2.1
    assert not icon.poll() and icon.visible()
    assert not icon.restore
    icon.close()


def test_visible_requires_own_registered_icon_and_taskbar(desktop):
    icon = ui.NotificationIcon()
    icon.poll()
    assert icon.ready and desktop.added == 1
    assert desktop.lookups and set(desktop.lookups) == {(40, 71, 0, bytes(16))}
    assert (980, 980) in desktop.owners
    assert ui.VisibleSampler(SimpleNamespace(read=signal), icon).read() == signal()


@pytest.mark.parametrize("fault", ["missing", "overflow", "hidden", "empty", "outside",
                                   "unowned", "covered", "api", "replaced", "no_shell"])
def test_icon_lost_between_polls_never_reads_foreground_or_idle(desktop, fault):
    icon = ui.NotificationIcon()
    icon.poll()
    assert icon.ready
    if fault == "missing":
        desktop.result = -1
    elif fault == "overflow":
        desktop.result = 1
    elif fault == "hidden":
        desktop.visible = False
    elif fault == "empty":
        desktop.bounds = (990, 970, 990, 990)
    elif fault == "outside":
        desktop.bounds = (960, 935, 1000, 950)
    elif fault == "unowned":
        desktop.target = 0
    elif fault == "covered":
        desktop.target = 99
    elif fault == "api":
        desktop.gui.WindowFromPoint.side_effect = OSError()
    else:
        desktop.taskbar = 52 if fault == "replaced" else 0
    desktop.now = .2
    sampler = Mock()
    sampler.read.return_value = signal()
    sample = ui.VisibleSampler(sampler, icon).read()
    sampler.read.assert_not_called()
    assert sample == dict(visible=False, locked=True, foreground=False, idle_sec=300, sampled_ns=200_000_000)
    assert not icon.ready


def test_loss_while_reading_discards_sample_and_suppresses_late_click(desktop):
    icon = ui.NotificationIcon()
    icon.poll()
    icon._message(icon.hwnd, 1044, 0, 514)

    def observe():
        desktop.result = -1
        return signal()

    result = ui.VisibleSampler(SimpleNamespace(read=observe), icon).read()
    assert not result["visible"] and not result["foreground"] and result["idle_sec"] == 300
    assert not icon.poll() and not icon.ready


def test_no_recovery_loop_or_silent_resume_after_failed_registration(desktop):
    desktop.register = False
    icon = ui.NotificationIcon()
    assert not icon.ready
    for tick in (1., 2., 4., 7., 10., 20.):
        desktop.now = tick
        icon.poll()
    assert desktop.added == 2
    desktop.register = True
    for tick in (30., 40., 50.):
        desktop.now = tick
        icon._message(icon.hwnd, icon.restart, 0, 0)
        assert not icon.poll() and not icon.ready
    assert desktop.added == 2 and icon.stopped


def test_restart_messages_cannot_bypass_delay_or_budget(desktop):
    icon = ui.NotificationIcon()
    icon.poll()
    desktop.result = -1
    for tick in (1., 1.5, 2., 2.99):
        desktop.now = tick
        icon._message(icon.hwnd, icon.restart, 0, 0)
        assert not icon.poll() and not icon.ready
        assert desktop.added == 1
    desktop.now = 3
    icon.poll()
    assert desktop.added == 2
    for tick in (6, 9, 12):
        desktop.now = tick
        icon._message(icon.hwnd, icon.restart, 0, 0)
        assert not icon.poll() and not icon.ready
    assert desktop.added == 2 and icon.stopped


def test_added_icon_alone_does_not_authorize_even_at_startup(desktop):
    desktop.result = -1
    icon = ui.NotificationIcon()
    assert not icon.ready
    icon.poll()
    assert not icon.ready
    assert desktop.added == 1


def test_no_shell_at_initialization_recovery_is_bounded_even_without_a_taskbar(desktop):
    desktop.taskbar = 0
    icon = ui.NotificationIcon()
    for tick in (0, 2, 5, 20):
        desktop.now = tick
        assert not icon.poll() and not icon.ready
    desktop.taskbar = 40
    desktop.now = 25
    icon.poll()
    assert not icon.ready and desktop.added == 0
    assert icon.stopped


def test_pump_quit_stops_observation_and_never_restarts(desktop):
    icon = ui.NotificationIcon()
    desktop.gui.PumpWaitingMessages.return_value = 1
    assert not icon.poll()
    assert not icon.ready and icon.stopped
    desktop.gui.PumpWaitingMessages.return_value = 0
    desktop.now = 9
    assert not icon.poll() and not icon.ready and desktop.added == 1


def test_missing_poll_until_after_last_recovery_window_never_reauthorizes(desktop):
    desktop.result = -1
    icon = ui.NotificationIcon()
    desktop.now = 2
    assert not icon.poll() and desktop.added == 2
    desktop.result = 0
    desktop.now = 20
    assert not icon.poll()
    assert icon.stopped and not icon.ready


def test_pump_failure_cannot_be_masked_by_successful_registration(desktop):
    icon = ui.NotificationIcon()
    desktop.gui.PumpWaitingMessages.side_effect = OSError()
    for tick in (1, 3, 4, 5, 9):
        desktop.now = tick
        assert not icon.poll() and not icon.ready
    assert icon.stopped


def test_one_public_retry_can_restore_only_the_new_taskbar(desktop):
    icon = ui.NotificationIcon()
    desktop.taskbar = 50
    desktop.target = 50
    assert not icon.poll() and not icon.ready
    desktop.now = 1.9
    assert not icon.poll() and not icon.ready and desktop.added == 1
    desktop.now = 2.1
    assert not icon.poll() and icon.ready and desktop.added == 2
    assert icon.shell == 50
    icon.close()
    icon.close()
    assert not icon.poll() and not icon.visible()
    desktop.gui.DestroyWindow.assert_called_once_with(71)
    desktop.gui.UnregisterClass.assert_called_once()


def test_partial_cover_and_negative_monitor_coordinates(desktop):
    desktop.bar = (-1600, -40, 0, 0)
    desktop.bounds = (-120, -40, -80, 0)
    icon = ui.NotificationIcon()
    assert icon.visible()
    desktop.gui.WindowFromPoint.side_effect = lambda xy: 99 if xy == (-81, -1) else 41
    assert not icon.visible()


@pytest.mark.parametrize("failure", ["exception", "false", "absent"])
def test_startup_requires_both_registration_and_proof(desktop, failure):
    if failure == "exception":
        desktop.gui.Shell_NotifyIcon.side_effect = OSError()
    elif failure == "false":
        desktop.register = 0
    else:
        desktop.taskbar = 0
    icon = ui.NotificationIcon()
    assert not icon.ready and not icon.stopped
    desktop.now, desktop.register, desktop.taskbar = 2.1, True, 40
    desktop.gui.Shell_NotifyIcon.side_effect = desktop.notify
    icon.poll()
    assert icon.ready and not icon.stopped


@pytest.mark.parametrize("ipc", ["delivered", "lost"])
def test_icon_loss_withdraws_app_network_and_command_scope(desktop, tmp_path, ipc):
    from agent.service.quota_ipc import quota_request
    from test_app_rules import APP, build_runtime
    from test_quota_engine import BASE, command

    engine, clock, native = build_runtime(tmp_path)
    identity = ("synthetic", 1)
    icon = ui.NotificationIcon()
    sampler = ui.VisibleSampler(SimpleNamespace(read=lambda: signal(clock.tick*1000)), icon)

    def publish(micros):
        clock.tick, desktop.now = micros, micros / 1_000_000
        message = {"operation": "quota_observe", "sample": sampler.read()}
        return quota_request(message, identity, identity, native.observe)

    assert command(engine, "lock", BASE)[1]["status"] == "applied"
    publish(100_000)
    assert native.tick()["restricted"] and native.eligible()
    assert native.application_decision(APP).mode == "block" and native.domain_state().mode == "restricted"
    used = engine.store.snapshot()["used_sec"]
    desktop.result = -1
    if ipc == "delivered":
        assert publish(200_000)["mode"] == "safe_stop"
    else:
        assert not sampler.read()["visible"]
        clock.tick = 1_000_000  # exactly 900 ms after the last authorized sample
    assert not native.tick()["collection"] and not native.eligible()
    assert native.application_decision(APP).mode == native.domain_state().mode == "safe_stop"
    assert engine.store.snapshot()["used_sec"] == used
    desktop.result = 0
    desktop.now = 1.1
    icon.poll()
    assert icon.ready and not native.eligible()
    publish(1_200_000)
    assert native.tick()["reason"] == "manual" and native.eligible()
    assert engine.store.snapshot()["used_sec"] == used


def test_status_explains_window_fallback_after_tray_loss(desktop):
    from agent.tray.product import ProductWindow

    status = ProductWindow.__new__(ProductWindow)
    status.startup = Mock()
    status.app_picker = None
    status.closed, status.window = False, Mock()
    status.icon_notice, status.dashboard = Mock(), Mock()
    status.retry_icon = Mock()
    status.retry_icon.winfo_manager.return_value = ""
    status.dashboard.reap.return_value = None
    status.icon = ui.NotificationIcon()
    status.tick()
    assert status.icon.ready
    assert status.icon_notice.configure.call_args.kwargs["text"] == ""
    desktop.result = -1
    status.tick()
    assert "thu nhỏ" in status.icon_notice.configure.call_args.kwargs["text"]
    desktop.now = 5
    status.tick()
    assert "khay Windows" in status.icon_notice.configure.call_args.kwargs["text"]
    status.retry_icon.pack.assert_called_once()
    status.window.lift.assert_not_called()


def test_tray_uses_owned_shield_and_releases_it_once(desktop):
    icon = ui.NotificationIcon()
    desktop.gui.LoadIcon.assert_not_called()
    assert icon.icon == 372
    assert desktop.gui.Shell_NotifyIcon.call_args.args[1][-1] == "OpenGuard Kids"
    icon.close()
    icon.close()
    desktop.gui.DestroyIcon.assert_called_once_with(372)


def test_right_click_is_separate_from_restore_and_scoped(desktop):
    icon = ui.NotificationIcon()
    desktop.gui.GetCursorPos.return_value = (96, 57)
    icon._message(42, 1044, 0, 517)
    assert icon.take_menu() is None
    icon._message(icon.hwnd, 1044, 0, 517)
    assert not icon.poll()
    assert icon.take_menu() == (96, 57)
    assert icon.take_menu() is None
    icon._message(icon.hwnd, 1044, 0, 514)
    assert icon.poll() and icon.take_menu() is None
    icon._message(icon.hwnd, 1044, 0, 517)
    icon._lost()
    assert icon.take_menu() is None


@pytest.mark.parametrize("name", ["NotifyIconOverflowWindow", "TopLevelWindowForOverflowXamlIsland"])
def test_real_shell_overflow_allows_icon_and_right_click(desktop, monkeypatch, name):
    desktop.gui.FindWindow.side_effect = lambda cls, _: {"Shell_TrayWnd":40, name:80}.get(cls, 0)
    desktop.gui.GetWindowRect.side_effect = lambda h: desktop.bar if h == 40 else (900,800,1250,940)
    desktop.gui.IsChild.side_effect = lambda parent, child: (parent, child) in ((40,41),(80,81))
    monkeypatch.setitem(sys.modules, "win32process", SimpleNamespace(GetWindowThreadProcessId=lambda h: (2,100)))
    icon = ui.NotificationIcon()
    desktop.bounds, desktop.target = (960,840,1000,880), 81
    desktop.gui.GetCursorPos.return_value = (980,860)
    for tick in (1,3,7):
        desktop.now = tick
        icon.poll()
        assert icon.visible() and not icon.stopped
    icon._message(icon.hwnd,1044,0,517)
    assert icon.take_menu() == (980,860)
    desktop.bounds, desktop.target = (960,960,1000,1000), 41
    assert icon.visible() and desktop.added == 1
    desktop.bounds, desktop.target = (960,840,1000,880), 81
    sys.modules["win32process"].GetWindowThreadProcessId = lambda h: (2, h)
    assert not icon.visible()


def test_recovery_refreshes_existing_registration_instead_of_duplicate_add(desktop):
    icon = ui.NotificationIcon()
    desktop.target = 99
    icon.poll()
    desktop.register = False  # Explorer refuses duplicate NIM_ADD
    desktop.now = 2.1
    icon.poll()
    assert not icon.ready
    desktop.target, desktop.now = 41, 2.4
    icon.poll()
    assert icon.visible() and desktop.added == 1


def test_taskbar_padding_is_not_the_icon(desktop):
    ctypes.windll.user32 = SimpleNamespace(GetSystemMetrics=lambda _: 16)
    desktop.bounds = (960, 940, 992, 988)
    desktop.gui.WindowFromPoint.side_effect = lambda xy: 99 if xy[1] < 952 else 41
    icon = ui.NotificationIcon()
    assert icon.visible()
    desktop.gui.WindowFromPoint.side_effect = lambda xy: 99 if xy[1] == 964 else 41
    assert not icon.visible()


def test_user_can_open_menu_after_safety_stop_without_resuming_collection(desktop):
    icon = ui.NotificationIcon()
    desktop.gui.GetCursorPos.return_value = (980, 980)
    icon._stop()
    icon._message(icon.hwnd, 1044, 0, 517)
    assert icon.take_menu() == (980, 980)
    assert icon.stopped and not icon.visible()
    icon.close()
    icon._message(71, 1044, 0, 517)
    assert icon.take_menu() is None


def test_explicit_recheck_after_safe_stop_requires_real_icon(desktop):
    icon = ui.NotificationIcon()
    desktop.result = -1
    icon.poll()
    desktop.now = 5
    icon.poll()
    assert icon.stopped
    desktop.result = 0
    desktop.target = 999
    assert not icon.recheck()
    assert icon.stopped and not icon.visible()
    desktop.target = 41
    icon.poll()
    assert icon.stopped
    assert icon.recheck()
    assert icon.visible() and not icon.stopped
    icon.close()
    assert not icon.recheck()
