"""Real spawned child with synthetic GUI signals, no Windows calls or credentials."""
import multiprocessing
import os
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

NAME = "OpenGuardKidsLab-" + "a"*32


def test_service_change_after_setup_cannot_rebind_a_running_dashboard():
    from agent.tray.scm_client import ScmSetupClient
    from agent.tray.child_dashboard import dashboard_clients

    lookup = Mock(side_effect=[23, 23, 23, 24])
    client = Mock()
    client.return_value.status.return_value = {"paired": True}
    setup = ScmSetupClient(NAME, "ogk-report-" + "a"*32, lookup=lookup, client=client)
    assert setup.status()["paired"]
    assert setup.verified_pid == 23
    board = dashboard_clients(NAME, 23, lookup=lambda _: 24)
    for provider in vars(board).values():
        assert provider.lookup(NAME) is None
    assert not setup.status()["paired"]
    assert setup.verified_pid is None


def test_stale_or_unverified_service_cannot_start_a_dashboard():
    from agent.tray.dashboard_process import DashboardProcess

    setup = SimpleNamespace(verified_pid=None)
    context = Mock()
    controller = DashboardProcess(NAME, setup, context=context)
    controller.bind_device("a")
    assert not controller.open()
    context.Process.assert_not_called()
    setup.verified_pid = 10
    controller.bind_device("a")
    assert controller.open()
    context.Process.return_value.is_alive.return_value = True
    setup.verified_pid = 11
    controller.bind_device("a")
    controller.stop.set.assert_called_once()


def worker(name, pid, stop, focus):
    assert pid == 23
    assert name == NAME
    assert multiprocessing.parent_process().is_alive()
    assert os.getpid() != multiprocessing.parent_process().pid
    if not focus.wait(8):
        raise RuntimeError("second open was not forwarded")
    focus.clear()
    if not stop.wait(8):
        raise RuntimeError("missing shutdown signal")


def wait_exit(controller):
    process = controller.process
    process.join(10)
    assert not process.is_alive() and process.exitcode == 0
    assert controller.reap() == 0
    assert controller.process is None


def synthetic_dashboard(name, pid, stop, focus):
    """Exercise the actual child entry, loop and cleanup with only Tk/Win32 replaced."""
    from agent.tray import child_dashboard as ui

    root = Mock()
    root.mainloop.side_effect = lambda: stop.wait(8)
    sys.modules["tkinter"] = SimpleNamespace(Tk=lambda: root)
    ui.require_standard_user = Mock()
    ui.dashboard_clients = Mock(return_value=SimpleNamespace(report=Mock()))
    board = ui.DashboardWindow.__new__(ui.DashboardWindow)
    board.window, board.panels, board.closed, board.job = root, [Mock()], False, None
    board.on_close, board.worker = stop.set, Mock()
    ui.DashboardWindow = Mock(return_value=board)
    if not focus.wait(8):
        raise RuntimeError("no parent focus")
    ui.run_dashboard(name, pid, stop, focus)
    ui.require_standard_user.assert_called_once()
    ui.dashboard_clients.assert_called_once()
    assert ui.dashboard_clients.call_args.args == (name, pid)
    assert ui.dashboard_clients.call_args.kwargs["lookup"](name) is None
    board.worker.shutdown.assert_called_once_with(wait=False, cancel_futures=True)
    root.lift.assert_called_once()
    root.destroy.assert_called_once()
    board.panels[0].dispose.assert_called_once()


def test_real_child_entry_uses_own_event_loop_and_cleans_up():
    import time
    from agent.tray.dashboard_process import DashboardProcess

    controller = DashboardProcess(NAME, SimpleNamespace(verified_pid=23), target=synthetic_dashboard)
    controller.bind_device("a")
    assert controller.open()
    try:
        assert controller.open()
        end = time.monotonic() + 8
        while controller.focus.is_set() and time.monotonic() < end:
            time.sleep(0.01)
        assert not controller.focus.is_set()
    finally:
        controller.bind_device(None)
        wait_exit(controller)


def failed_dashboard(*_):
    raise SystemExit(1)


def test_exit_without_parent_signal_can_be_reaped_without_restart():
    from agent.tray.dashboard_process import DashboardProcess

    controller = DashboardProcess(NAME, SimpleNamespace(verified_pid=23), target=failed_dashboard)
    controller.bind_device("a")
    assert controller.open()
    controller.process.join(10)
    assert controller.reap() == 1
    assert controller.device == "a" and controller.process is None
    assert controller.reap() is None


def test_real_spawn_focus_revoke_reopen_and_device_change():
    from agent.tray.dashboard_process import DashboardProcess

    controller = DashboardProcess(NAME, SimpleNamespace(verified_pid=23), target=worker)
    assert not controller.open()
    controller.bind_device("a")
    for successor in ("b", None):
        assert controller.open()
        child = controller.process
        try:
            assert child.pid != os.getpid() and not child.daemon
            assert controller.open() and controller.process is child
            controller.bind_device(successor)
            assert controller.stop.is_set()
            if child.is_alive():
                assert controller.process is child
        finally:
            controller.close()
            wait_exit(controller)
    assert not controller.open()


def test_child_has_only_scoped_clients_and_validated_service():
    from agent.tray.child_dashboard import dashboard_clients
    from agent.tray.dashboard_process import DashboardProcess

    assert set(vars(dashboard_clients(NAME, 23))) == {"report","requests","web","audit"}
    with pytest.raises(ValueError):
        DashboardProcess("OtherService", Mock())
    with pytest.raises(ValueError):
        dashboard_clients("OtherService", 23)


def test_stopping_child_cannot_be_refocused_or_replaced():
    from agent.tray.dashboard_process import DashboardProcess

    context = Mock()
    context.Event.side_effect = [Mock(), Mock()]
    process = context.Process.return_value
    process.is_alive.return_value = True
    controller = DashboardProcess(NAME, SimpleNamespace(verified_pid=23), context=context)
    controller.bind_device("a")
    assert controller.open()
    controller.bind_device("b")
    controller.stop.is_set.return_value = True
    assert not controller.open()
    controller.focus.set.assert_not_called()
    context.Process.assert_called_once()
    process.join.assert_not_called()
    process.terminate.assert_not_called()
    process.kill.assert_not_called()


def test_start_failure_does_not_leave_a_fake_running_handle():
    from agent.tray.dashboard_process import DashboardProcess

    context = Mock()
    context.Process.return_value.start.side_effect = OSError("synthetic launch failure")
    controller = DashboardProcess(NAME, SimpleNamespace(verified_pid=23), context=context)
    controller.bind_device("a")
    assert not controller.open()
    assert controller.process is None


@pytest.mark.parametrize("dead,stopped", [(True,False),(False,True)])
def test_shutdown_dominates_focus_and_disposes_all_panels(dead, stopped):
    from agent.tray.child_dashboard import DashboardWindow

    root, stop, focus, parent = Mock(), Mock(), Mock(), Mock()
    stop.is_set.return_value = stopped
    parent.is_alive.return_value = not dead
    focus.is_set.return_value = True
    board = DashboardWindow.__new__(DashboardWindow)
    board.window, board.panels, board.closed = root, (Mock(), Mock(), Mock(), Mock()), False
    board.on_close, board.worker = Mock(), Mock()
    board.job = None
    panels = board.panels
    board.tick(parent, stop, focus)
    board.close()
    root.lift.assert_not_called()
    root.after.assert_not_called()
    root.destroy.assert_called_once()
    board.on_close.assert_called_once()
    board.worker.shutdown.assert_called_once_with(wait=False, cancel_futures=True)
    for panel in panels:
        panel.dispose.assert_called_once()


def test_orphan_or_early_cancel_does_not_initialize_windows(monkeypatch):
    from agent.tray import child_dashboard

    parent, stop, focus = Mock(), Mock(), Mock()
    monkeypatch.setattr(multiprocessing, "parent_process", lambda: parent)
    check = Mock()
    monkeypatch.setattr(child_dashboard, "require_standard_user", check)
    for dead, stopped in ((True, False), (False, True)):
        parent.is_alive.return_value = not dead
        stop.is_set.return_value = stopped
        child_dashboard.run_dashboard(NAME, 23, stop, focus)
    check.assert_not_called()


@pytest.mark.parametrize("session,groups,allowed", [
    (1, [("S-1-5-32-545", 4)], True),
    (0, [], False),
    (3, [("S-1-5-32-544", 4)], False),
    (3, [("S-1-5-32-544", 16)], False),
])
def test_rejects_service_session_and_admin_even_if_group_is_deny_only(monkeypatch,session,groups,allowed):
    from agent.tray.child_dashboard import require_standard_user

    token = Mock()
    security = SimpleNamespace(OpenProcessToken=lambda *_:token,
        TokenSessionId=1,TokenGroups=2,GetTokenInformation=lambda _,key:{1:session,2:groups}[key],
        ConvertSidToStringSid=str)
    monkeypatch.setitem(sys.modules,"win32security",security)
    monkeypatch.setitem(sys.modules,"win32api",SimpleNamespace(GetCurrentProcess=lambda:1))
    monkeypatch.setitem(sys.modules,"win32con",SimpleNamespace(TOKEN_QUERY=8))
    if allowed:
        require_standard_user()
    else:
        with pytest.raises(PermissionError):
            require_standard_user()
    token.Close.assert_called_once()
