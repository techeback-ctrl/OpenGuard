"""A partial Lab restart must not initialize new quota, receipts or sync state."""
import sqlite3
import threading
from contextlib import closing
from types import SimpleNamespace

import pytest

from agent.service import product
from agent.service.runtime import ServiceRuntime
from agent.time.clock import SECOND, TrustedClock
from agent.time.usage import Sample
from shared.commands import command_expiry
from shared.policy import sign_policy
from tools.scm_lab import product_runtime as host

NOW = 1796880000000000
DEVICE = "9116822b-9e2b-41c3-946c-aa8673ef3b14"
ITEM = "c92f58a3-1b07-4a12-b2be-a2f43dd550d2"
ACTIVE = Sample(True, True, False, False, True, 0)


def publish(engine, signing, clock):
    policy = {"policy_id": "policy", "version": 1, "scope": {"device_id": DEVICE, "child_id": "child"},
              "quota": {"weekday_sec": 1, "weekend_sec": 1}, "schedule": "1"*336,
              "app_rules": [], "domain_rules": [], "safety_constraints": {"nt6_required": True}}
    engine.cache.accept(sign_policy(policy, signing))
    engine.clock = TrustedClock(clock, clock)
    engine.confirm({"server_time_utc": NOW, "latest_policy_version": 1, "pending_commands": []})
    assert engine.tick(ACTIVE)["used_sec"] == 1


def populated(core):
    service = core.runtime
    engine = service.quota.runtime.engine
    box = service.sync.sync.outbox
    ticks = [0]
    publish(engine, core.signing_key, lambda: ticks[0])
    ticks[0] = 61*SECOND*1000
    assert engine.tick(ACTIVE)["reason"] == "quota_exhausted"
    now = NOW + 61*SECOND
    entry = {"command_id": ITEM, "device_id": DEVICE, "kind": "lock", "issued_at": now,
             "expires_at": command_expiry("lock", now)}
    receipt = engine.journal.apply(entry, now, eligible=True)
    box.reconcile({**core.credentials.scope(), "server_time_utc": now,
                   "current_generation": 0, "deleted_through": None})
    assert service.quota.activity.dns("policy", "school.test", False)
    return engine.store.snapshot(), receipt, box.prepare()


@pytest.fixture
def saved(tmp_path, synthetic_agent_storage, monkeypatch):
    launches, visits = [], []
    def start(service, stop, ready):
        launches.append(service)
        return "composed"

    def enrollment(route, data):
        visits.append(route)
        return {"device_id": DEVICE, "child_id": "child", "refresh_token": "r"*43,
                "access_token": "a"*43, "expires_in": 900}
    wire = SimpleNamespace(host="localhost", port=8443, pin="0"*64, cafile="fixture", enrollment=enrollment)
    monkeypatch.setattr(ServiceRuntime, "run", start)
    def open_core(initialize=False):
        return product.ProductRuntime(tmp_path/"Góc #1%a", wire, "ogk-report-restart", ("fixture", 1),
                                      b"p"*32, ("school.test",), initialize=initialize, synthetic=True)
    first = open_core(True)
    assert first.pair("ABCD2345", True)["paired"]
    assert first._run_agent(threading.Event()) == "composed"
    state, receipt, batch = populated(first)
    return SimpleNamespace(root=first.root, data=first.root/"runtime", open=open_core, core=first,
                           state=state, receipt=receipt, batch=batch, launches=launches, visits=visits)


def refused(saved):
    with pytest.raises((ValueError, sqlite3.DatabaseError)):
        saved.open()._run_agent(threading.Event())
    assert len(saved.launches) == 1 and saved.visits == ["/enroll"]


def recovered(saved):
    core = saved.open()
    assert core._run_agent(threading.Event()) == "composed"
    engine = core.runtime.quota.runtime.engine
    assert engine.journal.state()["manual_locked"] and engine.journal.pending() == [saved.receipt]
    assert engine.store.snapshot() == saved.state and engine.cache.current()["version"] == 1
    box = core.runtime.sync.sync.outbox
    assert box.count() == 1
    box.reconcile({**core.credentials.scope(), "server_time_utc": NOW + 62*SECOND,
                   "current_generation": 0, "deleted_through": None})
    assert box.prepare() == saved.batch
    assert engine.tick(ACTIVE)["mode"] == "safe_stop"
    engine.confirm({"server_time_utc": NOW + 62*SECOND, "latest_policy_version": 1, "pending_commands": []})
    assert engine.tick(ACTIVE)["reason"] == "manual"
    assert engine.store.snapshot()["used_sec"] == 1
    now = NOW + 62*SECOND
    unlock = {"command_id": "f8b3ef80-3298-451d-af69-4941d33178ff", "device_id": DEVICE,
              "kind": "unlock", "issued_at": now, "expires_at": command_expiry("unlock", now)}
    assert not engine.journal.apply(unlock, now, eligible=True)["manual_locked"]
    assert engine.tick(ACTIVE)["reason"] == "quota_exhausted"


@pytest.mark.parametrize("paths", [
    ("quota/command.db",), ("quota/policy.db",), ("outbox.db",), ("quota",),
    ("quota/command.db", "quota/policy.db"),
    ("quota/command.db", "quota/policy.db", "outbox.db"),
])
def test_incomplete_runtime_never_reinitialized(saved, paths):
    missing = [saved.data/path for path in paths]
    original = [path.rename(saved.root/("held-"+path.name)) for path in missing]
    refused(saved)
    assert all(not path.exists() for path in missing)
    for file, path in zip(original, missing):
        file.rename(path)
    recovered(saved)


@pytest.mark.parametrize("path,table", [
    ("outbox.db", "sync_state"), ("outbox.db", "pending_batch"), ("outbox.db", "outbox_event"),
    ("outbox.db", "retention_floor"), ("quota/command.db", "lab_command_state"),
    ("quota/command.db", "lab_command_receipt"), ("quota/command.db", "lab_quota_state"),
    ("quota/policy.db", "current_policy"),
])
def test_missing_table_is_not_recreated_on_restart(saved, path, table):
    with closing(sqlite3.connect(saved.data/path, isolation_level=None)) as db:
        db.execute("DROP TABLE " + table)
    refused(saved)
    with closing(sqlite3.connect(saved.data/path)) as db:
        assert db.execute("SELECT name FROM sqlite_schema WHERE name=?", (table,)).fetchone() is None


@pytest.mark.parametrize("path,table", [("outbox.db", "sync_state"), ("quota/command.db", "lab_quota_state"),
                                        ("outbox.db", "retention_floor"), ("quota/policy.db", "current_policy")])
def test_missing_singleton_is_not_replaced(saved, path, table):
    with closing(sqlite3.connect(saved.data/path, isolation_level=None)) as db:
        db.execute("DELETE FROM " + table)
    refused(saved)
    with closing(sqlite3.connect(saved.data/path)) as db:
        assert db.execute("SELECT * FROM " + table).fetchall() == []


@pytest.mark.parametrize("which", ["journal", "policy", "outbox", "vault"])
def test_lost_file_during_use_is_not_recreated(saved, which):
    engine = saved.core.runtime.quota.runtime.engine
    store = {"journal": engine.journal, "policy": engine.cache, "outbox": saved.core.runtime.sync.sync.outbox,
             "vault": saved.core.credentials.vault}[which]
    path = store.path
    path.rename(saved.root/("held-"+path.name))
    with pytest.raises((ValueError, sqlite3.DatabaseError)):
        with closing(store._connect()):
            pass
    assert not path.exists()


def test_explicit_scm_reopen_requires_original_paired_runtime(saved, monkeypatch):
    monkeypatch.setattr(host, "verify_private", lambda *_: None)
    state = saved.root.parent/"service"
    state.mkdir()
    saved.data.rename(saved.root.parent/"held-runtime")
    saved.root.rename(state/"product")
    config = {"network": {"pin": "0"*64, "port": 8443}, "name": "OpenGuardKidsLab-"+"1"*32,
              "owner": "fixture", "sid": "fixture", "session": 1, "require_existing": True}
    with pytest.raises(ValueError, match="runtime"):
        host.product_runtime(saved.root.parent, state, config)
    assert not (state/"product"/"runtime").exists()


@pytest.mark.parametrize("initialize", [True, False])
def test_missing_vault_cannot_issue_a_new_identity_over_runtime(saved, initialize):
    path = saved.core.credentials.vault.path
    original = path.rename(saved.root/"held-vault")
    with pytest.raises(ValueError):
        saved.open(initialize)
    assert not path.exists()
    original.rename(path)
    recovered(saved)


def test_bad_pending_batch_stops_before_workers(saved):
    path = saved.data/"outbox.db"
    with closing(sqlite3.connect(path, isolation_level=None)) as db:
        db.execute("DELETE FROM outbox_event")
    refused(saved)
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("SELECT count(*) FROM pending_batch").fetchone() == (1,)


def test_restart_checks_batch_references_without_reading_event_contents(saved, monkeypatch):
    from agent.sync.outbox import Outbox

    def unexpected(*_):
        pytest.fail("event decrypted before authenticated sync")
    monkeypatch.setattr(Outbox, "_read_event", unexpected)
    core = saved.open()
    assert core._run_agent(threading.Event()) == "composed"
    assert core.runtime.sync.sync.outbox.count() == 1


def test_removing_runtime_after_vault_open_cannot_reclassify_first_use(saved):
    core = saved.open()
    held = saved.data.rename(saved.root/"held-runtime")
    with pytest.raises(ValueError, match="runtime"):
        core._run_agent(threading.Event())
    assert not saved.data.exists() and len(saved.launches) == 1
    held.rename(saved.data)
    recovered(saved)
