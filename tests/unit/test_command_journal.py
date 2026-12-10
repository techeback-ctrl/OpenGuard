"""Synthetic atomic effects: replay, persistence, rollback, time and scope."""
import sqlite3
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest

from agent.sync.command_journal import CommandJournal, synthetic_restricted
from shared.commands import TTL_US

NOW = 1796880000000000
KEY = b"j"*32


def command(kind="add15", issued=NOW, device="device"):
    return {"command_id": str(uuid.uuid4()), "device_id": device, "kind": kind,
            "issued_at": issued, "expires_at": issued + TTL_US}


@pytest.fixture
def journal(tmp_path):
    return CommandJournal(tmp_path / "journal.db", "device", "child", KEY, synthetic=True)


def test_concurrent_same_id_once(journal):
    data = command()
    with ThreadPoolExecutor(max_workers=8) as workers:
        receipts = list(workers.map(lambda _: journal.apply(data, NOW, eligible=True), range(8)))
    assert all(value == receipts[0] for value in receipts)
    assert journal.state()["bonus_sec"] == 900
    assert journal.pending() == [receipts[0]]


def test_replay_after_restart_and_conflict(journal):
    data = command()
    receipt = journal.apply(data, NOW, eligible=True)
    journal.confirm([data["command_id"]])
    restored = CommandJournal(journal.path, "device", "child", KEY, synthetic=True)
    assert restored.apply(data, NOW+1, eligible=True) == receipt
    assert restored.state()["bonus_sec"] == 900
    assert restored.pending() == []
    with pytest.raises(ValueError):
        restored.apply({**data, "kind": "lock"}, NOW+1, eligible=True)


def test_state_and_receipt_roll_back_together(journal):
    data = command()
    with closing(sqlite3.connect(journal.path, isolation_level=None)) as db:
        db.execute("""CREATE TRIGGER fail_receipt BEFORE INSERT ON lab_command_receipt
                       BEGIN SELECT RAISE(ABORT,'synthetic fault'); END""")
    with pytest.raises(sqlite3.IntegrityError):
        journal.apply(data, NOW, eligible=True)
    assert journal.state()["bonus_sec"] == 0
    assert journal.pending() == []
    with closing(sqlite3.connect(journal.path, isolation_level=None)) as db:
        db.execute("DROP TRIGGER fail_receipt")
    assert journal.apply(data, NOW, eligible=True)["added_sec"] == 900


@pytest.mark.parametrize("case", ["wrong_device", "expired", "future", "unknown_kind", "extra"])
def test_invalid_commands_never_change_state(journal, case):
    data = command()
    now = NOW
    if case == "wrong_device":
        data["device_id"] = "other"
    elif case == "expired":
        now += TTL_US
    elif case == "future":
        now -= 1
    elif case == "unknown_kind":
        data["kind"] = "shell"
    else:
        data["payload"] = {"anything": True}
    with pytest.raises(ValueError):
        journal.apply(data, now, eligible=True)
    assert journal.state()["bonus_sec"] == 0
    assert journal.pending() == []


def test_clock_rollback_and_stale_order(journal):
    recent = command(issued=NOW+10)
    assert journal.apply(recent, NOW+10, eligible=True)["added_sec"] == 900
    with pytest.raises(ValueError):
        journal.apply(command(issued=NOW+9), NOW+9, eligible=True)
    older = journal.apply(command(issued=NOW+9), NOW+11, eligible=True)
    assert older["status"] == "rejected"
    assert journal.state()["bonus_sec"] == 900


def test_rejected_command_no_effect(journal):
    data = command("lock")
    receipt = journal.apply(data, NOW, eligible=False)
    assert receipt["status"] == "rejected" and not receipt["manual_locked"]
    assert journal.apply(data, NOW+1, eligible=True) == receipt
    assert not journal.state()["manual_locked"]


def test_unlock_and_extra_time_do_not_override_constraints(journal):
    journal.apply(command("lock"), NOW, eligible=True)
    journal.apply(command("add15", NOW+1), NOW+1, eligible=True)
    assert journal.state()["manual_locked"] and journal.state()["bonus_sec"] == 900
    journal.apply(command("unlock", NOW+2), NOW+2, eligible=True)
    state = journal.state()
    assert not state["manual_locked"]
    assert synthetic_restricted(state, schedule_allowed=False, quota_allowed=True, group_allowed=True)
    assert synthetic_restricted(state, schedule_allowed=True, quota_allowed=False, group_allowed=True)
    assert not synthetic_restricted(state, schedule_allowed=False, quota_allowed=False,
                                    group_allowed=False, nt6=True)


def test_day_rollover_does_not_replay_credit(journal):
    old = command()
    journal.apply(old, NOW, eligible=True)
    next_day = NOW + 86400*1_000_000
    journal.apply(command("lock", next_day), next_day, eligible=True)
    assert journal.state()["bonus_sec"] == 0
    assert journal.apply(old, next_day, eligible=True)["added_sec"] == 900
    assert journal.state()["bonus_sec"] == 0


def test_journal_requires_explicit_synthetic_scope(tmp_path, journal):
    with pytest.raises(ValueError):
        CommandJournal(tmp_path / "disabled.db", "device", "child", KEY)
    with pytest.raises(ValueError):
        CommandJournal(journal.path, "other", "child", KEY, synthetic=True)
    with pytest.raises(ValueError):
        CommandJournal(journal.path, "device", "child", b"x"*32, synthetic=True)

def test_add15_cannot_cross_local_midnight(journal):
    day_us, offset = 86400*1_000_000, 7*3600*1_000_000
    boundary = ((NOW+offset)//day_us+1)*day_us-offset
    data = command(issued=boundary-1_000_000)
    with pytest.raises(ValueError):
        journal.apply(data, boundary+1, eligible=True)
    assert journal.state()["bonus_sec"] == 0

