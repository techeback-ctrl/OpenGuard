"""Safe Lock host exceptions and already-open, explicitly owned streams."""
import socket

import pytest
from dnslib import RCODE

from agent.policy.domain_rules import DomainState
from dns_fixture import ask, dns_lab

RULES = (("lessons.example", True, "allow"), ("library.example", False, "allow"),
         ("video.lessons.example", True, "block"), ("deny.edu", True, "block"),
         ("tongdai111.vn", False, "block"))
LOCK = DomainState(4, "restricted", RULES, "quota_exhausted")


@pytest.mark.parametrize("tcp", [False, True])
def test_locked_exceptions_on_wire(tcp):
    with dns_lab(provider=lambda: LOCK) as (endpoint, _, resolver, _):
        for name in ("MIT.EDU.", "class.campus.edu.vn", "tongdai111.vn", "student.hcmus.edu.vn",
                     "lessons.example", "docs.lessons.example", "library.example", "school.test"):
            assert ask(endpoint, name, tcp=tcp).header.rcode == RCODE.NOERROR, name
        count = len(resolver.received)
        for name in ("www.youtube.com", "googlevideo.com", "notedu.vn", "edu.vn",
                     "uni.edu.evil.test", "a.deny.edu", "sub.library.example", "otherlessons.example",
                     "video.lessons.example", "sub.tongdai111.vn", "ordinary.test"):
            assert ask(endpoint, name, tcp=tcp).header.rcode == RCODE.REFUSED, name
        assert len(resolver.received) == count


def test_exceptions_do_not_leak_between_versions():
    with dns_lab() as (endpoint, _, _, state):
        state[0] = LOCK
        assert ask(endpoint, "library.example").header.rcode == RCODE.NOERROR
        state[0] = DomainState(5, "restricted", (), "quota_exhausted")
        assert ask(endpoint, "library.example").header.rcode == RCODE.REFUSED


def test_live_connections_follow_grace_and_unlock():
    from agent.policy.web_sessions import OwnedWebSessions

    state = [DomainState(4, "grace", RULES)]
    streams = OwnedWebSessions(lambda: state[0])
    regular, peer = socket.socketpair()
    school, teacher = socket.socketpair()
    with regular, peer, school, teacher:
        with streams.watch("ordinary.test", regular), streams.watch("library.example", school):
            streams.poll(lambda: True)
            assert regular.fileno() >= 0
            state[0] = LOCK
            streams.poll(lambda: False)
            assert regular.fileno() >= 0
            streams.poll(lambda: True)
            assert regular.fileno() == -1 and school.fileno() >= 0
            state[0] = DomainState(4, "allowed", RULES)
            streams.poll(lambda: True)
            assert school.fileno() >= 0


@pytest.mark.parametrize("next_mode", ["safe_stop", "grace", "allowed"])
def test_policy_change_before_close_preserves_connection(next_mode):
    from agent.policy.web_sessions import OwnedWebSessions

    after = DomainState(0, next_mode, ()) if next_mode == "safe_stop" else DomainState(5, next_mode, ())
    states = iter([LOCK, after])
    streams = OwnedWebSessions(lambda: next(states))
    stream, peer = socket.socketpair()
    with stream, peer, streams.watch("video.example", stream):
        streams.poll(lambda: True)
        peer.sendall(b"x")
        assert stream.recv(1) == b"x"


def test_unregistered_connection_not_closed():
    from agent.policy.web_sessions import OwnedWebSessions

    streams = OwnedWebSessions(lambda: LOCK)
    stream, peer = socket.socketpair()
    with stream, peer:
        with streams.watch("video.example", stream):
            with pytest.raises(ValueError):
                with streams.watch("example.edu", stream):
                    pytest.fail("duplicate registration")
        streams.poll(lambda: True)
        assert stream.fileno() >= 0
