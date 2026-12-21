"""Protect the three existing Lab configurations without enabling extra services.

Versions 6/7/8 are the original enrollment/auth/activity schemas. Their protected
counterparts are 9/10/11. The old DDL remains available for real upgrade tests.
Only the private startup connection may perform this offline table rebuild.
"""
import sqlite3


PROTECTED = {6: 9, 7: 10, 8: 11}
LEGACY_LEVEL = {version: level for level, version in PROTECTED.items()}
AUDIT_INDEX = "CREATE INDEX audit_scope_time ON audit_entry(child_id,timestamp)"

DEVICE_REGISTRATION = """CREATE TABLE IF NOT EXISTS device_registration (
    registration_id TEXT PRIMARY KEY NOT NULL,
    child_id TEXT NOT NULL REFERENCES child(id) ON DELETE CASCADE,
    display_name BLOB NOT NULL CHECK(length(display_name)>=29),
    code_digest BLOB UNIQUE REFERENCES enrollment(code_digest) ON DELETE SET NULL,
    device_id TEXT UNIQUE,
    FOREIGN KEY(device_id, child_id) REFERENCES device(device_id, child_id) ON DELETE CASCADE,
    CHECK(device_id IS NULL OR (device_id=registration_id AND code_digest IS NULL))
) STRICT"""

CHILD = """CREATE TABLE secure_child (
    id TEXT PRIMARY KEY NOT NULL CHECK(length(id)>0),
    parent_id TEXT NOT NULL REFERENCES parent(id),
    display_alias BLOB NOT NULL CHECK(length(display_alias)>=29),
    age_band BLOB NOT NULL CHECK(length(age_band)>=29),
    timezone TEXT NOT NULL CHECK(length(timezone)>0)
) STRICT"""

AUDIT = """CREATE TABLE secure_audit (
    audit_id TEXT PRIMARY KEY NOT NULL CHECK(length(audit_id)>0),
    actor BLOB NOT NULL CHECK(length(actor)>=29),
    child_id TEXT NOT NULL REFERENCES child(id),
    device_id TEXT,
    timestamp INTEGER NOT NULL CHECK(timestamp>=0),
    source_ip BLOB NOT NULL CHECK(length(source_ip)>=29),
    old_values BLOB NOT NULL CHECK(length(old_values)>=29),
    new_values BLOB NOT NULL CHECK(length(new_values)>=29),
    FOREIGN KEY(device_id,child_id) REFERENCES device(device_id,child_id)
) STRICT"""

RECEIPT = """CREATE TABLE secure_ref (
    receipt_digest BLOB PRIMARY KEY NOT NULL CHECK(length(receipt_digest)=32),
    actor BLOB NOT NULL CHECK(length(actor)=32),
    child_id TEXT NOT NULL,
    generation INTEGER NOT NULL,
    UNIQUE(child_id,generation),
    FOREIGN KEY(child_id,generation) REFERENCES deletion_receipt(child_id,generation) ON DELETE CASCADE
) STRICT"""


def _profiles(db, fields):
    db.execute(CHILD)
    rows = db.execute("SELECT id,parent_id,display_alias,age_band,timezone FROM child")
    for child, parent, alias, band, zone in rows:
        db.execute("INSERT INTO secure_child VALUES (?,?,?,?,?)",
                   (child, parent, alias, fields.seal_band(child, band), zone))
    db.execute("DROP TABLE child")
    db.execute("ALTER TABLE secure_child RENAME TO child")


def _audits(db, fields):
    db.execute(AUDIT)
    rows = db.execute("""SELECT audit_id,actor,child_id,device_id,timestamp,source_ip,
                         old_values,new_values FROM audit_entry""")
    for ident, actor, child, device, stamp, ip, old, new in rows:
        sealed = fields.seal_actor(ident, child, device, stamp, actor)
        db.execute("INSERT INTO secure_audit VALUES (?,?,?,?,?,?,?,?)",
                   (ident, sealed, child, device, stamp, ip, old, new))
    db.execute("DROP TABLE audit_entry")
    db.execute("ALTER TABLE secure_audit RENAME TO audit_entry")
    db.execute(AUDIT_INDEX)


def _references(db, fields):
    db.execute(RECEIPT)
    rows = db.execute("SELECT receipt_digest,actor,child_id,generation FROM deletion_receipt_ref")
    for digest, actor, child, generation in rows:
        proof = fields.receipt_actor(digest, child, generation, actor)
        db.execute("INSERT INTO secure_ref VALUES (?,?,?,?)", (digest, proof, child, generation))
    db.execute("DROP TABLE deletion_receipt_ref")
    db.execute("ALTER TABLE secure_ref RENAME TO deletion_receipt_ref")


def _check_links(db):
    if db.execute("PRAGMA foreign_key_check").fetchone() is not None:
        raise sqlite3.IntegrityError("invalid reference in Lab schema")


def _check_table(db, chain, name, protected_sql=None):
    """Do not discard local changes or trust user_version on its own."""
    expected = protected_sql or next(statement for _, statements in chain for statement in statements
                                     if statement.startswith(f"CREATE TABLE {name} ("))
    table = db.execute("SELECT sql FROM sqlite_schema WHERE type='table' AND name=?", (name,)).fetchone()
    # SQLite quotes the table name after RENAME. Compare the complete body.
    if not table or table[0].partition("(")[2] != expected.partition("(")[2]:
        raise ValueError("unrecognized Lab table schema")
    extras = db.execute("""SELECT sql FROM sqlite_schema
        WHERE tbl_name=? AND type IN ('index','trigger') AND sql IS NOT NULL""", (name,)).fetchall()
    if extras != ([(AUDIT_INDEX,)] if name == "audit_entry" else []):
        raise ValueError("unrecognized Lab index or trigger schema")


def _check_schema(db, chain, protected, protected_refs):
    _check_table(db, chain, "child", CHILD if protected else None)
    _check_table(db, chain, "audit_entry", AUDIT if protected else None)
    if len(chain) == 8:
        _check_table(db, chain, "deletion_receipt_ref", RECEIPT if protected_refs else None)


def _upgrade(db, chain, fields):
    version = db.execute("PRAGMA user_version").fetchone()[0]
    level = LEGACY_LEVEL.get(version, version)
    target = len(chain)
    if target not in PROTECTED or not 0 <= level <= target:
        raise ValueError("unsupported schema version")
    if version == PROTECTED[target]:
        _check_schema(db, chain, True, True)
        return
    _check_links(db)
    for _, statements in chain[level:]:
        for statement in statements:
            db.execute(statement)
    _check_schema(db, chain, version in LEGACY_LEVEL, False)
    if version not in LEGACY_LEVEL:
        _profiles(db, fields)
        _audits(db, fields)
    if target == 8:
        _references(db, fields)
    _check_schema(db, chain, True, True)
    _check_links(db)
    db.execute(f"PRAGMA user_version={PROTECTED[target]}")



# Keep historical rows readable for audit/FK compatibility. They never become
# user accounts. Parent is the only account-table role; child-view uses its
# existing restricted child session, not a login in this table.
PARENT_ONLY = (
    """CREATE TRIGGER IF NOT EXISTS ogk_parent_only_insert BEFORE INSERT ON parent
       WHEN NEW.role IS NOT 'parent'
       BEGIN SELECT RAISE(ABORT,'unsupported application account role'); END""",
    """CREATE TRIGGER IF NOT EXISTS ogk_role_immutable BEFORE UPDATE OF role ON parent
       WHEN NEW.role IS NOT OLD.role
       BEGIN SELECT RAISE(ABORT,'application account role is immutable'); END""",
)

def migrate_private(db, chain, fields, backfill=None):
    """Rebuild referenced tables with SQLite FK checks bracketing the whole transaction."""
    if db.in_transaction or db.execute("PRAGMA foreign_keys").fetchone() != (1,):
        raise ValueError("idle connection with foreign keys required")
    if tuple(step for step, _ in chain) != tuple(range(1, len(chain) + 1)):
        raise ValueError("noncontiguous migrations")
    db.execute("PRAGMA secure_delete=ON")
    db.execute("PRAGMA foreign_keys=OFF")
    try:
        db.execute("BEGIN IMMEDIATE")
        _upgrade(db, chain, fields)
        db.execute(DEVICE_REGISTRATION)
        _check_table(db, chain, "device_registration", DEVICE_REGISTRATION)
        for statement in PARENT_ONLY:
            db.execute(statement)
        if backfill is not None:
            backfill(db)
            _check_links(db)
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.execute("PRAGMA foreign_keys=ON")
    if db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0]:
        raise RuntimeError("Lab checkpoint blocked. Close other database users and retry startup.")
