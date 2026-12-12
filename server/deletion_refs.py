"""Minimal keyed receipt lookup and completion-based TTL, independent of F4 audit."""
import hmac

from shared.commands import valid_command_id
from shared.events import RETENTION_US
from shared.policy_crypto import open_json


def receipt_digest(events,receipt_id):
    return hmac.digest(events.mac,b"OGK-DELETION-REF-V1\0"+receipt_id.encode("ascii"),"sha256")


def lookup(db,events,receipt_id):
    return db.execute("""SELECT actor,child_id,generation FROM deletion_receipt_ref
        WHERE receipt_digest=?""",(receipt_digest(events,receipt_id),)).fetchone()


def matches_issuer(fields, events, receipt_id, row, actor):
    if not actor:
        return False
    expected = fields.receipt_actor(receipt_digest(events, receipt_id), row[1], row[2], actor)
    return hmac.compare_digest(row[0], expected)


def bind(db,events,fields,receipt_id,actor,child,generation):
    digest = receipt_digest(events, receipt_id)
    proof = fields.receipt_actor(digest, child, generation, actor)
    db.execute("INSERT INTO deletion_receipt_ref VALUES (?,?,?,?)",
               (digest,proof,child,generation))


def visible(db,child,generation,now):
    return db.execute("""SELECT 1 FROM deletion_receipt WHERE child_id=? AND generation=?
        AND requested_at<=? AND (confirmed_at IS NULL OR (confirmed_at<=? AND confirmed_at>?))""",
                      (child,generation,now,now,now-RETENTION_US)).fetchone() is not None


def migrate_refs(db,events,fields,key,aad):
    """Backfill only still-verifiable legacy audit entries, before scheduled purge."""
    rows=db.execute("""SELECT audit_id,actor,child_id,timestamp,new_values FROM audit_entry
        WHERE audit_id LIKE 'deletion:%'""").fetchall()
    for audit_id,actor,child,stamp,sealed in rows:
        ident=audit_id[9:]
        if not valid_command_id(ident) or lookup(db,events,ident) is not None:
            continue
        value=open_json(sealed,key,aad(ident,b"new"))
        generation=value["generation"]
        receipt=db.execute("""SELECT requested_at,deleted_through FROM deletion_receipt
            WHERE child_id=? AND generation=?""",(child,generation)).fetchone()
        if receipt is None:
            continue
        if receipt!=(stamp,value["deleted_through"]) or stamp!=value["deleted_through"]:
            raise ValueError("legacy receipt binding inconsistent")
        issuer = fields.open_actor(audit_id, child, None, stamp, actor)
        bind(db,events,fields,ident,issuer,child,generation)


def purge_receipts(db,now):
    """ACKs remain pending until real completion; only completed history expires."""
    cutoff=now-RETENTION_US
    db.execute("""DELETE FROM deletion_ack WHERE EXISTS (SELECT 1 FROM deletion_receipt r
        WHERE r.child_id=deletion_ack.child_id AND r.generation=deletion_ack.generation
        AND r.confirmed_at IS NOT NULL AND r.confirmed_at<=?)""",(cutoff,))
    db.execute("DELETE FROM deletion_receipt WHERE confirmed_at IS NOT NULL AND confirmed_at<=?",(cutoff,))
