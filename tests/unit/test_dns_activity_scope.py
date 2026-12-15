"""Owned DNS attribution through the real signed quota and durable activity code."""
from threading import Event
from types import SimpleNamespace

import pytest
from dnslib import DNSRecord, RCODE

from agent.dns.proxy import DnsProxy
from agent.service.runtime import ServiceRuntime
from agent.sync.activity import ActivityProducer
from agent.sync.heartbeat import Heartbeat
from agent.sync.outbox import Outbox
from agent.sync.policy_sync import PolicySync, SyncCycle
from agent.time.managed_quota import ManagedQuota
from agent.time.runtime import QuotaRuntime
from shared.policy import sign_policy
from test_native_quota import signal
from test_quota_engine import BASE, SECOND, SIGN, Clock, confirm, make, policy


@pytest.fixture
def owned_dns(tmp_path, monkeypatch):
    clock = Clock()
    engine = make(tmp_path, clock)
    signed = policy(version=2)
    signed["domain_rules"] = [{"domain": "game.test", "include_subdomains": False, "action": "block"}]
    engine.cache.accept(sign_policy(signed, SIGN))
    clock.tick = 800_000
    confirm(engine, BASE + clock.tick, 2)
    wire = object()
    runtime = QuotaRuntime(engine, SyncCycle(Heartbeat(wire), PolicySync(wire, engine.cache)))
    quota = ManagedQuota(runtime, 1, clock=lambda: clock.tick * 1000, active=lambda _: True)
    outbox = Outbox(tmp_path / "activity.db", "device", "child", b"o" * 32,
                    ("school.test", "game.test"), synthetic=True, clock=lambda: clock.tick / SECOND)
    outbox.reconcile({"device_id": "device", "child_id": "child", "server_time_utc": BASE + clock.tick,
                      "current_generation": 0, "deleted_through": None})
    quota.activity = ActivityProducer(outbox)
    quota.observe(signal(clock.tick * 1000))
    assert quota.tick()["collection"] is True
    proxy = DnsProxy(("127.0.0.1", 5300), quota.domain_state, synthetic=True)
    # No external network or OS restriction; use the real parser, decision and callback.
    monkeypatch.setattr(proxy, "_forward", lambda query, name, snapshot: query.reply(ra=1, aa=0))
    service = ServiceRuntime.__new__(ServiceRuntime)
    service.running, service._stop = Event(), Event()
    service.running.set()
    service.quota, service.dns = quota, SimpleNamespace(proxy=proxy)
    return SimpleNamespace(clock=clock, engine=engine, quota=quota, outbox=outbox,
                           proxy=proxy, service=service)


@pytest.mark.parametrize("name,rcode,kind", [("school.test", RCODE.NOERROR, "domain_query"),
                                              ("game.test", RCODE.REFUSED, "blocked_domain")])
def test_owned_dns_activity_across_quota_second(owned_dns, name, rcode, kind):
    lab = owned_dns
    lab.clock.tick += 300_000
    lab.quota.observe(signal(lab.clock.tick * 1000))
    assert lab.engine.clock.read()[0] >= lab.quota.view["valid_until_us"]
    assert lab.quota.status()["collection"] is True
    assert lab.quota.domain_state().mode == "allowed"
    before = lab.engine.store.snapshot()
    response = lab.service.lab_dns_query(DNSRecord.question(name).pack())
    assert DNSRecord.parse(response).header.rcode == rcode
    assert lab.outbox.count() == 1, "RED: owned DNS event lost at quota-second boundary"
    batch = lab.outbox.prepare()
    assert [(event["type"], event["subject"]) for event in batch["events"]] == [(kind, name)]
    assert len(batch["events"][0]) == 7 and batch["events"][0]["duration_sec"] is None
    assert lab.engine.store.snapshot() == before  # read-only authorization, no new quota


@pytest.mark.parametrize("change", ["hidden", "expired", "revoked", "no_anchor", "no_collection"])
def test_owned_dns_requires_current_trusted_scope(owned_dns, change):
    lab = owned_dns
    if change == "hidden":
        lab.clock.tick += 1
        lab.quota.observe(signal(lab.clock.tick * 1000, visible=False))
    elif change == "expired":
        lab.clock.tick += 900_000
    elif change == "revoked":
        lab.quota._trust_lost()
    elif change == "no_anchor":
        lab.engine.clock.invalidate()
    elif change == "no_collection":
        lab.quota.view = {**lab.quota.view, "collection": False}
    lab.service.lab_dns_query(DNSRecord.question("school.test").pack())
    assert lab.outbox.count() == 0


@pytest.mark.parametrize("name,qtype", [("private.school.test", "A"), ("school.test", "TXT"),
                                          ("example.com", "A"), ("1.0.0.127.in-addr.arpa", "PTR")])
def test_dns_minimization_and_public_listener(owned_dns, name, qtype):
    lab = owned_dns
    lab.service.lab_dns_query(DNSRecord.question(name, qtype).pack())
    lab.proxy.handle(DNSRecord.question("school.test").pack())
    assert lab.outbox.count() == 0


@pytest.mark.parametrize("change", ["session", "epoch", "policy", "deletion", "stop"])
def test_owned_dns_drops_scope_changed_before_callback(owned_dns, monkeypatch, change):
    lab = owned_dns
    state = lab.proxy.state

    def changed():
        snapshot = state()
        if not getattr(changed, "done", False):
            changed.done = True
            lab.clock.tick += 1
            if change == "session":
                lab.quota.clear("session_transition")
                lab.quota.observe(signal(lab.clock.tick * 1000))
                lab.quota.tick()
            elif change == "epoch":
                lab.quota.runtime.invalidate("fixture")
                confirm(lab.engine, BASE + lab.clock.tick, 2)
                lab.quota.observe(signal(lab.clock.tick * 1000))
                lab.quota.tick()
            elif change == "policy":
                lab.engine.cache.accept(sign_policy(policy(version=3), SIGN))
                confirm(lab.engine, BASE + lab.clock.tick, 3)
                lab.quota.observe(signal(lab.clock.tick * 1000))
                lab.quota.tick()
            elif change == "deletion":
                now = BASE + lab.clock.tick
                lab.outbox.reconcile({"device_id": "device", "child_id": "child", "server_time_utc": now,
                                      "current_generation": 1, "deleted_through": now - 1})
            else:
                lab.service._stop.set()
        return snapshot

    monkeypatch.setattr(lab.proxy, "state", changed)
    lab.service.lab_dns_query(DNSRecord.question("school.test").pack())
    assert lab.outbox.count() == 0


def test_owned_dns_checks_scope_after_outbox_writer_wait(owned_dns, monkeypatch):
    lab = owned_dns
    connect = lab.outbox._connect

    def interrupted(*args, **kwargs):
        lab.clock.tick += 1
        lab.quota.observe(signal(lab.clock.tick * 1000, visible=False))
        return connect(*args, **kwargs)

    monkeypatch.setattr(lab.outbox, "_connect", interrupted)
    lab.service.lab_dns_query(DNSRecord.question("school.test").pack())
    monkeypatch.setattr(lab.outbox, "_connect", connect)
    assert lab.outbox.count() == 0
