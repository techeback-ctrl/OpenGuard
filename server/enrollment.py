"""Atomic, child-scoped enrollment for synthetic lab use."""
import hmac
import secrets
import uuid
from contextlib import closing

from server.crypto import PrivateFields
from server.db import connect
from server.device_auth import digest, now_us

BINDING_MIGRATION = (4, (
    """CREATE TABLE enrollment_binding (
        code_digest BLOB PRIMARY KEY REFERENCES enrollment(code_digest),
        child_id TEXT NOT NULL REFERENCES child(id),
        pending_consent BLOB CHECK(pending_consent IS NULL OR length(pending_consent)>=29),
        device_id TEXT REFERENCES device(device_id)
    ) STRICT""",
))
ACCESS_US = 900_000_000
REFRESH_US = 30 * 86400 * 1_000_000
CODE_US = 600_000_000
ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"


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

    def issue(self, session, csrf, child, consent):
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
            code = "".join(secrets.choice(ALPHABET) for _ in range(8))
            hashed = self.keyed(b"pairing", code)
            receipt = self.cipher.seal({"actor": owner[0], "target": child,
                                        "scope": "device_enrollment", "timestamp": now}, hashed)
            db.execute("INSERT INTO enrollment VALUES (?,?,?,NULL,NULL)",
                       (hashed, owner[0], now + CODE_US))
            db.execute("INSERT INTO enrollment_binding VALUES (?,?,?,NULL)",
                       (hashed, child, receipt))
            db.commit()
            return {"pairing_code": code, "expires_at": now + CODE_US}

    def enroll(self, code, fingerprint):
        if not isinstance(code, str) or len(code) != 8 or any(c not in ALPHABET for c in code):
            return None
        if not isinstance(fingerprint, str) or len(fingerprint) != 64:
            return None
        if any(c not in "0123456789abcdef" for c in fingerprint):
            return None
        hashed = self.keyed(b"pairing", code)
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            row = db.execute("""SELECT b.child_id,b.pending_consent,e.parent_id FROM enrollment e
                JOIN enrollment_binding b ON b.code_digest=e.code_digest
                JOIN child c ON c.id=b.child_id AND c.parent_id=e.parent_id
                JOIN parent p ON p.id=e.parent_id AND p.role='parent'
                WHERE e.code_digest=? AND e.consumed_at IS NULL AND e.expires_at>?""",
                             (hashed, now)).fetchone()
            if row is None or row[1] is None:
                return None
            return self._consume(db, hashed, row, fingerprint, now)

    def _consume(self, db, hashed, row, fingerprint, now):
        child, receipt, parent = row
        if not self._valid_consent(receipt, hashed, parent, child, now):
            return None
        device = str(uuid.uuid4())
        access, refresh = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        fp = self.keyed(b"fingerprint", fingerprint)
        db.execute("INSERT INTO device VALUES (?,?,?,'active',NULL,0)", (device, child, fp))
        db.execute("INSERT INTO device_credential VALUES (?,?,?,NULL)",
                   (device, digest(refresh), now + REFRESH_US))
        db.execute("INSERT INTO device_access VALUES (?,?,?)",
                   (digest(access), device, now + ACCESS_US))
        db.execute("UPDATE enrollment SET consumed_at=?,consent_receipt=? WHERE code_digest=?",
                   (now, receipt, hashed))
        db.execute("UPDATE enrollment_binding SET pending_consent=NULL,device_id=? WHERE code_digest=?",
                   (device, hashed))
        db.commit()
        return {"device_id": device, "child_id": child, "access_token": access,
                "refresh_token": refresh, "expires_in": 900}

    def _valid_consent(self, receipt, hashed, parent, child, now):
        from cryptography.exceptions import InvalidTag

        try:
            context = self.cipher.open(receipt, hashed)
        except (InvalidTag, ValueError, TypeError, UnicodeError):
            return False
        if not isinstance(context, dict):
            return False
        timestamp = context.get("timestamp")
        return (context.get("actor") == parent and context.get("target") == child
                and context.get("scope") == "device_enrollment"
                and type(timestamp) is int and 0 <= now - timestamp < CODE_US)
