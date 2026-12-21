"""Foreground policy and child-initiated appeal, no live desktop."""
from unittest import TestCase
from unittest.mock import Mock, patch

from agent.policy.app_rules import AppIdentity, evaluate
from agent.service.quota_ipc import quota_request
from agent.tray.game_guard import enforce, GameGuard

SESSION = ("sid", 3)
APP = AppIdentity("StudyGame.exe", "b" * 64, "ordinary")
VIEW = {"mode": "allowed", "restricted": False}


class SelectedWindows(TestCase):
    def test_windows_foreground_through_service_probe_and_hash(self):
        from agent.service.quota_ipc import QuotaPipeClient
        from agent.time.native_runtime import NativeQuota
        from agent.tray import game_guard
        rules = [dict(name=APP.name, sha256=APP.sha256, action="block")]
        quota = NativeQuota(Mock(), SESSION[1], clock=lambda: 100, active=lambda _: True)
        quota.view, quota.view_at = VIEW, 90
        quota.observe(dict(sampled_ns=90, locked=False, visible=True, foreground=True, idle_sec=0))
        quota.runtime.verified_view.return_value = ({"app_rules": rules}, VIEW)
        client = QuotaPipeClient.__new__(QuotaPipeClient)
        client.exchange = lambda msg: quota_request(msg, SESSION, SESSION, self.fail, quota.parent_application_decision)
        gui, processes, system, constants, api = Mock(), Mock(), Mock(), Mock(), Mock()
        gui.GetForegroundWindow.return_value = 7
        api.GetWindowsDirectory.return_value = "C:/Windows"
        proc = system.Process.return_value
        proc.name.return_value = APP.name
        proc.exe.return_value = "C:/Apps/" + APP.name
        cache = Mock()
        cache.read.return_value = dict(name=APP.name, sha256=APP.sha256)
        modules = dict(win32gui=gui, win32process=processes, psutil=system, pywintypes=Mock(error=OSError),
                       win32con=constants, win32api=api)
        with patch.dict("sys.modules", modules), patch("agent.tray.browser_windows.same_user", return_value=True), \
                patch.multiple(game_guard, caller=lambda: SESSION, foreground_in_scope=lambda _: True,
                               local_file=Mock(), same_file_version=Mock(return_value=True),
                               session_active=lambda _: True, default_input_desktop=lambda: True):
            def check(pid):
                processes.GetWindowThreadProcessId.return_value = (4, pid)
                return game_guard.foreground_game(VIEW, lambda: True, client.app_status, cache)
            self.assertEqual(check(57001), APP.name)
            self.assertEqual(check(57002), APP.name)
            cache.read.return_value["sha256"] = "d" * 64
            self.assertFalse(check(57002))
            rules[0]["action"] = "allow"
            self.assertFalse(check(57002))
            self.assertEqual(cache.read.call_count, 3)
            self.assertEqual(gui.PostMessage.call_count, 2)

    def test_nonfixed_selected_open_reopen_allow(self):
        rules = [dict(name=APP.name, sha256=APP.sha256, action="block")]
        def decide(identity):
            return evaluate(identity, rules, VIEW, authorized=True)
        def query(app):
            request = dict(operation="app_status", name=app.name, sha256=app.sha256)
            return quota_request(request, SESSION, SESSION, self.fail, decide)["app_status"]
        minimize = Mock()
        for _ in range(2):
            self.assertTrue(enforce(VIEW, APP, lambda: True, minimize, query))
        rules[0]["action"] = "allow"
        self.assertFalse(enforce(VIEW, APP, lambda: True, minimize, query))
        self.assertEqual(minimize.call_count, 2)

    def test_protected_targets_never_minimized(self):
        for name in ("explorer.exe", "mmc.exe", "msedge.exe", "OpenGuardKids.exe", "cmd.exe", "chrome.exe"):
            app = AppIdentity(name, APP.sha256, "ordinary")
            self.assertFalse(enforce(VIEW, app, lambda: True, self.fail, lambda _: "block"))

    def test_fixed_limit_only_offers_appeal_for_a_separate_parent_rule(self):
        from agent.tray.game_guard import notice_target
        guard = GameGuard()
        self.addCleanup(guard.close)
        app = AppIdentity("Spotify.exe", APP.sha256, "ordinary")
        limited = {"mode": "restricted"}
        target = notice_target(app, limited, lambda _: "allow", lambda: True)
        self.assertIn("giới hạn", guard._notice(target, 1))
        self.assertIsNone(guard.appeal_name)
        target = notice_target(app, limited, lambda _: "block", lambda: True)
        self.assertIn("bố mẹ", guard._notice(target, 2))
        self.assertEqual(guard.appeal_name, app.name)

    def test_notice_names_app_and_parent_and_resets(self):
        guard = GameGuard(app_status=Mock())
        self.addCleanup(guard.close)
        with patch.object(guard.pool, "submit") as submit:
            submit.return_value.exception.return_value = None
            submit.return_value.result.return_value = APP.name
            guard.update(VIEW)
            notice = guard.update(VIEW)
            self.assertIn("bố mẹ", notice)
            self.assertIn(APP.name, notice)
            self.assertEqual(guard.appeal_name, APP.name)
            guard.update({"mode": "safe_stop"})
            self.assertIsNone(guard.appeal_name)

    def test_bound_appeal_explicit_only(self):
        from agent.tray.app_appeal import submit_appeal
        client = Mock()
        client.list.return_value = dict(status="online", requests=[])
        client.submit.side_effect = lambda data: dict(status="accepted", request=data)
        self.assertEqual(submit_appeal(client, APP.name), "accepted")
        data = client.submit.call_args.args[0]
        self.assertEqual(data["subject"], "studygame.exe")
        self.assertEqual(data["kind"], "mistaken_block")
        self.assertEqual(data["subject_type"], "app")
        self.assertEqual(set(data), {"subject", "kind", "subject_type", "request_id"})
        client.list.return_value["requests"] = [dict(data, status="pending")]
        self.assertEqual(submit_appeal(client, APP.name), "pending")
        client.submit.assert_called_once()

    def test_no_write_after_visibility_loss_or_unconfirmed_request(self):
        from agent.tray.app_appeal import submit_appeal
        client = Mock()
        client.list.return_value = dict(status="online", requests=[])
        self.assertEqual(submit_appeal(client, APP.name, Mock(side_effect=[True,False])), "rejected")
        client.list.return_value["retry"] = {"subject": "studygame.exe"}
        self.assertEqual(submit_appeal(client, APP.name), "busy")
        client.list.return_value = dict(status="unavailable")
        self.assertEqual(submit_appeal(client, APP.name), "offline")
        client.submit.assert_not_called()
