"""T016/T027: real SQLite Lab upgrades, including populated legacy databases."""
import sqlite3
import uuid
from contextlib import closing

import pytest

from server.app import create_app
from server.auth_schema import ACCESS_MIGRATION
from server.command_schema import COMMAND_MIGRATION
from server.consent_crypto import ConsentCipher
from server.db import connect, migrate
from server.deletion import Deletions, aad
from server.device_auth import digest
from server.enrollment import Enrollment
from server.events import Events
from server.enrollment import BINDING_MIGRATION
from server.event_schema import EVENT_MIGRATION
from server.lifecycle_schema import LIFECYCLE_MIGRATION
from server.parent_auth_schema import PARENT_AUTH_MIGRATION
from server.schema import MIGRATIONS
from shared.policy_crypto import seal_json

LEGACY = MIGRATIONS + (ACCESS_MIGRATION, BINDING_MIGRATION, COMMAND_MIGRATION,
                       EVENT_MIGRATION, PARENT_AUTH_MIGRATION, LIFECYCLE_MIGRATION)
KEY = b"k" * 32
BAND = "synthetic-band-before-migration-59a7"
PAYLOADS = (b"s" * 40, b"o" * 40, b"n" * 40)


def legacy_database(path, version):
    with closing(connect(path)) as db:
        migrate(db, LEGACY[:version])
        for parent in ("issuer", "current"):
            db.execute("INSERT INTO parent VALUES (?,?,?,?,NULL)",
                       (parent, parent.encode().ljust(32), "$argon2id$fixture", "parent"))
        db.execute("INSERT INTO child VALUES ('c','current',?,?,'UTC')", (b"x" * 32, BAND))
        db.execute("INSERT INTO device VALUES ('d','c',?,'active',NULL,0)", (b"d" * 32,))
        db.execute("INSERT INTO audit_entry VALUES ('a','issuer','c','d',100,?,?,?)", PAYLOADS)
        if version == 8:
            db.execute("INSERT INTO deletion_state VALUES ('c',1,100)")
            db.execute("INSERT INTO deletion_receipt VALUES ('c',1,100,'agent_pending',100,NULL)")
            db.execute("INSERT INTO deletion_receipt_ref VALUES (?,'issuer','c',1)", (b"r" * 32,))
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
    assert BAND.encode() in path.read_bytes()


def launch(path, level, key=KEY):
    options = {}
    if level >= 7:
        options["parent_auth_key"] = b"h" * 32
    if level == 8:
        options.update(event_storage_key=b"v" * 32, event_domains=("school.test",))
    return create_app(db_path=path, enrollment_key=key,
                      consent_cipher=ConsentCipher(b"c" * 32), **options)


def protected_row(db):
    row = db.execute("""SELECT c.age_band, a.actor, c.parent_id, a.child_id, a.device_id,
        a.timestamp, a.source_ip, a.old_values, a.new_values
        FROM child c JOIN audit_entry a ON c.id=a.child_id WHERE a.audit_id='a'""").fetchone()
    assert isinstance(row[0], bytes), "age band is still readable text"
    assert isinstance(row[1], bytes), "audit issuer is still readable text"
    assert row[2:] == ("current", "c", "d", 100, *PAYLOADS)
    return row[:2]


@pytest.mark.parametrize(("start", "level"), [(6, 6), (6, 7), (6, 8), (7, 7), (7, 8), (8, 8)])
def test_upgrade_preserves_issuer_scope_and_ciphertexts(tmp_path, start, level):
    path = tmp_path / "legacy.db"
    legacy_database(path, start)
    launch(path, level)
    with closing(connect(path)) as db:
        band, actor = protected_row(db)
        from server.crypto import PrivateFields
        fields = PrivateFields(KEY)
        assert fields.open_band("c", band) == BAND
        assert fields.open_actor("a", "c", "d", 100, actor) == "issuer"
        assert db.execute("PRAGMA user_version").fetchone() == (level + 3,)
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        if start == 8:
            issuer = db.execute("SELECT actor FROM deletion_receipt_ref").fetchone()[0]
            assert issuer == fields.receipt_actor(b"r" * 32, "c", 1, "issuer")
            assert issuer != fields.receipt_actor(b"r" * 32, "c", 1, "current")
        for item in tmp_path.glob("legacy.db*"):
            assert BAND.encode() not in item.read_bytes(), item.suffix
    launch(path, level)
    with closing(connect(path)) as db:
        assert protected_row(db) == (band, actor)
        for sql in ("UPDATE child SET age_band='plaintext'", "UPDATE audit_entry SET actor='issuer'"):
            with pytest.raises(sqlite3.IntegrityError):
                db.execute(sql)


def test_bad_legacy_foreign_key_rejects_entire_upgrade(tmp_path):
    path = tmp_path / "bad.db"
    legacy_database(path, 6)
    with closing(connect(path)) as db:
        db.execute("PRAGMA foreign_keys=OFF")
        db.execute("UPDATE audit_entry SET actor='missing'")
    with pytest.raises((ValueError, sqlite3.IntegrityError)):
        launch(path, 8)
    with closing(connect(path)) as db:
        assert db.execute("PRAGMA user_version").fetchone() == (6,)
        assert db.execute("SELECT age_band FROM child").fetchone() == (BAND,)
        assert db.execute("SELECT actor FROM audit_entry").fetchone() == ("missing",)
        assert db.execute("SELECT 1 FROM sqlite_schema WHERE name='child_web_ticket'").fetchone() is None


def test_late_crypto_failure_rolls_back_ddl_data_and_fk_mode(tmp_path, monkeypatch):
    from server.crypto import PrivateFields
    from server.private_schema import migrate_private
    path = tmp_path / "fault.db"
    legacy_database(path, 8)
    fields = PrivateFields(KEY)

    def fail(*_):
        raise ValueError("injected failure after profile and audit rebuild")

    monkeypatch.setattr(fields, "receipt_actor", fail)
    with closing(connect(path)) as db:
        with pytest.raises(ValueError, match="injected failure"):
            migrate_private(db, LEGACY, fields)
        assert not db.in_transaction and db.execute("PRAGMA foreign_keys").fetchone() == (1,)
        assert db.execute("PRAGMA user_version").fetchone() == (8,)
        assert db.execute("SELECT age_band FROM child").fetchone() == (BAND,)
        assert db.execute("SELECT actor FROM audit_entry").fetchone() == ("issuer",)
        assert db.execute("SELECT actor FROM deletion_receipt_ref").fetchone() == ("issuer",)
        assert db.execute("SELECT name FROM sqlite_schema WHERE name GLOB 'secure_*'").fetchall() == []
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
    launch(path, 8)


@pytest.mark.parametrize("sql", [
    "ALTER TABLE child ADD COLUMN unreviewed TEXT",
    "CREATE INDEX unexpected ON audit_entry(timestamp)",
    "CREATE TRIGGER local_guard BEFORE DELETE ON child BEGIN SELECT RAISE(ABORT,'keep'); END",
    "ALTER TABLE deletion_receipt_ref ADD COLUMN shadow BLOB",
    "PRAGMA user_version=11",
])
def test_mismatched_snapshot_rejected_without_discarding_data(tmp_path, sql):
    path = tmp_path / "drift.db"
    legacy_database(path, 8)
    with closing(connect(path)) as db:
        db.execute(sql)
        before = db.execute("SELECT type,name,sql FROM sqlite_schema ORDER BY name").fetchall()
    with pytest.raises(ValueError, match="schema"):
        launch(path, 8)
    with closing(connect(path)) as db:
        assert db.execute("SELECT type,name,sql FROM sqlite_schema ORDER BY name").fetchall() == before
        assert db.execute("SELECT age_band FROM child").fetchone() == (BAND,)


def test_upgrade_denies_downgrade_and_missing_secret(tmp_path):
    path = tmp_path / "protected.db"
    legacy_database(path, 8)
    with pytest.raises(ValueError):
        launch(path, 8, None)
    assert BAND.encode() in path.read_bytes()
    launch(path, 8)
    for level in (6, 7):
        with pytest.raises(ValueError, match="unsupported schema"):
            launch(path, level)
    with closing(connect(path)) as db:
        assert db.execute("PRAGMA user_version").fetchone() == (11,)
        protected_row(db)


def test_v7_receipt_backfill_survives_audit_expiry_and_ownership_change(tmp_path):
    import hmac

    path = tmp_path / "old-receipt.db"
    legacy_database(path, 7)
    ident = str(uuid.uuid4())
    events = Events(path, b"v" * 32, ("school.test",), lambda: 110)
    key = hmac.digest(events.mac, b"OGK-DELETION-AUDIT-V1", "sha256")
    sealed = seal_json({"generation": 1, "deleted_through": 100}, key, aad(ident, b"new"))
    with closing(connect(path)) as db:
        for actor in ("issuer", "current"):
            db.execute("INSERT INTO session VALUES (?,?,NULL,500,NULL)", (digest(actor), actor))
        db.execute("INSERT INTO session VALUES (?,NULL,'c',500,NULL)", (digest("legacy-child"),))
        db.execute("INSERT INTO deletion_state VALUES ('c',1,100)")
        db.execute("INSERT INTO deletion_receipt VALUES ('c',1,100,'agent_pending',100,NULL)")
        db.execute("INSERT INTO deletion_ack VALUES ('c',1,'d',NULL)")
        db.execute("INSERT INTO audit_entry VALUES (?,'issuer','c',NULL,100,?,?,?)",
                   ("deletion:" + ident, *PAYLOADS[:2], sealed))
    launch(path, 8)
    enrollment = Enrollment(path, KEY, ConsentCipher(b"c" * 32))
    service = Deletions(events, enrollment, events.clock)
    with closing(connect(path)) as db:
        assert db.execute("SELECT count(*) FROM session WHERE child_id IS NOT NULL").fetchone() == (0,)
        assert db.execute("SELECT typeof(actor),length(actor) FROM deletion_receipt_ref").fetchone() == ("blob", 32)
        db.execute("DELETE FROM audit_entry")
        assert service.status("issuer", ident)[0] == service.status("current", ident)[0] == 403
        db.execute("UPDATE child SET parent_id='issuer'")
        code, result = service.status("issuer", ident)
        assert code == 200 and result["generation"] == 1 and result["server_status"] == "agent_pending"
        assert result["devices"][0]["device_id"] == "d"
        db.execute("UPDATE deletion_receipt_ref SET actor=?", (b"z" * 32,))
        assert service.status("issuer", ident)[0] == 403


def test_live_wal_and_shm_are_clean_after_checkpoint(tmp_path):
    path = tmp_path / "canary.db"
    legacy_database(path, 8)
    with closing(connect(path)) as observer:
        observer.execute("UPDATE child SET age_band=?", (BAND + "-wal",))
        wal = tmp_path / "canary.db-wal"
        shm = tmp_path / "canary.db-shm"
        assert BAND.encode() in wal.read_bytes()
        launch(path, 8)
        assert wal.exists() and shm.exists()
        assert all(BAND.encode() not in file.read_bytes() for file in (path, wal, shm))
        protected_row(observer)


def test_unverifiable_deletion_rolls_back_entire_v7_upgrade(tmp_path):
    path = tmp_path / "unverified.db"
    legacy_database(path, 7)
    with closing(connect(path)) as db:
        db.execute("INSERT INTO session VALUES (?,NULL,'c',500,NULL)", (digest("child-session"),))
        db.execute("INSERT INTO deletion_state VALUES ('c',1,100)")
        db.execute("INSERT INTO deletion_receipt VALUES ('c',1,100,'agent_pending',100,NULL)")
        db.execute("INSERT INTO audit_entry VALUES (?,'issuer','c',NULL,100,?,?,?)",
                   ("deletion:" + str(uuid.uuid4()), *PAYLOADS))
    with pytest.raises(ValueError):
        launch(path, 8)
    with closing(connect(path)) as db:
        assert db.execute("PRAGMA user_version").fetchone() == (7,)
        assert db.execute("SELECT age_band FROM child").fetchone() == (BAND,)
        assert db.execute("SELECT count(*) FROM audit_entry WHERE actor='issuer'").fetchone() == (2,)
        assert db.execute("SELECT count(*) FROM session WHERE child_id='c'").fetchone() == (1,)
        assert db.execute("SELECT 1 FROM sqlite_schema WHERE name='deletion_receipt_ref'").fetchone() is None


def test_busy_checkpoint_requires_retry_without_double_encryption(tmp_path):
    from server.crypto import PrivateFields
    from server.private_schema import migrate_private

    path = tmp_path / "busy.db"
    legacy_database(path, 6)
    with closing(connect(path)) as reader, closing(connect(path)) as writer:
        reader.execute("BEGIN")
        assert reader.execute("SELECT age_band FROM child").fetchone() == (BAND,)
        writer.execute("PRAGMA busy_timeout=25")
        with pytest.raises(RuntimeError, match="checkpoint blocked"):
            migrate_private(writer, LEGACY[:6], PrivateFields(KEY))
        assert writer.execute("PRAGMA user_version").fetchone() == (9,)
        assert writer.execute("PRAGMA foreign_keys").fetchone() == (1,)
        original = protected_row(writer)
        reader.rollback()
        launch(path, 6)
        assert protected_row(reader) == original
        assert BAND.encode() not in path.read_bytes()
        assert not (tmp_path / "busy.db-wal").read_bytes()


def test_provision_tool_requires_protected_auth_only_lab(tmp_path, monkeypatch, capsys):
    from tools import provision_parent

    path = tmp_path / "provision.db"
    legacy_database(path, 7)
    monkeypatch.setattr(provision_parent.sys, "argv", ["provision_parent", "--db", str(path)])
    monkeypatch.setattr(provision_parent.sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(provision_parent.sys.stderr, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _: "provision-fixture")
    monkeypatch.setattr(provision_parent.getpass, "getpass", lambda _: "synthetic-password-729")
    monkeypatch.setenv("OGK_PARENT_AUTH_KEY", (b"h" * 32).hex())
    with pytest.raises(SystemExit, match="rejected"):
        provision_parent.main()
    with closing(connect(path)) as db:
        assert db.execute("PRAGMA user_version").fetchone() == (7,)
    launch(path, 7)
    provision_parent.main()
    printed = capsys.readouterr()
    assert "Parent created" in printed.out
    assert "synthetic-password-729" not in printed.out + printed.err
    with closing(connect(path)) as db:
        assert db.execute("SELECT count(*) FROM parent").fetchone() == (3,)
