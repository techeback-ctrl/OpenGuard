"""Real loopback traffic on ephemeral ports, with a recorder in place of NRPT."""
import sys
import threading

import pytest
from dnslib import RCODE

from agent.dns import windows
from agent.dns.cloud_route import RouteSignal
from agent.dns.listener import _listeners, listening
from agent.policy.domain_rules import DomainState
from dns_fixture import Resolver, ask
from test_dns_service import wait_until


class RecordedRoute:
    def __init__(self):
        self.signal = RouteSignal()
        self.commands = []

    def update(self, healthy):
        self.commands.append(self.signal.instruction(healthy))

    def close(self):
        self.commands.append("close")


def temporary_listener(resolve, host, port, *, concurrent):
    assert port == 53
    return _listeners(resolve, host, 0, concurrent=concurrent)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows worker")
def test_session_and_policy_changes_only_flush_cache(monkeypatch):
    monkeypatch.setattr(windows, "_listeners", temporary_listener)
    state = DomainState(0, "safe_stop", ())
    service = windows.WindowsDns(lambda: state)
    service.route = route = RecordedRoute()
    resolver = Resolver()
    stop, ready = threading.Event(), threading.Event()
    worker = threading.Thread(target=service.run, args=(stop, ready))
    with listening(resolver.handle) as upstream:
        monkeypatch.setattr(windows, "windows_resolver", lambda: upstream)
        worker.start()
        try:
            assert ready.wait(5) and service.healthy
            wait_until(lambda: "apply" in route.commands)
            check_answers(service, resolver, RCODE.NOERROR)
            for mode in ("allowed", "grace", "restricted", "safe_stop", "restricted"):
                previous = route.commands.count("flush")
                state = DomainState(0 if mode == "safe_stop" else 1, mode, ())
                wait_until(lambda: route.commands.count("flush") > previous)
                expected = RCODE.REFUSED if mode == "restricted" else RCODE.NOERROR
                check_answers(service, resolver, expected)
            assert "release" not in route.commands
            assert route.commands.count("apply") == 1
        finally:
            stop.set()
            worker.join(10)
        assert not worker.is_alive() and route.commands[-1] == "close"


def check_answers(service, resolver, expected):
    resolver.received.clear()
    for endpoint in service.endpoints:
        for tcp in (False, True):
            assert ask(endpoint, "www.youtube.com", tcp=tcp).header.rcode == expected
            assert ask(endpoint, "school.edu.vn", tcp=tcp).header.rcode == RCODE.NOERROR
    sent = {row[0] for row in resolver.received}
    assert ("www.youtube.com" in sent) == (expected == RCODE.NOERROR)
    assert "school.edu.vn" in sent
