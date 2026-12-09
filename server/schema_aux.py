"""T005 auxiliary schema candidates; only synthetic lab writes are allowed."""

AUXILIARY = (
    """CREATE TABLE enrollment (
        code_digest BLOB PRIMARY KEY NOT NULL CHECK(length(code_digest)=32),
        parent_id TEXT NOT NULL REFERENCES parent(id),
        expires_at INTEGER NOT NULL CHECK(expires_at>=0),
        consumed_at INTEGER CHECK(consumed_at>=0 AND consumed_at<expires_at),
        consent_receipt BLOB CHECK(length(consent_receipt)>=29),
        CHECK((consumed_at IS NULL)=(consent_receipt IS NULL))
    ) STRICT""",
    """CREATE TRIGGER enrollment_consumed_immutable BEFORE UPDATE ON enrollment
        WHEN OLD.consumed_at IS NOT NULL
        BEGIN SELECT RAISE(ABORT,'consumed enrollment'); END""",
    """CREATE TABLE session (
        session_id_digest BLOB PRIMARY KEY NOT NULL CHECK(length(session_id_digest)=32),
        parent_id TEXT REFERENCES parent(id),
        child_id TEXT REFERENCES child(id),
        expires_at INTEGER NOT NULL CHECK(expires_at>=0),
        revoked_at INTEGER CHECK(revoked_at>=0),
        CHECK((parent_id IS NULL)<>(child_id IS NULL))
    ) STRICT""",
    """CREATE TABLE device_credential (
        device_id TEXT PRIMARY KEY NOT NULL REFERENCES device(device_id),
        refresh_digest BLOB NOT NULL UNIQUE CHECK(length(refresh_digest)=32),
        expiry INTEGER NOT NULL CHECK(expiry>=0),
        revoked_at INTEGER CHECK(revoked_at>=0)
    ) STRICT""",
    """CREATE TABLE child_request (
        id TEXT PRIMARY KEY NOT NULL CHECK(length(id)>0),
        child_id TEXT NOT NULL,
        device_id TEXT NOT NULL,
        kind TEXT NOT NULL CHECK(kind IN ('extra_time','mistaken_block')),
        safe_subject BLOB CHECK(length(safe_subject)>=29),
        status TEXT NOT NULL CHECK(status IN ('pending','granted','denied')),
        response BLOB CHECK(length(response)>=29),
        requested_at INTEGER NOT NULL CHECK(requested_at>=0),
        decided_at INTEGER CHECK(decided_at>=requested_at),
        CHECK((kind='mistaken_block')=(safe_subject IS NOT NULL)),
        CHECK((status='pending')=(decided_at IS NULL)),
        CHECK(status<>'pending' OR response IS NULL),
        FOREIGN KEY(device_id,child_id) REFERENCES device(device_id,child_id)
    ) STRICT""",
    """CREATE TABLE remote_command (
        command_id TEXT PRIMARY KEY NOT NULL CHECK(length(command_id)>0),
        device_id TEXT NOT NULL REFERENCES device(device_id),
        kind TEXT NOT NULL CHECK(kind IN ('lock','unlock','add15')),
        approved_payload BLOB CHECK(approved_payload IS NULL),
        issued_at INTEGER NOT NULL CHECK(issued_at>=0),
        expires_at INTEGER NOT NULL CHECK(expires_at>issued_at AND expires_at-issued_at<=300000000),
        status TEXT NOT NULL CHECK(status IN ('queued','applied','rejected','expired')),
        ack BLOB CHECK(length(ack)>=29),
        CHECK((status IN ('applied','rejected'))=(ack IS NOT NULL))
    ) STRICT""",
    """CREATE TABLE audit_entry (
        audit_id TEXT PRIMARY KEY NOT NULL CHECK(length(audit_id)>0),
        actor TEXT NOT NULL REFERENCES parent(id),
        child_id TEXT NOT NULL REFERENCES child(id),
        device_id TEXT,
        timestamp INTEGER NOT NULL CHECK(timestamp>=0),
        source_ip BLOB NOT NULL CHECK(length(source_ip)>=29),
        old_values BLOB NOT NULL CHECK(length(old_values)>=29),
        new_values BLOB NOT NULL CHECK(length(new_values)>=29),
        FOREIGN KEY(device_id,child_id) REFERENCES device(device_id,child_id)
    ) STRICT""",
    'CREATE INDEX audit_scope_time ON audit_entry(child_id,timestamp)',
    """CREATE TABLE deletion_receipt (
        child_id TEXT NOT NULL REFERENCES child(id),
        generation INTEGER NOT NULL CHECK(generation>0),
        deleted_through INTEGER NOT NULL CHECK(deleted_through>=0),
        server_status TEXT NOT NULL CHECK(server_status IN ('server_deleted','agent_pending','confirmed')),
        requested_at INTEGER NOT NULL CHECK(requested_at>=0),
        confirmed_at INTEGER CHECK(confirmed_at>=requested_at),
        CHECK((server_status='confirmed')=(confirmed_at IS NOT NULL)),
        PRIMARY KEY(child_id,generation)
    ) STRICT""",
    """CREATE TRIGGER deletion_receipt_current BEFORE INSERT ON deletion_receipt
        WHEN NOT EXISTS (SELECT 1 FROM deletion_state WHERE child_id=NEW.child_id
                         AND current_generation=NEW.generation AND deleted_through=NEW.deleted_through)
        BEGIN SELECT RAISE(ABORT,'deletion state mismatch'); END""",
    """CREATE TABLE deletion_ack (
        child_id TEXT NOT NULL,
        generation INTEGER NOT NULL,
        device_id TEXT NOT NULL,
        ack_at INTEGER CHECK(ack_at>=0),
        PRIMARY KEY(child_id,generation,device_id),
        FOREIGN KEY(child_id,generation) REFERENCES deletion_receipt(child_id,generation),
        FOREIGN KEY(device_id,child_id) REFERENCES device(device_id,child_id)
    ) STRICT""",
)
