"""Retain a verified offline policy only during a scoped refresh transport outage."""
from contextlib import nullcontext

from agent.sync.credentials import Credentials
from agent.time.native_runtime import NativeQuota


class ManagedQuota(NativeQuota):
    activity=None

    def activity_policy(self,*,active=False):
        with self.lock:
            sample=self._sample(self.clock())
            if active and not sample.active:
                return None
            policy,_=self.runtime.verified_view(sample)
            return policy

    def tick(self):
        view=super().tick()
        producer=self.activity
        if producer is not None:
            with self.lock:
                sample=self._sample(self.clock())
                if view["collection"] is not True or not sample.managed:
                    producer.discard()
                else:
                    if not sample.active or view["restricted"]:
                        producer.foreground(None,None,False)
                    if view["warning_sec"]!=producer.warning or view["restricted"]!=producer.restricted:
                        policy=self.activity_policy()
                        producer.quota(policy["policy_id"] if policy else None,view)
        return view

    def clear(self,reason):
        super().clear(reason)
        if self.activity is not None:
            self.activity.discard()

    def _trust_lost(self):
        self.runtime.invalidate("credential_unavailable")
        self.clear("credential_unavailable")

    def sync(self,stop,credentials):
        managed = isinstance(credentials, Credentials)
        watch = credentials.watch_trust(self._trust_lost) if managed else nullcontext()
        missing = False
        with watch:
            while not stop.is_set():
                if managed:
                    cache = self.runtime.engine.cache
                    token, interrupted = credentials.policy_access(cache.device, cache.child)
                else:
                    token, interrupted = credentials(), False
                if token is not None:
                    self.network(token)
                    missing = False
                elif not interrupted:
                    if not missing:
                        self.runtime.invalidate("credential_unavailable")
                    self.clear("credential_unavailable")
                    missing = True
                # The sampler still checks clock expiry, UI visibility and scope every tick.
                stop.wait(1)
