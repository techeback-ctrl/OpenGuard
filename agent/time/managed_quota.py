"""Retain a verified offline policy only during a scoped refresh transport outage."""
from contextlib import nullcontext
import time

from agent.sync.credentials import Credentials
from agent.time.native_runtime import NativeQuota
from shared.commands import local_day


class ManagedQuota(NativeQuota):
    activity=None

    def activity_policy(self,*,active=False):
        with self.lock:
            with self._observations:
                generation,sample=self.generation,self._sample(self.clock())
            if not sample.managed or (active and not sample.active):
                return None
            policy,_=self.runtime.verified_view(sample)
            with self._observations:
                latest=self._sample(self.clock())
                if generation!=self.generation or not latest.managed or (active and not latest.active):
                    return None
            return policy

    def tick(self):
        view=super().tick()
        producer=self.activity
        if producer is not None:
            with self.lock:
                with self._observations:
                    sample=self._sample(self.clock())
                    current=self.status()
                if view["collection"] is not True or current["collection"] is not True or not sample.managed:
                    producer.discard()
                else:
                    if not sample.active or view["restricted"]:
                        producer.foreground(None,None,False)
                    if view["warning_sec"]!=producer.warning or view["restricted"]!=producer.restricted:
                        policy=self.activity_policy()
                        producer.quota(policy["policy_id"] if policy else None,view)
        return view

    def _after_clear(self):
        if self.activity is not None:
            self.activity.discard()

    def _trust_lost(self):
        self.runtime.invalidate("credential_unavailable")
        self.clear("credential_unavailable")

    def ready_for_recheck(self):
        # A signed download can outlive the sample that requested it. A fresh
        # observation permits checking it again, never applying a command.
        with self.lock:
            return self._sample(self.clock()).managed

    def confirm_reconnect(self, token, current):
        with self.lock,self._observations:
            sample, generation = self._sample(self.clock()), self.generation
            if not sample.managed:
                return False

        def guard():
            # Called under the runtime lock. No OS lookup, lock wait or storage here.
            return generation == self.generation and current()

        day = local_day(time.time_ns() // 1000)
        confirmed = self.runtime.synchronize(token, sample, day, reconnect_guard=guard)
        with self.lock:
            if not confirmed and self.runtime.engine.clock.anchor is None and generation == self.generation:
                self.clear("policy_confirmation_failed")
        # Eligibility can perform SQLite reads. Recheck the reconnect guard
        # on both sides without holding the native observation lock.
        return confirmed and guard() and self.eligible() and guard()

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
