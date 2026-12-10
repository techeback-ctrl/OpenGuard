"""Add opaque, expiring access token storage."""
ACCESS_MIGRATION = (3, (
    """CREATE TABLE device_access (
        digest BLOB PRIMARY KEY NOT NULL CHECK(length(digest)=32),
        device_id TEXT NOT NULL UNIQUE REFERENCES device(device_id),
        expiry INTEGER NOT NULL CHECK(expiry>=0)
    ) STRICT""",
))
