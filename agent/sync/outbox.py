"""Encrypted, bounded SQLite outbox with one durable immutable pending batch."""
import time
import uuid
from threading import RLock
from contextlib import closing, contextmanager

from agent.storage.database import connect_store, create_store, require_tables
from agent.sync.request_retry import RequestRetry
from shared.commands import timestamp, valid_command_id
from shared.deletion import deletion_ack
from shared.events import (ANCHOR_US, BATCH_MAX, QUEUE_MAX, RETENTION_US, domain_allowlist,
                           event_eligible, receipt_for, validate_event, validate_state)
from shared.policy import canonical, valid_id, valid_key
from shared.policy_crypto import open_json, seal_json


class StaleBatch(ValueError):
    """A valid ACK arrived after local retention invalidated the pending batch."""


class Outbox:
    def __init__(self, path, device, child, storage_key, domains, *, synthetic=False,
                 clock=time.monotonic, initialize=None):
        if synthetic is not True or not valid_id(device) or not valid_id(child) or not valid_key(storage_key):
            raise ValueError("explicit synthetic outbox scope and key required")
        self.path, self.device, self.child, self.key = path, device, child, storage_key
        self.domains, self.clock = domain_allowlist(domains), clock
        self.anchor, self.last_tick = None, None
        self.generation,self.collection_floor = None,None
        self._time_lock = RLock()
        self.request_retry = RequestRetry(self)
        create = create_store(path, initialize)
        with closing(self._connect(create=create)) as db:
            db.execute("BEGIN IMMEDIATE")
            if create:
                self._initialize(db)
            else:
                require_tables(db, "sync_state", "outbox_event", "pending_batch", "retention_floor")
            state = self._state(db)
            self.request_retry.initialize(db)
            if state is not None:
                if db.execute("SELECT 1 FROM retention_floor WHERE slot=1").fetchone() is None:
                    raise ValueError("missing outbox retention floor")
                pending = self._batch_meta(db)
                if pending is not None:
                    for key in pending[2]:
                        if db.execute("SELECT 1 FROM outbox_event WHERE event_key=?", (key,)).fetchone() is None:
                            raise ValueError("pending batch lost an event")
                self._prune(db, state["server_time_utc"], state["deleted_through"])
            db.commit()

    def _initialize(self, db):
        db.execute("""CREATE TABLE sync_state (
            slot INTEGER PRIMARY KEY CHECK(slot=1), sealed BLOB NOT NULL) STRICT""")
        db.execute("""CREATE TABLE outbox_event (
            event_key TEXT PRIMARY KEY NOT NULL, ts INTEGER NOT NULL,
            interval_start INTEGER NOT NULL, sealed BLOB NOT NULL) STRICT""")
        db.execute("""CREATE TABLE pending_batch (
            slot INTEGER PRIMARY KEY CHECK(slot=1), sealed BLOB NOT NULL) STRICT""")
        db.execute("""CREATE TABLE retention_floor (
            slot INTEGER PRIMARY KEY CHECK(slot=1), sealed BLOB NOT NULL) STRICT""")
        db.execute("INSERT INTO sync_state VALUES (1,?)", (seal_json(None, self.key, self._aad("state")),))

    def _connect(self, *, create=False):
        db = connect_store(self.path, create=create)
        try:
            if db.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
                raise RuntimeError("outbox WAL required")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA secure_delete=ON")
            return db
        except BaseException:
            db.close()
            raise

    def _aad(self, purpose):
        return b"OGK-OUTBOX-LAB-V1\0" + canonical([self.device, self.child, purpose])

    def _state(self, db):
        row = db.execute("SELECT sealed FROM sync_state WHERE slot=1").fetchone()
        if row is None:
            raise ValueError("missing synchronization state")
        value = open_json(row[0], self.key, self._aad("state"))
        return None if value is None else validate_state(value, self.device, self.child)

    def estimated_now(self):
        with self._time_lock:
            return self._estimated_now()

    def _estimated_now(self):
        tick = self.clock()
        if self.last_tick is not None and tick < self.last_tick:
            self.anchor = None
            self.collection_floor = None
        self.last_tick = tick
        if self.anchor is None:
            return None
        server, received = self.anchor
        elapsed = int((tick-received)*1_000_000)
        if not 0 <= elapsed <= ANCHOR_US:
            self.anchor = None
            self.collection_floor = None
            return None
        return server+elapsed

    @staticmethod
    def check_progress(old, state):
        if old is None:
            return
        a, b = old["current_generation"], state["current_generation"]
        if b < a or state["server_time_utc"] < old["server_time_utc"]:
            raise ValueError("sync state regressed")
        before, after = old["deleted_through"], state["deleted_through"]
        if (a == b and before != after) or (before is not None and (after is None or after < before)):
            raise ValueError("deletion cutoff regressed")

    @contextmanager
    def report_snapshot(self, state, previous):
        """Read the committed deletion boundary and count together. Never reconcile from a view."""
        with self._time_lock, closing(self._connect()) as db:
            db.execute("BEGIN")
            stored = self._state(db)
            if state is not None:
                validate_state(state, self.device, self.child)
                self.check_progress(stored, state)
                self.check_progress(previous, state)
            local_generation = stored["current_generation"] if stored is not None else 0
            known = state if state is not None else previous
            if known is not None and known["current_generation"] > local_generation:
                yield None
            else:
                yield db.execute("SELECT count(*) FROM outbox_event").fetchone()[0]

    def reconcile(self, state, *, not_before=None):
        with self._time_lock:
            return self._reconcile(state, not_before=not_before)

    def _reconcile(self, state, *, not_before=None):
        validate_state(state, self.device, self.child)
        if not_before is not None and state["server_time_utc"] < not_before:
            raise ValueError("server time regressed against current anchor")
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            old = self._state(db)
            self.check_progress(old, state)
            if old is None or old["current_generation"] != state["current_generation"]:
                db.execute("DELETE FROM pending_batch")
            removed = self._prune(db, state["server_time_utc"], state["deleted_through"])
            db.execute("UPDATE sync_state SET sealed=? WHERE slot=1",
                       (seal_json(state, self.key, self._aad("state")),))
            db.commit()
        tick = self.clock()
        self.anchor, self.last_tick = (state["server_time_utc"], tick), tick
        if self.collection_floor is None or self.generation!=state["current_generation"]:
            self.collection_floor=state["server_time_utc"]
        self.generation = state["current_generation"]
        return removed

    def deletion_ack(self):
        """Derive ACK from durable local state, never a merely received request."""
        now = self.estimated_now()
        if now is None:
            raise ValueError("trusted deletion state unavailable")
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._state(db)
            if state is None:
                raise ValueError("authenticated deletion state required")
            ack = deletion_ack(state)
            if ack is None:
                return None
            self._prune(db, now, state["deleted_through"])
            rows = db.execute("SELECT event_key,ts,interval_start,sealed FROM outbox_event").fetchall()
            for row in rows:
                value, start = self._read_event(row)
                if not event_eligible(value, start, now, state["deleted_through"]):
                    raise ValueError("unreconciled local activity")
            db.commit()
            return ack

    def _floor(self, db, now):
        """Persist the greatest previously trusted cleanup time; not a reboot clock."""
        row = db.execute("SELECT sealed FROM retention_floor WHERE slot=1").fetchone()
        old = None if row is None else open_json(row[0], self.key, self._aad("retention_floor"))
        if old is not None and (type(old) is not int or old < 0 or old >= 2**63):
            raise ValueError("invalid retention floor")
        if old is not None and old >= now:
            return old
        db.execute("""INSERT INTO retention_floor VALUES (1,?)
                       ON CONFLICT(slot) DO UPDATE SET sealed=excluded.sealed""",
                   (seal_json(now, self.key, self._aad("retention_floor")),))
        return now

    def _prune(self, db, now, cutoff):
        now = self._floor(db, now)
        self.request_retry.prune(db, now)
        removed = db.execute("DELETE FROM outbox_event WHERE ts<=?", (now-RETENTION_US,)).rowcount
        if cutoff is not None:
            removed += db.execute("DELETE FROM outbox_event WHERE interval_start<=?", (cutoff,)).rowcount
        if removed:
            db.execute("DELETE FROM pending_batch")
        return removed

    def collection_stamp(self):
        """Transient authenticated generation/time, never a wall-clock fallback."""
        with self._time_lock:
            now = self._estimated_now()
            return None if now is None or self.generation is None else (self.generation, now)

    @contextmanager
    def collection(self):
        """Keep an observed timestamp and its durable insert on one anchor.

        No transport I/O occurs here. A concurrent deletion/reanchor must
        either precede the observation or follow its committed insertion.
        """
        with self._time_lock:
            yield self.collection_stamp()

    def enqueue(self, event_key, event, interval_start):
        return self._enqueue(event_key,event,interval_start,None)

    def enqueue_observed(self,event_key,event,interval_start,generation,*,current=None):
        """Internal producer only: authenticated generation and optional live-source guard."""
        if type(generation) is not int or generation<0 or current is not None and not callable(current):
            raise ValueError("invalid collection generation or guard")
        return self._enqueue(event_key,event,interval_start,generation,current=current)

    def _enqueue(self,event_key,event,interval_start,generation,*,current=None):
        if not valid_command_id(event_key):
            raise ValueError("stable event UUID required")
        value = validate_event(event, interval_start, self.domains, self.device, self.child)
        with self._time_lock:
            now = self._estimated_now()
            if (now is None or generation is None and interval_start<self.anchor[0]
                    or generation is not None and (generation!=self.generation
                        or self.collection_floor is None or interval_start<self.collection_floor)):
                raise ValueError("trusted collection interval unavailable")
            return self._enqueue_transaction(event_key,value,interval_start,now,generation,current=current)

    def _enqueue_transaction(self,event_key,value,interval_start,now,generation,*,current=None):
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            # The writer wait can outlive the native lease or owning session.
            if current is not None and current() is not True:
                return False
            state = self._state(db)
            if (state is None or generation is not None and generation!=state["current_generation"]
                    or not event_eligible(value, interval_start, now, state["deleted_through"])):
                raise ValueError("activity outside trusted retention or deletion scope")
            self._prune(db, now, state["deleted_through"])
            row = db.execute("SELECT event_key,ts,interval_start,sealed FROM outbox_event WHERE event_key=?",
                             (event_key,)).fetchone()
            record = [value, interval_start]
            if row is not None:
                if self._read_event(row) != record:
                    raise ValueError("conflicting event key")
                db.commit()
                return False
            if db.execute("SELECT count(*) FROM outbox_event").fetchone()[0] >= QUEUE_MAX:
                raise ValueError("outbox capacity reached")
            ts = value["ts"]
            db.execute("INSERT INTO outbox_event VALUES (?,?,?,?)",
                       (event_key, ts, interval_start, seal_json(record, self.key,
                        self._aad([event_key, ts, interval_start]))))
            # Roll back the whole insertion if the live source was invalidated.
            if current is not None and current() is not True:
                return False
            db.commit()
            return True

    def _read_event(self, row):
        key, ts, start, sealed = row
        record = open_json(sealed, self.key, self._aad([key, ts, start]))
        if not isinstance(record, list) or len(record) != 2 or record[1] != start:
            raise ValueError("invalid persisted event")
        event = validate_event(record[0], start, self.domains, self.device, self.child)
        if event["ts"] != ts:
            raise ValueError("invalid persisted timestamp")
        return [event, start]

    def _batch_meta(self, db):
        row = db.execute("SELECT sealed FROM pending_batch WHERE slot=1").fetchone()
        if row is None:
            return None
        meta = open_json(row[0], self.key, self._aad("batch"))
        if not isinstance(meta, list) or len(meta) != 3:
            raise ValueError("invalid persisted batch shape")
        bid, generation, keys = meta
        state = self._state(db)
        if (not valid_command_id(bid) or not timestamp(generation) or state is None
                or generation != state["current_generation"]
                or not isinstance(keys, list) or not 1 <= len(keys) <= BATCH_MAX
                or not all(valid_command_id(key) for key in keys) or len(set(keys)) != len(keys)):
            raise ValueError("invalid persisted batch metadata")
        return meta

    def _build(self, db, meta):
        bid, gen, keys = meta
        events, context = [], []
        for key in keys:
            row = db.execute("SELECT event_key,ts,interval_start,sealed FROM outbox_event WHERE event_key=?",
                             (key,)).fetchone()
            if row is None:
                raise ValueError("pending batch lost an event")
            event, start = self._read_event(row)
            events.append(event)
            context.append({"event_key": key, "interval_start": start})
        return {"idempotency_key": bid, "deletion_generation": gen, "events": events,
                "reconciliation_context": context}

    def prepare(self):
        now = self.estimated_now()
        if now is None:
            raise ValueError("trusted sync state unavailable")
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._state(db)
            if state is None:
                raise ValueError("authenticated deletion state required")
            self._prune(db, now, state["deleted_through"])
            meta = self._batch_meta(db)
            if meta is None:
                keys = [r[0] for r in db.execute("SELECT event_key FROM outbox_event ORDER BY rowid LIMIT ?",
                                                 (BATCH_MAX,))]
                if not keys:
                    db.commit()
                    return None
                meta = [str(uuid.uuid4()), state["current_generation"], keys]
                db.execute("INSERT INTO pending_batch VALUES (1,?)",
                           (seal_json(meta, self.key, self._aad("batch")),))
            batch = self._build(db, meta)
            db.commit()
            return batch

    def confirm(self, receipt, batch):
        if (not isinstance(receipt, dict) or receipt != receipt_for(batch)
                or type(receipt.get("accepted_count")) is not int
                or type(receipt.get("deletion_generation")) is not int):
            raise ValueError("unmatched durable ACK")
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            meta = self._batch_meta(db)
            if meta is None or self._build(db, meta) != batch:
                raise StaleBatch("ACK no longer matches pending batch")
            for key in meta[2]:
                db.execute("DELETE FROM outbox_event WHERE event_key=?", (key,))
            db.execute("DELETE FROM pending_batch")
            db.commit()

    def cleanup(self):
        now = self.estimated_now()
        if now is None:
            raise ValueError("trusted cleanup time unavailable")
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._state(db)
            removed = self._prune(db, now, state["deleted_through"])
            db.commit()
            return removed

    def retention_cleanup(self):
        """Independent sweep; never trust OS wall time after loss of anchor."""
        with self._time_lock, closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._state(db)
            now = self._estimated_now()
            if state is None:
                return "deferred"
            self._prune(db, now if now is not None else state["server_time_utc"],
                        state["deleted_through"])
            db.commit()
            return "ok" if now is not None else "deferred"

    def count(self):
        with closing(self._connect()) as db:
            return db.execute("SELECT count(*) FROM outbox_event").fetchone()[0]
