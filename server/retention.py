"""Transactional scoped retention/deletion helpers; no scheduling or OS side effects."""
from shared.commands import RETENTION_US, timestamp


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
