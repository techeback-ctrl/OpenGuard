"""A measured interval may span reanchor only within same trusted generation."""
import uuid
from contextlib import closing

import pytest

from agent.policy.app_rules import AppIdentity
from agent.sync.activity import ActivityProducer
from test_event_outbox import queue,event,state,BASE


def test_activity_interval_same_generation_reanchor(queue):
    outbox,clock=queue
    outbox.reconcile(state())
    producer=ActivityProducer(outbox,clock=lambda:clock[0])
    identity=AppIdentity("notepad.exe","b"*64,"ordinary")
    for index in range(11):
        clock[0]=index/5
        if index==5:
            outbox.reconcile(state(BASE+1_000_000))
        producer.foreground("policy",identity,True)
    producer.foreground(None,None,False)
    batch=outbox.prepare()
    assert [row["type"] for row in batch["events"]]==["app_start","app_stop"]
    assert batch["events"][-1]["duration_sec"]==2
    assert batch["reconciliation_context"][-1]["interval_start"]==BASE
    outbox.reconcile(state(BASE+2_000_001,1,BASE+2_000_000))
    assert outbox.count()==0
    with pytest.raises(ValueError):
        outbox.enqueue_observed(str(uuid.uuid4()),event(BASE+2_000_001),BASE+2_000_001,0)


def test_activity_requires_collection_floor_and_no_idle_gap(queue):
    outbox,clock=queue
    outbox.reconcile(state())
    producer=ActivityProducer(outbox,clock=lambda:clock[0])
    identity=AppIdentity("notepad.exe","b"*64,"ordinary")
    producer.foreground("policy",identity,True)
    clock[0]=5
    producer.foreground("policy",identity,True)
    producer.foreground(None,None,False)
    assert all(row["type"]=="app_start" for row in outbox.prepare()["events"])
    with pytest.raises(ValueError):
        outbox.enqueue_observed(str(uuid.uuid4()),event(BASE-1),BASE-1,0)
