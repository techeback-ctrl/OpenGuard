"""Caller-owned composition: run local sampling separately from network I/O.

The convenience step is for the synchronous synthetic Lab; production
scheduling must not block local sampling on a network round trip.
"""
import sqlite3

from agent.time.quota import safe_stop
from agent.sync.policy_sync import SyncCycle


class QuotaRuntime:
    def __init__(self,engine,cycle):
        if not isinstance(cycle,SyncCycle) or cycle.policy.cache is not engine.cache:
            raise ValueError("matching authenticated policy cycle required")
        self.engine,self.cycle = engine,cycle
        self.latest = None

    def heartbeat_payload(self,sample,bootstrap_day):
        saved = self.engine.store.snapshot()
        commands = self.engine.journal.state()
        restricted = self.latest is not None and self.latest["restricted"]
        status = "locked" if commands["manual_locked"] or sample.locked or restricted else "online" if sample.active else "idle"
        return {"status":status,"quota_period":saved["day"] or bootstrap_day,
                "quota_used_sec":saved["used_sec"]}

    def step(self,token,sample,bootstrap_day):
        try:
            reply = self.cycle.tick(token,self.heartbeat_payload(sample,bootstrap_day))
            if reply is not None:
                if self.cycle.policy_state not in ("updated","current"):
                    raise ValueError("unverified policy")
                self.engine.confirm(reply)
            elif (self.cycle.heartbeat.state in ("unauthorized","untrusted")
                  or self.cycle.policy_state=="rejected"):
                raise ValueError("authentication or policy rejected")
        except (ValueError,KeyError,sqlite3.Error,OSError):
            self.engine.clock.invalidate()
            self.latest = safe_stop("policy_confirmation_failed",self.engine.clock.anomaly)
            return self.latest
        return self.observe(sample)

    def observe(self,sample):
        """Caller samples locally without waiting for a network request."""
        self.latest = self.engine.tick(sample)
        return self.latest
