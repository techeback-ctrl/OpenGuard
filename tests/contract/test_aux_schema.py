"""Candidate auxiliary table migration; synthetic records only."""
import sqlite3

import pytest

from server import db, schema


@pytest.fixture
def conn(tmp_path):
    # AUX is a reserved Windows device basename, even with an extension.
    connection = db.connect(tmp_path / 'aux-schema.db')
    try:
        db.migrate(connection, schema.MIGRATIONS[:1])
        connection.execute('INSERT INTO parent VALUES (?,?,?,?,?)',
                           ('p', b'a'*32, '$argon2id$synthetic', 'parent', None))
        for child, device in [('c', 'd'), ('other', 'other-d')]:
            connection.execute('INSERT INTO child VALUES (?,?,?,?,?)',
                               (child, 'p', b'a'*32, '6-11', 'Asia/Ho_Chi_Minh'))
            connection.execute('INSERT INTO device VALUES (?,?,?,?,?,?)',
                               (device, child, b'a'*32, 'active', None, 0))
        db.migrate(connection, schema.MIGRATIONS)
        yield connection
    finally:
        connection.close()


def test_upgrade_and_repeat(conn):
    expected = {'enrollment', 'session', 'device_credential', 'child_request',
                'remote_command', 'audit_entry', 'deletion_receipt', 'deletion_ack'}
    assert {r[1] for r in conn.execute('PRAGMA table_list') if r[5]} >= expected
    assert conn.execute('SELECT count(*) FROM child').fetchone() == (2,)
    db.migrate(conn, schema.MIGRATIONS)
    assert conn.execute('PRAGMA user_version').fetchone() == (2,)
    assert conn.execute('PRAGMA foreign_key_check').fetchall() == []


def test_enrollment(conn):
    conn.execute('INSERT INTO enrollment VALUES (?,?,?,?,?)', (b'a'*32,'p',100,None,None))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute('UPDATE enrollment SET consumed_at=101,consent_receipt=?', (b'a'*32,))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute('UPDATE enrollment SET consumed_at=50')
    conn.execute('UPDATE enrollment SET consumed_at=50,consent_receipt=?', (b'a'*32,))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute('UPDATE enrollment SET consumed_at=NULL,consent_receipt=NULL')


def test_session_scope(conn):
    conn.execute('INSERT INTO session VALUES (?,?,?,?,?)', (b'a'*32,'p',None,100,None))
    conn.execute('INSERT INTO session VALUES (?,?,?,?,?)', (b'b'*32,None,'c',100,None))
    for parent, child in [('p','c'), (None,None), ('missing',None)]:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute('INSERT INTO session VALUES (?,?,?,?,?)',
                         (b'c'*32,parent,child,100,None))


def test_device_credential(conn):
    conn.execute('INSERT INTO device_credential VALUES (?,?,?,?)', ('d',b'a'*32,100,None))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute('INSERT INTO device_credential VALUES (?,?,?,?)', ('other-d',b'a'*32,100,None))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute('UPDATE device_credential SET refresh_digest=?', ('raw-secret',))


def test_child_request(conn):
    sql = 'INSERT INTO child_request VALUES (?,?,?,?,?,?,?,?,?)'
    conn.execute(sql, ('r','c','d','extra_time',None,'pending',None,10,None))
    for child, kind, subject in [('other','extra_time',None), ('c','mistaken_block',None),
                                 ('c','extra_time',b'a'*32), ('c','free_text',None)]:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(sql, ('bad',child,'d',kind,subject,'pending',None,10,None))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("UPDATE child_request SET status='granted'")
    conn.execute("UPDATE child_request SET status='granted',decided_at=11")


def test_command_allowlist_and_ack(conn):
    sql = 'INSERT INTO remote_command VALUES (?,?,?,?,?,?,?,?)'
    conn.execute(sql, ('cmd','d','lock',None,10,100,'queued',None))
    for kind, expires, status, ack in [('exec',100,'queued',None), ('lock',10,'queued',None),
                                       ('unlock',100,'applied',None), ('lock',100,'queued',b'a'*32)]:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(sql, ('bad','d',kind,None,10,expires,status,ack))
    conn.execute("UPDATE remote_command SET status='applied',ack=?", (b'a'*32,))


def test_audit_scope_and_ciphertext(conn):
    sql = 'INSERT INTO audit_entry VALUES (?,?,?,?,?,?,?,?)'
    conn.execute(sql, ('a','p','c','d',10,b'a'*32,b'b'*32,b'c'*32))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(sql, ('b','p','other','d',10,b'a'*32,b'b'*32,b'c'*32))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(sql, ('b','p','c','d',10,'127.0.0.1',b'b'*32,b'c'*32))


def test_deletion_ack_scope(conn):
    conn.execute('INSERT INTO deletion_state VALUES (?,?,?)', ('c',1,100))
    conn.execute('INSERT INTO deletion_receipt VALUES (?,?,?,?,?,?)', ('c',1,100,'server_deleted',100,None))
    conn.execute('INSERT INTO deletion_ack VALUES (?,?,?,?)', ('c',1,'d',None))
    for device, generation in [('other-d',1), ('d',2), ('d',1)]:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute('INSERT INTO deletion_ack VALUES (?,?,?,?)', ('c',generation,device,None))
    conn.execute('UPDATE deletion_ack SET ack_at=101')
    assert conn.execute('SELECT ack_at FROM deletion_ack').fetchone() == (101,)
