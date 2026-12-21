"""Synthetic foreground events and requests. No real desktop or network actions."""
from unittest.mock import Mock, patch

import pytest

from agent.tray.app_popup import ApplicationPopups
from agent.tray.game_guard import GameGuard
from agent.tray.quota import QuotaPanel
from agent.tray.requests import RESULTS

LIMIT = dict(mode="restricted", reason="quota_exhausted", restricted=True)
APP = "StudyGame.exe"
EVENT = ("quota_exhausted", APP)


@pytest.fixture
def panel(monkeypatch):
    ui = QuotaPanel.__new__(QuotaPanel)
    ui.view, ui.appeal = LIMIT.copy(), None
    ui.guard, ui.guard_notice, ui.on_notice = Mock(), Mock(), Mock()
    ui.guard.appeal_name = None
    ui.guard.update.return_value = "Đã yêu cầu thu nhỏ " + APP
    ui.guard.popup_event.return_value = EVENT
    ui.client, ui.dialogs, ui.clock = Mock(), Mock(), Mock(return_value=10)
    ui.client.list.return_value = dict(status="online", requests=[])
    ui.client.submit.side_effect = lambda data: dict(status="accepted", request=data)
    monkeypatch.setattr("agent.tray.popup_view.PopupView", ui.dialogs)
    monkeypatch.setattr("agent.tray.app_popup.monotonic", ui.clock)
    ui.popups = ApplicationPopups(None, lambda: ui.client, None)
    try:
        yield ui
    finally:
        ui.popups.close()


@pytest.mark.parametrize("error", [None, OSError("temporary lookup failure")])
def test_background_checks_stay_silent_and_next_real_block_still_shows(panel, error):
    guard = panel.guard = GameGuard()
    try:
        clock = Mock(return_value=1)
        with patch("agent.tray.game_guard.time", monotonic=clock), patch.object(guard.pool, "submit") as submit:
            work = submit.return_value
            work.done.return_value = True
            work.exception.return_value = error
            work.result.return_value = None
            for tick in range(60):
                clock.return_value = 1 + tick / 5
                panel.update_guard_notice()
            assert submit.call_count == 60
            panel.dialogs.assert_not_called()
            panel.on_notice.assert_not_called()
            assert not any(call.kwargs["text"] for call in panel.guard_notice.configure.call_args_list)
            work.exception.return_value = None
            work.result.return_value = ("limit", APP)
            panel.update_guard_notice()
            panel.dialogs.assert_called_once()
            panel.on_notice.assert_not_called()
            panel.popups.start()
            assert panel.popups.future.result(timeout=2) == "accepted"
            work.result.return_value = None
            panel.update_guard_notice()
            panel.dialogs.return_value.feedback.assert_called_with(RESULTS["accepted"])
            panel.popups.dismiss()
            for tick in range(60, 120):
                clock.return_value = 1 + tick / 5
                panel.update_guard_notice()
            panel.dialogs.assert_called_once()
            panel.on_notice.assert_not_called()
            assert submit.call_count == 122
    finally:
        guard.close()


def test_acknowledged_repeated_event_does_not_ask_again(panel):
    panel.update_guard_notice()
    panel.dialogs.call_args.args[3]()
    for tick in range(11, 80):
        panel.clock.return_value = tick
        panel.update_guard_notice()
    assert panel.dialogs.call_count == 1
    panel.on_notice.assert_not_called()
    panel.client.submit.assert_not_called()


def test_dismiss_after_server_reply_before_next_ui_tick(panel):
    panel.update_guard_notice()
    panel.popups.start()
    assert panel.popups.future.result(timeout=2) == "accepted"
    panel.popups.dismiss()
    panel.update_guard_notice()
    assert panel.dialogs.call_count == 1
    panel.on_notice.assert_not_called()


def test_duplicate_block_neither_steals_focus_nor_extends_action_deadline(panel):
    panel.update_guard_notice()
    original = panel.popups.expires
    for t in (11, 15, 20, 39):
        panel.clock.return_value = t
        panel.update_guard_notice()
    panel.dialogs.assert_called_once()
    panel.dialogs.return_value.window.lift.assert_not_called()
    assert panel.popups.expires == original
    panel.on_notice.assert_not_called()
    panel.clock.return_value = original
    panel.update_guard_notice()
    panel.dialogs.return_value.close.assert_called_once()
    panel.dialogs.assert_called_once()


@pytest.mark.parametrize("study", [False, True])
@pytest.mark.parametrize("status", ["accepted", "pending"])
def test_after_request_repeated_blocks_do_not_reopen_or_repost(panel, study, status):
    if status == "pending":
        panel.client.list.return_value["requests"] = [
            dict(kind="extra_time", status="pending"),
            dict(subject_type="app", subject=APP.lower(), status="pending")]
    panel.update_guard_notice()
    panel.popups.start(study=study)
    panel.popups.future.result(timeout=2)
    panel.update_guard_notice()
    panel.dialogs.return_value.feedback.assert_called_with(RESULTS[status])
    panel.popups.dismiss()
    for t in range(11, 80):
        panel.clock.return_value = t
        panel.update_guard_notice()
    assert panel.guard.update.call_count == 71
    assert panel.client.submit.call_count == (status == "accepted")
    panel.dialogs.assert_called_once()
    panel.on_notice.assert_not_called()
    panel.guard.popup_event.return_value = ("quota_exhausted", "Other.exe")
    panel.update_guard_notice()
    assert panel.dialogs.call_count == 2
    panel.guard.popup_event.return_value = EVENT
    panel.update_guard_notice()
    assert panel.dialogs.call_count == 2
    panel.clock.return_value = 111
    panel.update_guard_notice()
    assert panel.dialogs.call_count == 3


@pytest.mark.parametrize("reset", [dict(mode="safe_stop"), dict(mode="allowed"),
                                   dict(mode="restricted", reason="schedule")])
def test_quiet_period_ends_on_session_or_limit_change(panel, reset):
    panel.update_guard_notice()
    panel.popups.start()
    panel.popups.future.result(timeout=2)
    panel.update_guard_notice()
    panel.popups.dismiss()
    panel.popups.update(reset, None)
    panel.update_guard_notice()
    assert panel.dialogs.call_count == 2


def test_failed_send_allows_manual_retry(panel):
    panel.client.list.return_value = dict(status="offline")
    panel.update_guard_notice()
    panel.popups.start()
    panel.popups.future.result(timeout=2)
    panel.update_guard_notice()
    panel.dialogs.return_value.feedback.assert_called_with(RESULTS["offline"])
    panel.popups.dismiss()
    panel.update_guard_notice()
    assert panel.dialogs.call_count == 2
    panel.client.submit.assert_not_called()


def test_manual_lock_keeps_windows_notice(panel):
    panel.view["reason"] = "manual"
    panel.guard.popup_event.return_value = None
    panel.update_guard_notice()
    panel.dialogs.assert_not_called()
    panel.on_notice.assert_called_once_with(panel.guard.update.return_value)
