"""NT4 signed-policy/owned-ingress integration, not native desktop evidence."""
from unittest.mock import Mock
from types import SimpleNamespace

from dnslib import DNSRecord, RCODE

from agent.policy.app_controller import AppController
from agent.policy.app_rules import AppIdentity
from agent.service.block_notices import NoticeStore
from agent.tray.requests import RequestPanel
from test_dns_activity_scope import owned_dns
from test_quota_engine import BASE, command


def query(lab, name, *, owned=True):
    wire = DNSRecord.question(name).pack()
    result = lab.service.lab_dns_query(wire) if owned else lab.proxy.handle(wire)
    return DNSRecord.parse(result).header.rcode


def test_A03_app_verified_policy(owned_dns):
    lab = owned_dns
    lab.service.notices = NoticeStore()
    lab.service.app_controller = AppController(lab.service._app_decision, synthetic=True)
    command(lab.engine, "lock", BASE + lab.clock.tick)
    identity = AppIdentity("ordinary.exe", "b"*64, "ordinary")
    assert lab.service.lab_application_admission(identity).state == "launch_denied"
    assert lab.service.read_block_notice() == {"kind":"app","subject":"ordinary.exe","reason":"manual"}


def test_A04_dns_owned_refusal(owned_dns):
    lab = owned_dns
    lab.service.notices = NoticeStore()
    assert query(lab,"game.test",owned=False) == RCODE.REFUSED
    assert lab.service.read_block_notice() is None
    assert query(lab,"game.test") == RCODE.REFUSED
    assert lab.service.read_block_notice() == {"kind":"domain","subject":"game.test","reason":"block_parent"}


def test_A05_dns_network_error_and_nt6(owned_dns, monkeypatch):
    lab = owned_dns
    lab.service.notices = NoticeStore()
    def error(query, name, snapshot):
        raise OSError("synthetic upstream unavailable")
    monkeypatch.setattr(lab.proxy,"_forward",error)
    assert query(lab,"school.test") == RCODE.SERVFAIL
    assert lab.service.read_block_notice() is None
    assert query(lab,"outside.example") == RCODE.REFUSED
    assert lab.service.read_block_notice() is None


def test_A06_scope_revocation(owned_dns):
    lab = owned_dns
    lab.service.notices = NoticeStore()
    assert query(lab,"game.test") == RCODE.REFUSED
    assert lab.service.read_block_notice() is not None
    lab.quota.clear("session_transition")
    assert lab.service.read_block_notice() is None
    assert lab.outbox.prepare()["events"][0]["subject"] == "game.test"
    assert len(lab.outbox.prepare()["events"][0]) == 7


def test_A07_context_requires_explicit_submit():
    panel = SimpleNamespace(closed=False,can_send=True,pending=None,future=None,
                            subject=Mock(),notice=Mock(),submit=Mock())
    RequestPanel.use_block_domain(panel,"game.test")
    panel.subject.insert.assert_called_once_with(0,"game.test")
    panel.submit.assert_not_called()
    panel.pending={"request_id":"pending"}
    RequestPanel.use_block_domain(panel,"other.test")
    panel.subject.insert.assert_called_once()
