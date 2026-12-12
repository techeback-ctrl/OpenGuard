"""Bind new audit rows to an authorized issuer and verify command ownership."""
from shared.commands import PREVIEW_LIMIT, RETENTION_US, valid_previews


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
    WHERE d.status='active' AND p.role='parent' AND r.issued_at>? AND r.issued_at<=? """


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


def issued_command(db, fields, ident, parent, now):
    rows = db.execute(_SCOPED + "AND r.command_id=? AND p.id=?", (now-RETENTION_US, now, ident, parent))
    return next(_verified(rows, fields), None)


def recent_commands(db, fields, device, parent, now):
    rows = db.execute(_SCOPED + "AND r.device_id=? AND p.id=? ORDER BY r.issued_at DESC",
                      (now-RETENTION_US, now, device, parent))
    return _verified(rows, fields)


def offered_command(db, fields, device, child, now):
    rows = db.execute(_SCOPED + """AND r.device_id=? AND c.id=? AND r.status='queued'
                      AND r.expires_at>? ORDER BY r.issued_at""", (now-RETENTION_US, now, device, child, now))
    return next(_verified(rows, fields), None)


def pending_previews(db, fields, device, child, now):
    """Read the authorized queue head. This does not constitute a WSS offer."""
    rows = db.execute(_SCOPED + """AND r.device_id=? AND c.id=? AND r.status='queued'
                      AND r.expires_at>? ORDER BY r.issued_at LIMIT ?""",
                      (now-RETENTION_US, now, device, child, now, PREVIEW_LIMIT))
    result = [{"command_id": row[0], "kind": row[2], "expires_at": row[4]}
              for row in _verified(rows, fields)]
    if not valid_previews(result, now):
        raise ValueError("invalid stored command summary")
    return result


def device_command(db, fields, ident, device, child, now):
    rows = db.execute(_SCOPED + "AND r.command_id=? AND r.device_id=? AND c.id=?",
                      (now-RETENTION_US, now, ident, device, child))
    return next(_verified(rows, fields), None)
