"""Bind new audit rows to an authorized issuer and verify command ownership."""


def append_audit(db, fields, ident, parent, child, device, stamp, values):
    actor = fields.seal_actor(ident, child, device, stamp, parent)
    inserted = db.execute("""INSERT INTO audit_entry
        SELECT ?, ?, c.id, ?, ?, ?, ?, ? FROM child c JOIN parent p ON p.id=c.parent_id
        WHERE c.id=? AND p.id=? AND p.role='parent'""",
        (ident, actor, device, stamp, *values, child, parent))
    if inserted.rowcount != 1:
        raise ValueError("invalid audit scope")


_SCOPED = """SELECT r.command_id,r.device_id,r.kind,r.issued_at,r.expires_at,r.status,r.ack,
                     a.actor,a.child_id,p.id
    FROM remote_command r JOIN audit_entry a ON a.audit_id=r.command_id
        AND a.timestamp=r.issued_at AND a.device_id=r.device_id
    JOIN device d ON d.device_id=r.device_id AND d.child_id=a.child_id
    JOIN child c ON c.id=d.child_id JOIN parent p ON p.id=c.parent_id
    WHERE d.status='active' AND p.role='parent' """


def _verified(rows, fields):
    """Only attempt decryption after the query scopes the caller and device."""
    for row in rows:
        try:
            issuer = fields.open_actor(row[0], row[8], row[1], row[3], row[7])
        except ValueError:
            # Never deliver a later command past an unauthenticated queue entry.
            return
        if issuer == row[9]:
            yield row[:7]


def issued_command(db, fields, ident, parent):
    rows = db.execute(_SCOPED + "AND r.command_id=? AND p.id=?", (ident, parent))
    return next(_verified(rows, fields), None)


def recent_commands(db, fields, device, parent):
    rows = db.execute(_SCOPED + "AND r.device_id=? AND p.id=? ORDER BY r.issued_at DESC",
                      (device, parent))
    return _verified(rows, fields)


def offered_command(db, fields, device, child, now):
    rows = db.execute(_SCOPED + """AND r.device_id=? AND c.id=? AND r.status='queued'
                      AND r.issued_at<=? ORDER BY r.issued_at""", (device, child, now))
    return next(_verified(rows, fields), None)


def device_command(db, fields, ident, device, child):
    rows = db.execute(_SCOPED + "AND r.command_id=? AND r.device_id=? AND c.id=?",
                      (ident, device, child))
    return next(_verified(rows, fields), None)
