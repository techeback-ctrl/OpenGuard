"""Authorized command queue, encrypted audit/ACK, transactional delivery.

Only enabled by explicit synthetic lab configuration. No operating-system actions.
"""
import hmac
import sqlite3
from contextlib import closing
from ipaddress import ip_address

from server.db import connect
from server.device_auth import digest, lookup_device, now_us
from shared.commands import KINDS, ack_matches, command_expiry, valid_ack, valid_command_id
from shared.policy import valid_id, valid_key
from shared.policy_crypto import open_json, seal_json

SELECT_COMMAND = "SELECT command_id,device_id,kind,issued_at,expires_at,status,ack FROM remote_command"
FIELDS = ("command_id", "device_id", "kind", "issued_at", "expires_at")


def command_value(row):
    return dict(zip(FIELDS, row[:5]))


def aad(command_id, purpose):
    return b"OGK-COMMAND-LAB-V1:" + command_id.encode("ascii") + b":" + purpose


def parent_identity(db, session, now):
    if not isinstance(session, str) or not session or len(session) > 256 or not session.isascii():
        return None
    row = db.execute("""SELECT p.id FROM session s JOIN parent p ON p.id=s.parent_id
        WHERE s.session_id_digest=? AND s.revoked_at IS NULL AND s.expires_at>?
        AND p.role='parent'""", (digest(session), now)).fetchone()
    return row[0] if row else None


def owner(db, device, parent):
    return db.execute("""SELECT d.child_id FROM device d JOIN child c ON c.id=d.child_id
        WHERE d.device_id=? AND c.parent_id=? AND d.status='active'""",
                      (device, parent)).fetchone()


def expire(db, device, now):
    db.execute("""UPDATE remote_command SET status='expired'
        WHERE device_id=? AND status='queued' AND expires_at<=?""", (device, now))


class Commands:
    def __init__(self, path, enrollment, storage_key, clock=now_us):
        if not valid_key(storage_key) or storage_key == enrollment.key:
            raise ValueError("distinct explicit command storage key required")
        self.path, self.enrollment, self.key, self.clock = path, enrollment, storage_key, clock

    def _view(self, db, row):
        result = {**command_value(row), "status": row[5], "mode": "synthetic"}
        if row[6] is not None:
            result["receipt"] = open_json(row[6], self.key, aad(row[0], b"ack"))
        offered = db.execute("SELECT 1 FROM command_offer WHERE command_id=?", (row[0],)).fetchone()
        result["delivery_uncertain"] = bool(offered and row[5] in ("queued", "expired"))
        return result

    def issue(self, session, csrf, data, source):
        if not isinstance(data, dict) or set(data) != {"command_id", "device_id", "kind"}:
            return 400, None
        cid, device, kind = (data[k] for k in ("command_id", "device_id", "kind"))
        if not valid_command_id(cid) or not valid_id(device) or kind not in KINDS:
            return 400, None
        if not isinstance(session, str) or not session.isascii() or len(session) > 256:
            return 403, None
        if not isinstance(csrf, str) or not csrf.isascii() or not hmac.compare_digest(
                self.enrollment.csrf(session), csrf):
            return 403, None
        try:
            source = str(ip_address(source))
        except ValueError:
            return 400, None
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            parent = parent_identity(db, session, now)
            target = owner(db, device, parent) if parent else None
            if target is None:
                return 403, None
            return self._issue(db, cid, device, kind, parent, target[0], source, now)

    def _issue(self, db, cid, device, kind, parent, child, source, now):
        code,result = self.enqueue(db,cid,device,kind,parent,child,source,now)
        if code in (200,202):
            db.commit()
        return code,result

    def enqueue(self, db, cid, device, kind, parent, child, source, now):
        """Internal transaction-owned enqueue, shared with approved child requests."""
        if not db.in_transaction:
            raise ValueError("command enqueue requires a transaction")
        expire(db, device, now)
        old = db.execute(SELECT_COMMAND + " WHERE command_id=?", (cid,)).fetchone()
        if old is not None:
            actor = db.execute("SELECT actor FROM audit_entry WHERE audit_id=?", (cid,)).fetchone()
            if old[1:3] != (device, kind) or actor != (parent,):
                return 409, None
            result = self._view(db, old)
            return 200, result
        latest = db.execute("SELECT max(issued_at) FROM remote_command WHERE device_id=?",
                            (device,)).fetchone()[0]
        if latest is not None and now <= latest:
            return 409, None
        db.execute("""INSERT INTO remote_command VALUES (?,?,?,NULL,?,?,'queued',NULL)""",
                   (cid, device, kind, now, command_expiry(kind, now)))
        self._audit(db, cid, parent, child, device, source, kind, now)
        row = db.execute(SELECT_COMMAND + " WHERE command_id=?", (cid,)).fetchone()
        result = self._view(db, row)
        return 202, result

    def _audit(self, db, cid, parent, child, device, source, kind, now):
        values = (seal_json(source, self.key, aad(cid, b"ip")),
                  seal_json({"status": "not_created"}, self.key, aad(cid, b"old")),
                  seal_json({"status": "queued", "kind": kind}, self.key, aad(cid, b"new")))
        db.execute("INSERT INTO audit_entry VALUES (?,?,?,?,?,?,?,?)",
                   (cid, parent, child, device, now, *values))

    def status(self, session, cid):
        if not valid_command_id(cid):
            return 400, None
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            parent = parent_identity(db, session, now)
            row = db.execute(SELECT_COMMAND + " WHERE command_id=?", (cid,)).fetchone()
            actor = db.execute("SELECT actor FROM audit_entry WHERE audit_id=?", (cid,)).fetchone()
            if not parent or row is None or actor != (parent,) or owner(db, row[1], parent) is None:
                return 403, None
            expire(db, row[1], now)
            row = db.execute(SELECT_COMMAND + " WHERE command_id=?", (cid,)).fetchone()
            result = self._view(db, row)
            db.commit()
            return 200, result

    def recent(self,session,device):
        if not valid_id(device):
            return 400,None
        try:
            with closing(connect(self.path)) as db:
                db.execute("BEGIN IMMEDIATE")
                now = self.clock()
                parent = parent_identity(db,session,now)
                if not parent or owner(db,device,parent) is None:
                    return 403,None
                expire(db,device,now)
                rows = db.execute(SELECT_COMMAND + """ WHERE device_id=?
                    AND EXISTS(SELECT 1 FROM audit_entry a
                    WHERE a.audit_id=remote_command.command_id AND a.actor=?)
                    ORDER BY issued_at DESC LIMIT 20""",(device,parent)).fetchall()
                result = [self._view(db,row) for row in rows]
                db.commit()
                return 200,{"device_id":device,"commands":result}
        except (ValueError,TypeError,KeyError,sqlite3.Error):
            return 503,None

    def identity(self, token):
        with closing(connect(self.path)) as db:
            now = self.clock()
            row = lookup_device(db, token, now)
            return None if row is None else {"device_id": row[0], "child_id": row[1],
                                            "server_time_utc": now}

    def offer(self, token):
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            identity = lookup_device(db, token, now)
            if identity is None:
                return 401, None
            device, child = identity[:2]
            expire(db, device, now)
            row = db.execute(SELECT_COMMAND + """ WHERE device_id=? AND status='queued'
                AND issued_at<=? AND EXISTS(SELECT 1 FROM audit_entry a JOIN child c
                ON c.id=a.child_id JOIN parent p ON p.id=a.actor
                WHERE a.audit_id=remote_command.command_id AND a.device_id=?
                AND c.id=? AND c.parent_id=a.actor AND p.role='parent')
                ORDER BY issued_at LIMIT 1""", (device, now, device, child)).fetchone()
            if row is not None:
                db.execute("INSERT OR IGNORE INTO command_offer VALUES (?,?)", (row[0], now))
            db.commit()
            return 200, None if row is None else {"command": command_value(row), "server_time_utc": now}

    def acknowledge(self, token, receipt):
        if not valid_ack(receipt):
            return 400
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            identity = lookup_device(db, token, now)
            if identity is None:
                return 401
            return self._ack(db, identity, receipt, now)

    def _ack(self, db, identity, receipt, now):
        device, child = identity[:2]
        cid = receipt["command_id"]
        row = db.execute(SELECT_COMMAND + " WHERE command_id=? AND device_id=?", (cid, device)).fetchone()
        if row is None or not ack_matches(command_value(row), receipt):
            return 403
        issuer = db.execute("SELECT actor,child_id FROM audit_entry WHERE audit_id=?", (cid,)).fetchone()
        if issuer is None or issuer[1] != child or owner(db, device, issuer[0]) is None:
            return 403
        if row[6] is not None:
            existing = open_json(row[6], self.key, aad(cid, b"ack"))
            return 200 if existing == receipt else 409
        offered = db.execute("SELECT offered_at FROM command_offer WHERE command_id=?", (cid,)).fetchone()
        if offered is None or not offered[0] <= receipt["applied_at"] <= now:
            return 409
        sealed = seal_json(receipt, self.key, aad(cid, b"ack"))
        db.execute("UPDATE remote_command SET status=?,ack=? WHERE command_id=?",
                   (receipt["status"], sealed, cid))
        db.commit()
        return 200
