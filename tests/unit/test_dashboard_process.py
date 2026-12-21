"""Status UI must not host child panels or expose its sampling/setup capabilities."""
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from agent.tray.product import ProductWindow, clients_for

NAME = "OpenGuardKidsLab-" + "a" * 32
LIVE = dict(runtime="running", paired=True, device_id="device-a", state="connected",
            heartbeat="online")


def status_ui():
    ui = ProductWindow.__new__(ProductWindow)
    ui.closed = False
    ui.info = None
    ui.policy_notice = Mock()
    ui.window = Mock()
    ui.startup = Mock()
    ui.child = None
    ui.child_panels = ()
    ui.child_button = Mock()
    ui.child_button.instate.return_value = True
    ui.quota = Mock()
    ui.dashboard = Mock()
    ui.dashboard_notice = Mock()
    ui.dashboard.open.return_value = True
    return ui


def test_status_clients_only_expose_expected_scoped_capabilities(monkeypatch):
    from agent.tray.application_picker import TrayApplicationPicker

    clients = clients_for(NAME)
    assert set(vars(clients)) == {"setup", "quota", "app_picker", "appeal_client"}
    assert isinstance(clients.app_picker, TrayApplicationPicker)
    monkeypatch.setattr(clients.setup, "quota_pid", lambda: None)
    assert clients.appeal_client() is None


def test_open_child_delegates_without_tk_toplevel(monkeypatch):
    def forbidden(*_):
        pytest.fail("Status process created a Toplevel for the child")

    monkeypatch.setitem(sys.modules, "tkinter", SimpleNamespace(Toplevel=forbidden, ttk=Mock()))
    ui = status_ui()
    ui.on_state(LIVE)
    ui.open_child()
    ui.dashboard.open.assert_called_once_with()
    ui.quota.dispose.assert_not_called()


@pytest.mark.parametrize("change", [dict(state="reauthorize"), dict(state="untrusted"),
                                     dict(heartbeat="unauthorized"), dict(heartbeat="untrusted"),
                                     dict(runtime="failed"), dict(paired=False), dict(state="unavailable")])
def test_status_revocation_closes_child_independently(change):
    ui = status_ui()
    ui.on_state(LIVE)
    ui.on_state({**LIVE, **change})
    ui.child_button.state.assert_called_with(("disabled",))
    ui.dashboard.bind_device.assert_called_with(None)


def test_offline_still_scoped_and_does_not_enable_sampling():
    ui = status_ui()
    ui.on_state({**LIVE, "state":"offline", "heartbeat":"offline"})
    ui.dashboard.bind_device.assert_called_with("device-a")
    ui.child_button.state.assert_called_with(("!disabled",))
    ui.quota.dispose.assert_not_called()


def test_failure_to_launch_does_not_disable_status(monkeypatch):
    ui = status_ui()
    ui.child = Mock()
    monkeypatch.setitem(sys.modules, "tkinter", SimpleNamespace(ttk=Mock()))
    ui.dashboard.open.return_value = False
    ui.open_child()
    ui.dashboard_notice.configure.assert_called_once()
    assert ui.dashboard_notice.configure.call_args.kwargs["text"]
    ui.quota.dispose.assert_not_called()
    assert not ui.closed
