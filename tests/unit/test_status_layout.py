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
        view = dict(mode="restricted", reason="quota_exhausted", restricted=True,
                    remaining_sec=0, warning_sec=None, grace_sec=0)
        with patch.object(ui.quota.guard, "update", return_value=None) as update:
            ui.quota.show(view)
            update.assert_called_once_with(view)
        self.assertEqual(ui.icon_notice.configure.call_args.kwargs["text"], "")
        self.assertEqual(ui.child_button.pack.call_args.kwargs["side"], "right")
        self.assertEqual(ui.exit_button.pack.call_args.kwargs["side"], "right")
        self.assertEqual(ttk.Button.call_count, 3)
        ttk.Checkbutton.assert_not_called()
        BooleanVar.assert_not_called()
        ui.quota.warning.configure.assert_called_with(text="")

    def test_default_policy_matches_guard(self):
        from pathlib import Path
        import re
        html = Path("server/templates/policy_editor.html").read_text(encoding="utf8")
        files = re.findall(r"[a-z0-9.-]+\.exe\b", html)
        self.assertEqual(files, [])
        self.assertNotIn("Danh sách cố định", html)
        self.assertIn("Microsoft Store", html)
        self.assertIn("Cho phép", html)
        self.assertLess(html.index("Ngoại lệ an toàn"), html.index("Hạn mức sử dụng"))
        self.assertEqual(html.count('id="nt6-entries"'), 1)

    def test_safety_summary_and_collapsed_sources(self):
        from pathlib import Path
        from agent.policy.domain_rules import DomainState, lock_exception
        html = Path("server/templates/policy_editor.html").read_text(encoding="utf8")
        panel = html.split('id="safety-heading">')[1].split("</section>")[0]
        summary, detail = panel.split("<details>", 1)
        for suffix in (".edu", ".edu.vn"):
            self.assertIn(f"<code>{suffix}</code>", summary)
            host = "example" + suffix
            self.assertEqual(lock_exception(host, DomainState(1, "restricted", ())), "allow_education")
            state = DomainState(1, "restricted", ((host, True, "block"),))
            self.assertEqual(lock_exception(host, state), "block_parent")
        self.assertIn("Ví dụ", detail)
        self.assertIn('id="nt6-entries"', detail.split("</details>")[0])

    def test_grace_does_not_close_emergency_tabs(self):
        from agent.tray.game_guard import GameGuard, foreground_game
        guard = GameGuard()
        self.addCleanup(guard.close)
        with patch.object(guard.pool, "submit") as submit:
            guard.update(dict(mode="grace", reason="quota_exhausted", grace_sec=1))
            guard.update(dict(mode="restricted", reason="quota_exhausted", grace_sec=0, restricted=True))
            self.assertEqual([c.args[0] for c in submit.call_args_list], [foreground_game])
