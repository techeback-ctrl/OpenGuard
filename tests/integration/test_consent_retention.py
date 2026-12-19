"""Q4-G/I. Consumed consent belongs to exactly one management lifecycle."""
import asyncio
import sqlite3
import time
from contextlib import closing

import pytest

from server.db import connect
from server.device_auth import DeviceAuth
from server.device_revocation import DeviceRevocation
from server.events import Events
from server.retention_scheduler import ServerRetention
from shared.events import RETENTION_US
from test_deletion import request_id, status, submit as erase
from test_device_revocation import audit, read_state, revoke
from test_enrollment import FINGERPRINT, SESSION, endpoint, enrolled, issue, lab as base_lab
from test_heartbeat import heartbeat
from test_parent_auth import lab
from test_server_command_retention import pair, renew_through_retention


def service(lab, clock=None):
    return Events(lab[0], b"v"*32, ("school.test",), clock or lab[1].clock)


def snapshot(lab):
    with closing(connect(lab[0])) as db:
        db.execute("BEGIN")
        assert db.execute("PRAGMA foreign_key_check").fetchone() is None
        return tuple(db.execute(f"SELECT * FROM {name} ORDER BY code_digest").fetchall()
                     for name in ("enrollment", "enrollment_binding"))


def check_records(lab, expected):
    if snapshot(lab) != expected:
        pytest.fail("unexpected enrollment or binding rows", pytrace=False)


def revoked(lab, endpoint):
    device = enrolled(lab, endpoint)
    assert revoke(lab, endpoint, device)[0] == 303
    state = read_state(lab, device)
    assert state[0] == "revoked" and state[1] > 0 and state[2] == 0
    return device, state[1]


@pytest.mark.parametrize("offset", [-1, 0, 1])
def test_post_revocation_microsecond_boundary_and_idempotent_retry(lab, endpoint, offset):
    device, end = revoked(lab, endpoint)
    before = snapshot(lab)
    assert len(before[0]) == len(before[1]) == 1
    assert revoke(lab, endpoint, device)[0] == 303
    events = service(lab)
    for _ in range(2):
        events.cleanup(now=end + RETENTION_US + offset)
        check_records(lab, before if offset < 0 else ([], []))
        assert read_state(lab, device) == ("revoked", end, 0)
        assert revoke(lab, endpoint, device)[0] == 303
        assert len(audit(endpoint, device)) == (1 if offset < 0 else 0)
        assert heartbeat(endpoint, device)[0] == 401


def test_sibling_reenrollment_unused_code_and_deletion_ack_remain_distinct(lab, endpoint):
    first, sibling = enrolled(lab, endpoint), enrolled(lab, endpoint)
    ident = request_id()
    assert erase(lab, endpoint, first["child_id"], ident)[0] == 200
    assert revoke(lab, endpoint, first)[0] == 303
    end = read_state(lab, first)[1]
    replacement = enrolled(lab, endpoint)  # All three present the same installation fingerprint.
    assert issue(lab, endpoint)[0] == 200
    original = status(endpoint, ident)[1]
    assert original["server_status"] == "agent_pending"
    assert all(d["ack_at"] is None for d in original["devices"])
    rows, links = snapshot(lab)
    assert len(rows) == len(links) == 4
    old, = (b[0] for b in links if b[3] == first["device_id"])
    service(lab).cleanup(now=end + RETENTION_US)
    check_records(lab, tuple([r for r in group if r[0] != old] for group in (rows, links)))
    assert status(endpoint, ident)[1] == original
    for device in (sibling, replacement):
        assert heartbeat(endpoint, device)[0] == 200
    assert heartbeat(endpoint, first)[0] == 401


@pytest.mark.parametrize("case", [
    "missing_time", "zero", "prior", "active", "refresh_expired", "pending",
    "wrong_child", "wrong_owner", "wrong_role", "duplicate", "missing_binding",
])
def test_incomplete_scope_or_lack_of_end_evidence_does_not_start_retention(lab, endpoint, case):
    device, end = revoked(lab, endpoint)
    if case == "duplicate":
        assert issue(lab, endpoint)[0] == 200
    with closing(connect(lab[0])) as db:
        alter_scope(db, device["device_id"], case)
    before = snapshot(lab)
    service(lab).cleanup(now=end + 2*RETENTION_US)
    check_records(lab, before)


def alter_scope(db, device_id, case):
    statements = {
        "missing_time": "UPDATE device_credential SET revoked_at=NULL",
        "zero": "UPDATE device_credential SET revoked_at=0",
        "prior": "UPDATE device_credential SET revoked_at=(SELECT consumed_at-1 FROM enrollment)",
        "active": "UPDATE device SET status='active'",
        "pending": "UPDATE enrollment_binding SET pending_consent=zeroblob(29)",
        "wrong_child": "UPDATE enrollment_binding SET child_id='p2-child'",
        "wrong_owner": "UPDATE child SET parent_id='p2' WHERE id='p1-child'",
        "wrong_role": "UPDATE child SET parent_id='admin' WHERE id='p1-child'",
        "missing_binding": "DELETE FROM enrollment_binding",
    }
    if case == "duplicate":
        db.execute("UPDATE enrollment_binding SET device_id=? WHERE device_id IS NULL", (device_id,))
    elif case == "refresh_expired":
        db.execute("UPDATE device SET status='active'")
        db.execute("UPDATE device_credential SET expiry=0,revoked_at=NULL")
    else:
        db.execute(statements[case])


def test_earlier_credential_stop_does_not_override_later_management_end(lab, endpoint):
    device = enrolled(lab, endpoint)
    with closing(connect(lab[0])) as db:
        consumed, = db.execute("SELECT consumed_at FROM enrollment").fetchone()
        db.execute("UPDATE device_credential SET revoked_at=?", (consumed,))
    assert revoke(lab, endpoint, device)[0] == 303
    end = audit(endpoint, device)[0]["timestamp"]
    assert end > consumed
    before = snapshot(lab)
    service(lab).cleanup(now=end + RETENTION_US - 1)
    check_records(lab, before)
    service(lab).cleanup(now=end + RETENTION_US)
    check_records(lab, ([], []))


def test_atomic_cleanup_rolls_back_and_can_retry(lab, endpoint):
    device, end = revoked(lab, endpoint)
    before = snapshot(lab)
    with closing(connect(lab[0])) as db:
        db.execute("""CREATE TRIGGER prevent_removal BEFORE DELETE ON enrollment
            BEGIN SELECT RAISE(ABORT,'simulated delete failure'); END""")
    with pytest.raises(sqlite3.IntegrityError, match="simulated delete failure"):
        service(lab).cleanup(now=end + RETENTION_US)
    check_records(lab, before)
    assert len(audit(endpoint, device)) == 1
    with closing(connect(lab[0])) as db:
        db.execute("DROP TRIGGER prevent_removal")
    service(lab).cleanup(now=end + RETENTION_US)
    check_records(lab, ([], []))
    assert not audit(endpoint, device)


def test_clock_jump_defers_until_monotonic_time_catches_up(lab, endpoint):
    _, end = revoked(lab, endpoint)
    before = snapshot(lab)
    stamp, tick = end, 0
    guard = ServerRetention(service(lab, lambda: stamp), lambda: tick)
    assert guard.cleanup() == "ok"
    stamp += RETENTION_US
    assert guard.cleanup() == "deferred"
    check_records(lab, before)
    tick += RETENTION_US // 1_000_000
    assert guard.cleanup() == "ok"
    check_records(lab, ([], []))


def test_server_startup_without_client_traffic(lab):
    _, enrollment, app, _ = lab
    past = enrollment.clock() - RETENTION_US - 1_000_000
    enrollment.clock = lambda: past
    issued = enrollment.issue(SESSION, enrollment.csrf(SESSION), "p1-child", True)
    device = enrollment.enroll(issued["pairing_code"], FINGERPRINT)
    owner = DeviceRevocation(enrollment, service(lab))
    assert owner.revoke(SESSION, device["device_id"], "127.0.0.1") == 303
    assert len(snapshot(lab)[0]) == 1

    async def lifecycle():
        async with app.router.lifespan_context(app):
            assert app.state.retention_scheduler.status == "ok"
            check_records(lab, ([], []))

    asyncio.run(lifecycle())


def test_active_consent_is_usable_after_four_refreshes_across_ninety_days(lab):
    path, enrollment, _, _ = lab
    active = pair(enrollment, "a")
    before = snapshot(lab)
    now = enrollment.clock()
    assert before[0][0][3] < now - RETENTION_US
    token = renew_through_retention(enrollment, active, now)
    service(lab).cleanup(now=now)
    check_records(lab, before)
    auth = DeviceAuth(path, lambda: now, consent=enrollment.has_consent)
    assert auth.lookup(token)[0] == active["device_id"]


def test_periodic_sweep_of_two_revocations_without_network_traffic(lab):
    _, enrollment, app, _ = lab
    past = enrollment.clock() - RETENTION_US - 1_000_000
    enrollment.clock = lambda: past
    devices = [pair(enrollment, char, historical=False) for char in ("a", "b")]
    owner = DeviceRevocation(enrollment, service(lab))
    scheduler = app.state.retention_scheduler
    scheduler.interval = 0.025

    async def lifecycle():
        async with app.router.lifespan_context(app):
            assert len(snapshot(lab)[0]) == 2
            for device in devices:
                assert owner.revoke(SESSION, device["device_id"], "127.0.0.1") == 303
            deadline = time.monotonic() + 5
            while snapshot(lab) != ([], []):
                assert time.monotonic() < deadline
                await asyncio.sleep(0.025)
            assert scheduler.status == "ok"
        assert scheduler._worker is None

    asyncio.run(lifecycle())


def test_short_delete_rolls_back_whole_batch_without_retaining_orphan_enrollments(lab, endpoint):
    first, _ = revoked(lab, endpoint)
    _, end = revoked(lab, endpoint)
    before = snapshot(lab)
    with closing(connect(lab[0])) as db:
        db.execute("""CREATE TRIGGER skip_one BEFORE DELETE ON enrollment
            WHEN OLD.consumed_at=(SELECT MIN(consumed_at) FROM enrollment)
            BEGIN SELECT RAISE(IGNORE); END""")
    with pytest.raises(ValueError, match="incomplete consent cleanup"):
        service(lab).cleanup(now=end+RETENTION_US)
    check_records(lab, before)
    assert read_state(lab, first)[0] == "revoked"
    with closing(connect(lab[0])) as db:
        db.execute("DROP TRIGGER skip_one")
    service(lab).cleanup(now=end+RETENTION_US)
    check_records(lab, ([], []))
