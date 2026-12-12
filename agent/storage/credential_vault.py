"""Core-owned Windows credential vault: DPAPI key, private ACL, encrypted SQLite."""
import secrets
from contextlib import closing

from agent.storage.acl import current_sid,private_directory,verify_private
from agent.storage.database import connect_store
from agent.storage.keys import load_key
from agent.sync.credentials import valid_record
from shared.policy import canonical,valid_hash
from shared.policy_crypto import open_json,seal_json
from shared.transport_policy import trusted_pins

PREFIX=b"OGK-CREDENTIAL-VAULT-V1\0"


class CredentialVault:
    def __init__(self,directory,transport,*,initialize=False):
        pins = trusted_pins(transport.pin)
        self.root=private_directory(directory)
        self.path=self.root/"credentials.db"
        self.owner=current_sid()
        self.aad=PREFIX+canonical([transport.host,transport.port,pins])
        exists=self.path.exists()
        if not exists and initialize is not True:
            raise ValueError("credential vault missing")
        if exists:
            verify_private(self.path,self.owner)
        self.key=load_key(self.root,"credential-vault",initialize=initialize and not exists)
        with closing(self._connect(create=not exists)) as db:
            db.execute("BEGIN IMMEDIATE")
            if not exists:
                db.execute("CREATE TABLE credential_state(slot INTEGER PRIMARY KEY CHECK(slot=1),sealed BLOB NOT NULL) STRICT")
                db.execute("INSERT INTO credential_state VALUES (1,?)",
                           (seal_json({"fingerprint":secrets.token_hex(32),"record":None},self.key,self.aad),))
            state=self._state(db)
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
        value=open_json(row[0],self.key,self.aad)
        if (not isinstance(value,dict) or set(value)!={"fingerprint","record"}
                or not valid_hash(value["fingerprint"]) or value["record"] is not None and not valid_record(value["record"])):
            raise ValueError("invalid credential state")
        return value

    def read(self):
        with closing(self._connect()) as db:
            return self._state(db)["record"]

    def save(self,previous,value):
        if not valid_record(value):
            raise ValueError("invalid credential record")
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            current=self._state(db)
            if current["record"]!=previous:
                raise ValueError("credential writer conflict")
            current["record"]=value
            db.execute("UPDATE credential_state SET sealed=? WHERE slot=1",(seal_json(current,self.key,self.aad),))
            db.commit()
