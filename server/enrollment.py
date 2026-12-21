"""Atomic, child-scoped enrollment for synthetic lab use."""
import hmac
import secrets
import uuid
from contextlib import closing

from server.crypto import PrivateFields
from server.db import connect
from server.device_names import clear_code
from server.device_auth import ACCESS_SECONDS, ACCESS_US, REFRESH_US, digest, now_us
from shared.pairing import ALPHABET, CODE_LENGTH, valid_pairing_code

BINDING_MIGRATION = (4, (
    """CREATE TABLE enrollment_binding (
        code_digest BLOB PRIMARY KEY REFERENCES enrollment(code_digest),
        child_id TEXT NOT NULL REFERENCES child(id),
        pending_consent BLOB CHECK(pending_consent IS NULL OR length(pending_consent)>=29),
        device_id TEXT REFERENCES device(device_id)
    ) STRICT""",
))
CODE_US = 600_000_000


class Enrollment:
    def __init__(self, path, key, cipher, clock=now_us):
        if not isinstance(key, bytes) or len(key) < 32 or cipher is None:
            raise ValueError("explicit enrollment keys required")
        self.path, self.key, self.cipher, self.clock = path, key, cipher, clock
        self.fields = PrivateFields(key)

    def keyed(self, purpose, value):
        return hmac.digest(self.key, purpose + b"\0" + value.encode(), "sha256")

    def csrf(self, session):
        return self.keyed(b"csrf", session).hex()

    def issue(self, session, csrf, child, consent, registration=None):
        if consent is not True or not isinstance(session, str) or not session or len(session) > 256:
            return None
        if not isinstance(csrf, str) or not csrf.isascii() or not hmac.compare_digest(self.csrf(session), csrf):
            return None
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            owner = db.execute("""SELECT p.id FROM session s JOIN parent p ON p.id=s.parent_id
                JOIN child c ON c.parent_id=p.id WHERE s.session_id_digest=?
                AND s.expires_at>? AND s.revoked_at IS NULL AND p.role='parent' AND c.id=?""",
                               (digest(session), now, child)).fetchone()
            if owner is None:
                return None
            if registration is not None:
                clear_code(db, owner[0], child, registration)
            code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))
            hashed = self.keyed(b"pairing", code)
            receipt = self.cipher.seal({"actor": owner[0], "target": child,
                                        "scope": "device_enrollment", "timestamp": now}, hashed)
            db.execute("INSERT INTO enrollment VALUES (?,?,?,NULL,NULL)",
                       (hashed, owner[0], now + CODE_US))
            db.execute("INSERT INTO enrollment_binding VALUES (?,?,?,NULL)",
                       (hashed, child, receipt))
            if registration is not None:
                db.execute("UPDATE device_registration SET code_digest=? WHERE registration_id=?",
                           (hashed, registration))
            db.commit()
            return {"pairing_code": code, "expires_at": now + CODE_US}

    def enroll(self, code, fingerprint):
        if not valid_pairing_code(code):
            return None
        if not isinstance(fingerprint, str) or len(fingerprint) != 64:
            return None
        if any(c not in "0123456789abcdef" for c in fingerprint):
            return None
        hashed = self.keyed(b"pairing", code)
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            row = db.execute("""SELECT b.child_id,b.pending_consent,e.parent_id,e.expires_at FROM enrollment e
                JOIN enrollment_binding b ON b.code_digest=e.code_digest
                JOIN child c ON c.id=b.child_id AND c.parent_id=e.parent_id
                JOIN parent p ON p.id=e.parent_id AND p.role='parent'
                WHERE e.code_digest=? AND e.consumed_at IS NULL AND e.expires_at>?""",
                             (hashed, now)).fetchone()
            if row is None or row[1] is None:
                return None
            return self._consume(db, hashed, row, fingerprint, now)

    def _consume(self, db, hashed, row, fingerprint, now):
        child, receipt, parent, expiry = row
        if not self._valid_consent(receipt, hashed, parent, child, now, expiry):
            return None
        reserved = db.execute("""SELECT registration_id FROM device_registration
            WHERE code_digest=? AND child_id=? AND device_id IS NULL""", (hashed, child)).fetchone()
        # Previously issued, unexpired codes predate named devices.
        device = reserved[0] if reserved else str(uuid.uuid4())
        access, refresh = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        fp = self.keyed(b"fingerprint", fingerprint)
        db.execute("INSERT INTO device VALUES (?,?,?,'active',NULL,0)", (device, child, fp))
        if reserved:
            db.execute("UPDATE device_registration SET device_id=?,code_digest=NULL WHERE code_digest=?",
                       (device, hashed))
        db.execute("INSERT INTO device_credential VALUES (?,?,?,NULL)",
                   (device, digest(refresh), now + REFRESH_US))
        db.execute("INSERT INTO device_access VALUES (?,?,?)",
                   (digest(access), device, now + ACCESS_US))
        db.execute("UPDATE enrollment SET consumed_at=?,consent_receipt=? WHERE code_digest=?",
                   (now, receipt, hashed))
        db.execute("UPDATE enrollment_binding SET pending_consent=NULL,device_id=? WHERE code_digest=?",
                   (device, hashed))
        if getattr(self, "policy_enrollment", None):
            self.policy_enrollment(db, parent, child, device, now)
        db.commit()
        return {"device_id": device, "child_id": child, "access_token": access,
                "refresh_token": refresh, "expires_in": ACCESS_SECONDS}

    def has_consent(self, db, device, child, now):
        """Caller authenticates the device or child first, within this transaction."""
        row = db.execute("""SELECT e.consent_receipt,e.code_digest,e.parent_id,
                                   e.consumed_at,e.expires_at
            FROM enrollment_binding b JOIN enrollment e ON e.code_digest=b.code_digest
            JOIN device d ON d.device_id=b.device_id AND d.child_id=b.child_id
            JOIN child c ON c.id=b.child_id AND c.parent_id=e.parent_id
            JOIN parent p ON p.id=c.parent_id AND p.role='parent'
            WHERE b.device_id=? AND b.child_id=? AND d.status='active'
              AND b.pending_consent IS NULL AND e.consumed_at<=?
              AND NOT EXISTS (SELECT 1 FROM enrollment_binding other
                  WHERE other.device_id=b.device_id AND other.code_digest<>b.code_digest)""",
                         (device, child, now)).fetchone()
        if row is None:
            return False
        receipt, hashed, parent, consumed, expiry = row
        return self._valid_consent(receipt, hashed, parent, child, consumed, expiry)

    def _valid_consent(self, receipt, hashed, parent, child, consumed, expiry):
        from cryptography.exceptions import InvalidTag

        try:
            context = self.cipher.open(receipt, hashed)
        except (InvalidTag, ValueError, TypeError, RecursionError):
            return False
        if not isinstance(context, dict) or set(context) != {"actor", "target", "scope", "timestamp"}:
            return False
        timestamp = context.get("timestamp")
        return (context.get("actor") == parent and context.get("target") == child
                and context.get("scope") == "device_enrollment"
                and type(timestamp) is int and 0 <= timestamp <= consumed < expiry
                and expiry == timestamp + CODE_US)
