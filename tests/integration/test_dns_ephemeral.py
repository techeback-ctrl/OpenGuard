"""Real and fault-injected loopback pair allocation; no host network changes."""
import socket
import sys

import pytest
from dnslib import RCODE

from agent.dns import listener
from dns_fixture import Resolver, ask
from test_dns_service import windows_bind_error


def server_types(host):
    if host == "::1":
        return listener.LabTCP6, listener.LabUDP6
    return listener.LabTCP, listener.LabUDP


@pytest.mark.parametrize("host", ["127.0.0.1", "::1"])
@pytest.mark.parametrize("code", [10013, 10048])
def test_exhausted_tcp_candidates_switch_to_udp_selection(monkeypatch, host, code):
    tcp_type, udp_type = server_types(host)
    tcp_bind, udp_bind = tcp_type.server_bind, udp_type.server_bind
    activate = tcp_type.server_activate
    rejected, opened, dynamic_udp, activated = [], [], [], []

    def tracked_tcp(server):
        opened.append(server.socket)
        tcp_bind(server)

    def denied_udp(server):
        opened.append(server.socket)
        if server.server_address[1] != 0:
            rejected.append(server.server_address[:2])
            raise windows_bind_error(code)
        udp_bind(server)
        dynamic_udp.append(server.server_address[:2])

    def tracked_activate(server):
        activated.append(server.server_address[:2])
        activate(server)

    monkeypatch.setattr(tcp_type, "server_bind", tracked_tcp)
    monkeypatch.setattr(udp_type, "server_bind", denied_udp)
    monkeypatch.setattr(tcp_type, "server_activate", tracked_activate)
    try:
        with listener.bound_listeners(Resolver().handle, host=host) as pair:
            assert len(rejected) == listener.EPHEMERAL_ATTEMPTS
            assert len(set(rejected)) == len(rejected)
            assert pair.endpoint == dynamic_udp[-1]
            assert activated == [pair.endpoint]
            active = [server.socket for server in pair.servers]
            assert all(sock.fileno() == -1 for sock in opened if sock not in active)
            assert pair.servers[0].server_address[:2] == pair.servers[1].server_address[:2]
            for tcp in (False, True):
                assert ask(pair.endpoint, "school.test", tcp=tcp).header.rcode == RCODE.NOERROR
    except OSError as error:
        if (getattr(error, "winerror", None) == code and not dynamic_udp
                and len(rejected) == listener.EPHEMERAL_ATTEMPTS):
            pytest.fail("RED: exhausted TCP candidates never switch to UDP-first selection", pytrace=False)
        raise
    assert all(sock.fileno() == -1 for sock in opened)


@pytest.mark.parametrize("host", ["127.0.0.1", "::1"])
def test_both_selection_directions_exhaust_without_leaks(monkeypatch, host):
    tcp_type, udp_type = server_types(host)
    opened, selected, denied, activated = [], [], [], []
    error = windows_bind_error(10013)

    def track(protocol, bind):
        def wrapped(server):
            opened.append(server.socket)
            if server.server_address[1] != 0:
                denied.append(protocol)
                raise error
            bind(server)
            selected.append((protocol, server.server_address[:2]))
        return wrapped

    monkeypatch.setattr(tcp_type, "server_bind", track("tcp", tcp_type.server_bind))
    monkeypatch.setattr(udp_type, "server_bind", track("udp", udp_type.server_bind))
    monkeypatch.setattr(tcp_type, "server_activate", lambda server: activated.append(server))
    with pytest.raises(PermissionError) as result:
        with listener.bound_listeners(Resolver().handle, host=host):
            pytest.fail("partial pair published")
    n = listener.EPHEMERAL_ATTEMPTS
    assert result.value is error
    assert denied == ["udp"] * n + ["tcp"] * n
    assert len(selected) == 2 * n and len(set(selected)) == len(selected)
    assert len(opened) == 4 * n and all(sock.fileno() == -1 for sock in opened)
    assert activated == []


def test_activation_failure_rolls_back_both_bound_sockets(monkeypatch):
    opened, activations = [], []

    def track(bind):
        def wrapped(server):
            opened.append(server.socket)
            bind(server)
        return wrapped

    monkeypatch.setattr(listener.LabTCP, "server_bind", track(listener.LabTCP.server_bind))
    monkeypatch.setattr(listener.LabUDP, "server_bind", track(listener.LabUDP.server_bind))
    error = windows_bind_error(10013)

    def failed_activation(server):
        activations.append(server.socket)
        raise error

    monkeypatch.setattr(listener.LabTCP, "server_activate", failed_activation)
    with pytest.raises(PermissionError) as result:
        with listener.bound_listeners(Resolver().handle):
            pytest.fail("failed activation published")
    assert result.value is error and len(activations) == 1 and len(opened) >= 2
    assert all(sock.fileno() == -1 for sock in opened)


def test_one_hundred_real_dns_socket_lifecycles():
    for index in range(100):
        host = "::1" if index % 2 else "127.0.0.1"
        resolver = Resolver()
        with listener.bound_listeners(resolver.handle, host=host) as pair:
            assert pair.endpoint[0] == host and pair.endpoint[1] >= 1024
            assert pair.servers[0].server_address[:2] == pair.servers[1].server_address[:2]
            sockets = [server.socket for server in pair.servers]
            for sock in sockets:
                if sys.platform == "win32":
                    assert sock.getsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE)
                if host == "::1":
                    assert sock.getsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY) == 1
            for tcp in (False, True):
                answer = ask(pair.endpoint, "school.test", tcp=tcp)
                assert answer.header.rcode == RCODE.NOERROR and answer.rr
            assert len(resolver.received) == 2
            pair.check()
        assert all(sock.fileno() == -1 for sock in sockets)
        assert all(not worker.is_alive() for _, worker in pair.workers)
        if (index + 1) % 25 == 0:
            print(f"DNS lifecycle {index + 1}/100 PASS", flush=True)
    print("DNS real socket lifecycle receipt: IPv4=50 IPv6=50 UDP=100 TCP=100 closed=200", flush=True)
