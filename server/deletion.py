"""Parent-authorized deletion and authenticated, idempotent per-device ACK."""
import hmac
from contextlib import closing
from ipaddress import ip_address

from server.commands import parent_identity
from server.device_auth import lookup_device, now_us
from server.events import deletion_state
from server.retention import erase_child_activity, create_receipt, complete_receipts
from shared.commands import valid_command_id
from shared.deletion import confirmation, valid_ack
from shared.policy import valid_id
from shared.policy_crypto import open_json, seal_json


def audit_id(receipt_id):
    return "deletion:"+receipt_id


def aad(receipt_id, field):
    return b"OGK-DELETION-LAB-V1\0"+receipt_id.encode("ascii")+b"\0"+field


def owns_child(db, parent, child):
    return parent is not None and db.execute(
        "SELECT 1 FROM child WHERE id=? AND parent_id=?", (child, parent)).fetchone() is not None


def receipt_view(db, receipt_id, child, generation):
    row = db.execute("""SELECT deleted_through,server_status,requested_at,confirmed_at
        FROM deletion_receipt WHERE child_id=? AND generation=?""", (child, generation)).fetchone()
    if row is None:
        raise ValueError("missing deletion receipt")
    devices = db.execute("""SELECT a.device_id,a.ack_at,d.status FROM deletion_ack a
        JOIN device d ON d.device_id=a.device_id AND d.child_id=a.child_id
        WHERE a.child_id=? AND a.generation=? ORDER BY a.device_id""", (child, generation)).fetchall()
    return {"receipt_id": receipt_id, "child_id": child, "generation": generation,
            "deleted_through": row[0], "server_status": row[1],
            "requested_at": row[2], "confirmed_at": row[3],
            "devices": [{"device_id": d, "status": "confirmed" if ack is not None else "pending",
                         "ack_at": ack, "device_status": status} for d, ack, status in devices]}


class Deletions:
    def __init__(self, events, enrollment, clock=now_us):
        self.events, self.enrollment, self.clock = events, enrollment, clock
        self.key = hmac.digest(events.mac, b"OGK-DELETION-AUDIT-V1", "sha256")

    def _csrf(self, session, csrf):
        return (isinstance(session, str) and bool(session) and len(session)<=256 and session.isascii()
                and isinstance(csrf, str) and csrf.isascii()
                and hmac.compare_digest(self.enrollment.csrf(session), csrf))

    def _audit(self, db, receipt_id, actor, child, source, now, before, generation):
        db.execute("INSERT INTO audit_entry VALUES (?,?,?,NULL,?,?,?,?)",
                   (audit_id(receipt_id), actor, child, now,
                    seal_json(source, self.key, aad(receipt_id, b"ip")),
                    seal_json({"generation": before[0], "deleted_through": before[1]},
                              self.key, aad(receipt_id, b"old")),
                    seal_json({"generation": generation, "deleted_through": now},
                              self.key, aad(receipt_id, b"new"))))

    def _lookup(self, db, receipt_id):
        row = db.execute("SELECT actor,child_id,new_values FROM audit_entry WHERE audit_id=?",
                         (audit_id(receipt_id),)).fetchone()
        if row is None:
            return None
        meta = open_json(row[2], self.key, aad(receipt_id, b"new"))
        return row[0], row[1], meta["generation"]

    def issue(self, session, csrf, child, data, source):
        if (not valid_id(child) or not isinstance(data, dict)
                or set(data)!={"confirmation", "idempotency_key"} or data["confirmation"] is not True
                or not valid_command_id(data["idempotency_key"])):
            return 400, None
        if not self._csrf(session, csrf):
            return 403, None
        try:
            source = str(ip_address(source))
        except (TypeError, ValueError):
            return 400, None
        with closing(self.events._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            actor = parent_identity(db, session, now)
            if not owns_child(db, actor, child):
                return 403, None
            return self._issue(db, actor, child, data["idempotency_key"], source, now)

    def _issue(self, db, actor, child, receipt_id, source, now):
        try:
            old = self._lookup(db, receipt_id)
            if old is not None:
                if old[:2] != (actor, child):
                    return 409, None
                return 200, receipt_view(db, receipt_id, child, old[2])
            before = deletion_state(db, child)
            generation = erase_child_activity(db, child, now)
            create_receipt(db, child, generation, now)
            self._audit(db, receipt_id, actor, child, source, now, before, generation)
            result = receipt_view(db, receipt_id, child, generation)
        except ValueError:
            return 409, None
        db.commit()
        return 200, result

    def status(self, session, receipt_id):
        if not valid_command_id(receipt_id):
            return 400, None
        with closing(self.events._connect()) as db:
            db.execute("BEGIN")
            actor = parent_identity(db, session, self.clock())
            old = self._lookup(db, receipt_id)
            if old is None or actor != old[0] or not owns_child(db, actor, old[1]):
                return 403, None
            return 200, receipt_view(db, receipt_id, old[1], old[2])

    def acknowledge(self, token, ack):
        if not valid_ack(ack):
            return 400, None
        with closing(self.events._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            identity = lookup_device(db, token, now)
            if identity is None:
                return 401, None
            device, child = identity[:2]
            if (device, child) != (ack["device_id"], ack["child_id"]):
                return 403, None
            gen, cutoff = deletion_state(db, child)
            if (gen, cutoff) != (ack["generation"], ack["deleted_through"]) or cutoff > now:
                return 409, None
            target = db.execute("""SELECT 1 FROM deletion_ack WHERE child_id=?
                AND device_id=? AND generation<=? LIMIT 1""", (child, device, gen)).fetchone()
            # A later-generation ACK covers earlier cutoffs for this same device.
            db.execute("""UPDATE deletion_ack SET ack_at=? WHERE child_id=? AND device_id=?
                AND generation<=? AND ack_at IS NULL""", (now, child, device, gen))
            complete_receipts(db, child, now)
            db.commit()
            return 200, confirmation(ack, "confirmed" if target else "not_required")
