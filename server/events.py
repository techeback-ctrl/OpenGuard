"""Authenticated event ingest. Retry receipts and activity rows commit together."""
import hmac
from contextlib import closing

from server.db import connect
from server.device_auth import lookup_device, now_us
from shared.events import (RETENTION_US, domain_allowlist, event_eligible,
                           receipt_for, validate_batch)
from shared.policy import canonical, valid_key
from shared.policy_crypto import seal_json


def deletion_state(db, child):
    row = db.execute("SELECT current_generation,deleted_through FROM deletion_state WHERE child_id=?",
                     (child,)).fetchone()
    return row if row is not None else (0, None)


def subject_aad(event):
    return b"OGK-EVENT-SUBJECT-V1\0" + canonical(
        {k: v for k, v in event.items() if k != "subject"})


def purge_expired(db, now):
    """Called in a transaction; also suitable for an explicit scheduled cleanup."""
    db.execute("DELETE FROM activity_event WHERE ts<=?", (now-RETENTION_US,))
    db.execute("DELETE FROM event_key_receipt WHERE expires_at<=?", (now,))
    db.execute("""DELETE FROM event_batch_receipt WHERE EXISTS (
        SELECT 1 FROM event_batch_detail d WHERE d.device_id=event_batch_receipt.device_id
        AND d.idempotency_key_digest=event_batch_receipt.idempotency_key_digest
        AND d.expires_at<=?)""", (now,))


class Events:
    def __init__(self, path, storage_key, domains, clock=now_us):
        if not valid_key(storage_key):
            raise ValueError("explicit event storage key required")
        self.path, self.clock = path, clock
        self.key = hmac.digest(storage_key, b"OGK-EVENT-ENCRYPTION-V1", "sha256")
        self.mac = hmac.digest(storage_key, b"OGK-EVENT-RECEIPT-V1", "sha256")
        self.domains = domain_allowlist(domains)

    def _digest(self, purpose, data):
        return hmac.digest(self.mac, purpose+b"\0"+canonical(data), "sha256")

    def _connect(self):
        db = connect(self.path)
        try:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA secure_delete=ON")
            return db
        except BaseException:
            db.close()
            raise

    def state(self, token):
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            row = lookup_device(db, token, now)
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
            identity = lookup_device(db, token, now)
            if identity is None:
                return 401, None
            device, child = identity[:2]
            try:
                checked = validate_batch(batch, self.domains, device, child)
            except ValueError:
                return 400, None
            gen, cutoff = deletion_state(db, child)
            if cutoff is not None and cutoff > now:
                return 503, None
            if batch["deletion_generation"] != gen:
                return 409, None
            if any(not event_eligible(e, start, now, cutoff) for _, start, e in checked):
                return 422, None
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

    def cleanup(self):
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            purge_expired(db, self.clock())
            db.commit()

    def advance_deletion(self, child):
        """Internal synthetic fixture only; NOT a parent delete API or device ACK."""
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            gen, old = deletion_state(db, child)
            future = db.execute("SELECT 1 FROM activity_event WHERE child_id=? AND ts>? LIMIT 1",
                                (child, now)).fetchone()
            if future or (old is not None and now < old):
                raise ValueError("deletion clock regressed")
            db.execute("""INSERT INTO deletion_state VALUES (?,?,?)
                       ON CONFLICT(child_id) DO UPDATE SET current_generation=excluded.current_generation,
                       deleted_through=excluded.deleted_through""", (child, gen+1, now))
            db.execute("DELETE FROM activity_event WHERE child_id=?", (child,))
            db.execute("DELETE FROM event_key_receipt WHERE device_id IN (SELECT device_id FROM device WHERE child_id=?)",
                       (child,))
            db.execute("DELETE FROM event_batch_receipt WHERE device_id IN (SELECT device_id FROM device WHERE child_id=?)",
                       (child,))
            db.commit()
            return gen+1, now
