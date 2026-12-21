"""A consented synthetic journey. Physical LAN, Windows IPC, visibility and time are simulated."""
import threading
import time
import uuid
from collections import Counter
from contextlib import closing
from dataclasses import replace
from types import SimpleNamespace

import pytest
from dnslib import DNSRecord, RCODE

from agent.dns.listener import listening
from agent.service import product as product_module
from agent.service.ipc import ReportPipe
from agent.sync.managed import ManagedEventSync, RotatingCommandClient
from agent.sync.policy_push import PolicyPush
from agent.time.clock import SECOND, TrustedClock
from agent.time.managed_quota import ManagedQuota
from dns_fixture import Resolver, ask
from server import device_auth
from server.runtime import policy_key
from shared.commands import DAY_US, VN_OFFSET_US
from test_commands import payload
from test_dashboard_policy import draft, path
from test_dns_network import web_fixture
from test_dns_service import assert_closed, wait_until
from test_product_lan import lan, product
from test_quota_recovery import APP
from test_windows_quota_native import running
from tls_fixture import tls_endpoint
from tools.dns_lab.session import OwnedHttpsSession
from tools.lab_tls import generate


class Timeline:
    elapsed = 0

    def __init__(self):
        day = (device_auth.now_us() + VN_OFFSET_US) // DAY_US
        self.noon = day * DAY_US - VN_OFFSET_US + DAY_US // 2

    def time_ns(self):
        return (self.noon + self.elapsed) * 1000

    def monotonic(self):
        return self.elapsed / SECOND

    def nanos(self):
        return self.elapsed * 1000


@pytest.fixture
def journey(monkeypatch, request):
    clock = Timeline()
    monkeypatch.setattr(device_auth, "time", clock)
    monkeypatch.setattr(product_module, "time", clock)
    family = request.getfixturevalue("lan")
    family.clock = clock
    return family


def configure_workers(monkeypatch, clock, *, live_push=False):
    original = product_module.build_agent

    def build(*args):
        service = original(*args)
        quota = service.quota
        quota.clock = clock.nanos
        quota.active = lambda session: session == 1
        quota.runtime.engine.clock = TrustedClock(clock.nanos, clock.time_ns)
        quota.runtime.cycle.heartbeat.clock = clock.monotonic
        quota.activity.clock = clock.monotonic
        service.command_client.clock = clock.monotonic
        service.sync.sync.outbox.clock = clock.monotonic
        return service

    def pipe_ready(self, stop, ready):
        ready.set()
        stop.wait()

    def scheduled_by_test(self, stop, *args):
        stop.wait()
        return "stopped"

    monkeypatch.setattr(product_module, "build_agent", build)
    monkeypatch.setattr(ReportPipe, "serve", pipe_ready)
    # The test drives the real sampler, heartbeat and event transfer at precise simulated times.
    monkeypatch.setattr(ManagedQuota, "run", scheduled_by_test)
    monkeypatch.setattr(ManagedQuota, "sync", scheduled_by_test)
    if not live_push:
        monkeypatch.setattr(PolicyPush, "run", scheduled_by_test)
    monkeypatch.setattr(ManagedEventSync, "run", scheduled_by_test)


def enroll(family, upstream):
    core = product(family, dns_upstream=upstream)
    core.credentials.clock = family.clock.monotonic
    pair = {"operation": "pair", "code": family.code, "consent": True}
    assert not core.setup.dispatch(pair, ("other", 1))["paired"]
    paired = core.setup.dispatch(pair, core.identity)
    assert paired["paired"] and paired["runtime"] == "waiting"
    device = paired["device_id"]
    family.keys[(device, family.child)] = policy_key(family.server_root, device)
    policy = {**draft(), "quota": {"weekday_sec": 180, "weekend_sec": 180}}
    result = family.parent.send(path(paired), data=policy, headers=family.headers, expected=201)
    assert result["version"] == 1
    family.core = core
    return core


def sample(family, elapsed, *, active=True, visible=True):
    clock, core = family.clock, family.core
    service = core.runtime
    clock.elapsed = int(elapsed * SECOND)
    data = {"visible": visible, "locked": False, "foreground": active,
            "idle_sec": 0 if active else 300, "sampled_ns": clock.nanos()}
    service.quota_pipe.dispatch({"operation": "quota_observe", "sample": data}, core.identity)
    if elapsed % 60 == 0:
        service.quota.network(core.credentials())
    return service.quota.tick()


def test_live_push_and_urgent_commands_share_a_managed_session(journey, monkeypatch):
    configure_workers(monkeypatch, journey.clock, live_push=True)
    core = enroll(journey, None)
    route = path(core.credentials.scope())
    with running(core):
        assert core.agent_ready.wait(5)
        sample(journey, 0, active=False)
        wait_until(lambda: journey.parent.send(route+"/sync")["state"] == "applied")
        assert manual(journey, "lock")["manual_locked"]
        update = dict(draft(1), quota={"weekday_sec":720, "weekend_sec":720})
        journey.parent.send(route, data=update, headers=journey.headers, expected=201)
        wait_until(lambda: core.runtime.quota.runtime.engine.cache.current()["version"] == 2)
        wait_until(lambda: core.runtime.quota.runtime.engine.clock.anchor[2] == 2)
        locked = sample(journey, .25, active=False)
        assert locked["reason"] == "manual" and locked["remaining_sec"] == 720
        wait_until(lambda: journey.parent.send(route+"/sync")["state"] == "applied")
        assert core.status()["policy_version"] == 2
        assert not manual(journey, "unlock")["manual_locked"]
        assert sample(journey, .5, active=False)["mode"] == "allowed"


def consume(family):
    core = family.core
    service = core.runtime
    assert service.sync.sync.tick(core.credentials()) == "empty"
    warnings = set()
    for step in range(361):
        elapsed = step / 2
        view = sample(family, elapsed)
        if step == 0:
            wait_until(lambda: ("websocket", "/commands") in family.visits)
        if view["warning_sec"] is not None:
            warnings.add(view["warning_sec"])
        assert view["used_sec"] == min(int(elapsed) + 1, 180)
        assert view["mode"] == ("allowed" if elapsed < 180 else "grace")
        service.lab_foreground(APP)
    service.lab_foreground(None)
    assert warnings == {60} and view["grace_sec"] == 60
    assert core.status()["policy_version"] == 1 and core.status()["dns_ready"]
    device, = family.parent.send("/parent/dashboard")["children"][0]["devices"]
    assert device["presence"] == "online" and device["device_id"] == core.credentials.scope()["device_id"]
    assert device["published_version"] == 1


def check_access(service, web, mode):
    restricted = mode == "restricted"
    assert service.quota.domain_state().mode == mode
    assert service.quota.application_decision(APP).mode == ("block" if restricted else "allow")
    assert service.quota.application_decision(replace(APP, role="school")).mode == "exempt"
    assert {address[0] for address in service.dns.endpoints} == {"127.0.0.1", "::1"}
    for address in service.dns.endpoints:
        for tcp in (False, True):
            assert ask(address, "ordinary.test", tcp=tcp).header.rcode == (
                RCODE.REFUSED if restricted else RCODE.NOERROR)
            assert ask(address, "school.test", tcp=tcp).header.rcode == RCODE.NOERROR
            assert ask(address, "game.test", tcp=tcp).header.rcode == RCODE.REFUSED
    assert web.request()[0] == ("denied_policy" if restricted else "connected")


def expire(family, web):
    service = family.core.runtime
    check_access(service, web, "grace")
    first = web.connection.sock
    for step in range(361, 479):
        view = sample(family, step / 2)
        assert view["mode"] == "grace" and view["used_sec"] == 180
    assert view["grace_sec"] == 1
    check_access(service, web, "grace")
    assert web.connection.sock is first
    assert sample(family, 239.5)["mode"] == "grace"
    assert sample(family, 240)["reason"] == "quota_exhausted"
    check_access(service, web, "restricted")
    assert first.fileno() == -1
    assert service.lab_application_admission(APP).state == "launch_denied"
    for name, expected in (("school.test", RCODE.NOERROR), ("game.test", RCODE.REFUSED)):
        wire = DNSRecord.question(name).pack()
        assert DNSRecord.parse(service.lab_dns_query(wire)).header.rcode == expected
    return first


def observed_ack(family, ident, *, status="applied", added=0):
    deadline = time.monotonic() + 5
    status_seen, uncertain = "unavailable", False
    while time.monotonic() < deadline:
        row = family.parent.send("/commands/" + ident)
        status_seen = row.get("status", "unavailable")
        uncertain = row.get("delivery_uncertain") is True
        if "receipt" in row:
            ack = row["receipt"]
            assert ack["command_id"] == ident and ack["mode"] == "synthetic"
            assert ack["status"] == status and ack["added_sec"] == added
            return ack
        time.sleep(.05)
    # Status only: never print command identifiers, receipts or credentials.
    if status_seen not in ("queued", "applied", "rejected", "expired"):
        status_seen = "unavailable"
    pytest.fail(f"no authenticated command receipt (status={status_seen}, offered={uncertain})", pytrace=False)


def manual(family, kind, **expected):
    data = payload(family.core.credentials.scope(), kind)
    family.parent.send("/commands", data=data, headers=family.headers, expected=202)
    return observed_ack(family, data["command_id"], **expected)


def restore(family, web, first):
    core, service = family.core, family.core.runtime
    assert not manual(family, "unlock")["manual_locked"]
    check_access(service, web, "restricted")
    request = {"request_id": str(uuid.uuid4()), "kind": "extra_time", "subject_type": None, "subject": None}
    request_message = {"operation": "request_submit", "request": request}
    assert service.pipe.dispatch(request_message, core.identity)["status"] == "accepted"
    family.clock.elapsed += 100_000
    decision = {"decision": "grant", "expected_version": None}
    route = "/parent/requests/" + request["request_id"] + "/decision"
    granted = family.parent.send(route, data=decision, headers=family.headers)
    ident = granted["effect"]["command_id"]
    observed_ack(family, ident, added=900)
    check_access(service, web, "allowed")
    assert web.connection.sock is not first
    assert service.lab_application_admission(APP).state == "not_restricted"
    assert family.parent.send(route, data=decision, headers=family.headers)["effect"]["status"] == "applied"
    assert service.command_client.journal.state()["bonus_sec"] == 900
    final = sample(family, 240.25, active=False)
    assert final["remaining_sec"] == 900 and final["used_sec"] == 180
    row, = service.pipe.dispatch({"operation": "requests_read"}, core.identity)["requests"]
    assert row["request_id"] == request["request_id"] and row["effect"]["status"] == "applied"


def manual_cycle(family, web):
    service = family.core.runtime
    previous = web.connection.sock
    family.clock.elapsed += 50_000
    assert manual(family, "lock")["manual_locked"]
    check_access(service, web, "restricted")
    assert sample(family, 240.5, active=False)["reason"] == "manual"
    assert previous.fileno() == -1
    family.clock.elapsed += 50_000
    assert not manual(family, "unlock")["manual_locked"]
    check_access(service, web, "allowed")
    assert web.connection.sock is not previous
    view = sample(family, 240.75, active=False)
    assert view["used_sec"] == 180 and view["remaining_sec"] == 900


def verify_reports(family):
    core, service = family.core, family.core.runtime
    pending = service.pipe.dispatch({"operation": "report", "period": "day"}, core.identity)
    before = family.parent.send(f"/children/{family.child}/reports/day")
    batch = service.sync.sync.outbox.prepare()["events"]
    assert pending["local_pending"] == len(batch)
    counts = Counter(row["type"] for row in batch)
    assert counts["quota_warning"] == 1 and counts["locked"] == 2
    assert counts["domain_query"] == counts["blocked_domain"] == counts["blocked_app"] == 1
    assert sum(row["duration_sec"] for row in batch if row["type"] == "app_stop") == 180
    assert all(len(row) == 7 for row in batch)
    assert pending["report"]["app_duration_sec"] == before["app_duration_sec"] == 0
    assert before["event_count"] == 2  # Server request and grant, before the Agent batch.
    assert service.sync.sync.tick(core.credentials()) == "accepted"
    assert service.sync.sync.tick(core.credentials()) == "empty"
    for period in ("day", "week"):
        child = service.pipe.dispatch({"operation": "report", "period": period}, core.identity)
        assert child["status"] == "online" and child["local_pending"] == 0
        parent = family.parent.send(f"/children/{family.child}/reports/{period}")
        assert parent["event_count"] == before["event_count"] + pending["local_pending"]
        for field, value in (("app_duration_sec", 180), ("domain_query_count", 1),
                             ("blocked_app_count", 1), ("blocked_domain_count", 1)):
            assert child["report"][field] == parent[field] == value
        for field in ("top_apps", "top_domains", "days", "event_count"):
            assert child["report"][field] == parent[field]
    audit = service.pipe.dispatch({"operation": "audit", "page": 1}, core.identity)
    rows = audit["audit"]["entries"]
    assert rows == family.parent.send(f"/parent/{family.child}/audit/1")["entries"]
    assert sum(row["kind"] == "request" for row in rows) == 1
    assert sum(row["kind"] == "command" for row in rows) == 5


def exercise(journey, web):
    service = journey.core.runtime
    with service.quota.runtime.sampling_session():
        consume(journey)
        first = expire(journey, web)
        restore(journey, web, first)
        manual_cycle(journey, web)
        count = service.sync.sync.outbox.count()
        assert sample(journey, 241, visible=False)["mode"] == "safe_stop"
        assert manual(journey, "lock", status="rejected")["manual_locked"] is False
        assert service.quota.domain_state().mode == "safe_stop"
        assert service.lab_application_admission(APP).reason == "scope_unavailable"
        assert service.command_client.journal.state()["bonus_sec"] == 900
        assert service.sync.sync.outbox.count() == count
        assert sample(journey, 241.5, active=False)["mode"] == "allowed"
        verify_reports(journey)
    assert journey.visits.count(("http", "/heartbeat")) == 5
    assert journey.visits.count(("websocket", "/commands")) == 1


def test_single_core_from_enrollment_to_restored_access_and_consistent_history(journey, monkeypatch, tmp_path):
    configure_workers(monkeypatch, journey.clock)
    resolver = Resolver()
    with listening(resolver.handle) as upstream, tls_endpoint(web_fixture([]), generate(tmp_path/"owned")) as web:
        core = enroll(journey, upstream)
        with running(core):
            assert core.agent_ready.wait(5)
            service = core.runtime
            endpoint = service.dns.endpoint
            endpoints = service.dns.endpoints
            with closing(OwnedHttpsSession(web, endpoint, service.quota.domain_state,
                                           "ordinary", synthetic=True)) as session:
                exercise(journey, session)
        assert core.phase == "stopped" and not service.running.is_set()
        assert service.dns.endpoint is None and not service.dns.proxy.cache.entries
        assert service.dns.endpoints == ()
        for address in endpoints:
            assert_closed(address)
    assert {row[0] for row in resolver.received} == {"ordinary.test", "school.test"}


def command_consumer_ready(monkeypatch):
    """Signal only after actual pinned WSS resume and eligibility checks.

    This is a fixture observer, not a substitute for a Server ACK. Startup
    and reconnect tests still submit commands before delivery is ready.
    """
    ready = threading.Event()
    consume = RotatingCommandClient._consume

    def observed(client, channel, *args):
        ready.set()
        return consume(client, channel, *args)

    monkeypatch.setattr(RotatingCommandClient, "_consume", observed)
    return ready


@pytest.mark.parametrize("transition", ["unlock", "stop", "hidden"])
def test_service_rechecks_before_owned_close(journey, monkeypatch, transition):
    configure_workers(monkeypatch, journey.clock)
    delivery_ready = command_consumer_ready(monkeypatch)
    core = enroll(journey, None)
    with running(core):
        assert core.agent_ready.wait(5)
        service = core.runtime
        assert sample(journey, 0)["mode"] == "allowed"
        assert delivery_ready.wait(5), "authenticated WSS resume not ready before LOCK"
        assert service.quota.eligible() and service.running.is_set()
        journey.clock.elapsed += 100_000
        assert manual(journey, "lock")["manual_locked"]
        assert service.lab_application_admission(APP).state == "launch_denied"

        def probe():
            if transition == "unlock":
                journey.clock.elapsed += 100_000
                assert not manual(journey, "unlock")["manual_locked"]
            elif transition == "stop":
                service.running.clear()
            else:
                assert sample(journey, 0.25, visible=False)["mode"] == "safe_stop"
            return True

        target = SimpleNamespace(identity=APP, running=probe, request_close=lambda: pytest.fail("stale close"))
        assert service.lab_application_reconcile(APP, target).state == "not_restricted"


@pytest.mark.parametrize("loss", ["hidden", "expired", "power"])
def test_core_rejects_grant_when_session_is_lost_in_journal(journey, monkeypatch, loss):
    configure_workers(monkeypatch, journey.clock)
    delivery_ready = command_consumer_ready(monkeypatch)
    core = enroll(journey, None)
    with running(core):
        assert core.agent_ready.wait(5)
        service = core.runtime
        assert sample(journey, 0)["mode"] == "allowed"
        assert delivery_ready.wait(5), "authenticated WSS resume not ready before ADD15"
        assert service.quota.eligible() and service.running.is_set()
        journal = service.command_client.journal
        original = journal._existing
        def previous(db, command):
            result = original(db, command)
            if loss == "hidden":
                service.quota.clear("session_inactive")
            elif loss == "expired":
                journey.clock.elapsed += 900_000
            else:
                core.on_power_event(4)
            return result
        monkeypatch.setattr(journal, "_existing", previous)
        journey.clock.elapsed += 50_000
        receipt = manual(journey, "add15", status="rejected")
        assert receipt["added_sec"] == journal.state()["bonus_sec"] == 0
