"""App-only notice routing. No Windows actions, service, or browser."""
from unittest.mock import Mock

from agent.tray.game_guard import GameGuard

LIMIT = dict(mode="restricted", restricted=True, reason="quota_exhausted")
APP = "RobloxPlayerBeta.exe"


def test_guard_distinguishes_time_and_app_events():
    guard = GameGuard()
    try:
        guard._notice(("limit", APP), 1)
        assert guard.popup_event(LIMIT) == ("quota_exhausted", APP)
        assert guard.popup_event(dict(LIMIT, reason="manual")) is None
        guard._notice(("limit", APP), 5)
        assert guard.popup_event(dict(LIMIT, reason="schedule")) == ("schedule", APP)
        guard._notice(APP, 9)
        assert guard.popup_event(dict(mode="allowed")) == ("app_rule", APP)
        guard._notice(None, 13)
        assert guard.popup_event(LIMIT) is None
    finally:
        guard.close()


def test_three_app_cards_and_schedule():
    from agent.tray.popup_model import app_card, format_schedule
    quota = app_card("quota_exhausted", APP)
    assert "Roblox" in quota.body and quota.action == "Xin thêm giờ"
    assert app_card("app_rule", "Zalo.exe").action == "Báo chặn nhầm"
    assert app_card("schedule", APP).action == "Xem lịch sử dụng"
    assert app_card("manual", APP) is None
    assert app_card("schedule", "msedge.exe") is None
    days = format_schedule("1"*2 + "0"*44 + "11" + "0"*240 + "1"*48)
    assert "00:00–01:00" in days and "23:00–24:00" in days and "Cả ngày" in days
    assert "Chủ nhật" in days and "Thứ hai" in days
    assert format_schedule("0"*335) is None


def test_schedule_read_requires_matching_session_and_fresh_policy(monkeypatch):
    from agent.service.quota_ipc import QuotaPipe
    monkeypatch.setattr("agent.service.ipc.safe_sid", lambda s: s)
    provider = Mock(return_value="1"*336)
    pipe = QuotaPipe("test", "S-1-5-21-1-2-3-1001", 3, Mock(), schedule=provider)
    request = {"operation":"child_schedule"}
    assert pipe.dispatch(request, ("other",3)).get("schedule") is None
    assert pipe.dispatch(dict(request, pid=5), pipe.expected).get("schedule") is None
    provider.assert_not_called()
    assert pipe.dispatch(request, pipe.expected) == {"schedule": "1"*336}
    provider.return_value = "bad"
    assert pipe.dispatch(request, pipe.expected) == {"schedule": None}


def test_extra_time_click_never_grants_locally_or_reposts_pending():
    from agent.tray.time_request import request_time
    client = Mock()
    client.list.return_value = {"status":"online", "requests":[]}
    client.submit.side_effect = lambda data: dict(status="accepted", request=data)
    assert request_time(client, lambda: True) == "accepted"
    payload = client.submit.call_args.args[0]
    assert payload["kind"] == "extra_time" and payload["subject"] is None
    assert request_time(client, lambda: False) != "accepted"
    client.list.return_value["requests"] = [dict(payload,status="pending")]
    assert request_time(client, lambda: True) == "pending"
    client.submit.assert_called_once()


def test_popup_exception_does_not_break_status_or_tray():
    from agent.tray.quota import QuotaPanel
    ui = QuotaPanel.__new__(QuotaPanel)
    ui.guard = Mock()
    ui.guard.update.return_value = "existing notice"
    ui.guard.appeal_name = None
    ui.guard.popup_event.return_value = ("schedule", APP)
    ui.on_notice, ui.guard_notice, ui.popups = Mock(), Mock(), Mock()
    ui.appeal, ui.view = None, LIMIT
    ui.popups.update.side_effect = RuntimeError("synthetic UI failure")
    ui.update_guard_notice()
    ui.popups.update.assert_called_once()
    ui.on_notice.assert_called_once_with("existing notice")
    ui.guard_notice.configure.assert_called_once_with(text="existing notice")


def test_dialog_is_singleton_click_once_and_close_on_session_loss(monkeypatch):
    from agent.tray.app_popup import ApplicationPopups
    dialog, factory, schedule = Mock(), Mock(), Mock(return_value="1"*336)
    monkeypatch.setattr("agent.tray.popup_view.PopupView", dialog)
    ui = ApplicationPopups(None, factory, schedule)
    state = dict(LIMIT, reason="schedule")
    try:
        for _ in range(3):
            ui.update(state, ("schedule", APP))
        dialog.assert_called_once()
        schedule.assert_not_called()
        ui.start()
        ui.future.result(timeout=2)
        ui.update(state, None)
        ui.start()
        schedule.assert_called_once()
        factory.assert_not_called()
        assert "Thứ hai" in dialog.return_value.feedback.call_args.args[0]
        ui.update({"mode":"safe_stop"}, None)
        dialog.return_value.close.assert_called_once()
    finally:
        ui.close()


def test_schedule_reader_rechecks_generation_and_restriction():
    from agent.service.runtime import ServiceRuntime
    service = ServiceRuntime.__new__(ServiceRuntime)
    service.quota = Mock()
    service.quota.activity_policy.return_value = {"schedule": "1"*336}
    service.quota.status.return_value = LIMIT
    service._application_scope = Mock(side_effect=[1, 2, 2, 2, 2, 2])
    assert service._child_schedule() is None
    assert service._child_schedule() == "1"*336
    service.quota.status.return_value = {"mode": "allowed"}
    assert service._child_schedule() is None


def test_schedule_provider_failure_does_not_interrupt_existing_quota_pipe(monkeypatch):
    from agent.service.quota_ipc import QuotaPipe
    monkeypatch.setattr("agent.service.ipc.safe_sid", lambda s: s)
    unavailable = Mock(side_effect=RuntimeError("lost session"))
    pipe = QuotaPipe("test", "S-1-5-21-1-2-3-1001", 3, lambda sample: LIMIT, schedule=unavailable)
    assert pipe.dispatch({"operation":"child_schedule"}, pipe.expected) == {"schedule": None}
    assert pipe.dispatch({"operation":"quota_observe","sample":{}}, pipe.expected) == LIMIT


def test_closed_popup_cannot_prevent_remaining_status_cleanup():
    from agent.tray.quota import QuotaPanel
    ui = QuotaPanel.__new__(QuotaPanel)
    ui.closed, ui.job, ui.future, ui.generation = False, None, None, 4
    ui.executor, ui.popups, ui.block_notice = Mock(), Mock(), Mock()
    ui.popups.close.side_effect = RuntimeError("already destroyed")
    ui.dispose()
    ui.dispose()
    assert ui.closed and ui.inactive and ui.generation == 5
    ui.block_notice.dispose.assert_called_once()
    ui.popups.close.assert_called_once()


def test_quota_study_only_requests_named_app(monkeypatch):
    from agent.tray.app_popup import ApplicationPopups
    dialog, client = Mock(), Mock()
    monkeypatch.setattr("agent.tray.popup_view.PopupView", dialog)
    client.list.return_value = dict(status="online", requests=[])
    client.submit.side_effect = lambda data: dict(status="accepted", request=data)
    ui = ApplicationPopups(None, lambda: client, None)
    try:
        ui.update(LIMIT, ("quota_exhausted", APP))
        client.submit.assert_not_called()
        dialog.call_args.kwargs["study"]()
        ui.start()
        ui.future.result(timeout=2)
        client.submit.assert_called_once()
        data = client.submit.call_args.args[0]
        assert data["kind"] == "mistaken_block" and data["subject"] == APP.lower()
    finally:
        ui.close()
