from unittest import TestCase
from unittest.mock import Mock, patch

from agent.tray import product


class StatusLayout(TestCase):
    @patch("agent.tray.product.WindowsSampler")
    @patch("agent.tray.product.NotificationIcon")
    @patch("agent.tray.product.SetupPanel")
    @patch("agent.tray.product.StartupNotice")
    @patch.dict("sys.modules", tkinter=Mock())
    def test_footer_and_quota(self, startup, setup, icon, sampler):
        from tkinter import BooleanVar, ttk

        BooleanVar.return_value.get.return_value = False
        icon.return_value.stopped = False
        ttk.Label.side_effect = lambda *args, **kwargs: Mock()
        ttk.Button.side_effect = lambda *args, **kwargs: Mock()
        clients = Mock()
        clients.quota.read_notice = None
        ui = product.ProductWindow(Mock(), clients, Mock())
        self.addCleanup(ui.dispose)
        ui.child_button.winfo_manager.return_value = ""
        ui.on_state(dict(runtime="running", paired=True, state="connected",
                         heartbeat="online", device_id="fixture"))
        ui.quota.show(dict(mode="restricted", reason="quota_exhausted",
                           remaining_sec=0, warning_sec=None))
        self.assertEqual(ui.icon_notice.configure.call_args.kwargs["text"], "")
        self.assertEqual(ui.child_button.pack.call_args.kwargs["side"], "right")
        self.assertEqual(ui.exit_button.pack.call_args.kwargs["side"], "right")
        self.assertEqual(ttk.Button.call_count, 3)
        ttk.Checkbutton.assert_not_called()
        ui.quota.warning.configure.assert_called_with(text="")
