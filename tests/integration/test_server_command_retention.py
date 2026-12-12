"""T056/T064, T075/T082, T076/T083. Server time and synthetic SQLite only."""
import asyncio
import sqlite3
from contextlib import closing

import pytest

from server.app import create_app
from server.commands import Commands
from server.db import connect
from server.device_auth import DeviceAuth
from server.enrollment import Enrollment
from server.events import Events
from server.retention import erase_child_activity
from shared.commands import RETENTION_US, TTL_US
from test_commands import KEY, payload
from test_enrollment import SESSION, lab as base_lab

EVENT_KEY = b"v"*32
DOMAINS = ("school.test",)


def application(base_lab, full):
    path, service, _ = base_lab
    extra = {"event_storage_key": EVENT_KEY, "event_domains": DOMAINS} if full else {}
    return create_app(db_path=path, enrollment_key=service.key, consent_cipher=service.cipher,
                      command_storage_key=KEY, retention_interval=0.025, **extra)


def pair(service, char, *, historical=True):
    if historical:
        stamp = service.clock() - RETENTION_US - 5_000_000
        service = Enrollment(service.path, service.key, service.cipher, lambda: stamp)
    code = service.issue(SESSION, service.csrf(SESSION), "p1-child", True)
    return service.enroll(code["pairing_code"], char * 64)


def renew_through_retention(service, device, now):
    # Exercise the 90-day boundary with a valid credential, rotating before each 30-day expiry.
    current = device
    for offset in (3, 2, 1, 0):
        stamp = now - offset * (RETENTION_US // 4)
        auth = DeviceAuth(service.path, lambda: stamp, consent=service.has_consent)
        current = auth.refresh(current["refresh_token"], device["device_id"])
        assert current is not None
    return current["access_token"]


def issue_at(service, device, stamp, state):
    now = [stamp]
    queue = Commands(service.path, service, KEY, lambda: now[0])
    data = payload(device, "lock")
    assert queue.issue(SESSION, service.csrf(SESSION), data, "127.0.0.1")[0] == 202
    if state == "queued":
        return data, None
    now[0] += 1
    auth = device["access_token"]
    assert queue.offer(auth)[1]["command"]["command_id"] == data["command_id"]
    ack = {"command_id": data["command_id"], "device_id": data["device_id"],
           "applied_at": now[0], "manual_locked": state != "rejected", "mode": "synthetic",
           "status": "rejected" if state == "rejected" else "applied", "added_sec": 0}
    if state == "expired":
        now[0] += TTL_US
        assert queue.status(SESSION, data["command_id"])[1]["status"] == "expired"
    else:
        assert queue.acknowledge(auth, ack) == 200
    return data, ack


def records(path):
    with closing(connect(path)) as db:
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        return tuple({r[0] for r in db.execute(query)} for query in (
            "SELECT command_id FROM remote_command", "SELECT command_id FROM command_offer",
            "SELECT audit_id FROM audit_entry"))


@pytest.mark.parametrize("state", ["applied", "rejected", "expired", "queued"])
def test_atomic_cleanup_at_issue_boundary_across_devices(base_lab, state):
    path, service, _ = base_lab
    application(base_lab, True)
    first, second = pair(service, "a"), pair(service, "b")
    stamp = service.clock() - RETENTION_US
    old = issue_at(service, first, stamp, state)[0]["command_id"]
    other = issue_at(service, second, stamp+1, "applied")[0]["command_id"]
    events = Events(path, EVENT_KEY, DOMAINS)
    with closing(connect(path)) as db:
        db.execute("UPDATE device SET status='revoked' WHERE device_id=?", (first["device_id"],))
    before = records(path)
    assert before[0] == before[2] == {old, other}
    events.cleanup(now=stamp+RETENTION_US-1)
    assert records(path) == before
    for _ in range(2):
        events.cleanup(now=stamp+RETENTION_US)
        assert records(path) == ({other}, {other}, {other})
    events.cleanup(now=stamp+RETENTION_US+1)
    assert records(path) == (set(), set(), set())


@pytest.mark.parametrize("action", ["get", "recent", "duplicate", "ack"])
def test_expired_metadata_is_unreadable_before_next_sweep(base_lab, action, monkeypatch):
    path, service, _ = base_lab
    application(base_lab, True)
    device = pair(service, "a")
    now = service.clock()
    data, ack = issue_at(service, device, now-RETENTION_US, "applied")
    access = renew_through_retention(service, device, now)
    command_id = data["command_id"]
    queue = Commands(path, service, KEY, lambda: now)
    before = records(path)

    def forbidden(*_):
        pytest.fail("expired issuer must be filtered before decryption")

    monkeypatch.setattr(service.fields, "open_actor", forbidden)
    if action == "get":
        assert queue.status(SESSION, command_id) == (403, None)
    if action == "recent":
        assert queue.recent(SESSION, device["device_id"])[1]["commands"] == []
    if action == "duplicate":
        assert queue.issue(SESSION, service.csrf(SESSION), data, "127.0.0.1") == (409, None)
    if action == "ack":
        assert queue.acknowledge(access, ack) == 403
    assert before == records(path) == ({command_id}, {command_id}, {command_id})


def test_offered_before_expiry_reconciles_until_last_microsecond(base_lab):
    path, service, _ = base_lab
    application(base_lab, True)
    device = pair(service, "a")
    now = service.clock()
    data, ack = issue_at(service, device, now-RETENTION_US+1, "expired")
    access = renew_through_retention(service, device, now)
    queue = Commands(path, service, KEY, lambda: now)
    assert queue.acknowledge(access, ack) == 200
    assert queue.acknowledge(access, ack) == 200
    assert queue.status(SESSION, data["command_id"])[1]["receipt"] == ack
    assert queue.recent(SESSION, device["device_id"])[1]["commands"][0]["receipt"] == ack
    with closing(connect(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        erase_child_activity(db, device["child_id"], now)
        db.commit()
    assert queue.status(SESSION, data["command_id"])[1]["receipt"] == ack
    now += 1
    code = queue.acknowledge(access, ack)
    assert code == 403


def test_cleanup_aborts_as_one_transaction(base_lab):
    path, service, _ = base_lab
    application(base_lab, True)
    now = service.clock()
    issue_at(service, pair(service, "a"), now-RETENTION_US, "applied")
    before = records(path)
    with closing(connect(path)) as db:
        db.execute("""CREATE TRIGGER fail_cleanup BEFORE DELETE ON remote_command
                      BEGIN SELECT RAISE(ABORT,'controlled abort'); END""")
    with pytest.raises(sqlite3.IntegrityError):
        Events(path, EVENT_KEY, DOMAINS).cleanup(now=now)
    assert records(path) == before


@pytest.mark.parametrize("full", [True, False])
def test_startup_and_periodic_sweeps_without_device_traffic(base_lab, full):
    path, service, _ = base_lab
    app = application(base_lab, full)
    device = pair(service, "a")
    old = service.clock() - RETENTION_US - 2_000_000
    issue_at(service, device, old, "applied")

    async def lifecycle():
        async with app.router.lifespan_context(app):
            assert records(path) == (set(), set(), set())
            issue_at(service, device, old+100, "queued")
            async with asyncio.timeout(5):
                while records(path) != (set(), set(), set()):
                    await asyncio.sleep(0.025)
            assert app.state.retention_scheduler.status == "ok"
        assert app.state.retention_scheduler._worker is None

    asyncio.run(lifecycle())


def test_orphaned_command_is_purged_even_if_an_earlier_sweep_removed_audit(base_lab):
    path, service, _ = base_lab
    application(base_lab, False)
    now = service.clock()
    issue_at(service, pair(service, "a"), now-RETENTION_US, "applied")
    with closing(connect(path)) as db:
        db.execute("DELETE FROM audit_entry")
    queue = Commands(path, service, KEY, lambda: now)
    queue.cleanup(now=now)
    assert records(path) == (set(), set(), set())


def test_clock_before_issue_never_exposes_receipt_or_future_offer(base_lab):
    path, service, _ = base_lab
    application(base_lab, False)
    device = pair(service, "a", historical=False)
    now = service.clock()
    data, ack = issue_at(service, device, now+100, "applied")
    issue_at(service, device, now+200, "queued")
    queue = Commands(path, service, KEY, lambda: now)
    assert queue.status(SESSION, data["command_id"]) == (403, None)
    assert queue.recent(SESSION, device["device_id"])[1]["commands"] == []
    assert queue.offer(device["access_token"]) == (200, None)
    code = queue.acknowledge(device["access_token"], ack)
    assert code == 403


def test_no_unsupervised_cleanup_or_malformed_time(base_lab):
    from server.retention import purge_command_history

    path, service, _ = base_lab
    application(base_lab, False)
    now = service.clock()
    issue_at(service, pair(service, "a"), now-RETENTION_US, "applied")
    before = records(path)
    with closing(connect(path)) as db:
        with pytest.raises(ValueError):
            purge_command_history(db, now)
        db.execute("BEGIN IMMEDIATE")
        for invalid in (None, -1, True, float("inf"), 2**63):
            with pytest.raises(ValueError):
                purge_command_history(db, invalid)
        db.commit()
    assert records(path) == before
