"""Synthetic SQLite request, parent signal and scoped revision. No listener or Windows effects."""
import asyncio
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase

from agent.tray.requests import new_request
from server.app import create_app
from server.consent_crypto import ConsentCipher
from server.db import connect
from server.device_auth import digest
from server.enrollment import Enrollment, REFRESH_US
from server.events import Events
from server.parent_policy import ParentPolicies
from server.policy import Policies
from server.request_notices import RequestNotices
from server.request_pages import request_card
from server.requests import Requests

SESSION = "fixture-parent"
OTHER = "other-parent"
RULE = dict(name="StudyGame.exe", sha256="b"*64, action="block")


class AppealFlow(IsolatedAsyncioTestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "app.db"
        key, cipher = b"k"*32, ConsentCipher(b"c"*32)
        self.app = create_app(db_path=path, enrollment_key=key, consent_cipher=cipher,
                   policy_keys=lambda _: b"p"*32, policy_storage_key=b"s"*32,
                   command_storage_key=b"m"*32, event_storage_key=b"v"*32, event_domains=("game.test",))
        svc = Enrollment(path, key, cipher)
        with closing(connect(path)) as db:
            for parent in (SESSION, OTHER):
                db.execute("INSERT INTO parent VALUES (?,?,?,?,NULL)", (parent,digest(parent),"$argon2id$fixture","parent"))
                db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                           (digest(parent),parent,svc.clock()+REFRESH_US))
            db.execute("INSERT INTO child VALUES (?,?,?,?,?)",
                       ("child", SESSION, bytes(29), svc.fields.seal_band("child","lab"), "UTC"))
        self.csrf = svc.csrf(SESSION)
        code = svc.issue(SESSION, self.csrf, "child", True)
        self.device = svc.enroll(code["pairing_code"], "a"*64)
        self.ident = self.device["device_id"]
        policies = Policies(path, lambda _: b"p"*32, b"s"*32, consent=svc.has_consent)
        self.editor = ParentPolicies(policies, svc)
        events = Events(path, b"v"*32, ("game.test",), consent=svc.has_consent)
        self.service = Requests(events, svc, None, self.editor)
        self.notices = RequestNotices(self.service)
        draft = dict(expected_version=0, quota=dict(weekday_sec=1800,weekend_sec=3600), schedule="1"*336,
                     app_rules=[RULE, dict(RULE,name="Another.exe",sha256="c"*64)], domain_rules=[])
        self.assertEqual(self.editor.write(SESSION,self.csrf,self.ident,draft,"127.0.0.1")[0],201)

    async def test_commit_wakes_owner_and_allow_publishes_once(self):
        wait = asyncio.create_task(self.notices.wait(SESSION, 0))
        for _ in range(100):
            await asyncio.sleep(0.01)
            if self.notices._listeners:
                break
        self.assertIn(SESSION, self.notices._listeners)
        data = dict(new_request("app", RULE["name"]), device_id=self.ident)
        code, row = self.service.create(data, token=self.device["access_token"], device_auth=True)
        self.assertEqual(code, 200)
        status, value = await asyncio.wait_for(wait, 2)
        self.assertEqual((status, value["unread_count"]),(200,1))
        self.assertEqual(value["items"][0]["request_id"], row["request_id"])
        self.assertEqual(self.notices.snapshot(OTHER)[1]["items"], [])
        card = request_card(row, True, self.csrf)
        self.assertIn("Cho phép ứng dụng", card)
        self.assertIn("Giữ chặn", card)
        decision = dict(decision="grant", expected_version=1)
        for _ in range(2):
            code, updated = self.service.decide(SESSION,self.csrf,row["request_id"],decision,"127.0.0.1")
            self.assertEqual((code, updated["effect"]["version"]), (200, 2))
        _, current = self.editor.read(SESSION, self.ident)
        self.assertEqual(current["version"], 2)
        self.assertEqual([r["action"] for r in current["policy"]["app_rules"]], ["allow","block"])

    async def test_deny_preserves_revision_and_foreign_parent_cannot_approve(self):
        data = dict(new_request("app", RULE["name"]), device_id=self.ident)
        code, row = self.service.create(data, token=self.device["access_token"], device_auth=True)
        self.assertEqual(code, 200)
        other = self.service.enrollment.csrf(OTHER)
        wrong = self.service.decide(OTHER, other, row["request_id"],
                                    dict(decision="grant", expected_version=1), "127.0.0.1")
        self.assertEqual(wrong[0], 403)
        deny = dict(decision="deny", expected_version=None)
        code, result = self.service.decide(SESSION, self.csrf, row["request_id"], deny, "127.0.0.1")
        self.assertEqual((code, result["status"]), (200, "denied"))
        self.assertEqual(self.editor.read(SESSION, self.ident)[1]["version"], 1)

    async def test_cancelled_listener_leaves_no_subscription(self):
        async def disconnected():
            return True
        self.assertEqual(await self.notices.wait(SESSION, 0, disconnected), (408, None))
        self.assertFalse(self.notices._listeners)
        self.assertEqual(await self.notices.wait("expired", 0), (403, None))
