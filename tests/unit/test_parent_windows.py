from unittest import TestCase
from unittest.mock import Mock, patch

from agent.policy.app_rules import AppIdentity, evaluate
from agent.service.quota_ipc import QuotaPipeClient, quota_request
from agent.tray.game_guard import GameGuard, enforce

APP = AppIdentity("Spotify.exe", "a" * 64, "ordinary")
VIEW = dict(mode="allowed", restricted=False)
SESSION = ("sid", 2)


class ParentWindowTests(TestCase):
    def setUp(self):
        self.rules = [dict(name=APP.name, sha256=APP.sha256, action="block")]
        self.client = QuotaPipeClient.__new__(QuotaPipeClient)
        self.client.exchange = self.dispatch

    def dispatch(self, request, actual=SESSION):
        def decide(app):
            return evaluate(app, self.rules, VIEW, authorized=True)
        return quota_request(request, actual, SESSION, Mock(), decide)

    def test_open_restore_reopen_then_allow(self):
        calls = []
        def apply(app=APP, live=lambda: True):
            return enforce(VIEW, app, live, lambda: calls.append(app), self.client.app_status)
        for _ in range(3):
            self.assertTrue(apply())
        self.assertFalse(apply(AppIdentity(APP.name, "b" * 64, "ordinary")))
        self.assertFalse(apply(live=lambda: False))
        self.rules[0]["action"] = "allow"
        self.assertFalse(apply())
        self.assertEqual(calls, [APP] * 3)

    def test_scope_and_payload(self):
        request = dict(operation="app_status", name=APP.name, sha256=APP.sha256)
        self.assertEqual(self.dispatch(request), {"app_status": "block"})
        for invalid in (dict(request, pid=1), dict(request, name="explorer.exe"),
                        dict(request, sha256=None), dict(request, role="ordinary")):
            self.assertNotEqual(self.dispatch(invalid), {"app_status": "block"})
        self.assertNotEqual(self.dispatch(request, ("sid", 3)), {"app_status": "block"})

    def test_expiry_during_lookup_and_quota_exception(self):
        effect = Mock()
        live = Mock(side_effect=[True, False])
        self.assertFalse(enforce(VIEW, APP, live, effect, lambda app: "block"))
        effect.assert_not_called()
        restricted = dict(mode="restricted", reason="quota_exhausted", restricted=True)
        self.assertFalse(enforce(restricted, APP, lambda: True, effect, lambda app: "allow"))
        effect.assert_not_called()

    def test_worker_drops_stale_decision_on_stop(self):
        guard = GameGuard(app_status=self.client.app_status)
        self.addCleanup(guard.close)
        with patch.object(guard.pool, "submit") as submit:
            guard.update(VIEW)
            live = submit.call_args.args[2]
            self.assertTrue(live())
            guard.update(dict(mode="safe_stop"))
            self.assertFalse(live())
            submit.assert_called_once()

    def test_unverified_is_distinct_from_allow(self):
        for reply in (None, {}, {"app_status": True}, {"app_status": "block", "pid": 1}):
            self.client.exchange = Mock(return_value=reply)
            self.assertEqual(self.client.app_status(APP), "safe_stop")
            self.assertIsNone(enforce(VIEW, APP, lambda: True, self.fail, self.client.app_status))

    def test_scm_change_invalidates_reply(self):
        from agent.tray.scm_client import ScmQuotaClient
        from agent.service.ipc import service_pipe
        name = "OpenGuardKidsLab"
        channel = Mock()
        channel.return_value.app_status.return_value = "block"
        client = ScmQuotaClient(name, service_pipe(name), lookup=Mock(side_effect=[4, 4, 5]), client=channel)
        self.assertEqual(client.app_status(APP), "safe_stop")

    def test_foreground_windows_and_focus_change(self):
        from agent.tray import game_guard as guard
        gui, processes, system, constants, api = Mock(), Mock(), Mock(), Mock(), Mock()
        api.GetWindowsDirectory.return_value = "C:/Windows"
        processes.GetWindowThreadProcessId.return_value = (4, 5)
        proc = system.Process.return_value
        proc.name.return_value = APP.name
        proc.exe.return_value = "C:/Apps/" + APP.name
        cache = Mock()
        cache.read.return_value = dict(name=APP.name, sha256=APP.sha256)
        gui.GetForegroundWindow.return_value = 7
        modules = dict(win32gui=gui, win32process=processes, psutil=system, pywintypes=Mock(error=OSError),
                       win32con=constants, win32api=api)
        with patch.dict("sys.modules", modules), patch("agent.tray.browser_windows.same_user", return_value=True), \
                patch.multiple(guard, caller=lambda: SESSION, foreground_in_scope=lambda _: True,
                               local_file=Mock(), same_file_version=Mock(return_value=True),
                               session_active=lambda _: True, default_input_desktop=lambda: True):
            def check():
                probe = lambda app: "candidate" if isinstance(app, str) else self.client.app_status(app)
                return guard.foreground_game(VIEW, lambda: True, probe, cache)
            self.assertEqual(check(), APP.name)
            gui.PostMessage.assert_called_once_with(7, constants.WM_SYSCOMMAND, constants.SC_MINIMIZE, 0)
            gui.GetForegroundWindow.side_effect = [7, 7, 8]
            self.assertFalse(check())
            gui.GetForegroundWindow.side_effect = None
            self.rules[0]["action"] = "allow"
            self.assertFalse(check())
            gui.PostMessage.assert_called_once()

    def test_grace_obeys_parent_but_safe_stop_does_not_query(self):
        query = Mock(side_effect=self.client.app_status)
        effect = Mock()
        self.assertTrue(enforce(dict(VIEW, mode="grace"), APP, lambda: True, effect, query))
        for mode in ("safe_stop", "exempt"):
            self.assertFalse(enforce(dict(VIEW, mode=mode), APP, lambda: True, effect, query))
        query.assert_called_once_with(APP)
        effect.assert_called_once()
