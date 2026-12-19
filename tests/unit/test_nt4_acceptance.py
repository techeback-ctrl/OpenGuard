"""NT4 isolated tests; no desktop, OS enforcement or external traffic."""
import unittest

from agent.policy.app_controller import AppOutcome
from agent.tray.explanations import explanation
from agent.service.block_notices import NoticeStore, domain_notice, app_notice, notice_dispatch
from agent.tray.block_notice import notice_text
from shared.requests import DOMAIN_CTA, EXTRA_CTA


class NT4Acceptance(unittest.TestCase):
    def test_A03(self):
        self.assertNotIn("Lab", " ".join(explanation(AppOutcome("closed", "app_rule"))))
        self.assertEqual(app_notice("game.exe", AppOutcome("closed", "app_rule"))["reason"], "app_rule")
        self.assertIsNone(app_notice("game.exe", AppOutcome("unverified", "manual")))
        self.assertIsNone(app_notice("game.exe", AppOutcome("not_restricted", "nt6_or_safety")))

    def test_A04(self):
        value = domain_notice("private.game.test", "block_parent", ("game.test",))
        self.assertEqual(value, {"kind": "domain", "subject": "game.test", "reason": "block_parent"})
        self.assertEqual(domain_notice("www.google.com", "block_lock", ())["subject"], "google.com")
        self.assertIn("phụ huynh", notice_text(value)[2])

    def test_A05(self):
        for reason in ("outside_lab", "safety", "safe_stop", "allow_default", "SERVFAIL", "NXDOMAIN"):
            self.assertIsNone(domain_notice("game.test", reason, ("game.test",)))
        self.assertIsNone(domain_notice("private.unknown.test", "block_parent", ("game.test",)))
        self.assertIsNone(app_notice("C:/secret/game.exe", AppOutcome("closed", "manual")))

    def test_A06(self):
        now = [0]
        store = NoticeStore(clock=lambda: now[0])
        value = domain_notice("game.test", "block_parent", ("game.test",))
        self.assertTrue(store.publish(value, (1,)))
        self.assertFalse(store.publish(value, (1,)))
        self.assertEqual(notice_dispatch({"operation": "block_notice"}, ("child", 1), ("child", 1),
                                         lambda: store.read((1,))), {"notice": value})
        self.assertEqual(notice_dispatch({"operation": "block_notice"}, ("other", 1), ("child", 1),
                                         lambda: store.read((1,))), {"notice": None})
        self.assertIsNone(store.read((2,)))
        self.assertIsNone(store.read((1,)))
        self.assertTrue(store.publish(value, (2,)))
        now[0] = 30
        self.assertIsNone(store.read((2,)))

    def test_A07(self):
        from agent.tray.block_notice import contextual_actions
        value = domain_notice("game.test", "block_parent", ("game.test",))
        self.assertEqual(contextual_actions(value), (EXTRA_CTA, DOMAIN_CTA))
        self.assertEqual(contextual_actions(None), ())
        self.assertEqual(contextual_actions(app_notice("game.exe", AppOutcome("closed", "manual"))),
                         (EXTRA_CTA,))


if __name__ == "__main__":
    unittest.main()
