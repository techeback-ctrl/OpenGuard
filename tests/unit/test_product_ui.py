"""Visibility fail-safe and sanitized connection labels."""
from agent.tray.notification import VisibleSampler
from agent.tray.setup import status_text
from agent.service.setup_ipc import UNAVAILABLE


def test_icon_failure_disables_visible_scope():
    class Sampler:
        def read(self):
            return {"visible":True,"foreground":True,"locked":False,"idle_sec":1,"sampled_ns":7}
    class Icon:
        ready=False
        def visible(self):
            return self.ready
    icon=Icon()
    sampler=VisibleSampler(Sampler(),icon)
    value=sampler.read()
    assert not value["visible"] and not value["foreground"] and value["idle_sec"]==300
    icon.ready=True
    assert sampler.read()==Sampler().read()


def test_status_does_not_invent_policy_or_network():
    status,policy,reason=status_text(UNAVAILABLE)
    assert "Không kết nối" in status and "Phiên bản chính sách đã xác nhận: --" in policy
    assert "chưa sẵn sàng" in policy and "Chưa có" in reason


def test_child_window_uses_ttk_state_not_cget_string():
    from agent.tray.product import child_enabled

    class Button:
        def __init__(self,disabled):
            self.disabled=disabled
        def cget(self,key):
            # Native Tcl state objects are not required to compare equal to str.
            raise AssertionError("state must use ttk.instate")
        def instate(self,spec):
            assert spec==("!disabled",)
            return not self.disabled

    assert child_enabled(Button(False))
    assert not child_enabled(Button(True))


def test_poll_dispose_cancels_callback_and_releases_future():
    from concurrent.futures import Future
    from types import SimpleNamespace
    from agent.tray.lifecycle import dispose_polling

    calls=[]
    future=Future()
    panel=SimpleNamespace(closed=False,job="after-1",future=future,
        parent=SimpleNamespace(after_cancel=lambda job:calls.append(("cancel",job))))
    worker=SimpleNamespace(shutdown=lambda **kw:calls.append(("shutdown",kw)))
    assert dispose_polling(panel,worker)
    assert panel.closed and panel.job is None and panel.future is None
    assert calls==[("cancel","after-1"),("shutdown",{"wait":False,"cancel_futures":True})]
    assert not dispose_polling(panel,worker) and len(calls)==2


def test_notification_callback_only_restores_current_ready_icon(monkeypatch):
    import sys
    from types import SimpleNamespace
    from agent.tray.notification import NotificationIcon

    con=SimpleNamespace(WM_USER=1024,WM_LBUTTONUP=514,WM_LBUTTONDBLCLK=515,WM_RBUTTONUP=517)
    monkeypatch.setitem(sys.modules,"win32con",con)
    monkeypatch.setitem(sys.modules,"win32gui",SimpleNamespace(DefWindowProc=lambda *args:0))
    icon=NotificationIcon.__new__(NotificationIcon)
    icon.hwnd,icon.restart,icon.restore,icon.ready=7,8888,False,False
    icon._message(7,1044,0,514)
    assert not icon.restore
    icon.ready=True
    icon._message(8,1044,0,514)
    assert not icon.restore
    icon._message(7,1044,0,514)
    assert icon.restore


def test_tray_commands_and_access(monkeypatch):
    import sys
    from types import SimpleNamespace
    from unittest.mock import Mock
    from agent.tray import product

    menu = Mock()
    monkeypatch.setitem(sys.modules, "tkinter", SimpleNamespace(Menu=Mock(return_value=menu)))
    status = product.ProductWindow.__new__(product.ProductWindow)
    status.menu = None
    status.window, status.child_button, status.dashboard = Mock(), Mock(), Mock()
    status.icon, status.dashboard_notice, status.closed = Mock(), Mock(), False
    status.child_button.instate.return_value = False
    status.show_info = Mock()
    status.show_menu((17, 25))
    items = [c.kwargs for c in menu.add_command.call_args_list]
    assert [i["label"] for i in items] == [
        "Mở OpenGuard Kids", "Góc của em", "Trạng thái kết nối", "Thông tin phiên bản"]
    assert items[1]["state"] == "disabled"
    menu.tk_popup.assert_called_once_with(17, 25)
    items[0]["command"]()
    status.window.deiconify.assert_called_once()
    items[1]["command"]()
    status.dashboard.open.assert_not_called()
    status.child_button.instate.return_value = True
    items[1]["command"]()
    status.dashboard.open.assert_called_once()
    items[2]["command"]()
    items[3]["command"]()
    assert [c.args for c in status.show_info.call_args_list] == [("connection",), ("version",)]


def test_quota_alerts_remain_visible_while_main_window_is_in_tray():
    from unittest.mock import Mock
    from agent.tray.quota import QuotaPanel
    ui = QuotaPanel.__new__(QuotaPanel)
    ui.timer, ui.status, ui.warning, ui.on_notice = Mock(), Mock(), Mock(), Mock()
    view = dict(mode="allowed", reason="active", remaining_sec=600, warning_sec=600)
    ui.show(view)
    ui.show(view)
    ui.on_notice.assert_called_once()
    ui.show(dict(view, mode="grace", grace_sec=60, warning_sec=None))
    assert ui.on_notice.call_count == 2


def test_safe_stop_reasons():
    for reason,detail in (
        ("time_or_visibility_unavailable","thời gian máy chủ"),
        ("policy_unconfirmed","chính sách"),
        ("trusted_time_not_caught_up","mốc đã lưu"),
        ("untrusted_state","bộ đếm"),
        ("observation_unavailable","phiên sử dụng"),
        ("session_inactive","phiên Windows"),
        ("invalid_observation","mẫu đo"),
    ):
        model = {**UNAVAILABLE, "runtime":"running", "heartbeat":"online",
                 "state":"connected", "reason":reason}
        _,policy,message = status_text(model)
        assert detail in message, reason
        assert "--" in policy and "chưa sẵn sàng" in policy


def test_quota_exhaustion_does_not_imply_windows_enforcement():
    _, _, reason = status_text(dict(UNAVAILABLE, reason="quota_exhausted"))
    assert "chưa xác nhận chặn ứng dụng và web" in reason

def test_listener_ready_is_not_windows_routing():
    _, policy, _ = status_text(dict(UNAVAILABLE, dns_ready=True))
    assert "chưa xác minh DNS Windows" in policy
