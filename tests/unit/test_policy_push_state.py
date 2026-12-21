"""Verify scope, activation and the child's informational notice."""
import json
import sys
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from agent.sync.policy_push import PolicyPush
from agent.tray.policy_notice import PolicyNotice


@pytest.mark.parametrize("exit_path", ["send", "close", "write_error"])
def test_socket_reader_waits_for_upgrade_or_close(monkeypatch, exit_path):
    from shared.wss_client import UpgradeFirstConnection, ClientConnection

    reading = threading.Event()
    monkeypatch.setattr(ClientConnection, "__init__", lambda self: None)
    monkeypatch.setattr(ClientConnection, "recv_events", lambda self: reading.set())
    monkeypatch.setattr(ClientConnection, "close_socket", lambda self: None)

    def send(connection):
        assert not reading.is_set()
        if exit_path == "write_error":
            raise OSError("synthetic connection failure")

    monkeypatch.setattr(ClientConnection, "send_data", send)
    connection = UpgradeFirstConnection()
    reader = threading.Thread(target=connection.recv_events, daemon=True)
    reader.start()
    assert not reading.wait(.025)
    if exit_path == "close":
        connection.close_socket()
    elif exit_path == "write_error":
        with pytest.raises(OSError):
            connection.send_data()
    else:
        connection.send_data()
    reader.join(1)
    assert reading.is_set() and not reader.is_alive()


@pytest.fixture
def client():
    quota = Mock(generation=1)
    quota.runtime.engine.cache = SimpleNamespace(device="device", child="child")
    return PolicyPush(SimpleNamespace(host="localhost", port=443), quota)


def hint(**changes):
    return json.dumps(dict({"type": "policy_version", "version": 2,
                            "child_id": "child", "device_id": "device"}, **changes))


@pytest.mark.parametrize("change", [{"device_id":"other"}, {"child_id":"other"}, {"version":True},
                                    {"version":0}, {"version":2**63}, {"extra":1}, {"type":"lock"}])
def test_invalid_hint_never_triggers_refresh(client, change):
    ws = Mock()
    with pytest.raises(ValueError):
        client.receive(ws, "access", lambda: True, Mock(), raw=hint(**change))
    ws.send.assert_not_called()
    client.quota.confirm_reconnect.assert_not_called()


@pytest.mark.parametrize("reason", ["hidden", "stale", "failed", "newer", "interrupted"])
def test_no_success_without_matching_live_tick(client, reason):
    quota = client.quota
    quota.ready_for_recheck.return_value = reason != "hidden"
    quota.applied_version.return_value = 3 if reason == "newer" else None
    quota.confirm_reconnect.return_value = reason != "failed"
    stop = Mock()
    stop.wait.return_value = True
    result = client.apply(2, "access", lambda: reason != "interrupted", stop)
    assert result == ("failed" if reason == "failed" else "pending")
    quota.tick.assert_not_called()


def test_scope_loss_between_check_and_send(client):
    client.quota.applied_version.side_effect = [2, None]
    ws = Mock()
    ws.recv.return_value = '{"type":"policy_receipt","version":2,"outcome":"confirmed"}'
    client.receive(ws, "access", lambda: True, Mock(), raw=hint())
    assert json.loads(ws.send.call_args.args[0])["result"] == "pending"


def test_notice_single_action_no_duplicate_or_policy_control(monkeypatch):
    tk = Mock()
    monkeypatch.setitem(sys.modules, "tkinter", tk)
    notice = PolicyNotice(Mock())
    model = dict(device_id="fixture", heartbeat="online", policy_version=4)
    notice.update(model, False)
    notice.update(dict(model, policy_version=None), True)
    notice.update(dict(model, heartbeat="offline"), True)
    tk.Toplevel.assert_not_called()
    notice.update(model, True)
    notice.update(model, True)
    tk.Toplevel.assert_called_once()
    tk.ttk.Button.assert_called_once()
    assert tk.ttk.Button.call_args.kwargs["text"] == "Đã biết"
    assert "Lịch sử" in tk.ttk.Label.call_args.kwargs["text"]
    tk.ttk.Button.call_args.kwargs["command"]()
    assert notice.window is None
    notice.update(model, True)
    notice.update(dict(model, policy_version=3), True)
    tk.Toplevel.assert_called_once()
    notice.update(dict(model, policy_version=5), True)
    assert tk.Toplevel.call_count == 2
    notice.update(model, False)
    assert notice.window is None
