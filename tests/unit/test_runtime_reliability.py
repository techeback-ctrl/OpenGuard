"""Controlled regression for live quota and privacy-safe activity I/O boundaries."""
import asyncio
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from threading import Event, get_ident
from types import SimpleNamespace

import pytest
from fastapi import FastAPI

from agent.sync.activity import ActivityProducer
from server import event_api, report_api
from test_event_outbox import queue, state, BASE
from test_native_quota import lease_lab, signal


@pytest.mark.parametrize("visible", [True, False])
def test_pending_quota_transaction_keeps_native_observations_live(lease_lab, monkeypatch, visible):
    quota, clock, engine = lease_lab
    entered, release = Event(), Event()
    connect = engine.journal._connect

    def held(*args, **kwargs):
        entered.set()
        assert release.wait(8), "controlled transaction not released"
        return connect(*args, **kwargs)

    clock.advance()
    quota.observe(signal(clock.tick * 1000))
    monkeypatch.setattr(engine.journal, "_connect", held)
    with ThreadPoolExecutor(max_workers=2) as workers:
        tick = workers.submit(quota.tick)
        try:
            assert entered.wait(5)
            clock.advance()
            observation = workers.submit(quota.observe, signal(clock.tick * 1000, visible=visible))
            try:
                observation.result(timeout=2)
            except FutureTimeout:
                pytest.fail("RED: quota transaction blocks native observation", pytrace=False)
        finally:
            release.set()
        result = tick.result(timeout=5)
    monkeypatch.setattr(engine.journal, "_connect", connect)
    saved = engine.store.snapshot()
    if visible:
        assert saved["used_sec"] == 2
        assert saved["paid_second"] == (engine.clock.read()[0] // 1_000_000)
        assert result["mode"] == "allowed"
    else:
        assert saved["used_sec"] == 1
        assert result["mode"] == quota.status()["mode"] == "safe_stop"


def test_activity_stamp_and_enqueue_share_reconciliation_boundary(queue, monkeypatch):
    box, clock = queue
    box.reconcile(state())
    producer = ActivityProducer(box)
    original = box.collection_stamp

    def observed():
        # Another thread must not acquire the reconciliation lock between
        # the actual source timestamp and its durable insertion.
        def probe():
            acquired = box._time_lock.acquire(blocking=False)
            if acquired:
                box._time_lock.release()
            return acquired
        with ThreadPoolExecutor(max_workers=1) as worker:
            assert worker.submit(probe).result(timeout=2) is False, "RED: activity timestamp is not protected"
        return original()

    monkeypatch.setattr(box, "collection_stamp", observed)
    clock[0] = 2
    assert producer.dns("policy", "school.test", False)
    batch = box.prepare()
    assert len(batch["events"]) == 1
    assert batch["events"][0]["ts"] == BASE + 2_000_000
    assert len(batch["events"][0]) == 7


@pytest.mark.parametrize("route,method", [("/events/state", "state"), ("/events", "ingest"),
                                           ("/events/report/{period}", "device")])
def test_activity_routes_do_not_block_asgi_owner(monkeypatch, route, method):
    async def scenario():
        owner = get_ident()
        calls = []

        def store(*args):
            assert get_ident() != owner, "RED: activity storage blocks ASGI owner"
            calls.append(args)
            return 200, {"fixture": True}

        async def body(*args, **kwargs):
            return {"fixture": True}

        app = FastAPI()
        service = SimpleNamespace(**{method: store})
        monkeypatch.setattr(event_api, "bearer", lambda _: "synthetic")
        monkeypatch.setattr(report_api, "bearer", lambda _: "synthetic")
        monkeypatch.setattr(event_api, "read_object", body)
        if method == "device":
            report_api.register_report_details(app, service)
        else:
            event_api.register_events(app, service)
        endpoint = next(r.endpoint for r in app.routes if r.path == route)
        request = SimpleNamespace(url=SimpleNamespace(scheme="https", query=""))
        result = await endpoint(request, "day") if method == "device" else await endpoint(request)
        assert result.status_code == 200 and len(calls) == 1

    asyncio.run(scenario())
