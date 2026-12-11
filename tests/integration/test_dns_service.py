"""Disposable DNS worker lifecycle, real IPv6 transport and rollback."""
import socket
import threading
import time
from contextlib import contextmanager

import pytest
from dnslib import QTYPE,RCODE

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
