"""Caller-owned quota sampling and independently scheduled authenticated sync."""
import sqlite3
from contextlib import closing, contextmanager
from threading import RLock

from agent.time.quota import safe_stop
from agent.policy.app_rules import evaluate
from agent.sync.policy_sync import SyncCycle


class QuotaRuntime:
    def __init__(self,engine,cycle):
        if not isinstance(cycle,SyncCycle) or cycle.policy.cache is not engine.cache:
            raise ValueError("matching authenticated policy cycle required")
        self.engine,self.cycle = engine,cycle
        self.latest = None
        self.latest_version = None
        self.lock = RLock()
        self.epoch = 0

    @contextmanager
    def sampling_session(self):
        """Keep WAL files open for the sampler lifetime, without a transaction.

        Each operation still opens its own connection, verifies encrypted
        state and commits with the original durability settings. The two idle
        handles are owned and closed by the sampler thread.
        """
        with closing(self.engine.journal._connect()), closing(self.engine.cache._connect()):
            yield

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
        receipt_tick = None

        def received():
            nonlocal receipt_tick
            # Same monotonic clock domain as TrustedClock; no wall-clock inference.
            receipt_tick = self.engine.clock.mono()

        try:
            # The request and policy fetch must not block local observation.
            with self.lock:
                epoch = self.epoch
                payload = self.heartbeat_payload(sample,bootstrap_day)
            reply = self.cycle.tick(token,payload,on_receipt=received)
            with self.lock:
                if epoch!=self.epoch:
                    return False
                if reply is not None:
                    if self.cycle.policy_state not in ("updated","current"):
                        raise ValueError("unverified policy")
                    if receipt_tick is None:
                        raise ValueError("missing authenticated receipt time")
                    self.engine.confirm(reply,received_ns=receipt_tick)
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
            stamp = self.engine.clock.read()
            self.latest_version = stamp[1] if stamp is not None else None
            return self.latest

    def eligible(self,sample):
        with self.lock:
            return self.engine.command_eligible(sample)

    def invalidate(self,reason):
        with self.lock:
            self.epoch += 1
            self.engine.clock.invalidate()
            self.latest = safe_stop(reason)

    def verified_view(self,sample):
        """Snapshot while holding the runtime lock; no accounting side effects."""
        with self.lock:
            try:
                stamp = self.engine.clock.read()
                policy = self.engine.cache.current()
                view = self.latest or safe_stop("startup")
                deadline = view.get("valid_until_us")
                authorized = (sample.managed and sample.visible and not sample.locked
                              and not sample.sleeping and not sample.nt6 and stamp is not None
                              and policy is not None and self.latest_version==stamp[1]==policy["version"]
                              and type(deadline) is int and stamp[0]<deadline)
                if authorized:
                    return policy,view.copy()
            except (ValueError,sqlite3.Error,OSError):
                pass
            return None,safe_stop("untrusted_state")

    def application_decision(self,identity,sample):
        policy,view = self.verified_view(sample)
        return evaluate(identity,policy["app_rules"] if policy else [],view,
                        authorized=policy is not None)

    def domain_snapshot(self,sample):
        with self.lock:
            return self.engine.policy_view(sample)
