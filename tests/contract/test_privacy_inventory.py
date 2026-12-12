"""T076 / AC-030: compare SQLite as opened by the Server with PRIVACY.md."""
from contextlib import closing
from pathlib import Path

import pytest

from server.app import create_app
from server.consent_crypto import ConsentCipher
from server.db import connect


PRIVACY = Path(__file__).resolve().parents[2] / "PRIVACY.md"
FORBIDDEN = {"full_url", "window_title", "keystrokes", "screenshot", "clipboard",
             "raw_token", "password", "enrolled_at", "allocation_id", "allocated_sec",
             "allocation_expires_at"}
ACTIVITY = {"ts", "device_id", "child_id", "type", "subject", "duration_sec", "policy_id"}


def cells(line):
    return [item.strip().strip("`") for item in line.strip("|").split("|")]


def server_fields(document):
    fields = {}
    for line in document.splitlines():
        if not line.startswith("| `SERVER."):
            continue
        key, name, purpose, protection, access, lifecycle, classification = cells(line)
        assert key.endswith("." + name) and key not in fields, key
        assert all((purpose, protection, access, lifecycle)), key
        assert classification in {"K", "C", "M"}, key
        fields[key] = classification
    assert fields, "canonical Server field inventory is empty"
    return fields


def column_map(spec, entity, fields, covered):
    result = {}
    for item in spec.split(", "):
        physical, _, alias = item.strip("`").partition(" → ")
        name, kind = physical.split()
        assert name not in result and name.casefold() not in FORBIDDEN, name
        assert kind in {"TEXT", "INTEGER", "BLOB"}, name
        if alias != "metadata":
            key = f"SERVER.{entity}.{alias or name}"
            assert key in fields, f"unknown logical field {key}"
            covered.add(key)
        result[name] = kind
    return result


def server_mapping(document, version):
    fields = server_fields(document)
    section = document.partition("### Server SQLite columns in the Lab\n")[2]
    covered, tables = set(), {}
    for line in section.split("\n##", 1)[0].splitlines():
        if not line.startswith("| ") or not line[2:3].isdigit():
            continue
        since, table, entity, columns, purpose, access, lifecycle = cells(line)
        assert 1 <= int(since) <= 8 and table not in tables, table
        assert all((purpose, access, lifecycle)), f"incomplete inventory for {table}"
        assert any(key.startswith(f"SERVER.{entity}.") for key in fields), entity
        tables[table] = int(since), column_map(columns, entity, fields, covered)
    assert tables, "missing Server SQLite inventory"
    required = {key for key, kind in fields.items() if kind in {"K", "M"}}
    assert not required - covered, f"unmapped logical fields: {sorted(required - covered)}"
    assert set(tables["activity_event"][1]) == ACTIVITY, "ActivityEvent must have exactly seven fields"
    return {name: columns for name, (since, columns) in tables.items() if since <= version}


def sqlite_columns(db):
    tables = {}
    for schema, name, kind, _, _, strict in db.execute("PRAGMA table_list"):
        if name.startswith("sqlite_"):
            continue
        assert (schema, kind, strict) == ("main", "table", 1), name
        columns = db.execute("SELECT name, type, hidden FROM pragma_table_xinfo(?)", (name,))
        tables[name] = {}
        for column, sql_type, hidden in columns:
            assert not hidden, f"hidden or generated column {name}.{column}"
            tables[name][column] = sql_type
    return tables


def check_inventory(db, version):
    # Table introduction levels stay 1–8. Protected enrollment/auth/activity are 9–11.
    protected_version = {6: 9, 7: 10, 8: 11}[version]
    assert db.execute("PRAGMA user_version").fetchone() == (protected_version,)
    actual = sqlite_columns(db)
    expected = server_mapping(PRIVACY.read_text(encoding="utf-8"), version)
    assert expected.keys() == actual.keys(), "SQLite tables differ from PRIVACY.md"
    for table, columns in actual.items():
        assert expected[table] == columns, f"SQLite columns differ for {table}"


def configure(path, version):
    options = {}
    if version >= 7:
        options["parent_auth_key"] = b"a" * 32
    if version >= 8:
        options.update(policy_keys=lambda _: b"p" * 32, policy_storage_key=b"s" * 32,
                       command_storage_key=b"m" * 32, event_storage_key=b"v" * 32,
                       event_domains=("school.test",))
    create_app(db_path=path, enrollment_key=b"k" * 32,
               consent_cipher=ConsentCipher(b"c" * 32), **options)


@pytest.mark.parametrize("versions", [(6, 7, 8), (6, 8), (7, 8), (8, 8)])
def test_server_inventory_fresh_upgrade_and_reopen(tmp_path, versions):
    path = tmp_path / "server.db"
    for version in versions:
        configure(path, version)
        with closing(connect(path)) as db:
            check_inventory(db, version)
            assert db.execute("PRAGMA foreign_key_check").fetchall() == []


@pytest.mark.parametrize(("sql", "reason"), [
    ("ALTER TABLE child ADD COLUMN window_title TEXT", "columns differ for child"),
    ("ALTER TABLE activity_event ADD COLUMN full_url TEXT", "columns differ for activity_event"),
    ("ALTER TABLE device ADD COLUMN shadow TEXT AS (device_id)", "generated column"),
    ("CREATE TABLE unlisted (value TEXT) STRICT", "tables differ"),
    ("DROP TABLE child_web_ticket", "tables differ"),
])
def test_unlisted_storage_or_missing_table_fails(tmp_path, sql, reason):
    path = tmp_path / "mutated.db"
    configure(path, 8)
    with closing(connect(path)) as db:
        check_inventory(db, 8)
        db.execute(sql)
        with pytest.raises(AssertionError, match=reason):
            check_inventory(db, 8)


@pytest.mark.parametrize("index", [2, 3, 4, 5])
def test_logical_purpose_protection_access_and_lifecycle_required(index):
    text = PRIVACY.read_text(encoding="utf-8")
    row = next(line for line in text.splitlines() if line.startswith("| `SERVER.ActivityEvent.subject`"))
    parts = row.split("|")
    parts[index + 1] = " "
    with pytest.raises(AssertionError, match="SERVER.ActivityEvent.subject"):
        server_mapping(text.replace(row, "|".join(parts)), 8)


@pytest.mark.parametrize(("before", "after", "reason"), [
    ("subject BLOB", "subject BLOB → metadata", "unmapped logical fields"),
    ("subject BLOB", "subject BLOB → unknown", "unknown logical field"),
    ("subject BLOB", "full_url TEXT → subject", "full_url"),
    ("subject BLOB", "subject BLOB`, `extra TEXT → metadata", "ActivityEvent"),
])
def test_invalid_logical_mapping_cannot_authorize_activity_fields(before, after, reason):
    text = PRIVACY.read_text(encoding="utf-8")
    row = next(line for line in text.splitlines() if line.startswith("| 1 | `activity_event`"))
    with pytest.raises(AssertionError, match=reason):
        server_mapping(text.replace(row, row.replace(before, after)), 8)


def test_missing_physical_inventory_cannot_pass():
    text = PRIVACY.read_text(encoding="utf-8")
    with pytest.raises(AssertionError, match="missing Server SQLite inventory"):
        server_mapping(text.partition("### Server SQLite columns in the Lab")[0], 8)
