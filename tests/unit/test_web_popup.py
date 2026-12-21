"""Synthetic foreground, IPC and UI. No real apps, DNS route or named pipes."""
import subprocess
import sys
from pathlib import Path
from threading import Event
from unittest.mock import Mock

import pytest

LIMIT = dict(mode="restricted", restricted=True, reason="quota_exhausted", grace_sec=0)
MODEL = dict(dns_routed=True, dns_ready=True, paired=True, runtime="running", state="connected",
             heartbeat="online", device_id="test", policy_version=1)
DENIED = {"quota": True, "recent": True}


def popup(monkeypatch):
    from agent.tray.web_popup import WebPopups
    dialog, client = Mock(), Mock()
    monkeypatch.setattr("agent.tray.popup_view.PopupView", dialog)
    client.list.return_value = {"status": "online", "requests": []}
    client.submit.side_effect = lambda data: {"status":"accepted", "request":data}
    ui = WebPopups(None, Mock(return_value=DENIED), lambda: client,
                   foreground=Mock(return_value=(55, 72)), clock=Mock(return_value=100))
    return ui, dialog, client


def probe(ui):
    ui.update(MODEL, LIMIT)
    ui.probe.result(timeout=2)
    ui.update(MODEL, LIMIT)


def test_web_only_on_dns_refusal_and_explicit_time_request(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    try:
        probe(ui)
        dialog.assert_called_once()
        card = dialog.call_args.args[1]
        assert card.art == "clock" and "trang web" in card.body.lower()
        assert card.action == "Xin thêm giờ"
        client.submit.assert_not_called()
        ui.start()
        ui.start()
        ui.request.result(timeout=2)
        ui.update(MODEL, LIMIT)
        client.submit.assert_called_once()
        data = client.submit.call_args.args[0]
        assert data["kind"] == "extra_time" and data["subject"] is None
        assert "Đã gửi" in dialog.return_value.feedback.call_args.args[0]
        ui.dismiss()
        ui.clock.return_value += 1
        ui.update(MODEL, LIMIT)
        assert ui.probe is None
        dialog.assert_called_once()
    finally:
        ui.close()


def test_inactive_grace_schedule_and_app_popup_never_start_a_probe(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    try:
        for view in ({}, dict(LIMIT, reason="manual"), dict(LIMIT, reason="schedule"),
                     dict(LIMIT, mode="grace", grace_sec=35), dict(LIMIT, restricted=False)):
            ui.update(MODEL, view)
        for values in (dict(dns_routed=False), dict(paired=False), dict(heartbeat="untrusted")):
            ui.update(dict(MODEL, **values), LIMIT)
        ui.update(MODEL, LIMIT, app_open=True)
        assert ui.probe is None
        ui.read.assert_not_called()
        dialog.assert_not_called()
    finally:
        ui.close()


@pytest.mark.parametrize("fault", ["no_refusal", "background", "switch", "ipc_failure", "stale", "new_policy"])
def test_no_cross_session_or_false_notice(monkeypatch, fault):
    ui, dialog, client = popup(monkeypatch)
    try:
        if fault == "no_refusal":
            ui.read.return_value = {"quota":True,"recent":False}
        if fault == "background":
            ui.foreground.return_value = None
        if fault == "ipc_failure":
            ui.read.side_effect = OSError
        ui.update(MODEL, LIMIT)
        ui.probe.exception(timeout=2)
        if fault == "switch":
            ui.foreground.return_value = (55, 99)
        if fault == "stale":
            ui.clock.return_value += 4
        model = dict(MODEL, policy_version=2) if fault == "new_policy" else MODEL
        ui.update(model, LIMIT)
        dialog.assert_not_called()
        client.submit.assert_not_called()
    finally:
        ui.close()


def test_popup_gives_way_to_app_and_cancels_on_unlock(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    try:
        probe(ui)
        ui.update(MODEL, LIMIT, app_open=True)
        dialog.return_value.close.assert_called_once()
        ui.clock.return_value += 20
        probe(ui)
        ui.update(MODEL, {"mode":"allowed"})
        assert dialog.return_value.close.call_count == 2
        ui.start()
        client.submit.assert_not_called()
    finally:
        ui.close()


def test_verify_browser_without_content_or_specific_extension():
    from agent.tray.web_foreground import browser
    for name in ("msedge.exe", "chrome.exe", "CocCoc.exe", "browser.exe", "brave.exe", "opera.exe"):
        assert browser(name, "Chrome_WidgetWin_1")
    assert browser("firefox.exe", "MozillaWindowClass")
    assert browser("other.exe", "Other", default=lambda: True)
    assert not browser("discord.exe", "Chrome_WidgetWin_1", default=lambda: False)


@pytest.mark.parametrize("exe,cls", [
    ("chrome.exe", "Chrome_WidgetWin_1"), ("firefox.exe", "MozillaWindowClass"),
    ("browser.exe", "Chrome_WidgetWin_1"), ("msedge.exe", "Chrome_WidgetWin_1"),
])
def test_foreground_requires_recent_same_user_interaction(monkeypatch, exe, cls):
    from agent.tray import web_foreground as fg
    gui = Mock()
    gui.GetForegroundWindow.return_value = 35
    gui.IsIconic.return_value = False
    gui.GetClassName.return_value = cls
    processes = Mock()
    processes.GetWindowThreadProcessId.return_value = (9, 42)
    psutil = Mock()
    psutil.Process.return_value.name.return_value = exe
    monkeypatch.setitem(sys.modules, "psutil", psutil)
    monkeypatch.setitem(sys.modules, "win32gui", gui)
    monkeypatch.setitem(sys.modules, "win32process", processes)
    monkeypatch.setattr(fg, "caller", lambda: ("sid", 2))
    monkeypatch.setattr(fg, "read_idle", lambda: 0)
    monkeypatch.setattr(fg, "same_user", lambda pid, expected: (pid, expected) == (42, ("sid", 2)))
    monkeypatch.setattr(fg, "session_active", lambda session: session == 2)
    monkeypatch.setattr(fg, "default_input_desktop", lambda: True)
    assert fg.foreground_browser() == (35, 42)
    gui.GetWindowText.assert_not_called()
    monkeypatch.setattr(fg, "read_idle", lambda: 8)
    assert fg.foreground_browser() is None
    monkeypatch.setattr(fg, "read_idle", lambda: 0)
    monkeypatch.setattr(fg, "same_user", lambda *_: False)
    assert fg.foreground_browser() is None


def test_read_is_bound_to_confirmed_service_and_never_mutates_setup():
    from agent.tray.scm_client import ScmSetupClient
    channel = Mock()
    channel.return_value.exchange.return_value = DENIED
    source = ScmSetupClient("OpenGuardKidsLab", "ogk-report-lab", lookup=Mock(return_value=22), client=channel)
    assert source.read_web_notice() is None
    source._verified = (22, "running")
    assert source.read_web_notice() == DENIED
    channel.return_value.exchange.assert_called_once_with({"operation":"web_notice"})
    channel.return_value.exchange.side_effect = lambda _: (setattr(source.lookup, "return_value", 23) or DENIED)
    assert source.read_web_notice() is None
    assert source.quota_pid() == 22


def test_status_and_pairing_get_priority_over_web_checks():
    from agent.tray.scm_client import ScmSetupClient
    channel = Mock()
    source = ScmSetupClient("OpenGuardKidsLab", "ogk-report-lab", lookup=lambda _: 42, client=channel)
    source._verified = (42, "running")
    channel.return_value.exchange.return_value = DENIED

    def read_status():
        assert source.read_web_notice() is None
        return MODEL

    channel.return_value.status.side_effect = read_status
    assert source.status() == MODEL
    channel.return_value.exchange.assert_not_called()


def test_time_request_cancelled_when_session_lost_during_lookup(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    entered, release = Event(), Event()

    def read():
        entered.set()
        release.wait(3)
        return {"status":"online", "requests":[]}

    client.list.side_effect = read
    try:
        probe(ui)
        ui.start()
        assert entered.wait(2)
        task = ui.request
        ui.update(MODEL, {"mode":"safe_stop"})
        release.set()
        task.result(timeout=2)
        client.submit.assert_not_called()
        dialog.return_value.close.assert_called_once()
    finally:
        release.set()
        ui.close()


def test_product_dispatch_keeps_popup_errors_out_of_status_and_app_guard(monkeypatch):
    from agent.tray.product import ProductWindow
    from agent.tray.web_popup import WebPopups
    status = ProductWindow.__new__(ProductWindow)
    status.window, status.clients, status.setup, status.quota = Mock(), Mock(), Mock(), Mock()
    status.web_popups = None
    status.setup.model = MODEL
    status.quota.view, status.quota.inactive = LIMIT, False
    status.quota.popups.dialog = None
    update = Mock(side_effect=RuntimeError("optional popup unavailable"))
    monkeypatch.setattr(WebPopups, "update", update)
    status.poll_web_popup()
    update.assert_called_once_with(MODEL, LIMIT, app_open=False)
    status.quota.guard.update.assert_not_called()
    status.quota.popups.update.assert_not_called()
    status.quota.popups.dialog = Mock()
    status.poll_web_popup()
    update.assert_called_with(MODEL, LIMIT, app_open=True)
    status.stop_web_popup()
    assert status.web_popups is None


@pytest.mark.parametrize("entry,forbidden", [
    ("agent.tray.web_popup", ("agent.tray.app_popup", "agent.tray.game_guard", "agent.tray.app_appeal")),
    ("agent.tray.app_popup", ("agent.tray.web_popup", "agent.dns.web_signal", "agent.dns.windows")),
])
def test_controllers_load_independently(entry, forbidden):
    source = f"import sys, {entry}\nassert not set({forbidden!r}).intersection(sys.modules)"
    subprocess.run([sys.executable, "-B", "-c", source], check=True, timeout=15,
                   cwd=Path(__file__).resolve().parents[2])

OPEN = dict(mode="allowed", restricted=False, reason="quota_available", grace_sec=0)
NOTICE = dict(kind="domain", reason="block_parent", subject="example.org")


@pytest.mark.parametrize("case", ["send", "changed", "pending", "invalid", "schedule", "background"])
def test_domain_popup(monkeypatch, case):
    ui, dialog, client = popup(monkeypatch)
    value = NOTICE.copy()
    if case == "invalid":
        value["subject"] = "https://example.org/path"
    if case == "schedule":
        value["reason"] = "schedule"
    if case == "background":
        ui.foreground.return_value = None
    ui.read.return_value = {"notice": value}
    try:
        ui.update(MODEL, OPEN)
        assert ui.probe is not None
        ui.probe.result(timeout=2)
        ui.update(MODEL, OPEN)
        client.submit.assert_not_called()
        if case in ("invalid", "schedule", "background"):
            dialog.assert_not_called()
            return
        card = dialog.call_args.args[1]
        assert (card.art, card.subtitle, card.action) == ("shield", "example.org", "Báo chặn nhầm")
        if case == "changed":
            ui.update(dict(MODEL, policy_version=2), OPEN)
            ui.start()
            client.submit.assert_not_called()
            dialog.return_value.close.assert_called_once()
            return
        if case == "pending":
            client.list.return_value["requests"] = [dict(status="pending", subject_type="domain",
                                                         subject="example.org")]
        ui.start()
        ui.start()
        ui.request.result(timeout=2)
        if case == "send":
            client.submit.assert_called_once()
            data = client.submit.call_args.args[0]
            assert data["kind"] == "mistaken_block" and data["subject_type"] == "domain"
            assert data["subject"] == "example.org"
        else:
            client.submit.assert_not_called()
        ui.update(MODEL, LIMIT)
        dialog.return_value.close.assert_called_once()
    finally:
        ui.close()


def test_quota_study_sends_displayed_domain_without_typing(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    ui.read.return_value = dict(DENIED, domains=["example.org"])
    try:
        probe(ui)
        assert dialog.call_args.args[1].subtitle == "example.org"
        client.submit.assert_not_called()
        dialog.call_args.kwargs["study"]()
        ui.request.result(timeout=2)
        client.submit.assert_called_once()
        data = client.submit.call_args.args[0]
        assert data["subject_type"] == "domain" and data["subject"] == "example.org"
        assert data["kind"] == "mistaken_block"
    finally:
        ui.close()


def test_no_manual_domain_or_guessed_site(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    try:
        probe(ui)
        assert dialog.call_args.kwargs["study"] is None
        client.submit.assert_not_called()
    finally:
        ui.close()


def test_two_sites_require_selection_from_verified_list(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    ui.read.return_value = dict(DENIED, domains=["example.org", "example.com"])
    try:
        probe(ui)
        assert dialog.call_args.args[1].domains == ("example.org", "example.com")
        send = dialog.call_args.kwargs["study"]
        send("other.org")
        client.submit.assert_not_called()
        send("example.com")
        ui.request.result(timeout=2)
        assert client.submit.call_args.args[0]["subject"] == "example.com"
    finally:
        ui.close()


def test_loading_visible_while_waiting_for_delayed_dns(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    ui.read.side_effect = [DENIED, dict(DENIED, domains=["example.org"])]
    try:
        probe(ui)
        assert "Đang lấy tên miền…" in dialog.call_args.args[1].body
        assert dialog.call_args.kwargs["study"] is None
        ui.update(MODEL, LIMIT)
        ui.probe.result(timeout=2)
        ui.update(MODEL, LIMIT)
        assert dialog.return_value.replace.call_args.args[0].subtitle == "example.org"
        client.submit.assert_not_called()
    finally:
        ui.close()


@pytest.mark.parametrize("named", [False, True])
def test_quota_dialog_keeps_verified_domain_until_scope_change(monkeypatch, named):
    ui, dialog, client = popup(monkeypatch)
    if named:
        ui.read.return_value = dict(DENIED, domains=["example.org"])
    try:
        probe(ui)
        ui.clock.return_value += 65
        ui.update(MODEL, LIMIT)
        dialog.return_value.close.assert_not_called()
        client.submit.assert_not_called()
        if named:
            dialog.return_value.replace.assert_not_called()
            dialog.call_args.kwargs["study"]()
        else:
            ui.start()
        ui.request.result(timeout=2)
        sent = client.submit.call_args.args[0]
        assert sent["subject"] == ("example.org" if named else None)
        assert sent["kind"] == ("mistaken_block" if named else "extra_time")
        ui.update(MODEL, OPEN)
        dialog.return_value.close.assert_called_once()
    finally:
        ui.close()


def test_slow_observation_disables_actions_until_reconfirmed(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    ui.read.return_value = dict(DENIED, domains=["example.org"])
    try:
        probe(ui)
        ui.update(MODEL, dict(mode="safe_stop", reason="stale"))
        dialog.return_value.close.assert_not_called()
        ui.start()
        assert ui.request is None
        ui.update(MODEL, LIMIT)
        ui.start()
        ui.request.result(timeout=2)
        client.submit.assert_called_once()
        ui.update(dict(MODEL, paired=False), LIMIT)
        dialog.return_value.close.assert_called_once()
    finally:
        ui.close()


def test_domain_arrives_after_generic_popup(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    try:
        probe(ui)
        ui.read.return_value = dict(DENIED, domains=["alibabacloud.com"])
        ui.clock.return_value += .25
        ui.update(MODEL, LIMIT)
        assert ui.probe is not None
        ui.probe.result(timeout=2)
        ui.update(MODEL, LIMIT)
        replace = dialog.return_value.replace
        assert replace.call_args.args[0].subtitle == "alibabacloud.com"
        replace.call_args.kwargs["study"]()
        ui.request.result(timeout=2)
        assert client.submit.call_args.args[0]["subject"] == "alibabacloud.com"
        dialog.return_value.close.assert_not_called()
    finally:
        ui.close()


def test_domain_timeout_replaces_loading_once_without_dismissal(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    try:
        probe(ui)
        ui.clock.return_value += 3
        ui.update(MODEL, LIMIT)
        replacement = dialog.return_value.replace
        assert "Đang xác định" in replacement.call_args.args[0].body
        ui.clock.return_value += 7
        ui.update(MODEL, LIMIT)
        ui.update(MODEL, LIMIT)
        assert replacement.call_count == 2
        assert "Chưa xác định" in replacement.call_args.args[0].body
        assert replacement.call_args.kwargs.get("study") is None
        retry = replacement.call_args.kwargs["retry"]
        ui.read.return_value = dict(DENIED, domains=["alibabacloud.com"])
        retry()
        assert "Đang lấy tên miền" in replacement.call_args.args[0].body
        ui.update(MODEL, LIMIT)
        ui.probe.result(timeout=2)
        ui.update(MODEL, LIMIT)
        assert replacement.call_args.args[0].subtitle == "alibabacloud.com"
        dialog.return_value.close.assert_not_called()
        client.submit.assert_not_called()
    finally:
        ui.close()

@pytest.mark.parametrize("reason", ["observation_unavailable", "time_or_visibility_unavailable"])
def test_transient_quota_sample_hides_site_without_closing(monkeypatch, reason):
    ui, dialog, client = popup(monkeypatch)
    try:
        ui.read.return_value = dict(DENIED, domains=["example.org"])
        probe(ui)
        ui.update(MODEL, dict(mode="safe_stop", reason=reason))
        dialog.return_value.close.assert_not_called()
        assert ui.paused and not ui.named
        ui.start()
        assert ui.request is None
        ui.update(MODEL, LIMIT)
        ui.probe.result(timeout=2)
        ui.update(MODEL, LIMIT)
        assert ui.named
        ui.update(MODEL, dict(mode="safe_stop", reason=reason, clock_anomaly=True))
        dialog.return_value.close.assert_called_once()
    finally:
        ui.close()
