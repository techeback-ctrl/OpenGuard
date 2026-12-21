"""T045/T050 synthetic DNS and authenticated Status UI notice boundaries."""
from types import SimpleNamespace
from unittest.mock import Mock

from dnslib import DNSRecord, RCODE

from agent.dns.web_signal import web_notice
from agent.dns.windows import WindowsProxy
from agent.policy.domain_rules import DomainState
from agent.service.setup_ipc import setup_dispatch


def ask(proxy, name="ordinary.example", kind="A"):
    reply = proxy.handle(DNSRecord.question(name, kind).pack())
    return DNSRecord.parse(reply).header.rcode


def test_refusal_is_unchanged_and_notice_expires_without_identifiers():
    state = DomainState(4, "restricted", (), "quota_exhausted")
    proxy = WindowsProxy(lambda: state)
    proxy.web_signal.clock = lambda: 5
    assert ask(proxy) == RCODE.REFUSED
    assert "ordinary" not in repr(vars(proxy.web_signal))
    assert not proxy.web_signal.matches(DomainState(5, "restricted", (), "quota_exhausted"))
    assert proxy.web_signal.matches(state)
    proxy.web_signal.clock = lambda: 10
    assert not proxy.web_signal.matches(state)
    proxy.web_signal.record = Mock(side_effect=RuntimeError)
    assert ask(proxy) == RCODE.REFUSED


def test_no_web_signal_from_schedule_manual_explicit_block_or_allowed_school():
    state = DomainState(3, "restricted", (), "schedule")
    proxy = WindowsProxy(lambda: state)
    for reason in ("schedule", "manual", "quota_exhausted"):
        state = DomainState(3, "restricted", (("deny.example", True, "block"),), reason)
        assert ask(proxy, "deny.example" if reason == "quota_exhausted" else "normal.example") == RCODE.REFUSED
        assert not proxy.web_signal.matches(state)
    proxy.resolve = lambda name, kind: DNSRecord.question(name).reply()
    assert ask(proxy, "school.test") == RCODE.NOERROR
    assert not proxy.web_signal.matches(state)
    assert ask(proxy, kind="AAAA") == RCODE.REFUSED
    assert proxy.web_signal.matches(state)
    assert ask(proxy, "deny.example") == RCODE.REFUSED
    assert not proxy.web_signal.matches(state)
    assert ask(proxy) == RCODE.REFUSED
    proxy.resolve = Mock(side_effect=TimeoutError)
    assert ask(proxy, "school.test") == RCODE.SERVFAIL
    assert not proxy.web_signal.matches(state)


def test_optional_web_provider_failure_keeps_setup_dispatch_alive():
    provider = Mock()
    provider.web_notice.side_effect = RuntimeError("optional signal unavailable")
    assert "quota" not in setup_dispatch({"operation":"web_notice"}, ("sid",2), ("sid",2), provider)


def test_setup_web_notice_needs_matching_identity_exact_operation_and_active_route():
    from agent.service.product import ProductRuntime
    runtime = ProductRuntime.__new__(ProductRuntime)
    runtime.phase = "running"
    runtime.agent_ready = Mock()
    runtime.agent_ready.is_set.return_value = True
    state = DomainState(4, "restricted", (), "quota_exhausted")
    runtime.windows_dns_policy = lambda: state
    proxy = WindowsProxy(lambda: state)
    runtime.windows_dns = SimpleNamespace(healthy=True, endpoint=("127.0.0.1",53),
                                         route=SimpleNamespace(ready=True), proxy=proxy)
    expected = ("sid",2)

    def check(actual=expected, **extra):
        return setup_dispatch(dict(operation="web_notice", **extra), actual, expected, runtime)

    assert check() == {"quota": True, "recent": False}
    ask(proxy)
    assert "quota" not in check(("sid",3))
    assert "quota" not in check(name="forbidden")
    assert check() == {"quota": True, "recent": True}
    runtime.windows_dns.route.ready = False
    assert check() == {"quota": False, "recent": False}
    runtime.windows_dns.route.ready = True
    state = DomainState(4, "grace", ())
    assert check() == {"quota": False, "recent": False}


def test_web_policy_appeal_exposes_only_recent_registered_domain():
    state = DomainState(4, "allowed", (("example.org", True, "block"),))
    proxy = WindowsProxy(lambda: state)
    proxy.web_signal.clock = lambda: 5
    dns = SimpleNamespace(healthy=True, endpoint=True, route=SimpleNamespace(ready=True), proxy=proxy)
    assert ask(proxy, "private.example.org") == RCODE.REFUSED
    expected = {"notice": dict(kind="domain", subject="example.org", reason="block_parent")}
    assert web_notice(dns, lambda: state) == expected
    assert "private" not in repr(vars(proxy.web_signal))
    provider = Mock()
    provider.web_notice.return_value = expected
    assert setup_dispatch({"operation":"web_notice"}, ("sid",2), ("sid",2), provider) == expected
    assert "notice" not in setup_dispatch({"operation":"web_notice"}, ("sid",1), ("sid",2), provider)
    assert "notice" not in web_notice(dns, lambda: DomainState(5, "allowed", ()))
    proxy.web_signal.clock = lambda: 9
    assert "notice" not in web_notice(dns, lambda: state)
