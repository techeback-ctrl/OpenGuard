import sqlite3
import pytest
from server import db


def test_open(tmp_path):
    conn = db.connect(tmp_path / 'test.db')
    try:
        assert conn.execute('PRAGMA journal_mode').fetchone()[0] == 'wal'
        assert conn.execute('PRAGMA foreign_keys').fetchone()[0] == 1
    finally:
        conn.close()


def test_migration(tmp_path):
    conn = db.connect(tmp_path / 'test.db')
    try:
        db.migrate(conn, ((1, ('CREATE TABLE sample (id INTEGER PRIMARY KEY) STRICT',)),))
        db.migrate(conn, ((1, ('CREATE TABLE sample (id INTEGER PRIMARY KEY) STRICT',)),))
        assert conn.execute('PRAGMA user_version').fetchone()[0] == 1
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute('INSERT INTO sample VALUES (?)', ('invalid',))
    finally:
        conn.close()


def test_rollback(tmp_path):
    conn = db.connect(tmp_path / 'test.db')
    try:
        with pytest.raises(sqlite3.Error):
            db.migrate(conn, ((1, ('CREATE TABLE sample (id INTEGER) STRICT', 'INVALID SQL')),))
        assert conn.execute('PRAGMA user_version').fetchone()[0] == 0
        assert not conn.execute("SELECT name FROM sqlite_master WHERE name='sample'").fetchone()
    finally:
        conn.close()


def test_future_version(tmp_path):
    conn = db.connect(tmp_path / 'test.db')
    try:
        conn.execute('PRAGMA user_version=2')
        with pytest.raises(ValueError):
            db.migrate(conn, ())
    finally:
        conn.close()
