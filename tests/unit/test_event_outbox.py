"""Strict F3 and local journal boundaries, using only synthetic timestamps/subjects."""
from copy import deepcopy
import uuid
import sqlite3
from contextlib import closing

import pytest

from agent.sync.outbox import Outbox
from shared.events import DAY_US, EVENT_TYPES, RETENTION_US, receipt_for, validate_event

BASE = 1796880000000000
DOMAINS = ("school.test",)
KEY = b"o"*32


def event(ts=BASE, kind="domain_query", subject="school.test", duration=None):
    return {"ts": ts, "device_id": "device", "child_id": "child", "type": kind,
            "subject": subject, "duration_sec": duration, "policy_id": "policy"}


def state(ts=BASE, gen=0, cutoff=None):
    return {"device_id":"device","child_id":"child","server_time_utc":ts,
            "current_generation":gen,"deleted_through":cutoff}


@pytest.fixture
def queue(tmp_path):
    clock = [0]
    outbox = Outbox(tmp_path/"events.db","device","child",KEY,DOMAINS,
                    synthetic=True,clock=lambda:clock[0])
    return outbox, clock


@pytest.mark.parametrize("kind,subject,duration", [
    ("app_start","notepad.exe",None), ("app_stop","notepad.exe",2),
    ("domain_query","school.test",None), ("blocked_app","notepad.exe",None),
    ("blocked_domain","school.test",None), ("quota_warning",None,None),
    ("locked",None,None), ("unlock_request",None,None), ("override_granted",None,None),
])
def test_exact_nine_types(kind, subject, duration):
    value = event(BASE,kind,subject,duration)
    start = BASE-5_000_000 if duration is not None else BASE
    assert kind in EVENT_TYPES and len(EVENT_TYPES) == 9
    assert len(validate_event(value,start,DOMAINS,"device","child")) == 7


@pytest.mark.parametrize("kind,subject,duration,start", [
    ("app_start","C:\\users\\file.exe",None,BASE), ("app_stop","notepad.exe",-1,BASE),
    ("app_stop","notepad.exe",4,BASE-3_000_000),
    ("app_stop","window title",0,BASE), ("blocked_domain","a.school.test",None,BASE),
    ("locked","notepad.exe",None,BASE), ("domain_query","school.test",1,BASE),
    ("app_start","notepad.exe",None,BASE-1),
])
def test_invalid_event_minimization(kind,subject,duration,start):
    with pytest.raises(ValueError):
        validate_event(event(BASE,kind,subject,duration),start,DOMAINS,"device","child")


def test_trusted_anchor_required_and_rollback(queue):
    outbox, clock = queue
    with pytest.raises(ValueError):
        outbox.enqueue(str(uuid.uuid4()),event(),BASE)
    outbox.reconcile(state())
    clock[0] = 20
    key = str(uuid.uuid4())
    assert outbox.enqueue(key,event(BASE+20_000_000),BASE+20_000_000)
    clock[0] = 19
    assert outbox.estimated_now() is None
    with pytest.raises(ValueError):
        outbox.prepare()
    assert outbox.count() == 1
    with pytest.raises(ValueError):
        outbox.reconcile(state(BASE-1))


def test_generation_rollback_and_invalid_ack(queue):
    outbox, clock = queue
    outbox.reconcile(state())
    clock[0] = 1
    ts = BASE+1_000_000
    outbox.enqueue(str(uuid.uuid4()),event(ts),ts)
    batch = outbox.prepare()
    reply = receipt_for(batch)
    for change in [{"accepted_count":True},{"accepted_count":0},
                   {"idempotency_key":str(uuid.uuid4())},{"deletion_generation":1},
                   {"deletion_generation":False}]:
        with pytest.raises(ValueError):
            outbox.confirm({**reply,**change},batch)
        assert outbox.prepare() == batch
    outbox.reconcile(state(ts+1,1,ts))
    assert outbox.count() == 0
    with pytest.raises(ValueError):
        outbox.reconcile(state(ts+2))
    with pytest.raises(ValueError):
        outbox.confirm(reply,batch)


def test_retention_at_boundary_on_restart(queue):
    outbox, clock = queue
    outbox.reconcile(state())
    outbox.enqueue(str(uuid.uuid4()),event(),BASE)
    assert outbox.count() == 1
    reopened = Outbox(outbox.path,"device","child",KEY,DOMAINS,synthetic=True)
    assert reopened.reconcile(state(BASE+RETENTION_US-1)) == 0
    assert reopened.count() == 1
    assert reopened.reconcile(state(BASE+RETENTION_US)) == 1
    assert reopened.count() == 0


def test_corrupted_event_cannot_upload(queue):
    outbox, _ = queue
    outbox.reconcile(state())
    outbox.enqueue(str(uuid.uuid4()),event(),BASE)
    with closing(sqlite3.connect(outbox.path,isolation_level=None)) as db:
        db.execute("UPDATE outbox_event SET interval_start=interval_start-1")
    with pytest.raises(ValueError):
        outbox.prepare()
    assert outbox.count() == 1


def test_anchor_expires_and_no_real_configuration(queue,tmp_path):
    outbox, clock = queue
    outbox.reconcile(state())
    clock[0] = 3*86400+1
    assert outbox.estimated_now() is None
    with pytest.raises(ValueError):
        Outbox(tmp_path/"disabled.db","device","child",KEY,DOMAINS)
    with pytest.raises(ValueError):
        Outbox(outbox.path,"other","child",KEY,DOMAINS,synthetic=True)

def test_server_time_regression_against_live_anchor(queue):
    outbox, clock = queue
    outbox.reconcile(state())
    clock[0] = 10
    lower = outbox.estimated_now()
    with pytest.raises(ValueError):
        outbox.reconcile(state(BASE+1),not_before=lower)


def test_caller_loop_retries_network_loss_and_drains(queue):
    from agent.sync.event_sync import EventSync

    outbox, _ = queue
    outbox.reconcile(state())
    outbox.enqueue(str(uuid.uuid4()),event(),BASE)

    class Wire:
        failed = False

        def request(self, route, token, data=None):
            if not self.failed:
                self.failed = True
                raise OSError("synthetic offline")
            return state() if route == "/events/state" else receipt_for(data)

    class Stop:
        def __init__(self):
            self.waits = []

        def is_set(self):
            return len(self.waits) == 3

        def wait(self, seconds):
            self.waits.append(seconds)

    stop = Stop()
    assert EventSync(Wire(),outbox).run(stop,lambda:"token") == "stopped"
    assert stop.waits == [5,0.1,5]
    assert outbox.count() == 0
