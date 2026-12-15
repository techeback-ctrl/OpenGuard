"""Disposable DNS worker lifecycle, real IPv6 transport and rollback."""
import errno
import socket
import sys
import threading
import time
from contextlib import contextmanager, nullcontext
from types import SimpleNamespace

import pytest
from dnslib import QTYPE,RCODE

from agent.dns import listener
from agent.dns.listener import LabUDP,listening,bound_listeners
from agent.dns.service import DnsService
from agent.policy.domain_rules import DomainState
from dns_fixture import Resolver,ask


def wait_until(predicate,timeout=5):
    deadline = time.monotonic()+timeout
    while time.monotonic()<deadline:
        if predicate():
            return
        time.sleep(0.025)
    pytest.fail("DNS lifecycle condition not reached",pytrace=False)


@contextmanager
def running_dns(service):
    stop,ready = threading.Event(),threading.Event()
    errors = []

    def run():
        try:
            service.run(stop,ready)
        except Exception as error:
            errors.append(type(error).__name__)
            ready.set()

    worker = threading.Thread(target=run)
    worker.start()
    try:
        assert ready.wait(5) and not errors and service.endpoint
        yield service.endpoint,errors
    finally:
        stop.set()
        worker.join(12)
        assert not worker.is_alive()
        assert service.endpoint is None and not service.proxy.cache.entries


def assert_closed(endpoint):
    family = socket.AF_INET6 if endpoint[0]=="::1" else socket.AF_INET
    with socket.socket(family,socket.SOCK_STREAM) as client:
        client.settimeout(0.5)
        assert client.connect_ex(endpoint)!=0
    with socket.socket(family,socket.SOCK_DGRAM) as client:
        client.bind(endpoint)


def test_dns_worker_restart_and_idle_cache_invalidation():
    state = [DomainState(1,"allowed",())]
    resolver = Resolver()
    with listening(resolver.handle) as upstream:
        service = DnsService(upstream,lambda:state[0],synthetic=True)
        with running_dns(service) as (endpoint,errors):
            assert ask(endpoint,"ordinary.test").header.rcode==RCODE.NOERROR
            assert ask(endpoint,"ordinary.test",tcp=True).header.rcode==RCODE.NOERROR
            assert len(resolver.received)==1 and service.proxy.cache.entries
            state[0]=DomainState(2,"restricted",())
            wait_until(lambda:not service.proxy.cache.entries)
            assert ask(endpoint,"ordinary.test").header.rcode==RCODE.REFUSED
            assert ask(endpoint,"school.test").header.rcode==RCODE.NOERROR
            assert not errors
        assert not errors
        assert_closed(endpoint)
        state[0]=DomainState(3,"allowed",())
        before = len(resolver.received)
        with running_dns(service) as (fresh,errors):
            assert ask(fresh,"ordinary.test").header.rcode==RCODE.NOERROR
            assert len(resolver.received)==before+1
            assert not errors
        assert_closed(fresh)


def test_ipv6_loopback_dns_udp_tcp_and_aaaa():
    state = [DomainState(1,"allowed",())]
    resolver = Resolver()
    with listening(resolver.handle) as upstream:
        service = DnsService(upstream,lambda:state[0],synthetic=True,host="::1")
        with running_dns(service) as (endpoint,errors):
            assert endpoint[0]=="::1"
            for tcp in (False,True):
                answer = ask(endpoint,"ordinary.test",QTYPE.AAAA,tcp=tcp)
                assert answer.header.rcode==RCODE.NOERROR and str(answer.rr[0].rdata)=="::1"
            state[0]=DomainState(2,"restricted",())
            assert ask(endpoint,"ordinary.test",QTYPE.AAAA).header.rcode==RCODE.REFUSED
            assert ask(endpoint,"school.test",QTYPE.AAAA,True).header.rcode==RCODE.NOERROR
            assert not errors
        assert_closed(endpoint)


def test_dns_worker_fault_closes_both_listeners(monkeypatch):
    resolver = Resolver()
    with listening(resolver.handle) as upstream:
        service = DnsService(upstream,lambda:DomainState(1,"allowed",()),synthetic=True)
        with running_dns(service) as (endpoint,errors):
            def fault(*args):
                raise RuntimeError("synthetic handler fault")
            monkeypatch.setattr(service.proxy,"handle",fault)
            with pytest.raises(OSError):
                ask(endpoint,"ordinary.test")
            wait_until(lambda:errors==["RuntimeError"])
        assert_closed(endpoint)


def test_partial_bind_rollback(monkeypatch):
    seen = []

    def fail_bind(self):
        seen.append(self.server_address[:2])
        raise OSError("synthetic second listener failure")

    monkeypatch.setattr(LabUDP,"server_bind",fail_bind)
    with pytest.raises(OSError,match="second listener"):
        with bound_listeners(lambda *_:b""):
            pytest.fail("partial listener published")
    assert len(seen)==1
    assert_closed(seen[0])


def test_public_listener_and_unscoped_service_rejected():
    with pytest.raises(ValueError):
        with bound_listeners(lambda *_:b"",host="0.0.0.0"):
            pytest.fail("non-loopback binding")
    with pytest.raises(ValueError):
        DnsService(("127.0.0.1",5300),lambda:None)


@pytest.mark.parametrize("host", ["127.0.0.1", "::1"])
def test_ephemeral_bind_releases_partial_tcp_and_keeps_existing_udp(host, monkeypatch):
    family = socket.AF_INET6 if host == "::1" else socket.AF_INET
    udp = listener.LabUDP6 if host == "::1" else LabUDP
    bind = udp.server_bind
    tried = []
    with socket.socket(family, socket.SOCK_DGRAM) as other:
        if sys.platform == "win32":
            other.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        def collide_once(server):
            address = server.server_address[:2]
            tried.append(address)
            if len(tried) == 1:
                other.bind(address)
            bind(server)

        monkeypatch.setattr(udp, "server_bind", collide_once)
        with bound_listeners(Resolver().handle, host=host) as pair:
            assert 2 <= len(tried) <= 4
            assert pair.endpoint == tried[-1] and tried[0] != tried[-1]
            assert other.getsockname()[:2] == tried[0]
            with socket.socket(family, socket.SOCK_STREAM) as probe:
                probe.bind(tried[0])
            for tcp in (False, True):
                assert ask(pair.endpoint, "school.test", tcp=tcp).header.rcode == RCODE.NOERROR
        assert_closed(tried[-1])
    assert_closed(tried[0])


@pytest.mark.parametrize("code,expected", [(errno.EADDRINUSE, 4), (errno.EACCES, 1), (errno.EIO, 1)])
def test_bounded_dns_bind_does_not_retry_other_failures(monkeypatch, code, expected):
    tried = []
    def fail(server):
        tried.append(server.server_address[:2])
        raise OSError(code, "controlled bind failure")

    monkeypatch.setattr(LabUDP, "server_bind", fail)
    with pytest.raises(OSError) as error:
        with bound_listeners(Resolver().handle):
            pytest.fail("unpaired sockets published")
    assert error.value.errno == code and len(tried) == expected
    for address in tried:
        assert_closed(address)


def test_no_retry_of_fixed_port_or_caller(monkeypatch):
    # Simulate bind failure without ever opening a privileged or fixed port.
    calls = []
    def unavailable(address, handler):
        calls.append(address)
        raise OSError(errno.EADDRINUSE, "busy")
    with monkeypatch.context() as patch:
        patch.setattr(listener, "validate_bind", lambda *_: None)
        patch.setattr(listener, "LabTCP", lambda address, _: nullcontext(SimpleNamespace(server_address=address)))
        patch.setattr(listener, "LabUDP", unavailable)
        with pytest.raises(OSError):
            with bound_listeners(Resolver().handle, port=53):
                pytest.fail("fixed port substituted")
    assert calls == [("127.0.0.1", 53)]
    with pytest.raises(OSError, match="caller fault"):
        with bound_listeners(Resolver().handle) as pair:
            raise OSError(errno.EADDRINUSE, "caller fault")
    assert_closed(pair.endpoint)


def windows_bind_error(code):
    # Explicit Windows error metadata permits the same control on Linux.
    error = PermissionError(errno.EACCES, "simulated Windows bind failure") if code == 10013 else OSError(
        errno.EADDRINUSE, "simulated Windows bind failure")
    error.winerror = code
    return error


@pytest.mark.parametrize("winerror", [10048, 10013])
@pytest.mark.parametrize("host", ["127.0.0.1", "::1"])
def test_ephemeral_second_bind_recovers_from_windows_collision(monkeypatch, winerror, host):
    udp = listener.LabUDP6 if host == "::1" else LabUDP
    tcp_type = listener.LabTCP6 if host == "::1" else listener.LabTCP
    tcp_bind = tcp_type.server_bind
    opened = []

    def track_tcp(server):
        opened.append(server.socket)
        tcp_bind(server)

    monkeypatch.setattr(tcp_type, "server_bind", track_tcp)
    bind = udp.server_bind
    tried = []
    def bind_on_retry(server):
        opened.append(server.socket)
        tried.append(server.server_address[:2])
        if len(tried) == 1:
            raise windows_bind_error(winerror)
        bind(server)

    monkeypatch.setattr(udp, "server_bind", bind_on_retry)
    with bound_listeners(Resolver().handle, host=host) as pair:
        assert pair.endpoint == tried[-1] and 2 <= len(tried) <= listener.EPHEMERAL_ATTEMPTS
        assert pair.servers[0].server_address[:2] == pair.servers[1].server_address[:2]
        for tcp in (False, True):
            assert ask(pair.endpoint, "school.test", tcp=tcp).header.rcode == RCODE.NOERROR
    # A rejected UDP port need not become available: the OS or another
    # owner may still reserve it. Verify our actual handles were closed.
    assert len(opened) == 2 * len(tried)
    assert all(sock.fileno() == -1 for sock in opened)


@pytest.mark.parametrize("host", ["127.0.0.1", "::1"])
def test_persistent_windows_access_denial_is_bounded_and_never_publishes(monkeypatch, host):
    udp = listener.LabUDP6 if host == "::1" else LabUDP
    tcp_type = listener.LabTCP6 if host == "::1" else listener.LabTCP
    tcp_bind = tcp_type.server_bind
    opened = []

    def track_tcp(server):
        opened.append(server.socket)
        tcp_bind(server)

    monkeypatch.setattr(tcp_type, "server_bind", track_tcp)
    tried = []
    original = windows_bind_error(10013)

    def fail(server):
        opened.append(server.socket)
        tried.append(server.server_address[:2])
        raise original

    monkeypatch.setattr(udp, "server_bind", fail)
    with pytest.raises(PermissionError) as error:
        with bound_listeners(Resolver().handle, host=host):
            pytest.fail("partial listener published")
    # Four second-bind collisions permit one reverse-direction first bind.
    # This fixture denies that first UDP bind too; never retry genuine
    # first-bind denial, change privileges or publish any partial pair.
    n = listener.EPHEMERAL_ATTEMPTS
    assert error.value is original and len(tried) == n + 1
    assert tried[-1] == (host, 0)
    assert len(opened) == 2 * n + 1
    assert all(sock.fileno() == -1 for sock in opened)


def test_first_tcp_bind_access_denial_does_not_retry(monkeypatch):
    tried = []
    original = windows_bind_error(10013)

    def fail(server):
        tried.append(server.server_address[:2])
        raise original

    monkeypatch.setattr(listener.LabTCP, "server_bind", fail)
    with pytest.raises(PermissionError) as error:
        with bound_listeners(Resolver().handle):
            pytest.fail("first bind denial bypassed")
    assert error.value is original and tried == [("127.0.0.1", 0)]


def test_fixed_port_windows_access_denial_does_not_retry(monkeypatch):
    # Do not actually bind port 53. Exercise only the allocation transaction.
    tried = []
    original = windows_bind_error(10013)

    def fail(address, handler):
        tried.append(address)
        raise original

    monkeypatch.setattr(listener, "validate_bind", lambda *_: None)
    monkeypatch.setattr(listener, "LabTCP",
                        lambda address, _: nullcontext(SimpleNamespace(server_address=address)))
    monkeypatch.setattr(listener, "LabUDP", fail)
    with pytest.raises(PermissionError) as error:
        with bound_listeners(Resolver().handle, port=53):
            pytest.fail("fixed port denial bypassed")
    assert error.value is original and tried == [("127.0.0.1", 53)]


def test_dual_stack_service_shares_policy_and_closes_all_sockets():
    state = [DomainState(1, "allowed", ())]
    with listening(Resolver().handle) as upstream:
        service = DnsService(upstream, lambda: state[0], synthetic=True, dual_stack=True)
        with running_dns(service):
            addresses = service.endpoints
            assert {address[0] for address in addresses} == {"127.0.0.1", "::1"}
            for address in addresses:
                for tcp in (False, True):
                    assert ask(address, "ordinary.test", QTYPE.AAAA, tcp).header.rcode == RCODE.NOERROR
            state[0] = DomainState(2, "restricted", ())
            for address in addresses:
                for tcp in (False, True):
                    assert ask(address, "ordinary.test", QTYPE.AAAA, tcp).header.rcode == RCODE.REFUSED
                    assert ask(address, "school.test", QTYPE.AAAA, tcp).header.rcode == RCODE.NOERROR
            state[0] = DomainState(3, "allowed", ())
            assert all(ask(address, "ordinary.test").header.rcode == RCODE.NOERROR
                       for address in addresses)
        assert service.endpoints == ()
        for address in addresses:
            assert_closed(address)


def test_dual_stack_failure_never_publishes_partial_readiness(monkeypatch):
    from agent.dns import service as module

    seen = []
    original = module.bound_listeners

    @contextmanager
    def bind(resolve, *, host, port):
        if host == "::1":
            raise OSError("synthetic IPv6 startup fault")
        with original(resolve, host=host, port=port) as pair:
            seen.append(pair.endpoint)
            yield pair

    monkeypatch.setattr(module, "bound_listeners", bind)
    with listening(Resolver().handle) as upstream:
        service = DnsService(upstream, lambda: DomainState(1, "allowed", ()),
                             synthetic=True, dual_stack=True)
        ready = threading.Event()
        with pytest.raises(OSError, match="IPv6 startup fault"):
            service.run(threading.Event(), ready)
        assert not ready.is_set() and service.endpoint is None and service.endpoints == ()
        assert len(seen) == 1
        assert_closed(seen[0])
