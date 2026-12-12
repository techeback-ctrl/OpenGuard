"""SQLite-backed opaque access credentials; no plaintext token persistence."""
import hashlib
import secrets
import time
from contextlib import closing

from server.db import connect

ACCESS_SECONDS = 15 * 60
ACCESS_US = ACCESS_SECONDS * 1_000_000
REFRESH_US = 30 * 86400 * 1_000_000


def digest(token):
    return hashlib.sha256(token.encode("utf-8")).digest()


def now_us():
    return time.time_ns() // 1000


def lookup_device(db, token, now):
    """Resolve credentials and scope in the caller's current transaction."""
    if not isinstance(token, str) or not token or len(token) > 256 or not token.isascii():
        return None
    return db.execute(
        """SELECT d.device_id,d.child_id,d.policy_version,d.last_seen FROM device_access a
        JOIN device d ON d.device_id=a.device_id
        JOIN device_credential c ON c.device_id=d.device_id
        WHERE a.digest=? AND a.expiry>? AND c.expiry>?
        AND c.revoked_at IS NULL AND d.status='active'""",
        (digest(token), now, now)).fetchone()


def consented_device(db, token, now, consent):
    """Authorize ongoing management in the caller's transaction."""
    if not db.in_transaction:
        raise ValueError("device authorization requires a transaction")
    row = lookup_device(db, token, now)
    if row is None or consent is None or not consent(db, row[0], row[1], now):
        return None
    return row


def managed_target(db, parent, device, now, consent):
    """Resolve an owned, enrolled target before a parent can change its state."""
    if not db.in_transaction:
        raise ValueError("target authorization requires a transaction")
    row = db.execute("""SELECT d.child_id,d.policy_version FROM device d
        JOIN child c ON c.id=d.child_id
        JOIN device_credential k ON k.device_id=d.device_id
        WHERE d.device_id=? AND c.parent_id=? AND d.status='active'
        AND k.revoked_at IS NULL AND k.expiry>?""", (device, parent, now)).fetchone()
    if row is None or consent is None or not consent(db, device, row[0], now):
        return None
    return row


class DeviceAuth:
    def __init__(self, path, clock=now_us, *, consent=None):
        self.path = path
        self.clock = clock
        self.consent = consent

    def lookup(self, token):
        with closing(connect(self.path)) as db:
            db.execute("BEGIN")
            row = consented_device(db, token, self.clock(), self.consent)
            return (row[0], row[2]) if row else None

    def refresh(self, token, expected_device=None):
        if not token or len(token) > 256:
            return None
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            row = db.execute(
                """SELECT c.device_id,d.child_id FROM device_credential c JOIN device d
                ON d.device_id=c.device_id WHERE c.refresh_digest=?
                AND c.expiry>? AND c.revoked_at IS NULL AND d.status='active'""",
                (digest(token), now)).fetchone()
            if (row is None or (expected_device is not None and row[0] != expected_device)
                    or self.consent is None or not self.consent(db, row[0], row[1], now)):
                db.rollback()
                return None
            device = row[0]
            access, refresh = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
            db.execute("UPDATE device_credential SET refresh_digest=?,expiry=? WHERE device_id=?",
                       (digest(refresh), now + REFRESH_US, device))
            db.execute("DELETE FROM device_access WHERE device_id=?", (device,))
            db.execute("INSERT INTO device_access VALUES (?,?,?)",
                       (digest(access), device, now + ACCESS_US))
            db.commit()
            return {"device_id": device, "access_token": access, "refresh_token": refresh,
                    "expires_in": ACCESS_SECONDS}
