"""Bounded network transaction for one explicitly authorized disposable Client Lab.

The fixed synthetic endpoints exclude school, emergency, administration and
the control plane. No general Internet block or OS changes are performed by
this module. A local native adapter implements the compare/change contract.
"""
from dataclasses import dataclass
from uuid import UUID

from agent.policy.domain_rules import DomainState


class RecoveryRequired(RuntimeError):
    """A change could not be verified or safely restored; stop and inspect."""


@dataclass(frozen=True)
class Rule:
    name: str
    protocol: str
    addresses: tuple
    ports: tuple


@dataclass(frozen=True)
class Change:
    key: str
    before: object
    after: object


@dataclass(frozen=True)
class Plan:
    adapter: str
    run_id: str
    changes: tuple


def canonical_uuid(value):
    if type(value) is not str or str(UUID(value)) != value:
        raise ValueError("canonical Lab identity required")
    return value


def make_plan(adapter, run_id):
    adapter, run_id = canonical_uuid(adapter), canonical_uuid(run_id)
    if adapter == run_id:
        raise ValueError("separate adapter and run identities required")
    changes = [
        Change("dns4", ("192.0.2.53",), ("127.0.0.1",)),
        Change("dns6", ("2001:db8::53",), ("::1",)),
    ]
    for destination, addresses, ports in (
        ("ordinary", ("192.0.2.80", "2001:db8::80"), (80, 443)),
        ("resolver", ("192.0.2.54", "2001:db8::54"), (53, 443, 853)),
    ):
        for protocol in ("TCP", "UDP"):
            key = destination + "-" + protocol.lower()
            name = "OGK-Lab-" + run_id + "-" + key
            changes.append(Change(key, None, Rule(name, protocol, addresses, ports)))
    return Plan(adapter, run_id, tuple(changes))


class NetworkLease:
    """One local owner; recheck current authority before each native write.

    Restoration compares the exact expected value, never overwrites foreign
    drift, and attempts every other owned restoration even after a failure.
    Native cmdlets are not an OS-level atomic CAS; exclusive Lab ownership and
    independent admin recovery remain prerequisites for live execution.
    """
    def __init__(self, plan, backend):
        if not isinstance(plan, Plan) or plan != make_plan(plan.adapter, plan.run_id):
            raise ValueError("fixed Lab plan required")
        self.plan, self.backend = plan, backend
        self._owned = []
        self._needs_recovery = False

    @property
    def active(self):
        return bool(self._owned)

    def _restore(self, item):
        current = self.backend.read(item)
        if current != item.before:
            if current != item.after:
                raise RecoveryRequired("foreign change")
            self.backend.change(item, item.after, item.before)
            if self.backend.read(item) != item.before:
                raise RecoveryRequired("restoration not verified")
        confirmed = getattr(self.backend, "restored", None)
        if callable(confirmed):
            confirmed(item)

    def close(self):
        failed = []
        for item in reversed(self._owned):
            try:
                self._restore(item)
            except Exception:
                failed.append(item)
        self._owned = list(reversed(failed))
        self._needs_recovery = bool(failed)
        if failed:
            raise RecoveryRequired("owned restoration incomplete; preserve foreign state")

    def recover(self, attempted=None):
        """Explicit recovery of operations recorded before native mutation."""
        keys = tuple(item.key for item in self.plan.changes)
        selected = keys if attempted is None else tuple(attempted)
        if len(set(selected)) != len(selected) or any(key not in keys for key in selected):
            raise ValueError("unknown recovery operation")
        self._owned = [item for item in self.plan.changes if item.key in selected]
        self.close()

    def _activate(self, live):
        if any(self.backend.read(item) != item.before for item in self.plan.changes):
            raise RecoveryRequired("baseline unavailable; do not adopt existing changes")
        try:
            for item in self.plan.changes:
                if live() is not True:
                    self.close()
                    return
                if self.backend.read(item) != item.before:
                    raise RecoveryRequired("baseline changed before apply")
                # Track before calling: native operation may change then fail.
                self._owned.append(item)
                self.backend.change(item, item.before, item.after)
                if self.backend.read(item) != item.after:
                    raise RecoveryRequired("native change not verified")
            if live() is not True:
                self.close()
        except BaseException as error:
            try:
                self.close()
            except RecoveryRequired:
                error.add_note("independent admin recovery required")
            raise

    def reconcile(self, state, live):
        if not isinstance(state, DomainState) or not callable(live):
            self.close()
            raise ValueError("verified current policy scope required")
        try:
            if state.mode != "restricted" or live() is not True:
                self.close()
                return
            if self._needs_recovery:
                raise RecoveryRequired("previous restoration incomplete")
            if self.active:
                if (tuple(self._owned) != self.plan.changes
                        or any(self.backend.read(item) != item.after for item in self._owned)):
                    raise RecoveryRequired("active lease drift")
                return
            self._activate(live)
        except BaseException as error:
            try:
                self.close()
            except RecoveryRequired:
                error.add_note("independent admin recovery required")
            raise
