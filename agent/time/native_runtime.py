"""Bounded native-session Lab controller; no restriction actuator or activity upload."""
import threading
import time

from agent.sync.command_journal import CommandLease
from agent.time.clock import MAX_AGE
from agent.time.quota import safe_stop
from agent.policy.app_rules import AppDecision
from agent.policy.domain_rules import DomainState
from agent.time.usage import Sample
from agent.time.windows_session import session_active
from shared.commands import local_day

LEASE_NS = 900_000_000
TICK_SECONDS = 0.2
SAMPLE_FIELDS = {"visible","locked","foreground","idle_sec","sampled_ns"}


def valid_sample(value,now):
    return (isinstance(value,dict) and set(value)==SAMPLE_FIELDS
            and all(type(value[k]) is bool for k in ("visible","locked","foreground"))
            and type(value["idle_sec"]) is int and 0<=value["idle_sec"]<=300
            and type(value["sampled_ns"]) is int and value["sampled_ns"]>=0
            and 0<=now-value["sampled_ns"]<LEASE_NS)


class NativeQuota:
    def __init__(self,runtime,session,*,clock=time.monotonic_ns,active=session_active):
        if type(session) is not int or session<=0:
            raise ValueError("explicit interactive session required")
        self.runtime,self.session,self.clock,self.active = runtime,session,clock,active
        self.lock = threading.RLock()
        self.sample = None
        self.generation = 0
        self.last_stamp = -1
        self.blocked,self.sleeping = False,False
        self.view = safe_stop("no_visible_session")
        self.view_at,self.warning_until = -1,-1

    def clear(self,reason):
        with self.lock:
            self.generation += 1
            self.sample = None
            self.view = safe_stop(reason)
            self.view_at,self.warning_until = -1,-1

    def session_event(self,session,event):
        if session!=self.session or event not in range(1,9):
            return
        with self.lock:
            # WTS connect/logon/unlock do not restore a stale observation.
            self.blocked = event not in (1,3,5,8)
            self.last_stamp = max(self.last_stamp,self.clock())
            self.clear("session_transition")

    def power_event(self,event):
        if event not in (4,6,7,18):
            return
        with self.lock:
            self.sleeping = event==4
            self.last_stamp = max(self.last_stamp,self.clock())
            self.clear("power_transition")
            self.runtime.invalidate("power_transition")

    def observe(self,value):
        with self.lock:
            now = self.clock()
            if not valid_sample(value,now) or value["sampled_ns"]<=self.last_stamp:
                return safe_stop("invalid_observation")
            self.last_stamp = value["sampled_ns"]
            self.sample = value.copy()
            if not value["visible"] or value["locked"] or self.blocked or self.sleeping:
                self.clear("session_inactive")
                return self.view.copy()
            return self.status()

    def status(self):
        with self.lock:
            now = self.clock()
            if not self._fresh(now) or not 0<=now-self.view_at<LEASE_NS or not self.active(self.session):
                return safe_stop("observation_unavailable")
            return self.view.copy()

    def _fresh(self,now):
        return (not self.blocked and not self.sleeping and self.sample is not None
                and self.sample["visible"] and not self.sample["locked"]
                and valid_sample(self.sample,now))

    def _sample(self,now):
        if not self._fresh(now) or not self.active(self.session):
            return Sample(False,False,True,self.sleeping,False,300)
        value = self.sample
        return Sample(True,value["foreground"],False,False,True,value["idle_sec"])

    def tick(self):
        with self.lock:
            now = self.clock()
            sample = self._sample(now)
            view = self.runtime.observe(sample)
            if view["warning_sec"] is not None:
                self.warning_until = now+5_000_000_000
            elif (now<self.warning_until and view["mode"]=="allowed"
                  and self.view["warning_sec"] is not None
                  and view["remaining_sec"]<=self.view["warning_sec"]):
                view = {**view,"warning_sec":self.view["warning_sec"]}
            self.view,self.view_at = view,now
            return view.copy()

    def network(self,token):
        with self.lock:
            sample = self._sample(self.clock())
        # Network operations never hold the session lock or debit usage.
        if not self.runtime.synchronize(token,sample,local_day(time.time_ns()//1000)):
            self.clear("policy_confirmation_failed")

    def application_decision(self,identity):
        with self.lock:
            result = self.runtime.application_decision(identity,self._sample(self.clock()))
            # The SQLite read can outlive the visible session's observation.
            if result.mode!="exempt" and not self._sample(self.clock()).managed:
                return AppDecision("safe_stop","scope_unavailable")
            return result

    def domain_state(self):
        with self.lock:
            policy,view = self.runtime.domain_snapshot(self._sample(self.clock()))
            if not self._sample(self.clock()).managed:
                return DomainState.verified(None,None)
            return DomainState.verified(policy,view)

    def _command_context(self):
        """Permit fresh IPC observations during read-only eligibility I/O."""
        clock = self.runtime.engine.clock
        with self.lock:
            sample = self._sample(self.clock())
            context = self.generation, self.runtime.epoch, clock.anchor
            if not sample.managed or context[2] is None:
                return None
        # SQLite may wait on a writer. Do not hold the native observation
        # lock across that read. A new valid sample of the SAME session may
        # renew its lease, but any trust/lifecycle transition fails closed.
        if not self.runtime.eligible(sample):
            return None
        with self.lock:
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
