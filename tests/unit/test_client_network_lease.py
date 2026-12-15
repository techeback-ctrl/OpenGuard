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


def test_authority_exception_releases_active_lease():
    m, plan, backend = fixture()
    initial = backend.values.copy()
    lease = m.NetworkLease(plan, backend)
    locked = domain_rules.DomainState(1, "restricted", ())
    lease.reconcile(locked, lambda: True)

    def unavailable():
        raise OSError("synthetic scope failure")

    with pytest.raises(OSError, match="scope failure"):
        lease.reconcile(locked, unavailable)
    assert backend.values == initial, "RED: authority exception left restrictions active"


def test_failed_restore_cannot_be_reused_as_an_active_lease():
    m, plan, backend = fixture()
    lease = m.NetworkLease(plan, backend)
    locked = domain_rules.DomainState(1, "restricted", ())
    lease.reconcile(locked, lambda: True)
    backend.values["dns6"] = ("2001:db8::99",)
    with pytest.raises(m.RecoveryRequired):
        lease.close()
    assert lease.active
    backend.values["dns6"] = plan.changes[1].after
    with pytest.raises(m.RecoveryRequired):
        lease.reconcile(locked, lambda: True)
    assert not lease.active
    assert all(backend.values[item.key] == item.before for item in plan.changes)


def test_native_bridge_denies_hosted_and_wrong_confirmation(monkeypatch):
    from tools import windows_client_network as native

    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("OGK_CLIENT_NETWORK_LAB", "1")
    with pytest.raises(PermissionError):
        native.require_client_admin(native.CONFIRMATION)
    monkeypatch.delenv("GITHUB_ACTIONS")
    with pytest.raises(PermissionError):
        native.require_client_admin("not-confirmed")


def test_fixed_client_dns_never_enabled_by_default_or_on_hosted(monkeypatch):
    from agent.dns import listener

    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("OGK_CLIENT_NETWORK_LAB", "1")
    with pytest.raises(ValueError):
        listener.validate_bind("::1", 53)
    with pytest.raises(ValueError):
        listener.validate_bind("127.0.0.1", 53, client_lab=True)
    with pytest.raises(ValueError):
        listener.validate_bind("0.0.0.0", 53, client_lab=True)


def test_native_bridge_only_transitions_exact_plan_and_checks_readback(monkeypatch):
    from tools import windows_client_network as native
    m, plan, _ = fixture()
    monkeypatch.setattr(native, "require_client_admin", lambda _: None)
    monkeypatch.setattr(native, "resolver_ready", lambda: True)
    backend = native.WindowsClientBackend(plan, "S-1-5-21-1-2-3-1001",
                                          "a"*64, native.CONFIRMATION)
    calls = []
    recorded = []
    backend.receipt = SimpleNamespace(mark=lambda key: recorded.append(key),
                                      attempted=lambda: recorded.copy())

    def invoke(action, **fields):
        calls.append((action, fields))
        return {"value": ["127.0.0.1"]}

    monkeypatch.setattr(backend, "_invoke", invoke)
    item = plan.changes[0]
    backend.change(item, item.before, item.after)
    assert calls == [("change", {"key": "dns4", "before": item.before, "after": item.after})]
    assert recorded == ["dns4"]
    with pytest.raises(ValueError):
        backend.change(item, item.before, ("192.0.2.99",))
    with pytest.raises(ValueError):
        backend.read(replace(item, key="unowned"))
    monkeypatch.setattr(native, "resolver_ready", lambda: False)
    with pytest.raises(m.RecoveryRequired, match="NT6"):
        backend.change(item, item.before, item.after)
    monkeypatch.setattr(backend, "_invoke", lambda *_args, **_kwargs: {"value": ["192.0.2.53"]})
    backend.change(item, item.after, item.before)  # release must not depend on resolver health


def test_recovery_does_not_adopt_unrecorded_changes():
    m, plan, backend = fixture()
    first, second = plan.changes[:2]
    backend.values[first.key] = first.after
    backend.values[second.key] = second.after
    m.NetworkLease(plan, backend).recover([first.key])
    assert backend.values[first.key] == first.before
    assert backend.values[second.key] == second.after
    with pytest.raises(ValueError):
        m.NetworkLease(plan, backend).recover(["unowned"])


def test_receipt_exclusive_and_exact_recovery_identity(tmp_path, monkeypatch):
    from contextlib import nullcontext
    from tools import windows_client_receipt as receipts

    def directory(path, *, create=True):
        if create:
            path.mkdir(exist_ok=True)
        assert path.is_dir()
        return path

    monkeypatch.setattr(receipts, "current_sid", lambda: "synthetic")
    monkeypatch.setattr(receipts, "private_directory", directory)
    monkeypatch.setattr(receipts, "verify_private", lambda *args, **kwargs: None)
    monkeypatch.setattr(receipts, "own_created_objects", nullcontext)
    root = tmp_path / "receipt"
    scope = {"adapter": GUID, "run_id": RUN}
    record = receipts.RecoveryReceipt(scope, ["dns4", "dns6"], root=root)
    record.begin()
    record.mark("dns4")
    record.mark("dns4")
    assert record.attempted() == ["dns4"]
    with pytest.raises(ValueError, match="existing recovery"):
        receipts.RecoveryReceipt(scope, ["dns4", "dns6"], root=root).begin()
    with pytest.raises(ValueError, match="identity mismatch"):
        receipts.RecoveryReceipt({**scope, "run_id": GUID}, ["dns4", "dns6"],
                                  root=root).attempted()
    (root / "attempt-dns4").write_bytes(b"foreign")
    with pytest.raises(ValueError, match="operation mismatch"):
        record.finish()
    assert (root / "lease.json").is_file()
    (root / "attempt-dns4").write_bytes(record.raw)
    with pytest.raises(ValueError, match="unrestored recovery"):
        record.finish()
    record.clear("dns4")
    assert record.attempted() == []
    record.finish()
    assert not list(root.iterdir())
