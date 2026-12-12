"""Q4 lifecycle-only metadata: no new activity fields or duplicate audit history."""
LIFECYCLE_MIGRATION=(8,(
    """CREATE TABLE deletion_receipt_ref (
        receipt_digest BLOB PRIMARY KEY NOT NULL CHECK(length(receipt_digest)=32),
        actor TEXT NOT NULL REFERENCES parent(id),
        child_id TEXT NOT NULL,
        generation INTEGER NOT NULL,
        UNIQUE(child_id,generation),
        FOREIGN KEY(child_id,generation) REFERENCES deletion_receipt(child_id,generation) ON DELETE CASCADE
    ) STRICT""",
    """CREATE TABLE child_web_ticket (
        ticket_digest BLOB PRIMARY KEY NOT NULL CHECK(length(ticket_digest)=32),
        device_id TEXT NOT NULL UNIQUE,
        child_id TEXT NOT NULL,
        parent_id TEXT NOT NULL REFERENCES parent(id),
        expires_at INTEGER NOT NULL CHECK(expires_at>=0),
        FOREIGN KEY(device_id,child_id) REFERENCES device(device_id,child_id)
    ) STRICT""",
    """CREATE TABLE child_web_binding (
        session_digest BLOB PRIMARY KEY NOT NULL REFERENCES session(session_id_digest) ON DELETE CASCADE
            CHECK(length(session_digest)=32),
        device_id TEXT NOT NULL,
        child_id TEXT NOT NULL,
        parent_id TEXT NOT NULL REFERENCES parent(id),
        FOREIGN KEY(device_id,child_id) REFERENCES device(device_id,child_id)
    ) STRICT""",
    "CREATE INDEX child_web_scope ON child_web_binding(child_id)",
    # Earlier child session rows had no device binding. They cannot be
    # promoted to trusted web sessions during migration.
    "DELETE FROM session WHERE child_id IS NOT NULL",
))
