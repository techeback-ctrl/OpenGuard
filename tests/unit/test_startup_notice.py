"""NT1. Exercise the Status window without a real desktop, user or service."""
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from agent.service.setup_ipc import UNAVAILABLE
from agent.tray import product

RUNNING = dict(UNAVAILABLE, runtime="running", paired=True, state="connected",
               heartbeat="online", device_id="fixture-device")


class Label:
    def __init__(self, parent, **options):
        self.options = options
        self.mapped = False
        self.height, self.width = 64, 420
        self.resize = None

    def pack(self, **options):
        self.mapped = True

    def configure(self, **options):
        self.options.update(options)

    def bind(self, event, callback, **options):
        assert event == "<Configure>"
        self.resize = callback

    def winfo_viewable(self):
        return self.mapped

    def winfo_width(self):
        return self.width

    def winfo_reqwidth(self):
        return 400

    def winfo_height(self):
        return self.height

    def winfo_reqheight(self):
        return 60

    def destroy(self):
        self.mapped = False


@pytest.fixture
def status(monkeypatch):
    labels = []

    def label(*args, **kwargs):
        labels.append(Label(*args, **kwargs))
        return labels[-1]

    ttk = SimpleNamespace(Label=label, Button=Mock(), Frame=Mock())
    monkeypatch.setitem(sys.modules, "tkinter", SimpleNamespace(ttk=ttk))
    for name in ("SetupPanel", "NotificationIcon", "QuotaPanel", "WindowsSampler"):
        monkeypatch.setattr(product, name, Mock())
    product.NotificationIcon.return_value.poll.return_value = False
    product.NotificationIcon.return_value.stopped = False
    product.NotificationIcon.return_value.visible.return_value = True
    dashboard = Mock()
    dashboard.reap.return_value = None
    ui = product.ProductWindow(Mock(), Mock(), dashboard)
    ui.labels = labels
    return ui


def startup_labels(ui):
    labels = [label for label in ui.labels if "OpenGuard Kids" in label.options.get("text", "")]
    assert len(labels) == 2, "one persistent heading and explanation at launch"
    return labels


def test_notice_precedes_pairing_and_does_not_grant_consent(status):
    title, body = startup_labels(status)
    assert "đã mở" in title.options["text"] and "khởi động" not in title.options["text"]
    assert title.mapped and body.mapped
    for term in ("được phép", "tên ứng dụng", "thời gian", "tên miền", "phụ huynh",
                 "Góc của em", "xin thêm giờ", "báo chặn nhầm"):
        assert term in body.options["text"]
    status.clients.setup.pair.assert_not_called()
    assert status.quota is None


def test_status_polling_dashboard_and_icon_loss_do_not_replace_explanation(status):
    title, body = startup_labels(status)
    explanation = body.options["text"]
    for model in [RUNNING, RUNNING, dict(RUNNING, state="offline", heartbeat="offline")]:
        status.on_state(model)
        status.tick()
        assert "đã khởi động" in title.options["text"]
        status.open_child()
    status.icon.ready = False
    status.icon.stopped = True
    status.tick()
    assert "khay Windows" in status.icon_notice.options["text"]
    assert startup_labels(status) == [title, body] and body.options["text"] == explanation
    assert "fixture-device" not in str(body.options)
    status.dispose()
    assert not title.mapped and not body.mapped


@pytest.mark.parametrize("model", [UNAVAILABLE, dict(RUNNING, runtime="waiting", paired=False),
                                   dict(RUNNING, runtime="starting"), dict(RUNNING, runtime="failed"),
                                   dict(RUNNING, runtime="stopped"), dict(RUNNING, paired=False)])
def test_window_does_not_claim_running_service_after_loss_of_confirmation(status, model):
    status.on_state(RUNNING)
    status.on_state(model)
    title, body = startup_labels(status)
    assert "đã mở" in title.options["text"] and "khởi động" not in title.options["text"]
    assert body.mapped


def test_window_alone_keeps_quota_when_shell_loses_icon(status):
    status.on_state(RUNNING)
    status.icon.visible.return_value = status.icon.ready = False
    status.icon.stopped = True
    status.window.state.return_value = "normal"
    product.WindowsSampler.return_value.read.return_value = {"visible": True}
    status.tick()
    assert product.QuotaPanel.call_args.args[2].read()["visible"]
    status.app_picker.set_visible.assert_called_with(True)
    status.window.state.return_value = "iconic"
    status.tick()
    assert product.QuotaPanel.call_args.args[2].read()["visible"]
    status.window.deiconify.assert_not_called()


@pytest.mark.parametrize("fault", ["hidden", "too_short", "too_narrow", "destroyed"])
def test_sampling_will_not_begin_without_visible_notice(status, fault):
    status.on_state(RUNNING)
    sampler = product.QuotaPanel.call_args.args[2]
    title, body = startup_labels(status)
    if fault == "hidden":
        title.mapped = False
    if fault == "too_short":
        body.height = 59
    if fault == "too_narrow":
        body.width = 399
    if fault == "destroyed":
        body.winfo_viewable = Mock(side_effect=RuntimeError)
    result = sampler.read()
    assert result["locked"] and not result["visible"] and not result["foreground"]
    product.WindowsSampler.return_value.read.assert_not_called()


def test_notice_lost_during_sample_discards_result_and_can_recover(status):
    status.on_state(RUNNING)
    sampler = product.QuotaPanel.call_args.args[2]
    title, body = startup_labels(status)
    real = {"visible": True, "foreground": True, "idle_sec": 4, "locked": False, "sampled_ns": 1}

    def lose_notice():
        body.mapped = False
        return real

    reader = product.WindowsSampler.return_value.read
    reader.side_effect = lose_notice
    assert not sampler.read()["visible"]
    body.mapped = True
    reader.side_effect, reader.return_value = None, real
    assert sampler.read() == real
    assert reader.call_count == 2


def test_notice_wrap_tracks_current_widget_width(status):
    for label in startup_labels(status):
        for width in (636, 396, 782):
            label.resize(SimpleNamespace(width=width, widget=label))
            assert width - 24 <= label.options["wraplength"] < width


def test_x_keeps_tray_and_service_until_explicit_exit(status):
    status.on_state(RUNNING)
    status.window.protocol.assert_called_with("WM_DELETE_WINDOW", status.hide_to_tray)
    status.hide_to_tray()
    status.window.iconify.assert_not_called()
    status.window.withdraw.assert_called_once()
    status.icon.close.assert_not_called()
    status.quota.dispose.assert_not_called()
    status.window.state.return_value = "withdrawn"
    for label in startup_labels(status):
        label.mapped = False
    reader = product.WindowsSampler.return_value
    reader.read.return_value = {"visible": True}
    assert product.QuotaPanel.call_args.args[2].read()["visible"]
    status.icon.visible.return_value = False
    assert not product.QuotaPanel.call_args.args[2].read()["visible"]
    status.icon.ready = False
    status.tick()
    status.show_block_notice()
    status.window.deiconify.assert_not_called()
    status.window.lift.assert_not_called()
    status.window.state.return_value = "withdrawn"
    assert not product.QuotaPanel.call_args.args[2].read()["visible"]
    status.close()
    status.icon.close.assert_called_once()
    status.window.destroy.assert_called_once()


def test_no_withdraw_without_reachable_tray(status):
    status.icon.visible.return_value = False
    status.hide_to_tray()
    status.window.iconify.assert_not_called()
    status.window.withdraw.assert_not_called()


def test_restored_window_needs_visible_notice_again(status):
    status.on_state(RUNNING)
    status.hide_to_tray()
    status.restore()
    startup_labels(status)[1].mapped = False
    assert not product.QuotaPanel.call_args.args[2].read()["visible"]


def test_explorer_loss_never_raises_window_on_reconnect(status):
    status.on_state(RUNNING)
    status.hide_to_tray()
    status.window.state.return_value = "withdrawn"
    status.icon.ready = False
    status.icon.stopped = True
    status.icon.visible.return_value = False
    status.on_state(UNAVAILABLE)
    status.on_state(RUNNING)
    status.tick()
    status.window.deiconify.assert_not_called()
    status.window.lift.assert_not_called()
    status.icon.visible.return_value = True
    assert status.visible()
    status.icon.poll.return_value = True
    status.tick()
    status.window.deiconify.assert_called_once()


def test_minimized_expiry_reports_reason_without_activation(status):
    status.on_state(RUNNING)
    status.window.state.return_value = "iconic"
    status.quota.view = dict(mode="restricted", reason="quota_exhausted", remaining_sec=0, warning_sec=None)
    status.show_block_notice()
    assert "hết thời gian" in status.icon.notify.call_args.args[0]
    assert "hết thời gian" in status.window.title.call_args.args[0]
    status.window.deiconify.assert_not_called()
    status.window.lift.assert_not_called()
