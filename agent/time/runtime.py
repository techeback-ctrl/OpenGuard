"""Caller-owned quota sampling and independently scheduled authenticated sync."""
import sqlite3
from contextlib import closing, contextmanager
from threading import Lock, RLock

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
        self.sync_lock = Lock()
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

    def synchronize(self,token,sample,bootstrap_day,*,reconnect_guard=None):
        # Only one exchange owns the heartbeat schedule and policy cache at a time.
        # Never wait for this lock while holding a sampler or credential lock.
        with self.lock:
            epoch = self.epoch
        with self.sync_lock:
            return self._synchronize(token,sample,bootstrap_day,epoch,reconnect_guard)

    def _synchronize(self,token,sample,bootstrap_day,epoch,guard):
        receipt_tick = None

        def received():
            nonlocal receipt_tick
            # Same monotonic clock domain as TrustedClock; no wall-clock inference.
            receipt_tick = self.engine.clock.mono()

        try:
            # The request and policy fetch must not block local observation.
            with self.lock:
                if epoch != self.epoch or (guard is not None and not guard()):
                    return False
                payload = self.heartbeat_payload(sample,bootstrap_day)
            reply = self.cycle.tick(token,payload,on_receipt=received,reconnect=guard is not None)
            with self.lock:
                if epoch!=self.epoch:
                    return False
                if reply is not None:
                    if self.cycle.policy_state not in ("updated","current"):
                        raise ValueError("unverified policy")
                    if receipt_tick is None:
                        raise ValueError("missing authenticated receipt time")
                    if guard is not None and not guard():
                        return False
                    self.engine.confirm(reply,received_ns=receipt_tick)
                elif (self.cycle.heartbeat.state in ("unauthorized","untrusted")
                      or self.cycle.policy_state=="rejected"):
                    raise ValueError("authentication or policy rejected")
            return reply is not None or guard is None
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

    def observe_current(self,current):
        """Sample at the writer boundary, not before a potentially slow lock wait."""
        with self.lock:
            self.latest = self.engine.tick_current(current)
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
        """Keep the sampler lease, but read command effects committed since its tick."""
        with self.lock:
            deadline = (self.latest or {}).get("valid_until_us")
            if type(deadline) is not int:
                return None,safe_stop("untrusted_state")
            policy,view = self.engine.policy_view(sample)
            try:
                stamp = self.engine.clock.read() if policy is not None else None
            except (ValueError,OverflowError,OSError):
                stamp = None
            if (policy is None or stamp is None or stamp[0]>=deadline
                    or self.latest_version!=stamp[1] or policy["version"]!=stamp[1]):
                return None,safe_stop("untrusted_state")
            return policy,view

    def application_decision(self,identity,sample):
        policy,view = self.verified_view(sample)
        return evaluate(identity,policy["app_rules"] if policy else [],view,
                        authorized=policy is not None)

    def domain_snapshot(self,sample):
        with self.lock:
            return self.engine.policy_view(sample)
