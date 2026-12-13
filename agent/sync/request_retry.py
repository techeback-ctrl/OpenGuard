"""One encrypted in-flight child request. Never grant time or replay it here."""
from contextlib import closing

from agent.storage.database import require_tables
from shared.commands import timestamp
from shared.events import RETENTION_US
from shared.policy_crypto import open_json, seal_json
from shared.requests import CREATE_FIELDS, valid_create

INPUT_FIELDS = CREATE_FIELDS - {"device_id"}


class RequestRetry:
    def __init__(self, box):
        self.box = box
        self.aad = box._aad("pending_request")

    def initialize(self, db):
        """Run inside the transaction that validates the existing activity store."""
        version, = db.execute("PRAGMA user_version").fetchone()
        if version == 0:
            if db.execute("SELECT 1 FROM sqlite_schema WHERE name='pending_request'").fetchone():
                raise ValueError("inconsistent request storage version")
            db.execute("""CREATE TABLE pending_request (
                slot INTEGER PRIMARY KEY CHECK(slot=1), sealed BLOB NOT NULL) STRICT""")
            db.execute("INSERT INTO pending_request VALUES (1,?)", (seal_json(None, self.box.key, self.aad),))
            db.execute("PRAGMA user_version=1")
        elif version != 1:
            raise ValueError("unknown outbox version")
        require_tables(db, "pending_request")
        if self._read(db) is not None and self.box._state(db) is None:
            raise ValueError("request without synchronization state")

    def _valid(self, data):
        return (isinstance(data, dict) and set(data) == INPUT_FIELDS
                and valid_create({**data, "device_id": self.box.device}, self.box.domains))

    def _read(self, db):
        row = db.execute("SELECT sealed FROM pending_request WHERE slot=1").fetchone()
        if row is None:
            raise ValueError("missing request state")
        record = open_json(row[0], self.box.key, self.aad)
        if record is not None and (not isinstance(record, list) or len(record) != 2
                                   or not timestamp(record[0]) or not self._valid(record[1])):
            raise ValueError("invalid request state")
        return record

    def _write(self, db, record):
        sealed = seal_json(record, self.box.key, self.aad)
        if db.execute("UPDATE pending_request SET sealed=? WHERE slot=1", (sealed,)).rowcount != 1:
            raise ValueError("request state update failed")

    def prune(self, db, now):
        record = self._read(db)
        if record is not None and record[0] <= now - RETENTION_US:
            self._write(db, None)
            return None
        return record

    def _change(self, operation, server_time=None):
        box = self.box
        with box._time_lock, closing(box._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            state, now = box._state(db), box._estimated_now()
            if state is None or not timestamp(now):
                raise ValueError("trusted time unavailable")
            if server_time is not None:
                if not timestamp(server_time) or server_time < state["server_time_utc"]:
                    raise ValueError("request time regressed")
                now = max(now, server_time)
            floor = box._floor(db, now)
            current = self.prune(db, floor)
            if current is not None and current[0] > now:
                raise ValueError("request creation time not yet verified")
            result = operation(db, current, now)
            db.commit()
            return result

    def stage(self, value):
        if not self._valid(value):
            raise ValueError("invalid request")

        def insert(db, current, now):
            if current is not None:
                return False
            self._write(db, [now, value])
            return True
        return self._change(insert)

    def resolve(self, rows, server_time, expected_id=None):
        """Only use rows already authenticated and validated for this device and child."""
        def compare(db, current, now):
            if current is None:
                return None, None
            original = current[1]
            if expected_id is not None and original["request_id"] != expected_id:
                return None, None
            matches = [row for row in rows if row["request_id"] == original["request_id"]]
            if not matches:
                return original, None
            if len(matches) != 1 or any(matches[0][k] != original[k] for k in INPUT_FIELDS):
                raise ValueError("ambiguous request confirmation")
            self._write(db, None)
            return None, matches[0]
        return self._change(compare, server_time)

    def finish(self, original, *, requested_at=None):
        def clear(db, current, now):
            if current is None or current[1] != original:
                raise ValueError("request changed during delivery")
            if requested_at is not None and requested_at <= self.box._floor(db, now) - RETENTION_US:
                raise ValueError("expired request receipt")
            self._write(db, None)
        self._change(clear)
