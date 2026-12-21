from unittest.mock import Mock
from agent.policy.domain_rules import DomainState


def test_route_only_depends_on_resolver_health():
    from agent.dns.cloud_route import RouteSignal
    signal = RouteSignal()
    assert signal.instruction(healthy=True) == "apply"
    assert signal.instruction(healthy=True) == "hold"
    signal.request_cache_flush()
    assert signal.instruction(healthy=True) == "flush"
    assert signal.instruction(healthy=True) == "hold"
    assert signal.instruction(healthy=False) == "release"
    assert signal.instruction(healthy=True) == "apply"


def test_unpaired_and_shared_sessions_use_unfiltered_proxy(monkeypatch):
    from agent.dns import cloud_route
    from agent.service.product import ProductRuntime
    core = object.__new__(ProductRuntime)
    core.identity = ("user", 5)
    core.runtime = None
    assert core.windows_dns_policy().mode == "safe_stop"
    core.runtime = Mock()
    restricted = DomainState(1, "restricted", ())
    core.runtime.quota.domain_state.return_value = restricted
    monkeypatch.setattr(cloud_route, "active_session", lambda session: False)
    assert core.windows_dns_policy().mode == "safe_stop"
    core.runtime.quota.domain_state.assert_not_called()
    monkeypatch.setattr(cloud_route, "active_session", lambda session: session == 5)
    assert core.windows_dns_policy() == restricted


def test_routing_status_survives_unpaired_and_paused_quota():
    from agent.service.product import ProductRuntime
    core = object.__new__(ProductRuntime)
    core.credentials = Mock()
    core.credentials.status.return_value = {"state": "unpaired"}
    core.runtime = None
    core.phase = "waiting"
    core.windows_dns = Mock(healthy=True)
    core.windows_dns.route.ready = True
    assert core.status()["dns_routed"] is True
    core.phase = "running"
    from unittest.mock import MagicMock
    core.runtime = MagicMock()
    core.agent_ready = Mock()
    core.runtime.quota.status.return_value = {"reason": "session_inactive", "mode": "safe_stop"}
    assert core.status()["dns_routed"] is True
    core.windows_dns.healthy = False
    assert core.status()["dns_routed"] is False


def test_installed_scope_confined_to_managed_windows_cloud():
    from agent.dns.cloud_route import instance_id
    import pytest
    identity = "b" * 32
    assert instance_id("ogk-report-" + identity) == identity
    for name in ("ogk-report-lab", "other-" + identity, "ogk-report-" + identity + "/"):
        with pytest.raises(ValueError):
            instance_id(name)


def test_core_starts_dns_before_pairing_and_stops_it_on_exit(monkeypatch):
    import threading
    from agent.dns import cloud_route, windows
    from agent.service.product import ProductRuntime, LabServer

    stop, ready, listening = threading.Event(), threading.Event(), threading.Event()
    core = object.__new__(ProductRuntime)
    core.transport = Mock(spec=LabServer, cloud=True, host="control.example.org")
    core.root, core.pipe = "synthetic", "test"
    core.phase = "waiting"
    core.dns_upstream = ("windows", 53)
    core.credentials, core.setup = Mock(), Mock()
    core.setup.serve.side_effect = lambda stop, event: event.set()
    core.runtime = None

    def wait_for_pairing():
        assert listening.wait(3)
        assert core.windows_dns_policy().mode == "safe_stop"
        stop.set()
        return None

    def serve_dns(stop, ready):
        listening.set()
        assert stop.wait(5)

    core.credentials.scope.side_effect = wait_for_pairing
    dns = Mock()
    dns.run.side_effect = serve_dns
    monkeypatch.setattr(windows, "WindowsDns", Mock(return_value=dns))
    monkeypatch.setattr(cloud_route, "installed_route", Mock())
    assert core.run(stop, ready) == "stopped"
    assert ready.is_set() and stop.is_set()
    dns.run.assert_called_once()

def test_dns_indicator_requires_confirmed_route():
    from agent.service.setup_ipc import valid_status, UNAVAILABLE
    from agent.tray.setup import status_text
    model = dict(UNAVAILABLE, dns_ready=True, dns_routed=True)
    assert valid_status(model)
    assert "DNS Windows qua OpenGuard" in status_text(model)[1]
    waiting = dict(model, runtime="waiting", state="unpaired")
    assert "chưa áp dụng bộ lọc" in status_text(waiting)[0]
    assert not valid_status(dict(model, dns_routed=1))
    assert not valid_status(dict(model, dns_ready=False))
