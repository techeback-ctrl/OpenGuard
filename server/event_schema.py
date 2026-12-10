"""Retry-only metadata, never extra ActivityEvent fields."""
EVENT_MIGRATION = (6, (
    """CREATE TABLE event_batch_detail (
        device_id TEXT NOT NULL,
        idempotency_key_digest BLOB NOT NULL,
        payload_digest BLOB NOT NULL CHECK(length(payload_digest)=32),
        accepted_count INTEGER NOT NULL CHECK(accepted_count BETWEEN 1 AND 64),
        expires_at INTEGER NOT NULL,
        PRIMARY KEY(device_id,idempotency_key_digest),
        FOREIGN KEY(device_id,idempotency_key_digest)
            REFERENCES event_batch_receipt(device_id,idempotency_key_digest) ON DELETE CASCADE
    ) STRICT""",
    """CREATE TABLE event_key_receipt (
        device_id TEXT NOT NULL REFERENCES device(device_id),
        event_key_digest BLOB NOT NULL CHECK(length(event_key_digest)=32),
        payload_digest BLOB NOT NULL CHECK(length(payload_digest)=32),
        expires_at INTEGER NOT NULL,
        PRIMARY KEY(device_id,event_key_digest)
    ) STRICT""",
    "CREATE INDEX event_key_expiry ON event_key_receipt(expires_at)",
    "CREATE INDEX event_batch_expiry ON event_batch_detail(expires_at)",
))
