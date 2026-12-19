"""Publish only from the private server operator boundary, never parent HTTP."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import uuid

from server.db import connect
from shared.nt6 import catalog, validate_catalog
from shared.policy import canonical

TABLE = """CREATE TABLE IF NOT EXISTS nt6_catalog_revision (
    version INTEGER PRIMARY KEY NOT NULL CHECK(version>0),
    published_at INTEGER NOT NULL CHECK(published_at>=0),
    body TEXT NOT NULL CHECK(json_valid(body)),
    CHECK(COALESCE(json_extract(body,'$.version')=version,0))
) STRICT"""


class CatalogConflict(ValueError):
    """Concurrent or duplicate publication."""


def latest_catalog(db):
    exists = db.execute("SELECT 1 FROM sqlite_schema WHERE type='table' AND name='nt6_catalog_revision'").fetchone()
    if not exists:
        return None
    row = db.execute("SELECT body FROM nt6_catalog_revision ORDER BY version DESC LIMIT 1").fetchone()
    return validate_catalog(json.loads(row[0])) if row else None


def republish(db, policies, value):
    devices = db.execute("""SELECT device_id,child_id,policy_version FROM device
                         WHERE status='active' AND policy_version>0 ORDER BY device_id""").fetchall()
    count = 0
    now = policies.clock()
    for device, child, revision in devices:
        if policies.consent is None or not policies.consent(db, device, child, now):
            continue
        old = policies.read_revision(db, device, child, revision)
        new = {k: v for k, v in old.items() if k != "integrity_marker"}
        new.update(policy_id=str(uuid.uuid4()), version=revision + 1,
                   safety_constraints={"nt6_required": True, "nt6_catalog": value})
        policies.store_revision(db, new)
        count += 1
    return count


def publish_catalog(policies, expected_version, hosts):
    if type(expected_version) is not int or expected_version < 0:
        raise ValueError("invalid expected catalog version")
    value = catalog(expected_version + 1, hosts)
    with closing(connect(policies.path)) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(TABLE)
        old = latest_catalog(db)
        if expected_version != (old["version"] if old else 0):
            raise CatalogConflict("stale catalog version")
        if old and old["entries"] == value["entries"]:
            raise CatalogConflict("no catalog change")
        db.execute("INSERT INTO nt6_catalog_revision VALUES (?,?,?)",
                   (value["version"], policies.clock(), canonical(value).decode("ascii")))
        affected = republish(db, policies, value)
        db.commit()
    return value["version"], affected


def main():
    from server.consent_crypto import ConsentCipher
    from server.enrollment import Enrollment
    from server.policy import Policies
    from server.runtime import check_database, read_keys, policy_key
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--expected-version", required=True, type=int)
    parser.add_argument("--host", required=True, action="append")
    args = parser.parse_args()
    try:
        check_database(args.db, False)
        keys = read_keys(os.environ)
        enrollment = Enrollment(args.db, keys["ENROLLMENT"], ConsentCipher(keys["CONSENT"]))
        policies = Policies(args.db, lambda device: policy_key(keys["POLICY_SIGNING"], device),
                            keys["POLICY_STORAGE"], consent=enrollment.has_consent)
        revision, count = publish_catalog(policies, args.expected_version, args.host)
    except (ValueError, OSError, sqlite3.Error, RuntimeError, KeyError):
        raise SystemExit("NT6 publication refused; no changes committed.") from None
    print(f"NT6 revision {revision} published; {count} device policies updated.")


if __name__ == "__main__":
    main()
