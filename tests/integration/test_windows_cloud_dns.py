from dnslib import DNSRecord, QTYPE, RCODE, RR, A
import pytest

from agent.policy.domain_rules import DomainState


def test_windows_filter_without_network(monkeypatch):
    from agent.dns import windows
    state = DomainState(1, "allowed", (("deny.example", True, "block"),))
    sent = []

    def upstream(name, qtype, endpoint=None):
        sent.append(name)
        result = DNSRecord.question(name).reply()
        result.add_answer(RR(name, QTYPE.A, ttl=30, rdata=A("192.0.2.1")))
        return result

    monkeypatch.setattr(windows, "resolve_windows", upstream)
    proxy = windows.WindowsProxy(lambda: state)
    def ask(host):
        return DNSRecord.parse(proxy.handle(DNSRecord.question(host).pack())).header.rcode

    assert ask("www.youtube.com") == RCODE.NOERROR
    assert ask("x.deny.example") == RCODE.REFUSED
    state = DomainState(2, "restricted", (("example.org", False, "allow"),))
    assert ask("www.youtube.com") == RCODE.REFUSED
    for host in ("mit.edu", "uni.edu.vn", "example.org"):
        assert ask(host) == RCODE.NOERROR
    assert ask("mit.edu.evil.com") == RCODE.REFUSED
    assert sent == ["www.youtube.com", "mit.edu", "uni.edu.vn", "example.org"]
    state = DomainState(0, "safe_stop", ())
    assert ask("www.youtube.com") == RCODE.NOERROR


@pytest.mark.parametrize("address", ["127.0.0.1", "::1", "0.0.0.0", "224.0.0.1", "bad"])
def test_windows_upstream_cannot_reenter_proxy(address):
    from agent.dns.windows import resolver_address
    with pytest.raises(ValueError):
        resolver_address(address)


def test_control_plane_survives_lock_and_cannot_authorize_siblings(monkeypatch):
    from agent.dns import windows
    host = "control.example.org"
    locked = DomainState(2, "restricted", (("example.org", True, "block"),))
    proxy = windows.WindowsProxy(lambda: locked, control_host=host)
    assert proxy.decision(host, locked) == "safety"
    assert proxy.decision("sub." + host, locked) == "block_parent"
    assert proxy.decision(host + ".evil.net", locked) == "block_lock"


def test_use_saved_resolver_only_while_local_redirect_owned(monkeypatch):
    from agent.dns import windows
    monkeypatch.setattr(windows, "windows_resolver", lambda: ("192.0.2.1", 53))
    state = DomainState(2, "restricted", ())
    proxy = windows.WindowsProxy(lambda: state)
    proxy.pin_resolver()
    monkeypatch.setattr(windows, "windows_resolver", lambda: windows.resolver_address("127.0.0.1"))
    assert proxy.active_resolver() == ("192.0.2.1", 53)
    proxy.release_resolver()
    with pytest.raises(ValueError):
        proxy.active_resolver()

def test_slow_upstream_does_not_delay_blocked_names(monkeypatch):
    import threading
    from concurrent.futures import ThreadPoolExecutor
    from agent.dns import windows
    from agent.dns.listener import _listeners
    from agent.dns.wire import exchange
    entered, release = threading.Event(), threading.Event()
    state = DomainState(2, "restricted", ())

    def upstream(name, qtype, endpoint=None):
        entered.set()
        release.wait(3)
        return DNSRecord.question(name).reply()

    monkeypatch.setattr(windows, "resolve_windows", upstream)
    proxy = windows.WindowsProxy(lambda: state)
    with ThreadPoolExecutor(2) as pool, _listeners(proxy.handle, "127.0.0.1", 0, concurrent=True) as pair:
        pending = pool.submit(exchange, DNSRecord.question("mit.edu"), pair.endpoint)
        try:
            assert entered.wait(1)
            denied = exchange(DNSRecord.question("www.youtube.com"), pair.endpoint)
            assert denied.header.rcode == RCODE.REFUSED
            state = DomainState(3, "restricted", (("mit.edu", True, "block"),))
        finally:
            release.set()
        assert pending.result().header.rcode == RCODE.SERVFAIL


def test_chat_requests_during_quota_lock(monkeypatch):
    from agent.dns import windows
    from dnslib import CNAME
    state = DomainState(2, "restricted", (), "quota_exhausted")
    proxy = windows.WindowsProxy(lambda: state)
    alias = "auth.openai.com.cdn.cloudflare.net"

    def upstream(name, qtype, endpoint=None):
        reply = DNSRecord.question(name).reply()
        if name == "auth.openai.com":
            reply.add_answer(RR(name, QTYPE.CNAME, ttl=30, rdata=CNAME(alias)))
            name = alias
        reply.add_answer(RR(name, QTYPE.A, ttl=30, rdata=A("192.0.2.3")))
        return reply

    monkeypatch.setattr(windows, "resolve_windows", upstream)
    def ask(name):
        return DNSRecord.parse(proxy.handle(DNSRecord.question(name).pack())).header.rcode

    for name in ("github.com", "api.github.com", "chatgpt.com", "ws.chatgpt.com", "auth.openai.com", "cdn.oaistatic.com",
                 "files.oaiusercontent.com", "challenges.cloudflare.com", "api.openai.com"):
        assert ask(name) == RCODE.NOERROR
    for name in ("notgithub.com", "github.com.example.net", "github.io", "youtube.com",
                 "chatgpt.com.example.net", "fakeopenai.com", alias, "other.cloudflare.com"):
        assert ask(name) == RCODE.REFUSED
    state = DomainState(3, "restricted", (("openai.com", True, "block"),))
    assert ask("api.openai.com") == RCODE.REFUSED
    state = DomainState(4, "restricted", (("github.com", True, "block"),), "quota_exhausted")
    assert ask("github.com") == ask("api.github.com") == RCODE.REFUSED


def test_exception_cname_chain_scoped_to_original_question(monkeypatch):
    from agent.dns import windows
    from dnslib import CNAME
    rules = (("family.test", False, "allow"),)
    state = DomainState(1, "restricted", rules, "quota_exhausted")
    proxy = windows.WindowsProxy(lambda: state)

    def upstream(name, qtype, endpoint=None):
        reply = DNSRecord.question(name).reply()
        for alias in ("edge.example.net", "pool.example.net"):
            reply.add_answer(RR(name, QTYPE.CNAME, ttl=30, rdata=CNAME(alias)))
            name = alias
        reply.add_answer(RR(name, QTYPE.A, ttl=30, rdata=A("192.0.2.3")))
        return reply

    monkeypatch.setattr(windows, "resolve_windows", upstream)
    def ask(name):
        return DNSRecord.parse(proxy.handle(DNSRecord.question(name).pack())).header.rcode

    for name in ("web.mit.edu", "school.edu.vn", "family.test"):
        assert ask(name) == RCODE.NOERROR
    for name in ("edu.example.net", "sub.family.test", "edge.example.net", "pool.example.net"):
        assert ask(name) == RCODE.REFUSED
    state = DomainState(2, "restricted", rules + (("pool.example.net", False, "block"),))
    assert ask("web.mit.edu") == RCODE.SERVFAIL


def test_control_host_only_exempts_its_validated_alias_chain(monkeypatch):
    from dnslib import CNAME
    from agent.dns.windows import WindowsProxy

    host, alias = "control.example.org", "edge.example.net"
    state = DomainState(2, "restricted", (("example.net", True, "block"),), "quota_exhausted")
    proxy = WindowsProxy(lambda: state, control_host=host)
    def resolve(name, kind):
        assert name == host
        response = DNSRecord.question(name).reply()
        response.add_answer(RR(name, QTYPE.CNAME, rdata=CNAME(alias)))
        response.add_answer(RR(alias, QTYPE.A, rdata=A("192.0.2.1")))
        return response
    monkeypatch.setattr(proxy, "resolve", resolve)
    def unexpected(*args):
        pytest.fail("control host must not produce browsing activity")
    result = DNSRecord.parse(proxy.handle(DNSRecord.question(host.upper()+".").pack(), activity=unexpected))
    assert result.header.rcode == RCODE.NOERROR and len(result.rr) == 2
    assert DNSRecord.parse(proxy.handle(DNSRecord.question(alias).pack())).header.rcode == RCODE.REFUSED
