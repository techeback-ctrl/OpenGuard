"""Caller-owned quota/policy/heartbeat composition for synthetic acceptance.

No native sensing or restriction actuator. Existing CommandClient writes the
same journal; QuotaEngine reads its committed state atomically with counters.
"""
from agent.time.quota import safe_stop
from agent.sync.policy_sync import SyncCycle
from shared.commands import local_day


class QuotaRuntime:
    def __init__(self,engine,cycle):
        if not isinstance(cycle,SyncCycle) or cycle.policy.cache is not engine.cache:
            raise ValueError("matching authenticated policy cycle required")
        self.engine,self.cycle = engine,cycle

    def heartbeat_payload(self,view,sample,bootstrap_day):
        status = "locked" if view["restricted"] or sample.locked else "online" if sample.active else "idle"
        saved = self.engine.store.snapshot()
        # During bootstrap use the persisted day/usage, never invent a fresh allowance.
        return {"status":status,"quota_period":view["quota_period"] or saved["day"] or bootstrap_day,
                "quota_used_sec":view["used_sec"] if view["used_sec"] is not None else saved["used_sec"]}

    def step(self,token,sample,bootstrap_day):
        view = self.engine.tick(sample)
        reply = self.cycle.tick(token,self.heartbeat_payload(view,sample,bootstrap_day))
        if reply is None:
            if self.cycle.heartbeat.state in ("unauthorized","untrusted") or self.cycle.policy_state=="rejected":
                self.engine.clock.invalidate()
                return safe_stop("authentication_or_policy_rejected",self.engine.clock.anomaly)
            return view
        try:
            if self.cycle.policy_state not in ("updated","current"):
                raise ValueError("unverified policy")
            self.engine.confirm(reply)
        except (ValueError,KeyError):
            self.engine.clock.invalidate()
            return safe_stop("policy_confirmation_failed",self.engine.clock.anomaly)
        return self.engine.tick(sample)
