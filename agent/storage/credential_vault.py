"""Core-owned Windows credential vault: DPAPI key, private ACL, encrypted SQLite."""
import secrets
import re
from contextlib import closing

from agent.storage.acl import current_sid,private_directory,verify_private
from agent.storage.database import connect_store
from agent.storage.keys import load_key
from agent.sync.credentials import valid_record
from shared.policy import canonical,valid_hash,valid_key
from shared.policy_crypto import open_json,seal_json
from shared.transport_policy import trusted_pins

PREFIX=b"OGK-CREDENTIAL-VAULT-V1\0"


def checked_binding(value):
    required = {"fingerprint", "record"}
    if (not isinstance(value, dict) or not required <= value.keys()
            or not value.keys() <= required | {"binding_status", "policy_key", "runtime_slot"}
            or not valid_hash(value["fingerprint"])):
        raise ValueError("invalid credential state")
    record = value["record"]
    if record is not None and not valid_record(record):
        raise ValueError("invalid credential state")
    if "runtime_slot" in value and (not record or not isinstance(value["runtime_slot"], str)
            or not re.fullmatch("[a-f0-9]{24}", value["runtime_slot"])):
        raise ValueError("invalid runtime directory")
    if "policy_key" in value and "binding_status" not in value:
        raise ValueError("invalid protected policy key binding")
    # An old paired vault cannot prove it has never used its runtime.
    status = value.setdefault("binding_status", "unpaired" if record is None else "claimed")
    allowed = ("unpaired",) if record is None else ("pending", "claimed")
    if status not in allowed:
        raise ValueError("invalid credential state")
    if "policy_key" in value:
        key = value["policy_key"]
        if record is None or not valid_hash(key) or key == "0"*64:
            raise ValueError("invalid protected policy key")
    return value


class CredentialVault:
    def __init__(self,directory,transport,*,initialize=False,runtime_exists=None):
        pins = trusted_pins(transport.pin)
        self.root=private_directory(directory, create=initialize)
        self.path=self.root/"credentials.db"
        self.owner=current_sid()
        self.aad=PREFIX+canonical([transport.host,transport.port,pins])
        exists=self.path.exists()
        if not exists and (initialize is not True or any(self.root.iterdir())):
            raise ValueError("credential vault missing")
        if exists:
            verify_private(self.path,self.owner)
        self.key=load_key(self.root,"credential-vault",initialize=initialize and not exists)
        with closing(self._connect(create=not exists)) as db:
            db.execute("BEGIN IMMEDIATE")
            if not exists:
                db.execute("CREATE TABLE credential_state(slot INTEGER PRIMARY KEY CHECK(slot=1),sealed BLOB NOT NULL) STRICT")
                empty = {"fingerprint": secrets.token_hex(32), "record": None, "binding_status": "unpaired"}
                db.execute("INSERT INTO credential_state VALUES (1,?)", (seal_json(empty,self.key,self.aad),))
            state=self._state(db)
            self.runtime_name = "runtime"
            if "runtime_slot" in state:
                from agent.sync.lab_config import existing_directory
                self.runtime_name = "runtime-" + state["runtime_slot"]
                runtime_exists = existing_directory(self.root.parent / self.runtime_name)
            self.runtime_exists = runtime_exists
            if runtime_exists is not None and runtime_exists != (state["binding_status"] == "claimed"):
                raise ValueError("inconsistent runtime storage")
            self.fingerprint=state["fingerprint"]
            db.commit()

    def _connect(self, *, create=False):
        db=connect_store(self.path, create=create)
        try:
            verify_private(self.path,self.owner)
            if db.execute("PRAGMA journal_mode=WAL").fetchone()!=("wal",):
                raise ValueError("credential vault WAL required")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA secure_delete=ON")
            for suffix in ("-wal","-shm"):
                path=self.root/("credentials.db"+suffix)
                if path.exists():
                    verify_private(path,self.owner)
            return db
        except BaseException:
            db.close()
            raise

    def _state(self,db):
        row=db.execute("SELECT sealed FROM credential_state WHERE slot=1").fetchone()
        if row is None:
            raise ValueError("credential state missing")
        return checked_binding(open_json(row[0],self.key,self.aad))

    def _writer(self, db, previous):
        db.execute("BEGIN IMMEDIATE")
        current = self._state(db)
        if current["fingerprint"] != self.fingerprint or current["record"] != previous:
            raise ValueError("credential writer conflict")
        return current

    def _commit(self, db, state):
        blob = seal_json(state, self.key, self.aad)
        db.execute("UPDATE credential_state SET sealed=? WHERE slot=1", (blob,))
        if db.execute("SELECT sealed FROM credential_state WHERE slot=1").fetchone() != (blob,):
            raise ValueError("credential update failed")
        db.commit()

    def authorize_runtime(self, record, *, initialize):
        """Commit the sole pending claim before creating any runtime files."""
        if not valid_record(record) or type(initialize) is not bool:
            raise ValueError("paired runtime required")
        with closing(self._connect()) as db:
            current = self._writer(db, record)
            if current["binding_status"] != ("pending" if initialize else "claimed"):
                raise ValueError("inconsistent runtime storage")
            if initialize:
                current["binding_status"] = "claimed"
                self._commit(db, current)
            else:
                db.commit()

    def policy_key(self, record):
        """Read only the existing scope; a claimed runtime cannot acquire a new key."""
        if not valid_record(record):
            raise ValueError("paired runtime required")
        with closing(self._connect()) as db:
            current = self._state(db)
            if current["fingerprint"] != self.fingerprint or current["record"] != record:
                raise ValueError("credential binding changed")
            key = current.get("policy_key")
            if key is not None:
                return bytes.fromhex(key)
            if current["binding_status"] != "pending":
                raise ValueError("protected policy key missing")
            return None

    def save_policy_key(self, record, key):
        if not valid_record(record) or not valid_key(key) or key == bytes(32):
            raise ValueError("invalid protected policy key")
        with closing(self._connect()) as db:
            current = self._writer(db, record)
            previous = current.get("policy_key")
            if previous is not None:
                if previous != key.hex():
                    raise ValueError("policy key replacement refused")
                db.commit()
                return
            if current["binding_status"] != "pending":
                raise ValueError("protected policy key missing")
            current["policy_key"] = key.hex()
            self._commit(db, current)

    def read(self):
        with closing(self._connect()) as db:
            return self._state(db)["record"]

    def save(self,previous,value):
        if not valid_record(value):
            raise ValueError("invalid credential record")
        with closing(self._connect()) as db:
            current = self._writer(db, previous)
            if previous is None:
                current["binding_status"] = "pending"
            elif any(previous[k] != value[k] for k in ("device_id", "child_id")):
                raise ValueError("credential binding changed")
            current["record"]=value
            self._commit(db, current)

    def replace_revoked(self, previous, value):
        """Switch the sealed binding atomically. Never reopen a previous outbox."""
        from agent.sync.lab_config import existing_directory
        if not valid_record(previous) or not valid_record(value) or previous["device_id"] == value["device_id"]:
            raise ValueError("new device required")
        slot = secrets.token_hex(12)
        name = "runtime-" + slot
        with closing(self._connect()) as db:
            self._writer(db, previous)
            if existing_directory(self.root.parent / name):
                raise ValueError("runtime directory already exists")
            self._commit(db, {"fingerprint": self.fingerprint, "record": value,
                              "binding_status": "pending", "runtime_slot": slot})
        self.runtime_name, self.runtime_exists = name, False
