"""Independent lifecycle, trusted time and retention race tests."""
import sqlite3
import threading
import time
import uuid
from contextlib import closing

import pytest

from agent.sync.event_sync import EventSync
from agent.sync.outbox import Outbox, StaleBatch
from agent.sync.retention import agent_retention
from server.retention_scheduler import ServerRetention
from shared.events import DAY_US, RETENTION_US, receipt_for
from shared.retention_scheduler import RetentionScheduler
from test_event_outbox import BASE, DOMAINS, KEY, event, state, queue


def eventually(predicate):
    deadline = time.monotonic()+5
    while not predicate():
        if time.monotonic() >= deadline:
            pytest.fail("retention worker did not finish", pytrace=False)
        time.sleep(0.01)


def test_independent_worker_retries_and_stops():
    calls = []
    ready = threading.Event()

    def cleanup():
        calls.append(None)
        if len(calls) == 1:
            raise sqlite3.OperationalError("synthetic confidential error")
        ready.set()

    worker = RetentionScheduler(cleanup, 0.02)
    with worker:
        assert ready.wait(5)
        eventually(lambda: worker.status == "ok")
        with pytest.raises(RuntimeError):
            worker.start()
    count = len(calls)
    time.sleep(0.05)
    assert len(calls) == count
    worker.stop()


@pytest.mark.parametrize("interval", [0, -1, True, float("nan"), float("inf"), 3601])
def test_invalid_interval(interval):
    with pytest.raises(ValueError):
        RetentionScheduler(lambda: None, interval)


def test_server_clock_jump_defers_deletion():
    class Events:
        def __init__(self):
            self.now = BASE
            self.cleaned = []

        def clock(self):
            return self.now

        def cleanup(self, *, now):
            self.cleaned.append(now)

    events = Events()
    mono = [10]
    guard = ServerRetention(events, monotonic=lambda: mono[0])
    assert guard.cleanup() == "ok"
    mono[0] += 60
    events.now += DAY_US
    assert guard.cleanup() == "deferred"
    events.now = BASE-1
    assert guard.cleanup() == "deferred"
    events.now = BASE+60_000_000
    assert guard.cleanup() == "ok"
    mono[0] -= 1
    assert guard.cleanup() == "deferred"
    assert events.cleaned == [BASE,BASE+60_000_000]


def test_agent_offline_worker_prunes_at_exact_boundary(queue):
    outbox, clock = queue
    outbox.reconcile(state())
    outbox.enqueue(str(uuid.uuid4()),event(),BASE)
    outbox.reconcile(state(BASE+89*DAY_US))
    batch = outbox.prepare()
    assert batch is not None
    with agent_retention(outbox, 0.02) as worker:
        assert worker.status == "ok" and outbox.count() == 1
        clock[0] = 86400
        eventually(lambda: outbox.count() == 0)
        assert outbox.prepare() is None
    with pytest.raises(StaleBatch):
        outbox.confirm(receipt_for(batch),batch)


def test_agent_restart_uses_durable_floor_not_wall_time(queue):
    outbox, clock = queue
    outbox.reconcile(state())
    key = str(uuid.uuid4())
    outbox.enqueue(key,event(),BASE)
    with closing(sqlite3.connect(outbox.path)) as db:
        row = db.execute("SELECT * FROM outbox_event").fetchone()
    outbox.reconcile(state(BASE+RETENTION_US-1_000_000))
    clock[0] = 1
    assert outbox.retention_cleanup() == "ok"
    assert outbox.count() == 0
    # Restore only a stale row fixture while leaving the durable floor intact.
    with closing(sqlite3.connect(outbox.path,isolation_level=None)) as db:
        db.execute("INSERT INTO outbox_event VALUES (?,?,?,?)",row)
    restarted = Outbox(outbox.path,"device","child",KEY,DOMAINS,synthetic=True)
    assert restarted.count() == 0
    assert restarted.retention_cleanup() == "deferred"
    with pytest.raises(ValueError):
        restarted.prepare()


def test_agent_lost_anchor_defers_and_reconciles(queue):
    outbox, clock = queue
    outbox.reconcile(state())
    outbox.enqueue(str(uuid.uuid4()),event(),BASE)
    outbox.reconcile(state(BASE+89*DAY_US))
    clock[0] = 5
    assert outbox.retention_cleanup() == "ok"
    clock[0] = 4
    assert outbox.retention_cleanup() == "deferred"
    assert outbox.count() == 1
    with pytest.raises(ValueError):
        outbox.prepare()
    outbox.reconcile(state(BASE+RETENTION_US))
    assert outbox.count() == 0


def test_expired_anchor_does_not_infer_unknown_time(queue):
    outbox, clock = queue
    outbox.reconcile(state())
    outbox.enqueue(str(uuid.uuid4()),event(),BASE)
    clock[0] = 91*86400
    assert outbox.retention_cleanup() == "deferred"
    assert outbox.count() == 1
    with pytest.raises(ValueError):
        outbox.prepare()
    outbox.reconcile(state(BASE+RETENTION_US))
    assert outbox.count() == 0


def test_ack_racing_retention_is_safe_to_retry(queue):
    outbox, clock = queue
    outbox.reconcile(state())
    outbox.enqueue(str(uuid.uuid4()),event(),BASE)
    outbox.reconcile(state(BASE+RETENTION_US-1_000_000))
    current = state(BASE+RETENTION_US-1_000_000)

    class Wire:
        def request(self, route, token, data=None):
            if route == "/events/state":
                return current
            clock[0] = 1
            assert outbox.retention_cleanup() == "ok"
            return receipt_for(data)

    assert EventSync(Wire(),outbox).tick("token") == "reconcile_required"
    assert outbox.count() == 0

def test_runtime_retention_survives_network_authorization_failure(queue):
    from agent.sync.runtime import AgentSyncRuntime

    outbox, clock = queue
    outbox.reconcile(state())
    outbox.enqueue(str(uuid.uuid4()),event(),BASE)
    outbox.reconcile(state(BASE+89*DAY_US))
    failed = threading.Event()

    class Sync:
        def __init__(self):
            self.outbox = outbox

        def run(self, stop, credentials):
            failed.set()
            return "unauthorized"

    runtime = AgentSyncRuntime(Sync(), retention_interval=0.02)
    stop, result = threading.Event(), []
    worker = threading.Thread(target=lambda: result.append(runtime.run(stop,lambda:"token")))
    worker.start()
    try:
        assert failed.wait(5)
        clock[0] = 86400
        eventually(lambda: outbox.count() == 0)
        assert worker.is_alive()
    finally:
        stop.set()
        worker.join(5)
    assert not worker.is_alive()
    assert result == ["unauthorized"]

