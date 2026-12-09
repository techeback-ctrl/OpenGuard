"""Candidate core schema for synthetic T005 lab use, not a wire contract.

UTC times are integer epoch microseconds. Sensitive values use opaque BLOB
storage; length checks are not cryptographic verification. Actual AES-GCM,
Argon2id, keyed lookup and scope enforcement belong to service adapters.
"""

MIGRATIONS = ((1, (
    """CREATE TABLE parent (
        id TEXT PRIMARY KEY NOT NULL CHECK(length(id)>0),
        login_identifier BLOB NOT NULL UNIQUE CHECK(length(login_identifier)=32),
        password_hash TEXT NOT NULL CHECK(password_hash LIKE '$argon2id$%'),
        role TEXT NOT NULL CHECK(role IN ('parent','admin')),
        lock_until INTEGER CHECK(lock_until>=0)
    ) STRICT""",
    """CREATE TABLE child (
        id TEXT PRIMARY KEY NOT NULL CHECK(length(id)>0),
        parent_id TEXT NOT NULL REFERENCES parent(id),
        display_alias BLOB NOT NULL CHECK(length(display_alias)>=29),
        age_band TEXT NOT NULL CHECK(length(age_band)>0),
        timezone TEXT NOT NULL CHECK(length(timezone)>0)
    ) STRICT""",
    """CREATE TABLE device (
        device_id TEXT PRIMARY KEY NOT NULL CHECK(length(device_id)>0),
        child_id TEXT NOT NULL REFERENCES child(id),
        fingerprint_digest BLOB NOT NULL CHECK(length(fingerprint_digest)=32),
        status TEXT NOT NULL CHECK(status IN ('active','revoked')),
        last_seen INTEGER CHECK(last_seen>=0),
        policy_version INTEGER NOT NULL CHECK(policy_version>=0),
        UNIQUE(device_id,child_id)
    ) STRICT""",
    """CREATE TABLE policy_version (
        policy_id TEXT PRIMARY KEY NOT NULL CHECK(length(policy_id)>0),
        device_id TEXT NOT NULL,
        child_id TEXT NOT NULL,
        version INTEGER NOT NULL CHECK(version>0),
        quota TEXT NOT NULL CHECK(json_valid(quota) AND json_type(quota)='object'),
        schedule TEXT NOT NULL CHECK(length(schedule)=336 AND schedule NOT GLOB '*[^01]*'),
        rules BLOB NOT NULL CHECK(length(rules)>=29),
        safety_constraints BLOB NOT NULL CHECK(length(safety_constraints)>=29),
        integrity_marker BLOB NOT NULL CHECK(length(integrity_marker)=32),
        UNIQUE(device_id,version), UNIQUE(policy_id,device_id,child_id),
        FOREIGN KEY(device_id,child_id) REFERENCES device(device_id,child_id)
    ) STRICT""",
    """CREATE TRIGGER policy_revision_monotonic BEFORE INSERT ON policy_version
        WHEN NEW.version <= COALESCE((SELECT max(version) FROM policy_version
                                      WHERE device_id=NEW.device_id),0)
          OR NEW.version <= (SELECT policy_version FROM device WHERE device_id=NEW.device_id)
        BEGIN SELECT RAISE(ABORT,'stale policy revision'); END""",
    """CREATE TRIGGER policy_revision_immutable BEFORE UPDATE ON policy_version
        BEGIN SELECT RAISE(ABORT,'immutable policy revision'); END""",
    """CREATE TABLE activity_event (
        ts INTEGER NOT NULL CHECK(ts>=0),
        device_id TEXT NOT NULL,
        child_id TEXT NOT NULL,
        type TEXT NOT NULL CHECK(type IN (
            'app_start','app_stop','domain_query','blocked_app','blocked_domain',
            'quota_warning','locked','unlock_request','override_granted')),
        subject BLOB CHECK(subject IS NULL OR length(subject)>=29),
        duration_sec INTEGER,
        policy_id TEXT NOT NULL,
        CHECK((type='app_stop' AND duration_sec IS NOT NULL AND duration_sec>=0)
           OR (type<>'app_stop' AND duration_sec IS NULL)),
        CHECK((type IN ('app_start','app_stop','domain_query','blocked_app','blocked_domain')
                AND subject IS NOT NULL)
           OR (type IN ('quota_warning','locked','unlock_request') AND subject IS NULL)
           OR type='override_granted'),
        FOREIGN KEY(device_id,child_id) REFERENCES device(device_id,child_id),
        FOREIGN KEY(policy_id,device_id,child_id)
            REFERENCES policy_version(policy_id,device_id,child_id)
    ) STRICT""",
    'CREATE INDEX activity_scope_time ON activity_event(child_id,ts)',
    'CREATE INDEX activity_device_time ON activity_event(device_id,ts)',
    """CREATE TABLE deletion_state (
        child_id TEXT PRIMARY KEY NOT NULL REFERENCES child(id),
        current_generation INTEGER NOT NULL CHECK(current_generation>=0),
        deleted_through INTEGER CHECK(deleted_through>=0),
        CHECK(current_generation=0 OR deleted_through IS NOT NULL)
    ) STRICT""",
    """CREATE TRIGGER deletion_state_monotonic BEFORE UPDATE ON deletion_state
        WHEN NEW.child_id<>OLD.child_id
          OR NEW.current_generation<=OLD.current_generation
          OR (OLD.deleted_through IS NOT NULL AND
             (NEW.deleted_through IS NULL OR NEW.deleted_through<OLD.deleted_through))
        BEGIN SELECT RAISE(ABORT,'deletion state rollback'); END""",
    """CREATE TABLE event_batch_receipt (
        device_id TEXT NOT NULL REFERENCES device(device_id),
        idempotency_key_digest BLOB NOT NULL CHECK(length(idempotency_key_digest)=32),
        deletion_generation INTEGER NOT NULL CHECK(deletion_generation>=0),
        receipt_status TEXT NOT NULL CHECK(receipt_status IN ('accepted','acked')),
        PRIMARY KEY(device_id,idempotency_key_digest)
    ) STRICT""",
)),)

from server.schema_aux import AUXILIARY

MIGRATIONS += ((2, AUXILIARY),)
