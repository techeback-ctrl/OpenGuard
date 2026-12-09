"""Synthetic database contract tests; no real identity or activity."""
import sqlite3

import pytest

from server import db, schema


@pytest.fixture
def conn(tmp_path):
    connection = db.connect(tmp_path / 'core.db')
    try:
        db.migrate(connection, schema.MIGRATIONS)
        yield connection
    finally:
        connection.close()


def seed(conn):
    conn.execute('INSERT INTO parent VALUES (?,?,?,?,?)',
                 ('p', b'a'*32, '$argon2id$synthetic', 'parent', None))
    conn.execute('INSERT INTO child VALUES (?,?,?,?,?)',
                 ('c', 'p', b'a'*32, '6-11', 'Asia/Ho_Chi_Minh'))
    conn.execute('INSERT INTO child VALUES (?,?,?,?,?)',
                 ('other', 'p', b'b'*32, '6-11', 'Asia/Ho_Chi_Minh'))
    conn.execute('INSERT INTO device VALUES (?,?,?,?,?,?)',
                 ('d', 'c', b'a'*32, 'active', None, 0))
    conn.execute('INSERT INTO device VALUES (?,?,?,?,?,?)',
                 ('other-d', 'other', b'b'*32, 'active', None, 0))
    conn.execute('INSERT INTO policy_version VALUES (?,?,?,?,?,?,?,?,?)',
                 ('pol', 'd', 'c', 1, '{}', '0'*336, b'a'*32, b'a'*32, b'a'*32))
    conn.execute('INSERT INTO policy_version VALUES (?,?,?,?,?,?,?,?,?)',
                 ('other-pol', 'other-d', 'other', 1, '{}', '0'*336,
                  b'a'*32, b'a'*32, b'a'*32))


def event(conn, *, kind='app_stop', subject=b'a'*32, duration=5,
          child='c', device='d', policy='pol', ts=100):
    conn.execute('INSERT INTO activity_event VALUES (?,?,?,?,?,?,?)',
                 (ts, device, child, kind, subject, duration, policy))


def test_schema_shape(conn):
    expected = {'parent', 'child', 'device', 'policy_version',
                'activity_event', 'deletion_state', 'event_batch_receipt'}
    tables = {r[1]: r[5] for r in conn.execute('PRAGMA table_list')
              if r[1] in expected}
    assert tables == dict.fromkeys(expected, 1)
    cols = [r[1] for r in conn.execute('PRAGMA table_info(activity_event)')]
    assert cols == ['ts', 'device_id', 'child_id', 'type', 'subject',
                    'duration_sec', 'policy_id']
    db.migrate(conn, schema.MIGRATIONS)
    assert conn.execute('PRAGMA user_version').fetchone() == (len(schema.MIGRATIONS),)


@pytest.mark.parametrize('kind,subject,duration', [
    ('app_start', b'a'*32, None), ('app_stop', b'a'*32, 0),
    ('domain_query', b'a'*32, None), ('blocked_app', b'a'*32, None),
    ('blocked_domain', b'a'*32, None), ('quota_warning', None, None),
    ('locked', None, None), ('unlock_request', None, None),
    ('override_granted', None, None), ('override_granted', b'a'*32, None),
])
def test_allowed_types(conn, kind, subject, duration):
    seed(conn)
    event(conn, kind=kind, subject=subject, duration=duration)
    assert conn.execute('SELECT count(*) FROM activity_event').fetchone() == (1,)


@pytest.mark.parametrize('kwargs', [
    {'kind': 'screenshot'}, {'kind': 'domain_query'}, {'duration': -1},
    {'duration': None}, {'subject': None}, {'subject': 'plaintext.test'},
    {'subject': b'x'}, {'child': 'other'}, {'device': 'other-d'},
    {'policy': 'other-pol'}, {'ts': -1},
    {'kind': 'locked', 'duration': None},
    {'kind': 'domain_query', 'subject': None, 'duration': None},
])
def test_reject_invalid_events(conn, kwargs):
    seed(conn)
    with pytest.raises(sqlite3.IntegrityError):
        event(conn, **kwargs)
    assert conn.execute('SELECT count(*) FROM activity_event').fetchone() == (0,)


def test_immutable_policy_and_scope(conn):
    seed(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("UPDATE policy_version SET version=2 WHERE policy_id='pol'")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute('INSERT INTO policy_version SELECT ?,device_id,child_id,version,'
                     'quota,schedule,rules,safety_constraints,integrity_marker '
                     'FROM policy_version WHERE policy_id=?', ('dup', 'pol'))


def test_deletion_state_monotonic(conn):
    seed(conn)
    conn.execute('INSERT INTO deletion_state VALUES (?,?,?)', ('c', 1, 100))
    for generation, cutoff in [(0, 100), (1, 101), (2, 99)]:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute('UPDATE deletion_state SET current_generation=?,deleted_through=?',
                         (generation, cutoff))
    conn.execute('UPDATE deletion_state SET current_generation=2,deleted_through=101')
    assert conn.execute('SELECT current_generation,deleted_through FROM deletion_state').fetchone() == (2,101)


def test_batch_uniqueness(conn):
    seed(conn)
    row = ('d', b'a'*32, 0, 'accepted')
    conn.execute('INSERT INTO event_batch_receipt VALUES (?,?,?,?)', row)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute('INSERT INTO event_batch_receipt VALUES (?,?,?,?)', row)


def test_policy_rollback(conn):
    seed(conn)
    conn.execute('INSERT INTO policy_version SELECT ?,device_id,child_id,3,'
                 'quota,schedule,rules,safety_constraints,integrity_marker '
                 'FROM policy_version WHERE policy_id=?', ('new', 'pol'))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute('INSERT INTO policy_version SELECT ?,device_id,child_id,2,'
                     'quota,schedule,rules,safety_constraints,integrity_marker '
                     'FROM policy_version WHERE policy_id=?', ('stale', 'pol'))


def test_deletion_requires_cutoff(conn):
    seed(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute('INSERT INTO deletion_state VALUES (?,?,?)', ('c', 1, None))
    conn.execute('INSERT INTO deletion_state VALUES (?,?,?)', ('c', 0, None))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute('UPDATE deletion_state SET current_generation=1')
