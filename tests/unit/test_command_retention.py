"""Q4-G: no replay of expired sync metadata, no mutation of durable effects."""
import json
import sqlite3
from contextlib import closing
from types import SimpleNamespace

import pytest

from agent.sync.command_journal import CommandJournal
from agent.sync.commands import CommandConnection
from agent.sync.runtime import AgentSyncRuntime
from shared.commands import RETENTION_US
from shared.policy_crypto import open_json, seal_json
from test_command_journal import NOW, command, journal
from test_event_outbox import queue, state
from test_retention_scheduler import eventually


def resume(journal, now):
    sent = []
    def reply(timeout):
        ids = [r["command_id"] for r in sent[0]["receipts"]]
        return json.dumps({"type": "resumed", "confirmed": ids})
    socket = SimpleNamespace(send=lambda data: sent.append(json.loads(data)), recv=reply)
    CommandConnection(socket, journal, lambda: 0, 0, now, 0).resume()
    return sent


def count(journal):
    with closing(sqlite3.connect(journal.path)) as db:
        return db.execute("SELECT count(*) FROM lab_command_receipt").fetchone()[0]


def test_resume_uses_issue_time_and_preserves_more_recent_ack(journal):
    journal.apply(command(), NOW+1, eligible=True)
    recent = journal.apply(command("lock", NOW+2), NOW+3, eligible=True)
    unchanged = journal.state()
    assert resume(journal, NOW+RETENTION_US) == [{"type": "resume", "receipts": [recent]}]
    assert count(journal) == 1 and journal.pending() == []
    assert journal.state() == unchanged


def test_no_resume_on_clock_regression(journal):
    journal.apply(command(), NOW, eligible=True)
    with pytest.raises(ValueError, match="regress"):
        resume(journal, NOW-1)
    assert count(journal) == 1


@pytest.mark.parametrize("change", ["extra", "expires_at", "wrong_scope"])
def test_bad_persisted_envelope_never_sent_or_swept(journal, change):
    valid = command()
    journal.apply(valid, NOW, eligible=True)
    other = command("lock", NOW+1)
    journal.apply(other, NOW+1, eligible=True)
    cid = other["command_id"]
    with closing(journal._connect()) as db:
        raw, = db.execute("SELECT sealed FROM lab_command_receipt WHERE command_id=?", (cid,)).fetchone()
        stored = open_json(raw, journal.key, journal._aad(cid))
        if change == "extra":
            stored["full_url"] = "synthetic"
        elif change == "wrong_scope":
            stored["command"]["device_id"] = stored["receipt"]["device_id"] = "other"
        else:
            db.execute("UPDATE lab_command_receipt SET expires_at=0 WHERE command_id=?", (cid,))
        db.execute("UPDATE lab_command_receipt SET sealed=? WHERE command_id=?",
                   (seal_json(stored, journal.key, journal._aad(cid)), cid))
    with pytest.raises(ValueError):
        resume(journal, NOW+RETENTION_US+1)
    assert count(journal) == 2


def test_idle_sweep_needs_anchor_then_removes_expired_without_regrant(queue, journal):
    outbox, monotonic = queue
    journal.apply(command(), NOW, eligible=True)
    before = journal.state()
    runtime = AgentSyncRuntime(SimpleNamespace(outbox=outbox), .02, journal=journal)
    with runtime.retention as worker:
        assert worker.status == "deferred" and count(journal) == 1
        outbox.reconcile(state(NOW+RETENTION_US-1_000_000))
        eventually(lambda: worker.status == "ok")
        assert count(journal) == 1
        monotonic[0] = 1
        eventually(lambda: count(journal) == 0)
    assert journal.state() == before


def test_scheduler_rejects_foreign_journal(tmp_path, queue):
    foreign = CommandJournal(tmp_path/"other.db", "other", "child", b"j"*32, synthetic=True)
    with pytest.raises(ValueError, match="scope"):
        AgentSyncRuntime(SimpleNamespace(outbox=queue[0]), journal=foreign)
