"""FR-041 revised scope: two user roles; no in-app catalog operator."""
import inspect
import sqlite3
from contextlib import closing

import pytest

from server.app import create_app
from server.auth_schema import ACCESS_MIGRATION
from server.command_schema import COMMAND_MIGRATION
from server.consent_crypto import ConsentCipher
from server.db import connect, migrate
from server.device_auth import digest
from server.enrollment import BINDING_MIGRATION
from server.event_schema import EVENT_MIGRATION
from server.schema import MIGRATIONS
from server.commands import parent_identity


def make_app(path):
    return create_app(db_path=path, enrollment_key=b"e"*32,
                      consent_cipher=ConsentCipher(b"c"*32),
                      policy_keys=lambda _: b"s"*32, policy_storage_key=b"p"*32)


def test_only_two_user_surfaces_and_no_operator_routes(tmp_path):
    app = make_app(tmp_path / "new.db")
    paths = {r.path for r in app.routes}
    assert "/ui/operator/nt6" not in paths
    assert "/operator/nt6" not in paths
    assert "nt6_operator_token" not in inspect.signature(create_app).parameters
    assert "/ui/parent/devices/{device_id}/policy" in paths


def test_upgrade_keeps_legacy_rows_inert_and_rejects_role_changes(tmp_path):
    path = tmp_path / "legacy.db"
    chain = MIGRATIONS + (ACCESS_MIGRATION,BINDING_MIGRATION,COMMAND_MIGRATION,EVENT_MIGRATION)
    with closing(connect(path)) as db:
        migrate(db, chain)
        db.execute("INSERT INTO parent VALUES (?,?,?,?,NULL)", ("legacy",b"l"*32,"$argon2id$lab","admin"))
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)", (digest("legacy-session"),"legacy",10))
    make_app(path)
    make_app(path)
    with closing(connect(path)) as db:
        db.execute("INSERT INTO parent VALUES (?,?,?,?,NULL)", ("parent",b"p"*32,"$argon2id$lab","parent"))
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)", (digest("parent-session"),"parent",10))
        assert parent_identity(db, "parent-session", 1) == "parent"
        assert parent_identity(db, "legacy-session", 1) is None
        assert db.execute("SELECT role FROM parent WHERE id='legacy'").fetchone() == ("admin",)
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("INSERT INTO parent VALUES (?,?,?,?,NULL)", ("bad",b"b"*32,"$argon2id$lab","admin"))
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("UPDATE parent SET role='admin' WHERE id='parent'")
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("UPDATE parent SET role='parent' WHERE id='legacy'")
