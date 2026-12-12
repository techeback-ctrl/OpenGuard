"""Application gate for explicitly registered, cooperative Lab-owned applications.

No arbitrary PID control, process killing, machine lock or persistence.
The local Lab fixture owns the launch/close lifecycle and confirms exit.
"""
from dataclasses import dataclass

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

    def reconcile(self,identity,owned):
        """Only the explicit Lab-owned cooperative close interface is accepted.

        'closed' requires a verified transition from running to exited after
        a bounded close request. Never report success on timeout or error.
        """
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
            if owned.request_close() is True and not owned.running():
                return AppOutcome("closed",result.reason)
        except (OSError,ValueError,RuntimeError):
            pass
        return AppOutcome("unverified",result.reason)
