"""Lab-only minimal dispatch metadata; preserve existing command/audit tables."""
COMMAND_MIGRATION = (5, (
    """CREATE TABLE command_offer (
        command_id TEXT PRIMARY KEY REFERENCES remote_command(command_id),
        offered_at INTEGER NOT NULL CHECK(offered_at>=0)
    ) STRICT""",
    "CREATE INDEX command_pending ON remote_command(device_id,status,issued_at)",
))
