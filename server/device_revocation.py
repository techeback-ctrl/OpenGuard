"""M12. Stop one device's Server authority without erasing its history."""
import hmac
import sqlite3
import uuid
from contextlib import closing
from ipaddress import ip_address

from server.audit_store import append_audit
from server.commands import parent_identity
from server.db import connect
from shared.commands import valid_command_id
from shared.policy import canonical
from shared.policy_crypto import seal_json


def revocation_key(events):
    return hmac.digest(events.mac, b"OGK-REVOCATION-AUDIT-V1", "sha256")


def revocation_aad(ident, child, device, purpose):
    return canonical(["revocation", ident, child, device, purpose])


def stop_access(db, device, child, now):
    db.execute("UPDATE device SET status='revoked' WHERE device_id=? AND child_id=?", (device, child))
    db.execute("UPDATE device_credential SET revoked_at=? WHERE device_id=? AND revoked_at IS NULL",
               (now, device))
    db.execute("DELETE FROM device_access WHERE device_id=?", (device,))
    db.execute("DELETE FROM child_web_ticket WHERE device_id=?", (device,))
    db.execute("""UPDATE session SET revoked_at=? WHERE parent_id IS NULL
        AND child_id=? AND revoked_at IS NULL AND session_id_digest IN
        (SELECT session_digest FROM child_web_binding WHERE device_id=? AND child_id=?)""",
               (now, child, device, child))


class DeviceRevocation:
    def __init__(self, enrollment, events):
        self.enrollment = enrollment
        self.key = revocation_key(events)

    def revoke(self, session: str, device: str, source: str) -> int:
        if not valid_command_id(device):
            return 400
        try:
            source = str(ip_address(source))
        except ValueError:
            return 400
        try:
            with closing(connect(self.enrollment.path)) as db:
                db.execute("PRAGMA secure_delete=ON")
                db.execute("BEGIN IMMEDIATE")
                now = self.enrollment.clock()
                parent = parent_identity(db, session, now)
                row = db.execute("""SELECT d.child_id,d.status FROM device d
                    JOIN child c ON c.id=d.child_id
                    WHERE d.device_id=? AND c.parent_id=?""", (device, parent)).fetchone()
                if row is None:
                    return 403
                if row[1] == "revoked":
                    return 303
                stop_access(db, device, row[0], now)
                self._audit(db, parent, row[0], device, now, source)
                db.commit()
                return 303
        except (sqlite3.Error, ValueError, TypeError):
            return 503

    def _audit(self, db, parent, child, device, now, source):
        ident = "revocation:" + str(uuid.uuid4())
        values = (source, {"status": "active"}, {"status": "revoked"})
        sealed = tuple(seal_json(value, self.key, revocation_aad(ident, child, device, purpose))
                       for value, purpose in zip(values, ("ip", "old", "new")))
        append_audit(db, self.enrollment.fields, ident, parent, child, device, now, sealed)
