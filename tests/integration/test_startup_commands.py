"""Q2. Real queued command delivery across the start of an enrolled Core."""
import threading
import uuid

import pytest

from agent.sync.commands import CommandConnection
from agent.time.managed_quota import ManagedQuota
from test_commands import payload
from test_dns_service import wait_until
from test_product_journey import configure_workers, enroll, journey, observed_ack, sample
from test_product_lan import lan, product
from test_windows_quota_native import running


def queue(family, kind):
    data = payload(family.core.credentials.scope(), kind)
    result = family.parent.send("/commands", data=data, headers=family.headers, expected=202)
    assert result["status"] == "queued"
    return data["command_id"]


def grant(family):
    core = family.core
    request = {"request_id": str(uuid.uuid4()), "kind": "extra_time", "subject_type": None,
               "subject": None, "device_id": core.credentials.scope()["device_id"]}
    row = core.transport.request("/device/requests", core.credentials(), request)
    assert row["status"] == "pending"
    route = "/parent/requests/" + row["request_id"] + "/decision"
    data = {"decision": "grant", "expected_version": None}
    approval = family.parent.send(route, data=data, headers=family.headers)
    assert approval["effect"]["status"] == "queued"
    return approval["effect"]["command_id"]


def inspect_start(monkeypatch):
    checked = threading.Event()
    original = ManagedQuota.eligible

    def observed(self):
        result = original(self)
        if threading.current_thread().name == "ogk-commands" and not result:
            checked.set()
        return result

    monkeypatch.setattr(ManagedQuota, "eligible", observed)
    return checked


def pending(family, ident):
    status = family.parent.send("/commands/" + ident)
    assert status["status"] == "queued" and "receipt" not in status
    assert not status["delivery_uncertain"]
    assert family.core.runtime.command_client.journal.state()["last_issued"] == -1


@pytest.mark.parametrize("kind", ["lock", "unlock", "add15", "grant"])
def test_wait_for_first_policy_and_visible_session_before_delivery(journey, monkeypatch, kind):
    configure_workers(monkeypatch, journey.clock)
    checked = inspect_start(monkeypatch)
    core = enroll(journey, None)
    ident = grant(journey) if kind == "grant" else queue(journey, kind)
    with running(core):
        assert core.agent_ready.wait(5) and checked.wait(5)
        pending(journey, ident)
        checked.clear()
        assert sample(journey, 0, visible=False)["mode"] == "safe_stop"
        assert checked.wait(5)
        pending(journey, ident)
        assert sample(journey, .25, active=False)["mode"] == "allowed"
        added = 900 if kind in ("grant", "add15") else 0
        receipt = observed_ack(journey, ident, added=added)
        assert receipt["manual_locked"] == (kind == "lock")
        assert core.runtime.command_client.journal.state()["bonus_sec"] == added
        assert journey.visits.count(("websocket", "/commands")) == 1


def test_no_policy_yet_even_though_visible_and_stop_before_any_offer(journey, monkeypatch):
    configure_workers(monkeypatch, journey.clock)
    checked = inspect_start(monkeypatch)
    core = enroll(journey, None)
    ident = queue(journey, "add15")
    with running(core):
        assert core.agent_ready.wait(5)
        assert sample(journey, .1)["mode"] == "safe_stop"
        assert checked.wait(5)
        pending(journey, ident)
    pending(journey, ident)
    assert ("websocket", "/commands") not in journey.visits


def test_expired_grant_during_startup_not_offered_or_replayed(journey, monkeypatch):
    configure_workers(monkeypatch, journey.clock)
    checked = inspect_start(monkeypatch)
    core = enroll(journey, None)
    ident = grant(journey)
    with running(core):
        assert core.agent_ready.wait(5) and checked.wait(5)
        pending(journey, ident)
        assert sample(journey, 300, active=False)["mode"] == "allowed"
        wait_until(lambda: ("websocket", "/commands") in journey.visits)
        row = journey.parent.send("/commands/" + ident)
        assert row["status"] == "expired" and not row["delivery_uncertain"] and "receipt" not in row
        observed_ack(journey, queue(journey, "lock"))
        assert core.runtime.command_client.journal.state()["bonus_sec"] == 0


def test_queued_commands_keep_issue_order_after_reopening_credential_vault(journey, monkeypatch):
    configure_workers(monkeypatch, journey.clock)
    checked = inspect_start(monkeypatch)
    first = enroll(journey, None)
    with running(first):
        assert first.agent_ready.wait(5)
        assert sample(journey, 0, active=False)["mode"] == "allowed"
        wait_until(lambda: ("websocket", "/commands") in journey.visits)
    journey.clock.elapsed += 100_000
    one = queue(journey, "lock")
    journey.clock.elapsed += 100_000
    two = queue(journey, "add15")
    journey.clock.elapsed += 100_000
    three = queue(journey, "unlock")
    checked.clear()
    core = journey.core = product(journey, initialize=False)
    core.credentials.clock = journey.clock.monotonic
    with running(core):
        assert core.agent_ready.wait(5) and checked.wait(5)
        for ident in (one, two, three):
            pending(journey, ident)
        assert sample(journey, 60, active=False)["mode"] == "allowed"
        assert observed_ack(journey, one)["manual_locked"]
        assert observed_ack(journey, two, added=900)["manual_locked"]
        assert not observed_ack(journey, three)["manual_locked"]
        assert core.runtime.command_client.journal.state()["bonus_sec"] == 900
        assert journey.visits.count(("http", "/auth/device/refresh")) == 1


def test_resume_previous_commit_before_visibility_without_consuming_next_offer(journey, monkeypatch):
    configure_workers(monkeypatch, journey.clock)
    first = enroll(journey, None)
    ident = grant(journey)
    interrupted = threading.Event()
    with monkeypatch.context() as patch:
        patch.setattr(CommandConnection, "ack", lambda self, receipt: interrupted.set())
        with running(first):
            assert first.agent_ready.wait(5)
            assert sample(journey, 0, active=False)["mode"] == "allowed"
            assert interrupted.wait(5)
            saved = first.runtime.command_client.journal
            original = saved.state()
            assert original["bonus_sec"] == 900
            assert journey.parent.send("/commands/" + ident)["delivery_uncertain"]
    journey.clock.elapsed += 100_000
    next_id = queue(journey, "lock")
    core = journey.core = product(journey, initialize=False)
    core.credentials.clock = journey.clock.monotonic
    with running(core):
        assert core.agent_ready.wait(5)
        observed_ack(journey, ident, added=900)
        journal = core.runtime.command_client.journal
        wait_until(lambda: not journal.pending())
        assert core.runtime.quota.sample is None
        assert journal.state() == original and not original["manual_locked"]
        # The Server may have offered the next ID as soon as resume finished.
        row = journey.parent.send("/commands/" + next_id)
        assert row["status"] == "queued" and "receipt" not in row
        assert sample(journey, 60, active=False)["mode"] == "allowed"
        assert observed_ack(journey, next_id)["manual_locked"]
        assert journal.state()["bonus_sec"] == 900


def test_reconnect_with_rotated_token_holds_new_offers_until_visibility_returns(journey, monkeypatch):
    configure_workers(monkeypatch, journey.clock)
    checked = inspect_start(monkeypatch)
    core = enroll(journey, None)
    with running(core):
        assert core.agent_ready.wait(5)
        assert sample(journey, 0, active=False)["mode"] == "allowed"
        assert observed_ack(journey, queue(journey, "lock"))["manual_locked"]
        assert sample(journey, .1, visible=False)["mode"] == "safe_stop"
        checked.clear()
        core.credentials.reject(core.credentials())
        assert checked.wait(5)
        ident = queue(journey, "unlock")
        checked.clear()
        assert checked.wait(5)
        row = journey.parent.send("/commands/" + ident)
        assert row["status"] == "queued" and not row["delivery_uncertain"]
        assert sample(journey, 60, active=False)["reason"] == "manual"
        assert not observed_ack(journey, ident)["manual_locked"]
        assert journey.visits.count(("http", "/auth/device/refresh")) == 1
        assert journey.visits.count(("websocket", "/commands")) == 2
