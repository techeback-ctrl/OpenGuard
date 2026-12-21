"""Bounded native-session Lab controller; no restriction actuator or activity upload."""
import threading
import time

from agent.sync.command_journal import CommandLease
from agent.time.clock import MAX_AGE, SAMPLE_US, SECOND
from agent.time.quota import safe_stop
from agent.policy.app_rules import AppDecision
from agent.policy.desktop_apps import parent_rule
from agent.policy.domain_rules import DomainState
from agent.time.usage import Sample
from agent.time.windows_session import session_active
from shared.commands import local_day

LEASE_NS = 900_000_000
TICK_SECONDS = SAMPLE_US / SECOND
SAMPLE_FIELDS = {"visible","locked","foreground","idle_sec","sampled_ns"}


def valid_sample(value,now):
    if not isinstance(value, dict) or set(value) not in (SAMPLE_FIELDS, SAMPLE_FIELDS | {"foreground_pid"}):
        return False
    pid = value.get("foreground_pid")
    if "foreground_pid" in value and (type(pid) is not int or not 0 < pid <= 0xffffffff
            or not value["visible"] or value["locked"] or not value["foreground"] or value["idle_sec"] == 300):
        return False
    return (all(type(value[k]) is bool for k in ("visible","locked","foreground"))
            and type(value["idle_sec"]) is int and 0<=value["idle_sec"]<=300
            and type(value["sampled_ns"]) is int and value["sampled_ns"]>=0
            and 0<=now-value["sampled_ns"]<LEASE_NS)


class NativeQuota:
    def __init__(self,runtime,session,*,clock=time.monotonic_ns,active=session_active):
        if type(session) is not int or session<=0:
            raise ValueError("explicit interactive session required")
        self.runtime,self.session,self.clock,self.active = runtime,session,clock,active
        self.lock = threading.RLock()
        # Native observations must not wait for SQLite or policy I/O.
        self._observations = threading.RLock()
        self.sample = None
        self.generation = 0
        self.last_stamp = -1
        self.blocked,self.sleeping = False,False
        self.view = safe_stop("no_visible_session")
        self.view_at,self.warning_until = -1,-1

    def _clear_locked(self,reason):
        self.generation += 1
        self.sample = None
        self.view = safe_stop(reason)
        self.view_at,self.warning_until = -1,-1

    def _after_clear(self):
        """Optional source cleanup, never under the observation lock."""

    def clear(self,reason):
        with self._observations:
            self._clear_locked(reason)
        self._after_clear()

    def session_event(self,session,event):
        if session!=self.session or event not in range(1,9):
            return
        with self._observations:
            self.blocked = event not in (1,3,5,8)
            self.last_stamp = max(self.last_stamp,self.clock())
            self._clear_locked("session_transition")
        self._after_clear()

    def power_event(self,event):
        if event not in (4,6,7,18):
            return
        # Serialize clock invalidation with the decision worker, but never
        # keep the observation lock during runtime/producer operations.
        with self.lock:
            with self._observations:
                self.sleeping = event==4
                self.last_stamp = max(self.last_stamp,self.clock())
                self._clear_locked("power_transition")
            self.runtime.invalidate("power_transition")
        self._after_clear()

    def observe(self,value):
        with self._observations:
            now = self.clock()
            if not valid_sample(value,now) or value["sampled_ns"]<=self.last_stamp:
                return safe_stop("invalid_observation")
            self.last_stamp = value["sampled_ns"]
            self.sample = value.copy()
            if value["visible"] and not value["locked"] and not self.blocked and not self.sleeping:
                return self.status()
            self._clear_locked("session_inactive")
            result = self.view.copy()
        self._after_clear()
        return result

    def status(self):
        with self._observations:
            now = self.clock()
            if not self._fresh(now) or not 0<=now-self.view_at<LEASE_NS or not self.active(self.session):
                return safe_stop("observation_unavailable")
            return self.view.copy()

    def _fresh(self,now):
        return (not self.blocked and not self.sleeping and self.sample is not None
                and self.sample["visible"] and not self.sample["locked"]
                and valid_sample(self.sample,now))

    def _sample(self,now):
        with self._observations:
            if not self._fresh(now) or not self.active(self.session):
                return Sample(False,False,True,self.sleeping,False,300)
            value = self.sample
            return Sample(True,value["foreground"],False,False,True,value["idle_sec"])

    def visible_session_generation(self):
        with self._observations:
            return self.generation if self._sample(self.clock()).managed else None

    def _publish_tick(self,generation,now,view):
        with self._observations:
            if generation!=self.generation:
                return self.view.copy()
            if view["warning_sec"] is not None:
                self.warning_until = now+5_000_000_000
            elif (now<self.warning_until and view["mode"]=="allowed"
                  and self.view["warning_sec"] is not None
                  and view["remaining_sec"]<=self.view["warning_sec"]):
                view = {**view,"warning_sec":self.view["warning_sec"]}
            self.view,self.view_at = view,now
            return self.view.copy()

    def tick(self):
        with self.lock:
            with self._observations:
                generation = self.generation
            observed_at = self.clock()

            def current():
                nonlocal observed_at
                with self._observations:
                    observed_at = self.clock()
                    if generation!=self.generation:
                        return Sample(False,False,True,self.sleeping,False,300)
                    return self._sample(observed_at)

            # Production runtime selects the sample after the durable writer
            # transaction is acquired. Lightweight synthetic recorders retain
            # the original single-sample interface.
            observe_current = getattr(self.runtime,"observe_current",None)
            view = observe_current(current) if callable(observe_current) else self.runtime.observe(current())
            return self._publish_tick(generation,observed_at,view)

    def network(self,token):
        with self.lock:
            sample = self._sample(self.clock())
        # Network operations never hold the session lock or debit usage.
        if not self.runtime.synchronize(token,sample,local_day(time.time_ns()//1000)):
            self.clear("policy_confirmation_failed")

    def _decision_sample(self):
        # A new observation alone cannot renew a pre-interruption decision.
        now = self.clock()
        if self.view["mode"] == "safe_stop" or not 0 <= now-self.view_at < LEASE_NS:
            return Sample(False,False,True,self.sleeping,False,300)
        return self._sample(now)

    def application_decision(self,identity):
        return self._checked_decision(identity, self.runtime.application_decision)

    def parent_application_decision(self, target):
        def decide(app, sample):
            return parent_rule(app, *self.runtime.verified_view(sample))
        return self._checked_decision(target, decide)

    def _checked_decision(self, identity, decide):
        with self._observations:
            generation,sample = self.generation,self._decision_sample()
        result = decide(identity, sample)
        # The SQLite read can outlive the visible session's observation.
        with self._observations:
            if result.mode!="exempt" and (generation!=self.generation or not self._decision_sample().managed):
                return AppDecision("safe_stop","scope_unavailable")
        return result

    def domain_state(self):
        with self._observations:
            generation,sample = self.generation,self._decision_sample()
        policy,view = self.runtime.domain_snapshot(sample)
        with self._observations:
            if generation!=self.generation or not self._decision_sample().managed:
                return DomainState.verified(None,None)
        return DomainState.verified(policy,view)

    def _command_context(self):
        """Permit fresh IPC observations during read-only eligibility I/O."""
        clock = self.runtime.engine.clock
        with self._observations:
            sample = self._sample(self.clock())
            context = self.generation, self.runtime.epoch, clock.anchor
            if not sample.managed or context[2] is None:
                return None
        # SQLite may wait on a writer. Do not hold the native observation
        # lock across that read. A new valid sample of the SAME session may
        # renew its lease, but any trust/lifecycle transition fails closed.
        if not self.runtime.eligible(sample):
            return None
        with self._observations:
            if (context != (self.generation, self.runtime.epoch, clock.anchor)
                    or not self._sample(self.clock()).managed):
                return None
            return context

    def eligible(self):
        return self._command_context() is not None

    def command_lease(self):
        context = self._command_context()
        if context is None:
            return False
        generation, epoch, anchor = context
        clock = self.runtime.engine.clock

        def current():
            # The journal owns the write transaction. Do not take sampler locks,
            # access SQLite again or query the OS from this callback.
            sample = self.sample
            return (sample is not None and valid_sample(sample, self.clock())
                    and sample["visible"] and not sample["locked"]
                    and anchor is not None and 0 <= clock.mono()-anchor[1] < MAX_AGE*1000
                    and clock.anchor == anchor and self.runtime.epoch == epoch
                    and not self.blocked and not self.sleeping and self.generation == generation)

        return CommandLease(current)

    def run(self,stop):
        try:
            with self.runtime.sampling_session():
                while not stop.is_set():
                    start = time.monotonic()
                    self.tick()
                    stop.wait(max(0,TICK_SECONDS-(time.monotonic()-start)))
        finally:
            self.clear("service_stopped")

    def sync(self,stop,credentials):
        while not stop.is_set():
            self.network(credentials())
            stop.wait(1)
