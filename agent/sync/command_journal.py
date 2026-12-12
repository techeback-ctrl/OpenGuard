"""Durable synthetic command effects and receipt journal; no native enforcement."""
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass

from agent.storage.database import connect_store, create_store, require_tables

from shared.commands import (RETENTION_US, ack_matches, local_day, timestamp,
                             valid_command, valid_command_id)
from shared.policy import canonical, valid_id, valid_key
from shared.policy_crypto import open_json, seal_json

INITIAL = {"manual_locked": False, "bonus_sec": 0, "day": None,
           "last_issued": -1, "last_time": -1}
MAX_PENDING = 32


@dataclass(frozen=True)
class CommandLease:
    """Recheck an already authorized offer without waiting on the sampler or a second DB."""
    current: Callable[[], bool]


class CommandJournal:
    def __init__(self, path, device, child, key, *, synthetic=False, initialize=None):
        if synthetic is not True or not valid_id(device) or not valid_id(child) or not valid_key(key):
            raise ValueError("explicit scoped synthetic journal configuration required")
        self.path, self.device, self.child, self.key = path, device, child, key
        initialize = create_store(path, initialize)
        with closing(self._connect(create=initialize)) as db:
            db.execute("BEGIN IMMEDIATE")
            if initialize:
                db.execute("""CREATE TABLE lab_command_state (
                    slot INTEGER PRIMARY KEY CHECK(slot=1), sealed BLOB NOT NULL) STRICT""")
                db.execute("""CREATE TABLE lab_command_receipt (
                    command_id TEXT PRIMARY KEY, expires_at INTEGER NOT NULL,
                    sealed BLOB NOT NULL, confirmed INTEGER NOT NULL CHECK(confirmed IN (0,1))) STRICT""")
                db.execute("INSERT INTO lab_command_state VALUES (1,?)",
                           (seal_json(INITIAL, key, self._aad("state")),))
            else:
                require_tables(db, "lab_command_state", "lab_command_receipt")
            self._state(db)
            db.commit()

    def _connect(self, *, create=False):
        db = connect_store(self.path, create=create)
        try:
            if db.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
                raise RuntimeError("journal WAL required")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA secure_delete=ON")
            return db
        except BaseException:
            db.close()
            raise

    def _aad(self, purpose):
        return b"OGK-LAB-COMMAND-V1\0" + canonical([self.device, self.child, purpose])

    def _state(self, db):
        row = db.execute("SELECT sealed FROM lab_command_state WHERE slot=1").fetchone()
        if row is None:
            raise ValueError("missing command state")
        value = open_json(row[0], self.key, self._aad("state"))
        if not isinstance(value, dict) or set(value) != set(INITIAL):
            raise ValueError("invalid command state")
        return value

    def state(self):
        with closing(self._connect()) as db:
            return self._state(db)

    def _record(self, cid, expiry, sealed):
        record = open_json(sealed, self.key, self._aad(cid))
        if (not isinstance(record, dict) or set(record) != {"command", "receipt"}
                or not ack_matches(record["command"], record["receipt"])
                or record["command"]["device_id"] != self.device
                or record["command"]["command_id"] != cid
                or record["command"]["expires_at"] != expiry):
            raise ValueError("invalid persisted receipt")
        return record

    def _existing(self, db, command):
        cid = command["command_id"]
        row = db.execute("SELECT expires_at,sealed FROM lab_command_receipt WHERE command_id=?", (cid,)).fetchone()
        if row is None:
            return None
        record = self._record(cid, *row)
        if record["command"] != command:
            raise ValueError("conflicting command replay")
        return record["receipt"]

    def apply(self, command, now, *, eligible, before_effect=None):
        if not valid_command(command) or command["device_id"] != self.device or not timestamp(now):
            raise ValueError("invalid command scope or time")
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._state(db)
            if now < state["last_time"]:
                raise ValueError("trusted clock regressed")
            pending = self._pending(db, now)
            old = self._existing(db, command)
            if old is not None:
                db.commit()
                return old
            if before_effect is not None:
                # Only a nonblocking session check and monotonic clock may run here.
                checked = before_effect()
                if checked is None:
                    return None
                if not timestamp(checked) or checked < now:
                    raise ValueError("trusted clock regressed")
                now = checked
            if not command["issued_at"] <= now < command["expires_at"]:
                raise ValueError("command outside validity window")
            if len(pending) >= MAX_PENDING:
                raise ValueError("pending receipt limit reached")
            if isinstance(eligible, CommandLease):
                eligible = eligible.current()
            receipt = self._effect(command, now, state, eligible is True)
            self._commit_effect(db, command, state, receipt)
            return receipt

    def _effect(self, command, now, state, eligible):
        kind = command["kind"]
        day = local_day(now)
        if state["day"] is not None and day < state["day"]:
            raise ValueError("trusted quota day regressed")
        if state["day"] != day:
            state["day"], state["bonus_sec"] = day, 0
        allowed = eligible and command["issued_at"] > state["last_issued"]
        added = 0
        if allowed:
            if kind == "lock":
                state["manual_locked"] = True
            elif kind == "unlock":
                state["manual_locked"] = False
            elif kind == "add15":
                state["bonus_sec"] += 900
                added = 900
        state["last_issued"] = max(state["last_issued"], command["issued_at"])
        state["last_time"] = now
        return {"command_id": command["command_id"], "device_id": self.device,
                "status": "applied" if allowed else "rejected", "applied_at": now,
                "manual_locked": state["manual_locked"], "added_sec": added,
                "mode": "synthetic"}

    def _commit_effect(self, db, command, state, receipt):
        cid = command["command_id"]
        record = {"command": command, "receipt": receipt}
        db.execute("UPDATE lab_command_state SET sealed=? WHERE slot=1",
                   (seal_json(state, self.key, self._aad("state")),))
        db.execute("INSERT INTO lab_command_receipt VALUES (?,?,?,0)",
                   (cid, command["expires_at"], seal_json(record, self.key, self._aad(cid))))
        db.commit()

    def _pending(self, db, now):
        if now is not None:
            db.execute("DELETE FROM lab_command_receipt WHERE confirmed=1 AND expires_at<=?", (now,))
        rows = db.execute("""SELECT command_id,expires_at,sealed FROM lab_command_receipt
                             WHERE confirmed=0 ORDER BY rowid LIMIT ?""", (MAX_PENDING+1,)).fetchall()
        if len(rows) > MAX_PENDING:
            raise ValueError("pending receipt limit reached")
        receipts = []
        for cid, expiry, sealed in rows:
            record = self._record(cid, expiry, sealed)
            if now is not None and record["command"]["issued_at"] <= now - RETENTION_US:
                db.execute("DELETE FROM lab_command_receipt WHERE command_id=?", (cid,))
            else:
                receipts.append(record["receipt"])
        return receipts

    def needs_resume(self):
        """Check for work before authentication without opening any sealed receipt."""
        with closing(self._connect()) as db:
            return db.execute("SELECT 1 FROM lab_command_receipt WHERE confirmed=0 LIMIT 1").fetchone() is not None

    def pending(self, *, now=None):
        """Transport and periodic sweeps supply trusted time. No-time reads are local only."""
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE" if now is not None else "BEGIN")
            if now is not None and (not timestamp(now) or now < self._state(db)["last_time"]):
                raise ValueError("invalid or regressed command clock")
            receipts = self._pending(db, now)
            db.commit()
            return receipts

    def confirm(self, ids):
        if not isinstance(ids, list) or len(ids) > MAX_PENDING or not all(valid_command_id(x) for x in ids):
            raise ValueError("invalid receipt confirmation")
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            for cid in ids:
                if db.execute("UPDATE lab_command_receipt SET confirmed=1 WHERE command_id=?",
                              (cid,)).rowcount != 1:
                    raise ValueError("unknown receipt confirmation")
            db.commit()


def synthetic_restricted(state, *, schedule_allowed, quota_allowed, group_allowed, nt6=False):
    """UNLOCK changes manual state only. NT6 always remains exempt in this model."""
    if nt6 is True:
        return False
    return (state["manual_locked"] or not all((schedule_allowed is True,
                                              quota_allowed is True, group_allowed is True)))
