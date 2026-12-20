from unittest.mock import Mock
from agent.policy.domain_rules import DomainState


def test_supervised_route_tracks_scope_not_quota():
    from agent.dns.cloud_route import RouteSignal
    signal = RouteSignal(lambda: True)
    for mode, expected in (("allowed","apply"), ("grace","flush"), ("restricted","flush"),
                           ("restricted","hold"), ("allowed","flush")):
        assert signal.next(DomainState(1, mode, ()), True) == expected
    assert signal.next(DomainState(0,"safe_stop",()), True) == "release"
    assert signal.next(DomainState(2,"allowed",()), False) == "release"
    assert signal.next(DomainState(2,"restricted",()), True) == "apply"
    assert signal.next(DomainState(3,"restricted",()), True) == "flush"


def test_nonexclusive_session_releases_route():
    from agent.dns.cloud_route import RouteSignal
    scope = Mock(return_value=True)
    signal = RouteSignal(scope)
    locked = DomainState(1, "restricted", ())
    assert signal.next(locked, True) == "apply"
    scope.return_value = False
    assert signal.next(locked, True) == "release"


def test_installed_scope_confined_to_managed_windows_cloud():
    from agent.dns.cloud_route import instance_id
    import pytest
    identity = "b" * 32
    assert instance_id("ogk-report-" + identity) == identity
    for name in ("ogk-report-lab", "other-" + identity, "ogk-report-" + identity + "/"):
        with pytest.raises(ValueError):
            instance_id(name)

def test_dns_indicator_requires_confirmed_route():
    from agent.service.setup_ipc import valid_status, UNAVAILABLE
    from agent.tray.setup import status_text
    model = dict(UNAVAILABLE, dns_ready=True, dns_routed=True)
    assert valid_status(model)
    assert "DNS Windows qua OpenGuard" in status_text(model)[1]
    assert not valid_status(dict(model, dns_routed=1))
    assert not valid_status(dict(model, dns_ready=False))
