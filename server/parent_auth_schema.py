"""One current consecutive-failure counter per account; no attempt history."""
PARENT_AUTH_MIGRATION = (7, (
    """CREATE TABLE parent_login_state (
        parent_id TEXT PRIMARY KEY REFERENCES parent(id) ON DELETE CASCADE,
        failed_count INTEGER NOT NULL CHECK(failed_count BETWEEN 1 AND 4)
    ) STRICT""",
))
