"""T030/T045/T050/T086: transactional, narrowly scoped Client adapter contract."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from agent.policy import domain_rules

GUID = "b7836f72-9917-4b49-8b6f-03e7288c3cd8"
RUN = "977e4fa7-8387-4d75-9c0c-74ea37d4801b"


def implementation():
    from agent.policy import client_network
    return client_network


class Backend:
    """Simulates compare-and-change, including an operation which changed then failed."""
    def __init__(self, plan):
        self.plan = plan
        self.values = {item.key: item.before for item in plan.changes}
        self.events = []
        self.fail = None

    def read(self, item):
        return self.values[item.key]

    def change(self, item, before, after):
        assert self.values[item.key] == before
        self.events.append((item.key, before, after))
        self.values[item.key] = after
        if self.fail == item.key:
            self.fail = None
            raise OSError("synthetic failure after change")


def fixture():
    module = implementation()
    plan = module.make_plan(GUID, RUN)
    backend = Backend(plan)
    return module, plan, backend


def test_plan_is_exact_and_excludes_nt6():
    m, plan, backend = fixture()
    assert plan.adapter == GUID and plan.run_id == RUN
    assert len(plan.changes) == 6
    assert [item.key for item in plan.changes[:2]] == ["dns4", "dns6"]
    assert plan.changes[0].after == ("127.0.0.1",)
    assert plan.changes[1].after == ("::1",)
    rules = [item.after for item in plan.changes[2:]]
    assert {rule.protocol for rule in rules} == {"TCP", "UDP"}
    assert {rule.addresses for rule in rules} == {
        ("192.0.2.80", "2001:db8::80"), ("192.0.2.54", "2001:db8::54")}
    assert all("Any" not in rule.addresses and rule.ports for rule in rules)
    assert len({rule.name for rule in rules}) == 4


def test_lock_unlock_add15_and_safe_stop_do_not_touch_foreign_state():
    m, plan, backend = fixture()
    lease = m.NetworkLease(plan, backend)
    live = lambda: True
    baseline = backend.values.copy()
    backend.values["unrelated"] = "admin-owned"
    lease.reconcile(domain_rules.DomainState(1, "allowed", ()), live)
    assert backend.values == {**baseline, "unrelated": "admin-owned"}
    lease.reconcile(domain_rules.DomainState(1, "restricted", ()), live)
    assert all(backend.values[item.key] == item.after for item in plan.changes)
    prior = len(backend.events)
    lease.reconcile(domain_rules.DomainState(1, "restricted", ()), live)
    assert len(backend.events) == prior  # ADD15 with manual lock does not unlock.
    lease.reconcile(domain_rules.DomainState(1, "allowed", ()), live)
    assert backend.values == {**baseline, "unrelated": "admin-owned"}
    lease.reconcile(domain_rules.DomainState(2, "restricted", ()), live)
    lease.reconcile(domain_rules.DomainState(0, "safe_stop", ()), live)
    assert backend.values == {**baseline, "unrelated": "admin-owned"}


@pytest.mark.parametrize("position", range(6))
def test_partial_apply_rolls_back_even_after_mutating_then_failing(position):
    m, plan, backend = fixture()
    baseline = backend.values.copy()
    backend.fail = plan.changes[position].key
    lease = m.NetworkLease(plan, backend)
    with pytest.raises(OSError):
        lease.reconcile(domain_rules.DomainState(1, "restricted", ()), lambda: True)
    assert backend.values == baseline


def test_loss_of_live_scope_mid_apply_releases_owned_changes():
    m, plan, backend = fixture()
    baseline = backend.values.copy()
    lease = m.NetworkLease(plan, backend)
    lease.reconcile(domain_rules.DomainState(1, "restricted", ()),
                    lambda: len(backend.events) < 2)
    assert backend.values == baseline
    assert not lease.active


def test_foreign_drift_is_not_overwritten_but_other_owned_changes_are_released():
    m, plan, backend = fixture()
    lease = m.NetworkLease(plan, backend)
    lease.reconcile(domain_rules.DomainState(1, "restricted", ()), lambda: True)
    backend.values["dns4"] = ("192.0.2.99",)
    with pytest.raises(m.RecoveryRequired):
        lease.close()
    assert backend.values["dns4"] == ("192.0.2.99",)
    assert all(backend.values[item.key] == item.before for item in plan.changes[1:])


def test_recovery_uses_exact_plan_after_process_restart():
    m, plan, backend = fixture()
    for item in plan.changes:
        backend.values[item.key] = item.after
    m.NetworkLease(plan, backend).recover()
    assert all(backend.values[item.key] == item.before for item in plan.changes)


def test_fresh_activation_refuses_existing_state_even_if_identical():
    m, plan, backend = fixture()
    first = plan.changes[-1]
    backend.values[first.key] = first.after
    with pytest.raises(m.RecoveryRequired):
        m.NetworkLease(plan, backend).reconcile(domain_rules.DomainState(1, "restricted", ()),
                                                lambda: True)
    assert not backend.events


@pytest.mark.parametrize("adapter,run", [("invalid", RUN), (GUID, "*"), (GUID, GUID)])
def test_invalid_or_ambiguous_identity(adapter, run):
    with pytest.raises(ValueError):
        implementation().make_plan(adapter, run)
