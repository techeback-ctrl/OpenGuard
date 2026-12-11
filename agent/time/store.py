"""One encrypted operational counter, sharing the existing command journal transaction."""
from contextlib import closing
from datetime import date

from shared.policy_crypto import open_json,seal_json

INITIAL = {"day":None,"used_sec":0,"floor_us":-1,"paid_second":-1,
           "grace_until":None,"last_remaining":None,"clock_anomaly":False}


class QuotaStore:
    def __init__(self,journal,*,initialize=False):
        self.journal = journal
        with closing(journal._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE IF NOT EXISTS lab_quota_state (
                slot INTEGER PRIMARY KEY CHECK(slot=1), sealed BLOB NOT NULL) STRICT""")
            if db.execute("SELECT 1 FROM lab_quota_state WHERE slot=1").fetchone() is None:
                if initialize is not True:
                    raise ValueError("quota state missing; explicit enrollment initialization required")
                db.execute("INSERT INTO lab_quota_state VALUES (1,?)",
                           (self.seal(INITIAL),))
            self.read(db)
            db.commit()

    def seal(self,state):
        return seal_json(state,self.journal.key,self.journal._aad("quota-state-v1"))

    def read(self,db):
        row = db.execute("SELECT sealed FROM lab_quota_state WHERE slot=1").fetchone()
        if row is None:
            raise ValueError("missing operational counter")
        state = open_json(row[0],self.journal.key,self.journal._aad("quota-state-v1"))
        if (not isinstance(state,dict) or set(state)!=set(INITIAL)
                or type(state["clock_anomaly"]) is not bool
                or type(state["used_sec"]) is not int or not 0<=state["used_sec"]<=86400
                or any(type(state[k]) is not int or state[k]<-1 for k in ("floor_us","paid_second"))
                or any(state[k] is not None and (type(state[k]) is not int or state[k]<0)
                       for k in ("grace_until","last_remaining"))):
            raise ValueError("invalid operational counter")
        day = state["day"]
        if day is not None and (not isinstance(day,str) or date.fromisoformat(day).isoformat()!=day):
            raise ValueError("invalid quota period")
        if day is None and state!=INITIAL:
            raise ValueError("invalid initial counter")
        if state["paid_second"]>state["floor_us"]//1_000_000:
            raise ValueError("reservation ahead of trusted time")
        return state

    def snapshot(self):
        with closing(self.journal._connect()) as db:
            return self.read(db)

    def save(self,db,state):
        db.execute("UPDATE lab_quota_state SET sealed=? WHERE slot=1",(self.seal(state),))
