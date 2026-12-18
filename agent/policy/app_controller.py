"""Application gate for explicitly registered, cooperative Lab-owned applications.

No arbitrary PID control, process killing, machine lock or persistence.
The local Lab fixture owns the launch/close lifecycle and confirms exit.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from threading import Lock

from agent.policy.app_rules import AppDecision,AppIdentity


@dataclass(frozen=True)
class AppOutcome:
    state: str
    reason: str


class AppController:
    def __init__(self,decide,*,synthetic=False):
        if synthetic is not True or not callable(decide):
            raise ValueError("explicit authorized application Lab required")
        self.decide = decide

    def admission(self,identity):
        if not isinstance(identity,AppIdentity):
            raise ValueError("registered application identity required")
        decision = self.decide(identity)
        if not isinstance(decision,AppDecision):
            return AppOutcome("unavailable","invalid_decision")
        if decision.mode=="block":
            return AppOutcome("launch_denied",decision.reason)
        if decision.mode in ("allow","exempt","safe_stop"):
            return AppOutcome("not_restricted",decision.reason)
        return AppOutcome("unavailable","invalid_decision")

    def reconcile(self,identity,owned,*,current=None):
        """Only the explicit Lab-owned cooperative close interface is accepted.

        'closed' requires a verified transition from running to exited after
        a bounded close request. Never report success on timeout or error.
        """
        if current is not None and current() is not True:
            return AppOutcome("not_restricted","scope_unavailable")
        result = self.admission(identity)
        if result.state!="launch_denied":
            return result
        try:
            if owned.identity!=identity or not owned.running():
                return AppOutcome("unavailable","target_unavailable")
            # An owned process probe can span UNLOCK, expiry or loss of visibility.
            result = self.admission(identity)
            if result.state!="launch_denied":
                return result
            if owned.identity!=identity:
                return AppOutcome("unavailable","target_unavailable")
            if current is not None and current() is not True:
                return AppOutcome("not_restricted","scope_unavailable")
            if owned.request_close() is True and not owned.running():
                return AppOutcome("closed",result.reason)
        except (OSError,ValueError,RuntimeError):
            pass
        return AppOutcome("unverified",result.reason)


@dataclass(eq=False)
class Registration:
    identity: AppIdentity
    target: object
    active: bool = True
    outcome: AppOutcome | None = None


class OwnedApplications:
    """Transient registry of explicitly supplied cooperative Lab children.

    No enumeration, arbitrary PID/path lookup, elevation or persistence.
    A close is attempted only while registration and service scope are live.
    """
    def __init__(self, controller, *, on_outcome=None):
        if not isinstance(controller, AppController):
            raise ValueError("owned application controller required")
        self.controller = controller
        self.on_outcome = on_outcome
        self._entries = []
        self._lock = Lock()

    @contextmanager
    def watch(self, identity, owned):
        if (not isinstance(identity, AppIdentity) or owned.identity != identity
                or not callable(owned.running) or not callable(owned.request_close)):
            raise ValueError("explicit matching owned application required")
        entry = Registration(identity, owned)
        with self._lock:
            if len(self._entries) >= 16 or any(item.target is owned for item in self._entries):
                raise ValueError("owned application registry unavailable")
            self._entries.append(entry)
        try:
            yield entry
        finally:
            with self._lock:
                entry.active = False
                self._entries.remove(entry)

    def poll(self, live):
        with self._lock:
            entries = tuple(self._entries)
        for entry in entries:
            def current():
                return entry.active and live() is True
            if entry.outcome is not None or not current():
                continue
            outcome = self.controller.reconcile(entry.identity, entry.target, current=current)
            # Never retry a failed cooperative close continuously, or claim
            # success without the controller's verified exit.
            if current() and outcome.state in ("closed", "unavailable", "unverified"):
                entry.outcome = outcome
                if self.on_outcome is not None:
                    self.on_outcome(entry.identity,outcome)

    def run(self, stop):
        try:
            while not stop.is_set():
                self.poll(lambda: not stop.is_set())
                stop.wait(0.25)
        finally:
            # A registration belongs to this service lifetime only.
            with self._lock:
                for entry in self._entries:
                    entry.active = False
