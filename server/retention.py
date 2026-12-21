"""Transactional scoped retention/deletion helpers; no scheduling or OS side effects."""
from shared.commands import RETENTION_US, timestamp


def purge_ended_consent(db, now):
    """Remove only unambiguous, consumed enrollments after management ends."""
    if not db.in_transaction or not timestamp(now):
        raise ValueError("consent cleanup requires a transaction and valid UTC")
    cutoff = now - RETENTION_US
    removed = db.execute("""DELETE FROM enrollment_binding WHERE code_digest IN (
        SELECT b.code_digest FROM enrollment_binding b
        JOIN enrollment e ON e.code_digest=b.code_digest
        JOIN device d ON d.device_id=b.device_id AND d.child_id=b.child_id
        JOIN device_credential k ON k.device_id=d.device_id
        JOIN child c ON c.id=d.child_id AND c.parent_id=e.parent_id
        JOIN parent p ON p.id=c.parent_id AND p.role='parent'
        WHERE d.status='revoked' AND k.revoked_at>0 AND k.revoked_at<=?
          AND e.consumed_at<=k.revoked_at AND e.consent_receipt IS NOT NULL
          AND b.pending_consent IS NULL AND b.device_id IN (
              SELECT device_id FROM enrollment_binding WHERE device_id IS NOT NULL
              GROUP BY device_id HAVING COUNT(*)=1)
          AND b.device_id NOT IN (
              SELECT device_id FROM audit_entry WHERE device_id IS NOT NULL
              AND audit_id GLOB 'revocation:*' AND timestamp>?)
        ) RETURNING code_digest""", (cutoff, cutoff)).fetchall()
    if removed:
        deleted = db.executemany("DELETE FROM enrollment WHERE code_digest=?", removed)
        if deleted.rowcount != len(removed):
            raise ValueError("incomplete consent cleanup")


def purge_command_history(db, now):
    """Delete delivery evidence and the original F4 record at the issue-time boundary."""
    if not db.in_transaction or not timestamp(now):
        raise ValueError("command cleanup requires a transaction and valid UTC")
    cutoff = now - RETENTION_US
    db.execute("""DELETE FROM command_offer WHERE command_id IN
                  (SELECT command_id FROM remote_command WHERE issued_at<=?)""", (cutoff,))
    db.execute("""DELETE FROM audit_entry WHERE timestamp<=? AND audit_id IN
                  (SELECT command_id FROM remote_command WHERE issued_at<=?)""", (cutoff, cutoff))
    db.execute("DELETE FROM remote_command WHERE issued_at<=?", (cutoff,))
    purge_policy_delivery(db, now)


def purge_policy_delivery(db, now):
    if not db.in_transaction or not timestamp(now):
        raise ValueError("policy receipt cleanup requires a transaction and valid UTC")
    if db.execute("SELECT 1 FROM sqlite_schema WHERE type='table' AND name='policy_delivery'").fetchone():
        cutoff = now - RETENTION_US
        db.execute("DELETE FROM policy_delivery WHERE coalesce(received_us,published_us)<=?", (cutoff,))
        db.execute("UPDATE policy_delivery SET published_us=NULL WHERE published_us<=?", (cutoff,))


def deletion_state(db, child):
    row = db.execute("SELECT current_generation,deleted_through FROM deletion_state WHERE child_id=?",
                     (child,)).fetchone()
    return row if row is not None else (0, None)


def erase_child_activity(db, child, now):
    """Caller owns BEGIN IMMEDIATE and commit; no quota or policy mutation."""
    gen, old = deletion_state(db, child)
    future = db.execute("SELECT 1 FROM activity_event WHERE child_id=? AND ts>? LIMIT 1",
                        (child, now)).fetchone()
    if future or (old is not None and now < old):
        raise ValueError("deletion clock regressed")
    generation = gen+1
    db.execute("""INSERT INTO deletion_state VALUES (?,?,?)
               ON CONFLICT(child_id) DO UPDATE SET current_generation=excluded.current_generation,
               deleted_through=excluded.deleted_through""", (child, generation, now))
    db.execute("DELETE FROM activity_event WHERE child_id=?", (child,))
    db.execute("""DELETE FROM event_key_receipt WHERE device_id IN
                  (SELECT device_id FROM device WHERE child_id=?)""", (child,))
    db.execute("""DELETE FROM event_batch_receipt WHERE device_id IN
                  (SELECT device_id FROM device WHERE child_id=?)""", (child,))
    return generation


def create_receipt(db, child, generation, now):
    db.execute("INSERT INTO deletion_receipt VALUES (?,?,?,'agent_pending',?,NULL)",
               (child, generation, now, now))
    # Include revoked devices conservatively; revocation is not evidence of erasure.
    db.execute("""INSERT INTO deletion_ack(child_id,generation,device_id,ack_at)
                  SELECT child_id,?,device_id,NULL FROM device WHERE child_id=?""",
               (generation, child))
    complete_receipts(db, child, now)


def complete_receipts(db, child, now):
    db.execute("""UPDATE deletion_receipt SET server_status='confirmed',confirmed_at=?
        WHERE child_id=? AND server_status<>'confirmed'
        AND NOT EXISTS (SELECT 1 FROM deletion_ack a
            WHERE a.child_id=deletion_receipt.child_id AND a.generation=deletion_receipt.generation
            AND a.ack_at IS NULL)""", (now, child))


def pending_for_device(db, child, device, generation):
    return db.execute("""SELECT 1 FROM deletion_ack WHERE child_id=? AND device_id=?
        AND generation<=? AND ack_at IS NULL LIMIT 1""", (child, device, generation)).fetchone() is not None
