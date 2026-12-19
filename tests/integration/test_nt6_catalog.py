"""A04: real SQLite, HTTPS ASGI routes, signed policy and Agent cache."""
import asyncio
import json
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from fastapi import FastAPI

from agent.policy.domain_rules import DomainState, evaluate
from agent.policy.product_nt6 import ProductNt6
from agent.policy.verify import PolicyCache
from agent.sync.policy_sync import PolicySync
from server.auth_schema import ACCESS_MIGRATION
from server.db import connect, migrate
from server.device_api import register_policy
from server.device_auth import digest
from server.nt6_admin import register_nt6_admin
from server.nt6_catalog import CatalogConflict, latest_catalog, publish_catalog
from server.parent_policy import ParentPolicies, draft_value
from server.parent_policy_api import register_parent_policy
from server.policy import Policies
from server.schema import MIGRATIONS
from shared.nt6 import REVIEWED_HOSTS
from shared.policy import sign_policy

HOSTS = [host for host in REVIEWED_HOSTS if host != "student.hcmus.edu.vn"]
OPERATOR = "a" * 64
SIGN = b"s" * 32


class Enrollment:
    @staticmethod
    def has_consent(db, device, child, now):
        return device == "device" and child == "child"

    @staticmethod
    def csrf(session):
        return "fixture-csrf"


class A04CatalogTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Path(directory.name) / "server.db"
        self.cache_path = Path(directory.name) / "agent.db"
        with closing(connect(self.db)) as db:
            migrate(db, MIGRATIONS + (ACCESS_MIGRATION,))
            db.execute("INSERT INTO parent VALUES (?,?,?,?,NULL)", ("p", b"u"*32, "$argon2id$lab", "parent"))
            db.execute("INSERT INTO child VALUES (?,?,?,?,?)", ("child", "p", b"x"*29, "test", "UTC"))
            db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)", (digest("parent"), "p", 100))
            for device in ("device", "without-consent"):
                db.execute("INSERT INTO device VALUES (?,?,?,?,NULL,0)", (device, "child", b"x"*32, "active"))
                db.execute("INSERT INTO device_credential VALUES (?,?,?,NULL)", (device, digest(device), 100))
            db.execute("INSERT INTO device_access VALUES (?,?,100)", (digest("agent"), "device"))
        self.policies = Policies(self.db, lambda _: SIGN, b"p"*32, clock=lambda: 1,
                                 consent=Enrollment.has_consent)
        self.app = FastAPI()
        register_nt6_admin(self.app, self.policies, OPERATOR)
        register_policy(self.app, self.policies)
        register_parent_policy(self.app, ParentPolicies(self.policies, Enrollment()))
        self.cache = self.open_cache()

    def open_cache(self):
        return PolicyCache(self.cache_path, "device", "child", SIGN, b"c"*32)

    def request(self, method, url, *, headers=None, body=None):
        async def run():
            pairs = [(b"host", b"test"), (b"cookie", b"session=parent")]
            pairs += [(k.lower().encode(), v.encode()) for k,v in (headers or {}).items()]
            raw = json.dumps(body).encode() if body is not None else b""
            if body is not None:
                pairs.append((b"content-type", b"application/json"))
            scope = {"type":"http", "asgi":{"version":"3.0"}, "scheme":"https", "http_version":"1.1",
                     "path":url, "method":method, "query_string":b"", "headers":pairs,
                     "client":("127.0.0.1",1234), "server":("test",443)}
            sent = []
            async def receive():
                return {"type":"http.request", "body":raw, "more_body":False}
            async def send(message):
                sent.append(message)
            await self.app(scope, receive, send)
            data = b"".join(m.get("body",b"") for m in sent if m["type"]=="http.response.body")
            return SimpleNamespace(status_code=sent[0]["status"], text=data.decode(),
                                   json=lambda: json.loads(data))
        return asyncio.run(run())

    def policy(self, device="device", version=1):
        data = {"quota":{"weekday_sec":0,"weekend_sec":0},"schedule":"0"*336,"app_rules":[],
                "domain_rules":[{"domain":HOSTS[0],"action":"block","include_subdomains":True}]}
        return draft_value(device, "child", version, data)

    def operator_post(self, hosts=HOSTS, token=OPERATOR):
        return self.request("POST", "/operator/nt6", headers={"Authorization":"Bearer "+token},
                            body={"expected_version":0,"hosts":hosts})

    def test_signed_agent_sync_and_precedence_after_reopen(self):
        self.policies.publish(self.policy())
        response = self.operator_post()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {"version":1,"device_policies_updated":1})
        outer = self

        class Transport:
            def request(self, path, token):
                response = outer.request("GET", path, headers={"Authorization":"Bearer "+token})
                outer.assertEqual(response.status_code, 200)
                return response.json()

        self.assertTrue(PolicySync(Transport(), self.cache).sync("agent", 2))
        cache = self.open_cache()
        self.assertEqual(cache.current()["domain_rules"], self.policy()["domain_rules"])
        product = ProductNt6(cache)
        for host in HOSTS:
            self.assertEqual(product.decision(host.upper()+".", lambda _: "block_parent"), "safety")
        for host in ("school.test", "evil."+HOSTS[0], HOSTS[0]+".example.com", "fake.example", "123"):
            self.assertEqual(product.decision(host, lambda _: "block_parent"), "block_parent")
        self.assertEqual(evaluate(HOSTS[0], DomainState(1,"restricted",()), {}), "outside_lab")

    def test_parent_can_view_but_not_publish_catalog(self):
        self.assertIn("Khóa nhà vận hành", self.request("GET","/ui/operator/nt6").text)
        self.assertEqual(self.request("GET","/operator/nt6").status_code, 403)
        self.assertEqual(self.operator_post(token="parent").status_code, 403)
        self.assertEqual(self.operator_post().status_code, 201)
        path = "/parent/devices/device/policy"
        self.assertEqual(self.request("GET", path).json()["nt6_catalog"]["version"], 1)
        self.assertIn("Phụ huynh chỉ xem", self.request("GET","/ui"+path).text)
        draft = {**self.policy(),"expected_version":0,"safety_constraints":{"nt6_required":False}}
        self.assertEqual(self.request("POST",path,body=draft,
                                      headers={"X-CSRF-Token":"fixture-csrf"}).status_code, 400)
        self.assertEqual(self.request("GET", path).json()["policy"], None)
        self.policies.publish(self.policy())
        current = self.request("GET", path).json()["policy"]
        self.assertEqual(current["safety_constraints"]["nt6_catalog"]["version"], 1)

    def test_invalid_hosts_stale_and_duplicate_publication(self):
        for invalid in (HOSTS[:-1], HOSTS+["school.test"], ["evil."+HOSTS[0], *HOSTS[1:]],
                        ["*.hcmus.edu.vn", *HOSTS[1:]], [*HOSTS, HOSTS[0]], [None, *HOSTS[1:]]):
            self.assertEqual(self.operator_post(invalid).status_code, 400)
        self.assertEqual(self.operator_post().status_code, 201)
        self.assertEqual(self.operator_post().status_code, 409)
        with self.assertRaises(CatalogConflict):
            publish_catalog(self.policies, 1, HOSTS)

    def test_publish_is_atomic_and_skips_devices_without_consent(self):
        for device in ("device", "without-consent"):
            self.policies.publish(self.policy(device))
        with closing(connect(self.db)) as db:
            db.execute("CREATE TRIGGER abort_a04 BEFORE UPDATE OF policy_version ON device "
                       "BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(sqlite3.Error):
            publish_catalog(self.policies, 0, HOSTS)
        with closing(connect(self.db)) as db:
            self.assertIsNone(latest_catalog(db))
            db.execute("DROP TRIGGER abort_a04")
        self.assertEqual(publish_catalog(self.policies,0,HOSTS), (1,1))
        with closing(connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT policy_version FROM device ORDER BY device_id").fetchall(),
                             [(2,), (1,)])

    def test_second_catalog_version_reaches_active_device_and_survives_parent_policy_change(self):
        self.policies.publish(self.policy())
        self.assertEqual(publish_catalog(self.policies, 0, HOSTS), (1, 1))
        new_hosts = [*HOSTS, "student.hcmus.edu.vn"]
        self.assertEqual(publish_catalog(self.policies, 1, new_hosts), (2, 1))
        envelope = self.policies.publish(self.policy(version=4))
        self.cache.accept(envelope)
        self.assertEqual(ProductNt6(self.cache).snapshot()["version"], 2)
        self.assertTrue(ProductNt6(self.cache).is_exempt("student.hcmus.edu.vn"))

    def test_real_app_operator_routes_are_explicitly_opt_in(self):
        from server.app import create_app
        from server.consent_crypto import ConsentCipher

        config = {"db_path":self.db, "enrollment_key":b"e"*32,
                  "consent_cipher":ConsentCipher(b"g"*32), "policy_keys":lambda _:SIGN,
                  "policy_storage_key":b"p"*32}
        self.app = create_app(**config)
        self.assertEqual(self.request("GET","/operator/nt6").status_code, 404)
        with self.assertRaises(ValueError):
            create_app(**config, nt6_operator_token="invalid")
        self.app = create_app(**config, nt6_operator_token=OPERATOR)
        self.assertEqual(self.request("GET","/operator/nt6").status_code, 403)
        self.assertEqual(self.request("GET","/operator/nt6",
                                     headers={"Authorization":"Bearer "+OPERATOR}).status_code, 200)
        self.assertEqual(self.request("GET","/ui/dashboard-assets/nt6_admin.js").status_code, 200)

    def test_cache_rejects_catalog_omission_and_tampered_source(self):
        publish_catalog(self.policies, 0, HOSTS)
        envelope = self.policies.publish(self.policy())
        self.assertTrue(self.cache.accept(envelope))
        with self.assertRaisesRegex(ValueError, "catalog rollback"):
            self.cache.accept(sign_policy(self.policy(version=2), SIGN))
        value = self.cache.current()
        value["safety_constraints"]["nt6_catalog"]["entries"][0]["source"] = "https://untrusted.example"
        with self.assertRaises(ValueError):
            sign_policy(value, SIGN)
        self.assertEqual(self.open_cache().current()["version"], 1)
