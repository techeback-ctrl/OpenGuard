"""Retain a verified offline policy only during a scoped refresh transport outage."""
from contextlib import nullcontext
import time

from agent.sync.credentials import Credentials
from agent.time.native_runtime import NativeQuota
from agent.time.clock import MAX_AGE
from agent.policy.domain_rules import DomainState
from agent.policy.app_rules import AppDecision, evaluate
from shared.commands import local_day


class ManagedQuota(NativeQuota):
    activity=None
    foreground_name=None

    def applied_version(self):
        """Confirm a published native sample and its still-valid signed policy."""
        context = self.activity_context()
        if context is None:
            return None
        policy = self.activity_policy()
        _, _, anchor = context
        if policy and context == self.activity_context() and anchor[2] == policy["version"]:
            return policy["version"]
        return None

    def activity_policy(self,*,active=False):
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

    def dns_activity_context(self):
        return self.activity_context()

    def activity_context(self):
        """Transient authority for owned activity, never a quota grant."""
        with self._observations:
            clock=self.runtime.engine.clock
            anchor=clock.anchor
            if (anchor is None or not 0<=clock.mono()-anchor[1]<MAX_AGE*1000
                    or self.runtime.latest_version!=anchor[2]
                    or self.status()["collection"] is not True):
                return None
            return self.generation,self.runtime.epoch,anchor

    def collect_app_denial(self,context,generation,identity,reason,*,live):
        """Verify the same denial without extending the sampler reservation."""
        with self.lock:
            producer=self.activity

            def current():
                return (producer is not None and producer is self.activity and live()
                        and context is not None and self.activity_context()==context)

            if type(generation) is not int or not current():
                return False
            policy,view=self.runtime.domain_snapshot(self._sample(self.clock()))
            if policy is None or policy["version"]!=self.runtime.latest_version:
                return False
            decision=evaluate(identity,policy["app_rules"],view,authorized=True)
            if decision!=AppDecision("block",reason) or not current():
                return False
            return producer.blocked_app(policy["policy_id"],identity,
                                        expected_generation=generation,current=current)

    def collect_dns_activity(self,context,generation,name,blocked,snapshot,*,live):
        """Reauthorize the exact DNS decision, not the previous reserved second."""
        with self.lock:
            producer=self.activity

            def current():
                return (producer is not None and producer is self.activity and live()
                        and context is not None and self.dns_activity_context()==context
                        and self.runtime.latest_version==snapshot.version)

            if type(generation) is not int or not current() or snapshot.mode=="safe_stop":
                return False
            # policy_view checks the signed cache, authenticated clock, durable
            # counter floor and latest command/schedule state without charging.
            # Its result must match the resolver's snapshot. The prior tick's
            # next-second deadline is a reservation boundary, not a fresh DNS
            # authorization; do not extend it or reuse its policy decision.
            policy,view=self.runtime.domain_snapshot(self._sample(self.clock()))
            if DomainState.verified(policy,view)!=snapshot or not current():
                return False
            return producer.dns(policy["policy_id"],name,blocked,
                                expected_generation=generation,current=current)

    def _foreground(self, producer, sample, view, observed):
        if self.foreground_name is None:
            if not sample.active or view["restricted"]:
                producer.foreground(None, None, False)
            return
        context = self.activity_context()
        if context is None or observed is None:
            producer.discard()
            return

        pid = observed.get("foreground_pid")

        def current():
            with self._observations:
                return (producer is self.activity and context == self.activity_context()
                        and self.sample is not None and self.sample.get("foreground_pid") == pid)

        if not sample.active or view["restricted"] or pid is None:
            producer.observe_name(None, None, guard=current)
            return
        name = self.foreground_name(pid, observed["sampled_ns"])
        # A signed policy read can straddle a paid second. Re-evaluate read-only
        # without extending the quota reservation or charging another second.
        policy, decision = self.runtime.domain_snapshot(sample)
        if not policy or policy["version"] != context[2][2]:
            producer.discard()
            return
        if decision["mode"] not in ("allowed", "grace"):
            name = None
        if current():
            producer.observe_name(policy["policy_id"], name, guard=current)

    def tick(self):
        view=super().tick()
        producer=self.activity
        if producer is not None:
            with self.lock:
                with self._observations:
                    sample=self._sample(self.clock())
                    observed=self.sample
                    current=self.status()
                if view["collection"] is not True or current["collection"] is not True or not sample.managed:
                    producer.discard()
                else:
                    self._foreground(producer, sample, current, observed)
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
        if not (confirmed and guard() and self.eligible() and guard()):
            return False
        # A session restored during the download can still have a safe-stop
        # snapshot. Re-evaluate through the same serialized sampler before a
        # command can run. The journal charges at most once per active second.
        with self.lock:
            if not guard():
                return False
            if self.status()["mode"] == "safe_stop" and self.tick()["mode"] == "safe_stop":
                return False
        return guard()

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
