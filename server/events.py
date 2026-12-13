"""Authenticated event ingest. Retry receipts and activity rows commit together."""
import hmac
from contextlib import closing

from server.db import connect
from server.device_auth import consented_device, now_us
from server.retention import (deletion_state, erase_child_activity, pending_for_device,
                              purge_command_history, purge_ended_consent)
from shared.commands import timestamp
from shared.events import (RETENTION_US, domain_allowlist, event_eligible,
                           receipt_for, validate_batch)
from shared.policy import canonical, valid_key
from shared.policy_crypto import open_json, seal_json
from server.request_activity import TYPES as SERVER_EVENT_TYPES
from server.deletion_refs import purge_receipts
from server.child_web_state import cleanup_web


def subject_aad(event):
    return b"OGK-EVENT-SUBJECT-V1\0" + canonical(
        {k: v for k, v in event.items() if k != "subject"})


def purge_expired(db, now):
    """Called in a transaction; also suitable for an explicit scheduled cleanup."""
    purge_command_history(db, now)
    db.execute("DELETE FROM activity_event WHERE ts<=?", (now-RETENTION_US,))
    db.execute("DELETE FROM child_request WHERE requested_at<=?",(now-RETENTION_US,))
    db.execute("DELETE FROM audit_entry WHERE timestamp<=?",(now-RETENTION_US,))
    purge_receipts(db,now)
    cleanup_web(db,now)
    db.execute("DELETE FROM event_key_receipt WHERE expires_at<=?", (now,))
    db.execute("""DELETE FROM event_batch_receipt WHERE EXISTS (
        SELECT 1 FROM event_batch_detail d WHERE d.device_id=event_batch_receipt.device_id
        AND d.idempotency_key_digest=event_batch_receipt.idempotency_key_digest
        AND d.expires_at<=?)""", (now,))


class Events:
    def __init__(self, path, storage_key, domains, clock=now_us, *, consent=None):
        if not valid_key(storage_key):
            raise ValueError("explicit event storage key required")
        self.path, self.clock = path, clock
        self.consent = consent
        self.key = hmac.digest(storage_key, b"OGK-EVENT-ENCRYPTION-V1", "sha256")
        self.mac = hmac.digest(storage_key, b"OGK-EVENT-RECEIPT-V1", "sha256")
        self.domains = domain_allowlist(domains)

    def _digest(self, purpose, data):
        return hmac.digest(self.mac, purpose+b"\0"+canonical(data), "sha256")

    def can_write_activity(self, db, device, child, now, cutoff):
        """After authorization, verify one retained event before using keyed retry IDs."""
        if not db.in_transaction:
            raise ValueError("transactional event write required")
        lower = max(now - RETENTION_US, cutoff if cutoff is not None else -1)
        row = db.execute("""SELECT ts,device_id,child_id,type,subject,duration_sec,policy_id
            FROM activity_event WHERE device_id=? AND child_id=? AND ts>? AND ts<=?
            ORDER BY ts DESC,rowid DESC LIMIT 1""", (device, child, lower, now)).fetchone()
        if row is None:
            # No proof is expected for an empty scope. Orphaned live receipts are not empty.
            return db.execute("""SELECT 1 FROM event_key_receipt
                WHERE device_id=? AND expires_at>? LIMIT 1""", (device, now)).fetchone() is None
        event = dict(zip(("ts", "device_id", "child_id", "type", "subject", "duration_sec", "policy_id"), row))
        if event["subject"] is not None:
            try:
                open_json(event["subject"], self.key, subject_aad(event))
            except ValueError:
                return False
            return True
        # A null subject is only valid for instantaneous events (start == ts).
        digest = self._digest(b"event-payload", [event, event["ts"]])
        return db.execute("""SELECT 1 FROM event_key_receipt
            WHERE device_id=? AND expires_at=? AND payload_digest=? LIMIT 1""",
            (device, event["ts"] + RETENTION_US, digest)).fetchone() is not None

    def _connect(self):
        db = connect(self.path)
        try:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA secure_delete=ON")
            return db
        except BaseException:
            db.close()
            raise

    def device_identity(self, db, token, now):
        """Check both access and enrollment in the caller's current transaction."""
        return consented_device(db, token, now, self.consent)

    def state(self, token):
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            row = self.device_identity(db, token, now)
            if row is None:
                return 401, None
            device, child = row[:2]
            gen, cutoff = deletion_state(db, child)
            if cutoff is not None and cutoff > now:
                return 503, None
            purge_expired(db, now)
            db.commit()
            return 200, {"device_id": device, "child_id": child, "server_time_utc": now,
                         "current_generation": gen, "deleted_through": cutoff}

    def ingest(self, token, batch):
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            identity = self.device_identity(db, token, now)
            if identity is None:
                return 401, None
            device, child = identity[:2]
            try:
                checked = validate_batch(batch, self.domains, device, child)
            except ValueError:
                return 400, None
            if any(e["type"] in SERVER_EVENT_TYPES for _,_,e in checked):
                return 403,None
            gen, cutoff = deletion_state(db, child)
            if cutoff is not None and cutoff > now:
                return 503, None
            if batch["deletion_generation"] != gen or pending_for_device(db, child, device, gen):
                return 409, None
            if any(not event_eligible(e, start, now, cutoff) for _, start, e in checked):
                return 422, None
            if not self.can_write_activity(db, device, child, now, cutoff):
                return 503, None
            purge_expired(db, now)
            return self._ingest(db, device, batch, checked)

    def _ingest(self, db, device, batch, checked):
        bid = self._digest(b"batch-id", [device, batch["idempotency_key"]])
        fingerprint = self._digest(b"batch-payload", batch)
        old = db.execute("""SELECT payload_digest,accepted_count FROM event_batch_detail
                           WHERE device_id=? AND idempotency_key_digest=?""", (device, bid)).fetchone()
        if old is not None:
            if not hmac.compare_digest(old[0], fingerprint) or old[1] != len(checked):
                return 409, None
            db.commit()
            return 200, receipt_for(batch)
        # Old-schema receipts cannot be assumed to prove the current payload.
        if db.execute("SELECT 1 FROM event_batch_receipt WHERE device_id=? AND idempotency_key_digest=?",
                      (device, bid)).fetchone():
            return 409, None
        for event_key, start, event in checked:
            result = self._insert_event(db, event_key, start, event)
            if result != 200:
                return result, None
        db.execute("INSERT INTO event_batch_receipt VALUES (?,?,?,'accepted')",
                   (device, bid, batch["deletion_generation"]))
        db.execute("INSERT INTO event_batch_detail VALUES (?,?,?,?,?)",
                   (device, bid, fingerprint, len(checked),
                    min(e["ts"] for _, _, e in checked)+RETENTION_US))
        db.commit()
        return 200, receipt_for(batch)

    def _insert_event(self, db, event_key, start, event):
        device, child = event["device_id"], event["child_id"]
        key = self._digest(b"event-id", [device, event_key])
        fingerprint = self._digest(b"event-payload", [event, start])
        old = db.execute("SELECT payload_digest FROM event_key_receipt WHERE device_id=? AND event_key_digest=?",
                         (device, key)).fetchone()
        if old is not None:
            return 200 if hmac.compare_digest(old[0], fingerprint) else 409
        policy = db.execute("SELECT 1 FROM policy_version WHERE policy_id=? AND device_id=? AND child_id=?",
                            (event["policy_id"], device, child)).fetchone()
        if policy is None:
            return 403
        subject = event["subject"]
        sealed = None if subject is None else seal_json(subject, self.key, subject_aad(event))
        db.execute("INSERT INTO activity_event VALUES (?,?,?,?,?,?,?)",
                   (event["ts"], device, child, event["type"], sealed,
                    event["duration_sec"], event["policy_id"]))
        db.execute("INSERT INTO event_key_receipt VALUES (?,?,?,?)",
                   (device, key, fingerprint, event["ts"]+RETENTION_US))
        return 200

    def cleanup(self, *, now=None):
        now = self.clock() if now is None else now
        if not timestamp(now):
            raise ValueError("invalid retention time")
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            purge_ended_consent(db, now)
            purge_expired(db, now)
            db.commit()

    def advance_deletion(self, child):
        """Internal synthetic fixture only; NOT a parent delete API or device ACK."""
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            generation = erase_child_activity(db, child, now)
            db.commit()
            return generation, now
