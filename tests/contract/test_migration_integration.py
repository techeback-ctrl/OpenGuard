"""Integration checks for the complete SQLite migration chain."""
import sqlite3

import pytest

from server.db import connect, migrate
from server.schema import MIGRATIONS


def test_reopen_and_upgrade_preserves_data(tmp_path):
    path = tmp_path / "ogk.db"
    conn = connect(path)
    migrate(conn, MIGRATIONS[:1])
    conn.execute("INSERT INTO parent(id,login_identifier,password_hash,role) VALUES(?,?,?,?)",
                 ("synthetic-parent", bytes(32), "$argon2id$fixture", "parent"))
    conn.close()
    conn = connect(path)
    try:
        migrate(conn, MIGRATIONS)
        migrate(conn, MIGRATIONS)
        assert conn.execute("PRAGMA user_version").fetchone() == (2,)
        assert conn.execute("SELECT id FROM parent").fetchall() == [("synthetic-parent",)]
        assert conn.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert conn.execute("PRAGMA foreign_key_check").fetchall() == []
        assert conn.execute("PRAGMA foreign_keys").fetchone() == (1,)
        assert conn.execute("PRAGMA journal_mode").fetchone() == ("wal",)
    finally:
        conn.close()


def test_failed_upgrade_rolls_back_schema_and_version(tmp_path):
    conn = connect(tmp_path / "ogk.db")
    try:
        migrate(conn, MIGRATIONS[:1])
        broken = MIGRATIONS[:1] + ((2, ("CREATE TABLE temporary_probe(id INTEGER) STRICT",
                                       "INVALID SQL")),)
        with pytest.raises(sqlite3.OperationalError):
            migrate(conn, broken)
        assert conn.execute("PRAGMA user_version").fetchone() == (1,)
        assert conn.execute("SELECT name FROM sqlite_master WHERE name='temporary_probe'").fetchall() == []
        migrate(conn, MIGRATIONS)
        assert conn.execute("PRAGMA user_version").fetchone() == (2,)
    finally:
        conn.close()
