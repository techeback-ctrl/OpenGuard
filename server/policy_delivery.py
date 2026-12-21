"""One current delivery receipt per device. No policy body or heartbeat history."""
from contextlib import closing

from server.db import connect
from server.device_auth import consented_device
from server.devices import presence
from server.retention import purge_policy_delivery
from shared.commands import RETENTION_US


TABLE = """CREATE TABLE IF NOT EXISTS policy_delivery (
    device_id TEXT PRIMARY KEY REFERENCES device(device_id) ON DELETE CASCADE,
    version INTEGER NOT NULL CHECK(version > 0),
    published_us INTEGER,
    result TEXT NOT NULL CHECK(result IN ('pending','failed','applied')),
    received_us INTEGER,
    FOREIGN KEY(device_id,version) REFERENCES policy_version(device_id,version) ON DELETE CASCADE
) STRICT"""


class PolicyDelivery:
    def __init__(self, editor):
        self.editor = editor
        self.path = editor.policies.path
        self.clock = editor.policies.clock
        with closing(connect(self.path)) as db:
            db.execute(TABLE)
            db.execute("""CREATE TRIGGER IF NOT EXISTS clear_policy_delivery
                AFTER UPDATE OF status,policy_version ON device
                WHEN NEW.status != 'active' OR NEW.policy_version != OLD.policy_version
                BEGIN DELETE FROM policy_delivery WHERE device_id=OLD.device_id; END""")

    def cleanup(self, *, now):
        """Policy-only servers do not have a command or event cleanup worker."""
        with closing(connect(self.path)) as db:
            db.execute("PRAGMA secure_delete=ON")
            db.execute("BEGIN IMMEDIATE")
            purge_policy_delivery(db, now)
            db.commit()

    def published(self, db, device, version, now):
        db.execute("""INSERT INTO policy_delivery(device_id,version,published_us,result)
                      VALUES (?,?,?,'pending')""", (device, version, now))

    def identity(self, token):
        with closing(connect(self.path)) as db:
            db.execute("BEGIN")
            row = consented_device(db, token, self.clock(), self.editor.enrollment.has_consent)
            return row[:3] if row else None

    def record(self, token, scope, version, result):
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            row = consented_device(db, token, now, self.editor.enrollment.has_consent)
            if not row or row[:2] != scope:
                return "denied"
            if row[2] != version:
                return "superseded"
            if result != "pending":
                db.execute("""INSERT INTO policy_delivery(device_id, version, result, received_us)
                    VALUES (?,?,?,?) ON CONFLICT(device_id) DO UPDATE SET
                    result=excluded.result,received_us=excluded.received_us
                    WHERE policy_delivery.version=excluded.version
                      AND policy_delivery.result!='applied' AND policy_delivery.result!=excluded.result""",
                           (scope[0], version, result, now))
            db.commit()
            return "confirmed"

    def status(self, session, device):
        with closing(connect(self.path)) as db:
            db.execute("BEGIN")
            now = self.clock()
            identity = self.editor._authorize(db, session, device, now)
            if not identity:
                return 403, None
            _, child, version = identity
            last, published, result, received = db.execute("""
                SELECT d.last_seen,r.published_us,r.result,r.received_us FROM device d
                LEFT JOIN policy_delivery r ON d.device_id=r.device_id AND d.policy_version=r.version
                WHERE d.device_id=? AND d.child_id=?""", (device, child)).fetchone()
        state = "offline" if presence(last, now) == "offline" else "pending"
        if received is not None and 0 <= now - received < RETENTION_US:
            state = result
        applied = received if state == "applied" else None
        delay = None
        if applied is not None and published is not None and now-RETENTION_US < published <= applied:
            delay = (applied-published)//1000
        return 200, {"version": version, "state": state, "ack_ms": applied//1000 if applied else None,
                     "delay_ms": delay}
