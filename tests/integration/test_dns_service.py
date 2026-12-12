"""Disposable DNS worker lifecycle, real IPv6 transport and rollback."""
import errno
import socket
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


@pytest.mark.parametrize("winerror,expect_retry", [(10048, True), (10013, False)])
def test_windows_simulated_udp_errors_respect_permissions(monkeypatch, winerror, expect_retry):
    bind = LabUDP.server_bind
    tried = []
    def bind_on_retry(server):
        tried.append(server.server_address[:2])
        if len(tried) == 1:
            error = OSError("simulated Windows bind failure")
            error.winerror = winerror
            raise error
        bind(server)
    monkeypatch.setattr(LabUDP, "server_bind", bind_on_retry)
    if expect_retry:
        with bound_listeners(Resolver().handle) as pair:
            assert pair.endpoint == tried[-1] and len(tried) >= 2
    else:
        with pytest.raises(OSError) as error:
            with bound_listeners(Resolver().handle):
                pytest.fail("access failure must not be retried")
        assert error.value.winerror == winerror and len(tried) == 1
    for address in tried:
        assert_closed(address)
