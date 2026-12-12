"""Q4-B. Rotation starts a fresh 30-day window only inside the winning transaction."""
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest

from server.db import connect
from server.device_auth import DeviceAuth, digest
from test_enrollment import lab, endpoint, SESSION, FINGERPRINT, wss
from test_agent_credentials import wire
from shared.pinned_https import RemoteRejected

MINUTES_15 = 15 * 60 * 1_000_000
DAYS_30 = 30 * 24 * 60 * 60 * 1_000_000


@pytest.fixture
def paired(lab):
    path, service, _ = lab
    now = [service.clock()]
    service.clock = lambda: now[0]
    code = service.issue(SESSION, service.csrf(SESSION), "p1-child", True)["pairing_code"]
    tokens = service.enroll(code, FINGERPRINT)
    auth = DeviceAuth(path, service.clock, consent=service.has_consent)
    return auth, now, tokens


def deadlines(auth):
    with closing(connect(auth.path)) as db:
        return db.execute("""SELECT a.expiry,c.expiry FROM device_credential c
            JOIN device_access a ON a.device_id=c.device_id""").fetchone()


def test_rotate_one_microsecond_before_deadline_and_reopen(paired, lab):
    auth, now, first = paired
    assert deadlines(auth) == (now[0]+MINUTES_15, now[0]+DAYS_30)
    now[0] += DAYS_30 - 1
    second = auth.refresh(first["refresh_token"], first["device_id"])
    expected = now[0]+MINUTES_15, now[0]+DAYS_30
    assert deadlines(auth) == expected
    auth = DeviceAuth(lab[0], lab[1].clock, consent=lab[1].has_consent)
    now[0] += 1
    assert auth.lookup(second["access_token"]) == (first["device_id"], 0)
    assert auth.refresh(first["refresh_token"]) is None
    assert deadlines(auth) == expected
    now[0] = expected[0] - 1
    assert auth.lookup(second["access_token"]) is not None
    now[0] += 1
    assert auth.lookup(second["access_token"]) is None
    now[0] = expected[1]
    assert auth.refresh(second["refresh_token"]) is None
    assert deadlines(auth) == expected


def test_second_rotation_after_original_deadline(paired):
    auth, now, first = paired
    now[0] += DAYS_30 // 2
    second = auth.refresh(first["refresh_token"])
    now[0] += DAYS_30 - 1
    third = auth.refresh(second["refresh_token"])
    if third is None:
        pytest.fail("valid rotated credential expired at the original deadline")
    assert deadlines(auth) == (now[0]+MINUTES_15, now[0]+DAYS_30)
    now[0] += 1
    assert auth.refresh(second["refresh_token"]) is None
    assert auth.lookup(third["access_token"]) == (first["device_id"], 0)


def test_concurrent_rotation_moves_only_the_winning_pair(paired):
    auth, now, first = paired
    now[0] += MINUTES_15 // 2
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: auth.refresh(first["refresh_token"]), range(4)))
    assert sum(value is not None for value in results) == 1
    winner = next(value for value in results if value is not None)
    assert auth.lookup(first["access_token"]) is None
    assert auth.lookup(winner["access_token"]) is not None
    with closing(connect(auth.path)) as db:
        assert db.execute("SELECT count(*) FROM device_access").fetchone() == (1,)
        saved = db.execute("SELECT refresh_digest FROM device_credential").fetchone()[0]
        assert saved == digest(winner["refresh_token"])
    assert deadlines(auth) == (now[0]+MINUTES_15, now[0]+DAYS_30)


@pytest.mark.parametrize("cause", ["device", "token", "revoked", "expired", "consent"])
def test_rejection_does_not_extend_either_deadline(paired, cause):
    auth, now, first = paired
    original = deadlines(auth)
    now[0] += DAYS_30 if cause == "expired" else 42
    with closing(connect(auth.path)) as db:
        if cause == "revoked":
            db.execute("UPDATE device_credential SET revoked_at=?", (now[0],))
        if cause == "consent":
            db.execute("DELETE FROM enrollment_binding")
    token = "wrong" if cause == "token" else first["refresh_token"]
    target = "wrong" if cause == "device" else first["device_id"]
    assert auth.refresh(token, target) is None
    assert deadlines(auth) == original


def test_failed_access_insert_rolls_back_refresh_digest_and_deadline(paired):
    auth, now, first = paired
    initial = deadlines(auth)
    now[0] += 42
    with closing(connect(auth.path)) as db:
        db.execute("""CREATE TRIGGER fail_new_access BEFORE INSERT ON device_access
            BEGIN SELECT RAISE(ABORT,'synthetic failure'); END""")
        with pytest.raises(sqlite3.IntegrityError):
            auth.refresh(first["refresh_token"])
        db.execute("DROP TRIGGER fail_new_access")
    assert deadlines(auth) == initial
    assert auth.lookup(first["access_token"]) is not None
    assert auth.refresh(first["refresh_token"]) is not None
    assert deadlines(auth) == (now[0]+MINUTES_15, now[0]+DAYS_30)


def test_pinned_https_refresh_and_wss_use_the_same_deadline(lab, endpoint, tmp_path):
    service = lab[1]
    utc = service.clock
    day_29 = utc() - DAYS_30 + DAYS_30 // 30
    service.clock = lambda: day_29
    code = service.issue(SESSION, service.csrf(SESSION), "p1-child", True)["pairing_code"]
    first = service.enroll(code, FINGERPRINT)
    transport = wire(endpoint, tmp_path)
    data = {key: first[key] for key in ("device_id", "refresh_token")}
    before = utc()
    result = transport.enrollment("/auth/device/refresh", data)
    after = utc()
    access, refresh = deadlines(DeviceAuth(lab[0]))
    assert before <= access - MINUTES_15 == refresh - DAYS_30 <= after
    assert result["expires_in"] == 900
    with pytest.raises(RemoteRejected) as exc:
        transport.enrollment("/auth/device/refresh", data)
    assert exc.value.status == 401
    wss(endpoint, first["access_token"], False)
    wss(endpoint, result["access_token"], True)
