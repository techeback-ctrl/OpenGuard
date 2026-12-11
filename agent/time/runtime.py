"""Caller-owned quota sampling and independently scheduled authenticated sync."""
import sqlite3
from threading import RLock

from agent.time.quota import safe_stop
from agent.sync.policy_sync import SyncCycle


class QuotaRuntime:
    def __init__(self,engine,cycle):
        if not isinstance(cycle,SyncCycle) or cycle.policy.cache is not engine.cache:
            raise ValueError("matching authenticated policy cycle required")
        self.engine,self.cycle = engine,cycle
        self.latest = None
        self.lock = RLock()
        self.epoch = 0

    def heartbeat_payload(self,sample,bootstrap_day):
        with self.lock:
            saved = self.engine.store.snapshot()
            commands = self.engine.journal.state()
            restricted = self.latest is not None and self.latest["restricted"]
            status = "idle" if not sample.managed or not sample.visible else (
                "locked" if commands["manual_locked"] or sample.locked or restricted else
                "online" if sample.active else "idle")
            return {"status":status,"quota_period":saved["day"] or bootstrap_day,
                    "quota_used_sec":saved["used_sec"]}

    def synchronize(self,token,sample,bootstrap_day):
        try:
            # The request and policy fetch must not block local observation.
            with self.lock:
                epoch = self.epoch
                payload = self.heartbeat_payload(sample,bootstrap_day)
            reply = self.cycle.tick(token,payload)
            with self.lock:
                if epoch!=self.epoch:
                    return False
                if reply is not None:
                    if self.cycle.policy_state not in ("updated","current"):
                        raise ValueError("unverified policy")
                    self.engine.confirm(reply)
                elif (self.cycle.heartbeat.state in ("unauthorized","untrusted")
                      or self.cycle.policy_state=="rejected"):
                    raise ValueError("authentication or policy rejected")
            return True
        except (ValueError,KeyError,sqlite3.Error,OSError):
            with self.lock:
                self.engine.clock.invalidate()
                self.latest = safe_stop("policy_confirmation_failed",self.engine.clock.anomaly)
            return False

    def step(self,token,sample,bootstrap_day):
        if not self.synchronize(token,sample,bootstrap_day):
            return self.latest
        return self.observe(sample)

    def observe(self,sample):
        with self.lock:
            self.latest = self.engine.tick(sample)
            return self.latest

    def eligible(self,sample):
        with self.lock:
            return self.engine.command_eligible(sample)

    def invalidate(self,reason):
        with self.lock:
            self.epoch += 1
            self.engine.clock.invalidate()
            self.latest = safe_stop(reason)
