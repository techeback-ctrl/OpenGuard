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
