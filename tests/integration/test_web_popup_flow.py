"""Windows DNS to Status popup. Synthetic foreground, named pipe and request transport."""
from types import SimpleNamespace
from unittest.mock import Mock

from dnslib import DNSRecord, RCODE
import pytest

from agent.dns.windows import WindowsProxy
from agent.policy.domain_rules import DomainState
from agent.service.product import ProductRuntime
from agent.service.setup_ipc import setup_dispatch
from agent.tray.product import ProductWindow
from agent.tray.scm_client import ScmSetupClient


def service():
    state = DomainState(9, "restricted", (), "quota_exhausted")
    core = ProductRuntime.__new__(ProductRuntime)
    core.phase = "running"
    core.agent_ready = Mock()
    core.agent_ready.is_set.return_value = True
    core.windows_dns_policy = lambda: state
    proxy = WindowsProxy(core.windows_dns_policy)
    core.windows_dns = SimpleNamespace(healthy=True, endpoint=("127.0.0.1",53),
                                       route=SimpleNamespace(ready=True), proxy=proxy)
    expected = ("sid", 4)
    pipe = Mock()
    pipe.return_value.exchange.side_effect = lambda request: setup_dispatch(request, expected, expected, core)
    setup = ScmSetupClient("OpenGuardKidsLab", "ogk-report-lab", lookup=lambda _: 44, client=pipe)
    setup._verified = (44, "running")
    return setup, proxy


def status_window(setup, requests):
    status = ProductWindow.__new__(ProductWindow)
    status.web_popups = None
    status.window = Mock()
    status.setup = SimpleNamespace(model=dict(paired=True, state="connected", runtime="running",
        heartbeat="online", policy_version=9, device_id="fixture", dns_ready=True, dns_routed=True))
    status.clients = SimpleNamespace(setup=setup, appeal_client=lambda: requests)
    view = dict(mode="restricted", restricted=True, reason="quota_exhausted", grace_sec=0)
    status.quota = SimpleNamespace(inactive=False, view=view, popups=SimpleNamespace(dialog=None))
    return status


@pytest.mark.parametrize("kind", ["A", "AAAA"])
def test_refusal_opens_one_shared_popup_and_click_only_requests_time(monkeypatch, kind):
    from agent.tray import web_popup

    setup, proxy = service()
    requests = Mock()
    requests.list.return_value = {"status":"online", "requests":[]}
    requests.submit.side_effect = lambda data: {"status":"accepted", "request":data}
    status = status_window(setup, requests)
    dialog = Mock()
    monkeypatch.setattr("agent.tray.popup_view.PopupView", dialog)
    monkeypatch.setattr(web_popup, "foreground_browser", lambda: (123, 45))
    monkeypatch.setattr(web_popup, "current_window", lambda: (123, 45))
    query = DNSRecord.question("synthetic.example", kind).pack()
    try:
        assert DNSRecord.parse(proxy.handle(query)).header.rcode == RCODE.REFUSED
        status.poll_web_popup()
        status.web_popups.probe.result(timeout=2)
        status.poll_web_popup()
        status.poll_web_popup()
        dialog.assert_called_once()
        _, card, action, _ = dialog.call_args.args
        assert "synthetic" not in card.body and ".exe" not in card.body
        requests.submit.assert_not_called()
        action()
        status.web_popups.request.result(timeout=2)
        status.poll_web_popup()
        requests.submit.assert_called_once()
        data = requests.submit.call_args.args[0]
        assert data["kind"] == "extra_time" and data["subject"] is None
        assert DNSRecord.parse(proxy.handle(query)).header.rcode == RCODE.REFUSED
        status.quota.inactive = True
        status.poll_web_popup()
        dialog.return_value.close.assert_called_once()
        assert status.web_popups is None
    finally:
        status.stop_web_popup()
