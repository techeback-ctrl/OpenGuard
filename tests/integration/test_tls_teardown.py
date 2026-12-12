"""Fixture teardown must let an owned peer finish closing before server shutdown."""
from types import SimpleNamespace

import pytest

import tls_fixture


class ClosingPeer:
    def __init__(self, *, stuck=False):
        self.stuck = stuck
        self.server_state = SimpleNamespace(connections={1}, tasks={1})
        self.elapsed = 0
        self.requested = None

    def advance(self, seconds):
        self.elapsed += seconds
        if not self.stuck and self.elapsed >= .02:
            self.server_state.connections.clear()
            self.server_state.tasks.clear()

    @property
    def should_exit(self):
        return self.requested is not None

    @should_exit.setter
    def should_exit(self, value):
        assert value is True
        self.requested = self.elapsed


def worker(server):
    return SimpleNamespace(is_alive=lambda: not server.should_exit, join=lambda _: None)


def simulate_time(monkeypatch, server):
    clock = SimpleNamespace(monotonic=lambda: server.elapsed, sleep=server.advance)
    monkeypatch.setattr(tls_fixture, "time", clock)


def test_client_close_drains_before_server_requests_a_second_close(monkeypatch):
    server = ClosingPeer()
    simulate_time(monkeypatch, server)
    tls_fixture.shutdown(server, worker(server), [])
    assert .02 <= server.requested <= 1.1


def test_lingering_client_is_still_reported_with_bounded_wait(monkeypatch):
    server = ClosingPeer(stuck=True)
    simulate_time(monkeypatch, server)
    with pytest.raises(AssertionError, match="connections remain"):
        tls_fixture.shutdown(server, worker(server), [])
    assert server.requested <= 1.1


def test_tls_error_is_never_hidden_even_after_client_disconnect(monkeypatch):
    server = ClosingPeer()
    server.advance(.02)
    simulate_time(monkeypatch, server)
    with pytest.raises(AssertionError, match="InvalidState"):
        tls_fixture.shutdown(server, worker(server), [("server thread", "InvalidState", None)])
