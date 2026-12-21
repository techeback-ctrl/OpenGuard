"""Synthetic browser and resolver identity checks, no system logging or live DNS."""
from types import SimpleNamespace
from unittest.mock import Mock
import struct

import pytest

from agent.dns.web_signal import WebSignal, web_notice
from agent.policy.domain_rules import DomainState
from agent.service.setup_ipc import valid_web_reply
from test_dns_activity_scope import owned_dns

STATE = DomainState(7, "restricted", (), "quota_exhausted")


def test_scoped_domain_expires_and_requires_current_policy():
    now = [0]
    signal = WebSignal(lambda: now[0])
    signal.record(STATE)
    dns = SimpleNamespace(healthy=True, endpoint=True, route=SimpleNamespace(ready=True),
                          proxy=SimpleNamespace(web_signal=signal))
    signal.confirm(STATE, "example.org")
    signal.confirm(STATE, "example.org")
    reply = web_notice(dns, lambda: STATE)
    assert valid_web_reply(reply) and reply["domains"] == ["example.org"]
    assert "domains" not in web_notice(dns, lambda: DomainState(8,"restricted",(),"quota_exhausted"))
    now[0] = 4
    assert "domains" not in web_notice(dns, lambda: STATE)


@pytest.mark.parametrize("bad", [["abc.example.org"], ["http://example.org/"], ["example.org"]*2,
                                 [], [None], ["127.0.0.1"], ["example.org", "a.org", "b.org", "c.org"]])
def test_reject_unsafe_dns_choices(bad):
    assert not valid_web_reply(dict(quota=True, recent=True, domains=bad))


def packet(pid=43, address="127.0.0.1", name="private.example.org"):
    return ((name+"\0").encode("utf-16-le") + struct.pack("<I", 1)
            + (address+"\0").encode("utf-16-le") + struct.pack("<II", 0, pid))


@pytest.mark.parametrize("case", ["ok", "wrong_session", "not_browser", "old", "wrong_dns", "different", "stopped"])
def test_dns_client_correlates_exact_query_once(monkeypatch, case):
    from agent.dns import browser_dns as mod
    now = [100.0]
    pending = mod.BrowserQueries(lambda: now[0])
    publish = Mock()
    monkeypatch.setattr(mod, "scoped_process", lambda *a, **k:
                        None if case == "wrong_session" else "other.exe" if case == "not_browser" else "chrome.exe")
    pending.expect("private.example.org", 1, ("sid", 1), publish, lambda: case != "stopped")
    now[0] += 10 if case == "old" else 0.5
    data = packet(address="8.8.8.8" if case == "wrong_dns" else "127.0.0.1",
                  name="other.example.org" if case == "different" else "private.example.org")
    pending.event(data, 100.0)
    pending.event(data, 100.0)
    assert publish.call_count == int(case == "ok")
    assert "private.example.org" not in repr(pending.entries)


def exhaust_quota(lab):
    from test_native_quota import signal

    for _ in range(241):
        lab.clock.advance()
        lab.quota.observe(signal(lab.clock.tick * 1000))
        lab.quota.tick()
    assert lab.quota.domain_state().lock_reason == "quota_exhausted"


@pytest.mark.parametrize("expired", [False, True])
def test_shared_resolver_to_encrypted_report(owned_dns, monkeypatch, expired):
    from agent.dns import observed, browser_dns, cloud_route
    from agent.dns.windows import WindowsDns
    from agent.service.product import ProductRuntime
    from dnslib import DNSRecord, RCODE
    lab = owned_dns
    if expired:
        exhaust_quota(lab)
    product = ProductRuntime.__new__(ProductRuntime)
    product.phase, product.runtime, product.agent_ready = "running", lab.service, lab.service.running
    product.identity = ("sid", 1)
    monkeypatch.setattr(cloud_route, "active_session", lambda _: True)
    dns = product.windows_dns = WindowsDns(product.windows_dns_policy)
    dns.healthy, dns.route = True, SimpleNamespace(ready=True)
    dns.observer, dns.browser_only = product.dns_observer, True
    monkeypatch.setattr(dns.proxy, "_forward", lambda q, *args: q.reply())
    monkeypatch.setattr(observed, "owner_pid", lambda *args: 987)
    monkeypatch.setattr(browser_dns, "scoped_process", lambda *a, **k: "msedge.exe")
    resolver = observed.ScopedResolver(dns, lab.service._stop)
    pending = browser_dns.BrowserQueries(lambda: 100)
    resolver.shared = SimpleNamespace(pid=987, pending=pending)
    reply = resolver.from_peer(DNSRecord.question("private.example.org").pack(), False,
                               ("127.0.0.1", 12345), ("127.0.0.1", 53))
    assert DNSRecord.parse(reply).header.rcode == (RCODE.REFUSED if expired else RCODE.NOERROR)
    if expired:
        assert dns.proxy.web_signal.matches(lab.quota.domain_state())
    before = lab.outbox.count()
    if not expired:
        assert before == 0
    pending.event(packet(), 100)
    assert lab.outbox.count() == before + 1
    check_dns_report(lab.outbox.prepare()["events"], expired)


def check_dns_report(events, expired):
    from datetime import timezone
    from shared.reporting import aggregate, from_us

    event, = [row for row in events if row["subject"] == "example.org"]
    assert event["type"] == ("blocked_domain" if expired else "domain_query")
    report = aggregate(events, [from_us(event["ts"]).date().isoformat()], timezone.utc, include_web=True)
    assert report["blocked_domain_count"] == int(expired)
    assert len(event) == 7 and event["duration_sec"] is None


def test_event_record_filter_and_layout():
    import ctypes as c
    import time
    from agent.dns.client_trace import ClientTrace, Record, DNS, Logfile, Properties
    assert (Logfile.callback.offset, Properties.name.offset, Record.data.offset) == (424, 120, 96)
    trace = ClientTrace()
    trace.pid, trace.pending = 123, Mock()
    body = c.create_string_buffer(packet())
    record = Record(pid=123, timestamp=int((time.time()+11644473600)*1e7),
                    event=3011, version=2, length=len(packet()), data=c.addressof(body))
    record.provider[:] = DNS
    trace._record(c.pointer(record))
    trace.pending.event.assert_called_once()
    assert trace.pending.event.call_args.args[0] == packet()
    record.pid = 456
    trace._record(c.pointer(record))
    trace.pending.event.assert_called_once()


@pytest.mark.parametrize("host,base", [("private.example.org", "example.org"),
                                       ("www.alibabacloud.com", "alibabacloud.com")])
def test_shared_quota_notice_requires_matching_browser(monkeypatch, host, base):
    from threading import Event
    from agent.dns import observed, browser_dns
    from agent.dns.windows import WindowsDns
    from dnslib import DNSRecord, RCODE
    dns = WindowsDns(lambda: STATE)
    dns.healthy, dns.route, dns.endpoint = True, SimpleNamespace(ready=True), True
    publish = Mock(return_value=True)
    dns.observer = lambda: (("sid", 1), publish)
    monkeypatch.setattr(observed, "owner_pid", lambda *a: 987)
    monkeypatch.setattr(browser_dns, "scoped_process", lambda *a, **k: "msedge.exe")
    resolver = observed.ScopedResolver(dns, Event())
    pending = browser_dns.BrowserQueries(lambda: 100)
    resolver.shared = SimpleNamespace(pid=987, pending=pending)
    reply = resolver.from_peer(DNSRecord.question(host).pack(), False,
                               ("127.0.0.1", 12345), ("127.0.0.1", 53))
    assert DNSRecord.parse(reply).header.rcode == RCODE.REFUSED
    assert "domains" not in web_notice(dns, lambda: STATE)
    pending.event(packet(name=host), 100)
    publish.assert_called_once_with(base, True, STATE)
    assert web_notice(dns, lambda: STATE)["domains"] == [base]


def test_late_delivery_preserves_original_event_timestamp(monkeypatch):
    from agent.dns import browser_dns
    now = [100.]
    signal = WebSignal(lambda: now[0])
    signal.record(STATE)
    pending = browser_dns.BrowserQueries(lambda: now[0])
    monkeypatch.setattr(browser_dns, "scoped_process", lambda *a, **kw: "msedge.exe")
    pending.expect("private.example.org", 1, ("sid", 1),
                   lambda: signal.confirm(STATE, "example.org"), lambda: True)
    now[0] += 8
    assert not signal.matches(STATE)
    pending.expire()
    pending.event(packet(), 100.1)
    assert signal.choices(STATE) == ["example.org"]


def test_retry_can_match_after_previous_response_window(monkeypatch):
    from agent.dns import browser_dns
    now = [100.]
    pending = browser_dns.BrowserQueries(lambda: now[0])
    monkeypatch.setattr(browser_dns, "scoped_process", lambda *a, **kw: "msedge.exe")
    old, retry = Mock(), Mock()
    pending.expect("private.example.org", 1, ("sid", 1), old, lambda: True)
    now[0] += 2
    pending.expect("private.example.org", 1, ("sid", 1), retry, lambda: True)
    pending.event(packet(), 100.2)
    old.assert_called_once()  # Original timestamp uniquely identifies the earlier request.
    retry.assert_not_called()
    pending.event(packet(), 102.1)
    retry.assert_called_once()


def test_overlapping_replies_remain_ambiguous(monkeypatch):
    from agent.dns import browser_dns
    now = [100.]
    pending = browser_dns.BrowserQueries(lambda: now[0])
    monkeypatch.setattr(browser_dns, "scoped_process", lambda *a, **kw: "msedge.exe")
    publish = Mock()
    for stamp in (100., 100.5):
        now[0] = stamp
        pending.expect("private.example.org", 1, ("sid", 1), publish, lambda: True)
    pending.event(packet(), 100.51)
    publish.assert_not_called()


def test_delayed_browser_evidence_outside_retry_overlap(monkeypatch):
    from agent.dns import browser_dns
    now = [100.]
    pending = browser_dns.BrowserQueries(lambda: now[0])
    monkeypatch.setattr(browser_dns, "scoped_process", lambda *a, **kw: "msedge.exe")
    first, second = Mock(), Mock()
    for stamp, publish in ((100., first), (100.5, second)):
        now[0] = stamp
        pending.expect("private.example.org", 1, ("sid", 1), publish, lambda: True)
    now[0] = 103.
    for stamp in (100.1, 100.1, 100.6, 101.2, 101.2):
        pending.event(packet(), stamp)
    first.assert_called_once()
    second.assert_called_once()


def test_busy_domain_keeps_latest_unique_response_and_expires(monkeypatch):
    from agent.dns import browser_dns
    pending = browser_dns.BrowserQueries(lambda: now)
    monkeypatch.setattr(browser_dns, "scoped_process", lambda *a, **kw: "msedge.exe")
    publish = Mock()
    for i in range(9):
        now = 100. + i * .5
        pending.expect("private.example.org", 1, ("sid", 1), publish, lambda: True)
    now = 105.
    pending.event(packet(), 100.6)
    publish.assert_not_called()
    pending.event(packet(), 104.8)
    publish.assert_called_once()
    now = 114.
    pending.expire()
    assert not pending.entries
