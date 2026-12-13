"""A Lab decision is valid only for the session and target that are still present."""
import json
import threading
from dataclasses import replace
from types import SimpleNamespace

import pytest

from agent.policy.app_controller import AppController
from agent.sync.command_journal import CommandJournal
from agent.sync.commands import CommandConnection
from agent.sync.credentials import Credentials
from agent.sync.managed import RotatingCommandClient
from agent.time.clock import MAX_AGE
from test_app_rules import APP, build_runtime
from test_command_journal import command as offer, journal, NOW, KEY
from test_quota_engine import BASE, command


@pytest.mark.parametrize("change", ["unlock", "visibility", "session", "target", "expired"])
def test_revalidate_after_asking_owned_application_if_running(tmp_path, change):
    engine, clock, native = build_runtime(tmp_path)
    command(engine, "lock", BASE)
    target = SimpleNamespace(identity=APP, request_close=lambda: pytest.fail("stale close"))

    def running():
        if change == "unlock":
            clock.tick += 10_000
            command(engine, "unlock", BASE + clock.tick)
        elif change == "visibility":
            native.clear("session_inactive")
        elif change == "session":
            native.active = lambda _: False
        elif change == "target":
            target.identity = replace(APP, role="school")
        else:
            clock.tick += 900_000
        return True

    target.running = running
    gate = AppController(native.application_decision, synthetic=True)
    outcome = gate.reconcile(APP, target)
    assert outcome.state == ("unavailable" if change == "target" else "not_restricted")


@pytest.mark.parametrize("change", ["lease", "session", "clock", "storage", "trust", "age"])
def test_no_applied_command_on_authority_loss_during_storage_read(tmp_path, monkeypatch, change):
    engine, clock, native = build_runtime(tmp_path)
    current = engine.store.snapshot
    if change == "age":
        clock.tick = MAX_AGE - 1
        native.observe({**native.sample, "sampled_ns": clock.tick * 1000})
        assert native.eligible()

    def read():
        state = current()
        if change == "lease":
            clock.tick += 900_000
        elif change == "session":
            native.active = lambda _: False
        elif change == "trust":
            engine.clock.invalidate()
        elif change == "age":
            clock.tick += 1
        elif change == "storage":
            raise RuntimeError("journal WAL required")
        else:
            raise OSError("clock unavailable")
        return state

    monkeypatch.setattr(engine.store, "snapshot", read)
    assert native.eligible() is False


def channel_for(journal, item, clock, on_receive):
    def receive(timeout):
        on_receive()
        return json.dumps({"type": "command", "command": item, "server_time_utc": NOW})

    channel = CommandConnection(SimpleNamespace(recv=receive), journal, clock, 0, NOW, 0)
    channel.ack = lambda receipt: pytest.fail("ACK for abandoned offer")
    return channel


@pytest.mark.parametrize("stage", ["receive", "eligibility", "journal"])
@pytest.mark.parametrize("loss", ["stop", "rotation"])
def test_offer_abandoned_on_service_stop_or_credential_change(tmp_path, monkeypatch, stage, loss):
    stop = threading.Event()
    device = "efadc2f2-8932-44cd-abef-65042745feac"
    journal = CommandJournal(tmp_path / "journal.db", device, "child", KEY, synthetic=True)
    binding = {"device_id": device, "child_id": "child", "refresh_token": "v"*43}
    active = Credentials(None, SimpleNamespace(read=lambda: binding), clock=lambda: 0)
    active.token, active.state, active.due = "a"*43, "connected", 780
    original = active()

    def interrupt(at):
        if stage == at:
            if loss == "stop":
                stop.set()
            else:
                active.token = "b"*43
        return True

    pending = journal._pending
    def delayed(db, now):
        result = pending(db, now)
        interrupt("journal")
        return result

    monkeypatch.setattr(journal, "_pending", delayed)
    item = offer("lock", device=device)
    channel = channel_for(journal, item, lambda: 0, lambda: interrupt("receive"))
    client = RotatingCommandClient("unused", None, None, journal)
    client._consume(channel, stop, active, original, lambda: interrupt("eligibility"))
    assert not journal.state()["manual_locked"] and journal.pending() == []
    assert journal.apply(item, NOW, eligible=True)["status"] == "applied"


def test_command_expiring_while_waiting_for_journal_cannot_add_time(journal, monkeypatch):
    elapsed = [0]
    pending = journal._pending
    def delayed(db, now):
        result = pending(db, now)
        elapsed[0] = 300
        return result

    monkeypatch.setattr(journal, "_pending", delayed)
    channel = channel_for(journal, offer("add15"), lambda: elapsed[0], lambda: None)
    with pytest.raises(ValueError, match="validity"):
        channel.receive(eligible=True)
    assert journal.state()["bonus_sec"] == 0 and not journal.pending()
