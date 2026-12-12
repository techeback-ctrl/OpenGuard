"""Child browser binding and cleanup; never infer scope from a browser parameter."""
from server.device_auth import digest

ACTIVE_SCOPE="""SELECT d.device_id,d.child_id,c.parent_id
    FROM device d JOIN child c ON c.id=d.child_id
    JOIN parent p ON p.id=c.parent_id JOIN device_credential k ON k.device_id=d.device_id
    WHERE d.status='active' AND p.role='parent' AND k.revoked_at IS NULL AND k.expiry>?"""


def valid_token(value):
    return isinstance(value,str) and 0<len(value)<=256 and value.isascii()


def active_scope(db,device,now):
    return db.execute(ACTIVE_SCOPE+" AND d.device_id=?",(now,device)).fetchone()


def session_scope(db, session, now):
    """Resolve an existing binding. Revoking one's own session needs no data access."""
    if not valid_token(session):
        return None
    row=db.execute("""SELECT b.device_id,b.child_id,b.parent_id FROM session s
        JOIN child_web_binding b ON b.session_digest=s.session_id_digest
        WHERE s.session_id_digest=? AND s.parent_id IS NULL AND s.child_id=b.child_id
        AND s.expires_at>? AND s.revoked_at IS NULL""",(digest(session),now)).fetchone()
    if row is None or active_scope(db, row[0], now) != row:
        return None
    return row


def child_identity(db, session, now, consent):
    scope = session_scope(db, session, now)
    if scope is None or consent is None or not consent(db, scope[0], scope[1], now):
        return None
    return scope[1]


def cleanup_web(db,now):
    db.execute("DELETE FROM child_web_ticket WHERE expires_at<=?",(now,))
    db.execute("""DELETE FROM session WHERE child_id IS NOT NULL
        AND (expires_at<=? OR revoked_at IS NOT NULL)""",(now,))
