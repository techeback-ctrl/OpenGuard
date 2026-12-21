"""Regression for scoped Windows measurements, with no workstation observations."""
import pytest
from types import SimpleNamespace
from threading import Event
from dnslib import DNSRecord, RCODE
from agent.dns import observed
from agent.dns.windows import WindowsDns
from agent.service.windows_owner import reportable_name
from agent.time.native_runtime import valid_sample
from agent.dns.windows import WindowsProxy
from agent.service.quota_ipc import quota_request
from agent.sync.activity import ActivityProducer
from shared.events import valid_subject
from test_dns_activity_scope import owned_dns
from test_native_quota import signal


def sample(lab, **kwargs):
    lab.clock.tick += 200_000
    value = signal(lab.clock.tick * 1000, **kwargs)
    assert quota_request({"operation":"quota_observe", "sample":value}, ("user",1), ("user",1),
                         lab.quota.observe)["collection"]
    lab.quota.tick()


def test_owned_pid_becomes_duration(owned_dns):
    lab = owned_dns
    lab.quota.activity = ActivityProducer(lab.outbox, clock=lambda:lab.clock.tick / 1e6)
    lab.quota.foreground_name = lambda pid, stamp: "chrome.exe" if pid == 12 else None
    for _ in range(11):
        sample(lab, foreground_pid=12)
    sample(lab, foreground_pid=15)
    events = lab.outbox.prepare()["events"]
    assert [(e["type"], e["subject"], e["duration_sec"]) for e in events] == [
        ("app_start", "chrome.exe", None), ("app_stop", "chrome.exe", 2)]


def test_same_process_resampled_during_lookup(owned_dns):
    lab = owned_dns
    lab.quota.activity = ActivityProducer(lab.outbox, clock=lambda:lab.clock.tick / 1e6)

    def renew(pid, stamp):
        lab.clock.tick += 1
        lab.quota.observe(signal(stamp+1000, foreground_pid=pid))
        return "demo.exe"

    lab.quota.foreground_name = renew
    for _ in range(11):
        sample(lab, foreground_pid=12)
    sample(lab, foreground=False)
    assert lab.outbox.count() == 2


def test_windows_proxy_minimizes_domain(owned_dns, monkeypatch):
    lab = owned_dns
    proxy = WindowsProxy(lab.quota.domain_state)
    monkeypatch.setattr(proxy, "_forward", lambda q, name, state:q.reply())
    rows = []
    for name in ("private.store.example.co.uk", "host.internal", "co.uk", "127.0.0.1"):
        proxy.handle(DNSRecord.question(name).pack(), activity=lambda *args:rows.append(args[:2]))
    assert rows == [("example.co.uk", False)]
    assert valid_subject("domain_query", rows[0][0], ())


@pytest.mark.parametrize("subject", ["private.example.co.uk", "example.com/path", "co.uk", "1.2.3.4",
                                      "private.school.test", "school.test", "UPPER.com", "host.internal"])
def test_unsuitable_subjects_rejected(subject):
    assert not valid_subject("domain_query", subject, ())


@pytest.mark.parametrize("pid", [False, True, 0, -1, 2**32, 0.1, "12", None])
def test_strict_transient_pid(pid):
    assert not valid_sample(signal(1, foreground_pid=pid), 1)


@pytest.mark.parametrize("change", [{"visible":False}, {"locked":True}, {"idle_sec":300}, {"foreground":False}])
def test_inactive_pid_declined(change):
    assert not valid_sample(signal(1, foreground_pid=17, **change), 1)


def test_labels_exclude_protected_hosts():
    assert reportable_name("C:/Apps/CHROME.EXE") == "chrome.exe"
    for name in ("explorer.exe", "ogk-test.exe", "pwsh.exe", "report.txt", "taskmgr.exe"):
        assert reportable_name("C:/apps/"+name) is None


@pytest.mark.parametrize("action", ["lost", "shared", "rebound", "unhealthy", "stop", "failed", "authorized"])
def test_dns_account_and_owner_recheck(owned_dns, monkeypatch, action):
    lab, published = owned_dns, []
    dns = WindowsDns(lab.quota.domain_state)
    dns.healthy, dns.route = True, SimpleNamespace(ready=True)
    dns.observer = lambda:(("scope", 1), lambda *row:published.append(row[:2]))
    stop = Event()
    resolver = observed.ScopedResolver(dns, stop)
    pids = iter((22, 23 if action == "rebound" else 22))
    monkeypatch.setattr(observed, "owner_pid", lambda *args:next(pids))
    monkeypatch.setattr(observed, "scoped_process", lambda *args:action != "shared")

    def resolve(q, name, state):
        if action == "lost":
            lab.quota.clear("session_inactive")
        if action == "unhealthy":
            dns.healthy = False
        if action == "stop":
            stop.set()
        reply = q.reply()
        if action == "failed":
            reply.header.rcode = RCODE.SERVFAIL
        return reply

    monkeypatch.setattr(dns.proxy, "_forward", resolve)
    answer = resolver.from_peer(DNSRecord.question("www.example.org").pack(), False,
                                ("127.0.0.1",3456), ("127.0.0.1",53))
    code = RCODE.SERVFAIL if action in ("failed","lost") else RCODE.NOERROR
    assert DNSRecord.parse(answer).header.rcode == code
    assert published == ([("example.org",False)] if action == "authorized" else [])


def test_dns_ambiguous_socket_has_no_owner(monkeypatch):
    import sys
    peer = ("127.0.0.1", 3050)
    target = ("127.0.0.1", 53)
    rows = [SimpleNamespace(pid=8, laddr=SimpleNamespace(ip=peer[0], port=peer[1]))]
    monkeypatch.setitem(sys.modules, "psutil", SimpleNamespace(net_connections=lambda kind:rows))
    assert observed.owner_pid(peer, target, False) == 8
    rows.append(SimpleNamespace(pid=9, laddr=SimpleNamespace(ip="0.0.0.0", port=peer[1])))
    assert observed.owner_pid(peer, target, False) is None
