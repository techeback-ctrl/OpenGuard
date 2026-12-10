"""Encrypted single-current-policy cache; monotonic revision across normal restart."""
import hmac
import sqlite3
from contextlib import closing

from shared.policy import canonical, valid_id, valid_key, verify_policy
from shared.policy_crypto import open_json, seal_json


class PolicyCache:
    def __init__(self, path, device_id, child_id, signing_key, storage_key):
        if not valid_id(device_id) or not valid_id(child_id):
            raise ValueError("explicit device and child scope required")
        if not valid_key(signing_key) or not valid_key(storage_key) or signing_key == storage_key:
            raise ValueError("distinct explicit policy and storage keys required")
        self.path, self.device, self.child = path, device_id, child_id
        self.signing_key, self.storage_key = signing_key, storage_key
        with closing(self._connect()) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS current_policy (
                slot INTEGER PRIMARY KEY CHECK(slot=1), version INTEGER NOT NULL CHECK(version>0),
                sealed BLOB NOT NULL CHECK(length(sealed)>=29)) STRICT""")

    def _connect(self):
        db = sqlite3.connect(self.path, isolation_level=None)
        try:
            if db.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
                raise RuntimeError("policy cache WAL required")
            return db
        except BaseException:
            db.close()
            raise

    def _aad(self, version):
        return b"OGK-CACHE-V1\0" + canonical([self.device, self.child, version])

    def _read(self, db):
        row = db.execute("SELECT version,sealed FROM current_policy WHERE slot=1").fetchone()
        if row is None:
            return None
        envelope = open_json(row[1], self.storage_key, self._aad(row[0]))
        value = verify_policy(envelope, self.signing_key, self.device, self.child)
        if value["version"] != row[0]:
            raise ValueError("cache revision mismatch")
        return envelope

    def current(self):
        with closing(self._connect()) as db:
            envelope = self._read(db)
            return None if envelope is None else verify_policy(envelope, self.signing_key, self.device, self.child)

    def accept(self, envelope):
        value = verify_policy(envelope, self.signing_key, self.device, self.child)
        version = value["version"]
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            old = self._read(db)
            if old is not None and version <= old["version"]:
                if version < old["version"]:
                    raise ValueError("policy rollback rejected")
                if not hmac.compare_digest(envelope["integrity_marker"], old["integrity_marker"]):
                    raise ValueError("conflicting same revision rejected")
                return False
            sealed = seal_json(envelope, self.storage_key, self._aad(version))
            db.execute("""INSERT INTO current_policy VALUES (1,?,?)
                       ON CONFLICT(slot) DO UPDATE SET version=excluded.version,sealed=excluded.sealed""",
                       (version, sealed))
            db.commit()
            return True
