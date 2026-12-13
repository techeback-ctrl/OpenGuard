"""Owner-approved L01. No second bootstrap after loss of the complete runtime."""
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from types import SimpleNamespace

import pytest

from agent.service import components
from agent.service.product import ProductRuntime
from agent.service.runtime import ServiceRuntime
from shared.policy_crypto import open_json, seal_json
from test_core_storage_restart import DEVICE, recovered, saved


def sealed(vault):
    with closing(vault._connect()) as db:
        return db.execute("SELECT sealed FROM credential_state").fetchone()[0]


def current(vault):
    return open_json(sealed(vault), vault.key, vault.aad)


def replace(vault, state):
    blob = seal_json(state, vault.key, vault.aad)
    with closing(vault._connect()) as db:
        db.execute("UPDATE credential_state SET sealed=?", (blob,))
    return blob


def legacy(vault):
    return replace(vault, {"fingerprint": vault.fingerprint, "record": vault.read()})


@pytest.mark.parametrize("initialize", [False, True])
@pytest.mark.parametrize("old", [False, True])
def test_loss_before_reopen_never_reissues_quota(saved, initialize, old):
    vault = saved.core.credentials.vault
    before = legacy(vault) if old else sealed(vault)
    held = saved.data.rename(saved.root/"held-runtime")
    with pytest.raises(ValueError, match="runtime"):
        saved.open(initialize)._run_agent(threading.Event())
    assert not saved.data.exists() and len(saved.launches) == 1
    assert saved.visits == ["/enroll"] and sealed(vault) == before
    held.rename(saved.data)
    recovered(saved)
    assert sealed(vault) == before


@pytest.fixture
def machine(tmp_path, synthetic_agent_storage, monkeypatch):
    visits, launches = [], []
    def exchange(route, data):
        visits.append(route)
        result = {"device_id": DEVICE, "access_token": "a"*43, "expires_in": 900,
                  "refresh_token": ("r" if len(visits) == 1 else "s")*43}
        if route == "/enroll":
            result["child_id"] = "child"
        return result

    def start(service, stop, ready):
        launches.append(service)
        return "composed"

    wire = SimpleNamespace(host="localhost", port=8443, pin="0"*64, cafile="fixture", enrollment=exchange)
    monkeypatch.setattr(ServiceRuntime, "run", start)
    def open_core(initialize=False):
        return ProductRuntime(tmp_path/"client", wire, "ogk-report-runtime", ("fixture", 1),
                              b"p"*32, ("school.test",), initialize=initialize, synthetic=True)
    first = open_core(True)
    return SimpleNamespace(first=first, open=open_core, vault=first.credentials.vault,
                           data=first.root/"runtime", launches=launches, visits=visits)


def pair(machine):
    assert machine.first.pair("ABCD2345", True)["paired"]
    assert not machine.data.exists() and machine.visits == ["/enroll"]


@pytest.mark.parametrize("old", [False, True])
def test_only_new_pairing_can_authorize_first_creation(machine, old):
    if old:
        legacy(machine.vault)
        machine.first = machine.open()
    else:
        assert current(machine.vault).get("binding_status") == "unpaired"
    assert not machine.first.pair("ABCD2345", False)["paired"]
    assert not machine.visits
    pair(machine)
    assert current(machine.vault).get("binding_status") == "pending"
    waiting = machine.open()
    assert waiting.credentials() and current(machine.vault)["binding_status"] == "pending"
    assert waiting._run_agent(threading.Event()) == "composed"
    assert current(machine.vault)["binding_status"] == "claimed"
    assert "binding_status" not in waiting.status()
    assert machine.visits == ["/enroll", "/auth/device/refresh"]


def test_failure_before_first_mkdir_cannot_return_consumed_authority(machine, monkeypatch):
    pair(machine)
    def interrupt(path, *, create):
        assert path == machine.data and create is True
        raise OSError("simulated interruption")

    with monkeypatch.context() as patch:
        patch.setattr(components, "private_directory", interrupt)
        with pytest.raises(OSError, match="interruption"):
            machine.first._run_agent(threading.Event())
    with pytest.raises(ValueError, match="runtime"):
        machine.open(True)._run_agent(threading.Event())
    assert not machine.launches and not machine.data.exists()
    assert machine.visits == ["/enroll"] and current(machine.vault)["binding_status"] == "claimed"


def test_two_open_cores_cannot_both_create_runtime(machine, monkeypatch):
    pair(machine)
    other = machine.open()
    entered, release = threading.Event(), threading.Event()
    original = components.private_directory
    def hold_first(path, *, create):
        if path == machine.data and not entered.is_set():
            entered.set()
            if not release.wait(10):
                pytest.fail("second Core did not finish")
        return original(path, create=create)

    monkeypatch.setattr(components, "private_directory", hold_first)
    with ThreadPoolExecutor(max_workers=1) as pool:
        first = pool.submit(machine.first._run_agent, threading.Event())
        try:
            assert entered.wait(5)
            with pytest.raises(ValueError, match="runtime"):
                other._run_agent(threading.Event())
            assert not machine.data.exists() and not machine.launches
        finally:
            release.set()
        assert first.result(timeout=5) == "composed"
    assert len(machine.launches) == 1 and machine.visits == ["/enroll"]


def test_token_rotation_cannot_restore_consumed_authority(machine):
    pair(machine)
    writer = machine.open()
    assert machine.first._run_agent(threading.Event()) == "composed"
    assert writer.credentials()
    machine.data.rename(machine.data.with_name("held"))
    with pytest.raises(ValueError, match="runtime"):
        machine.open()._run_agent(threading.Event())
    assert len(machine.launches) == 1 and not machine.data.exists()
    assert machine.visits == ["/enroll", "/auth/device/refresh"]


@pytest.mark.parametrize("status", ["pending", "unpaired", True, 1, [], {}, None, "other"])
def test_existing_runtime_rejects_inconsistent_or_unknown_status_without_writing(saved, status):
    vault = saved.core.credentials.vault
    blob = replace(vault, {**current(vault), "binding_status": status})
    with pytest.raises(ValueError):
        saved.open(True)._run_agent(threading.Event())
    assert sealed(vault) == blob and len(saved.launches) == 1 and saved.visits == ["/enroll"]


@pytest.mark.parametrize("paired", [True, False])
def test_existing_directory_is_never_evidence_for_a_new_binding(machine, paired):
    if paired:
        pair(machine)
    machine.data.mkdir()
    before = sealed(machine.vault)
    with pytest.raises(ValueError, match="runtime"):
        machine.open(True)
    assert sealed(machine.vault) == before and not list(machine.data.iterdir())


def test_stale_core_cannot_claim_after_refresh(machine):
    pair(machine)
    fresh = machine.open()
    assert fresh.credentials()
    with pytest.raises(ValueError):
        machine.first._run_agent(threading.Event())
    assert not machine.launches and not machine.data.exists()
    assert fresh._run_agent(threading.Event()) == "composed"


@pytest.mark.parametrize("field", ["device_id", "child_id"])
def test_refresh_must_keep_same_binding(machine, field):
    pair(machine)
    old = machine.vault.read()
    before = sealed(machine.vault)
    change = "other" if field == "child_id" else "35dd51c5-4573-4477-955b-363bc709a55a"
    with pytest.raises(ValueError):
        machine.vault.save(old, {**old, field: change, "refresh_token": "t"*43})
    assert sealed(machine.vault) == before


def test_changed_fingerprint_cannot_be_used_by_an_open_core(machine):
    pair(machine)
    before = replace(machine.vault, {**current(machine.vault), "fingerprint": "e"*64})
    with pytest.raises(ValueError):
        machine.first._run_agent(threading.Event())
    assert not machine.launches and not machine.data.exists() and sealed(machine.vault) == before


def test_legacy_pair_is_not_granted_rights_after_refresh(machine):
    pair(machine)
    legacy(machine.vault)
    assert machine.first.credentials.vault.read() == machine.first.credentials.record
    before = machine.vault.read()
    machine.vault.save(before, {**before, "refresh_token": "x"*43})
    with pytest.raises(ValueError, match="runtime"):
        machine.open()._run_agent(threading.Event())
    assert not machine.launches and not machine.data.exists()


@pytest.mark.parametrize("trigger", [
    "BEFORE UPDATE ON credential_state BEGIN SELECT RAISE(IGNORE); END",
    "AFTER UPDATE ON credential_state BEGIN UPDATE credential_state SET sealed=OLD.sealed; END",
])
def test_uncommitted_claim_never_opens_runtime(machine, trigger):
    pair(machine)
    with closing(machine.vault._connect()) as db:
        db.execute("CREATE TRIGGER skip_write " + trigger)
    before = sealed(machine.vault)
    with pytest.raises(ValueError):
        machine.first._run_agent(threading.Event())
    assert not machine.launches and not machine.data.exists() and sealed(machine.vault) == before
    with closing(machine.vault._connect()) as db:
        db.execute("DROP TRIGGER skip_write")
    assert machine.open()._run_agent(threading.Event()) == "composed"


@pytest.mark.parametrize("name", ["runtime", "quota", "credentials", "state"])
def test_directory_disappears_after_stat_without_being_recreated(saved, monkeypatch, name):
    from agent.service import product
    from agent.storage import credential_vault
    target, module = {"runtime": (saved.data, components), "quota": (saved.data/"quota", components),
                      "credentials": (saved.root/"credentials", credential_vault),
                      "state": (saved.root, product)}[name]
    original = module.private_directory
    held = saved.root.parent/"original"
    def detach(path, **options):
        if path == target:
            path.rename(held)
        return original(path, **options)
    with monkeypatch.context() as patch:
        patch.setattr(module, "private_directory", detach)
        with pytest.raises(ValueError):
            saved.open(True)._run_agent(threading.Event())
    assert held.exists() and not target.exists()
    assert len(saved.launches) == 1 and saved.visits == ["/enroll"]
    held.rename(target)
    recovered(saved)


@pytest.mark.parametrize("name", ["credential-vault.dpapi", "credentials.db-wal", "credentials.db-shm"])
def test_remaining_key_or_sidecar_is_not_a_clean_install(machine, name):
    pair(machine)
    missing = machine.vault.path
    missing.rename(machine.data.parent/"held-db")
    leftover = machine.vault.root/name
    leftover.write_bytes(b"fixture")
    with pytest.raises(ValueError):
        machine.open(True)
    assert not missing.exists() and leftover.read_bytes() == b"fixture"
    assert machine.visits == ["/enroll"] and not machine.data.exists()


def test_windows_private_directory_cannot_create_on_reopen(tmp_path, monkeypatch):
    import sys
    from agent.storage import acl, keys

    created = []
    monkeypatch.setattr(acl, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setattr(acl, "current_sid", lambda: "synthetic-owner")
    monkeypatch.setattr(acl, "safe_sid", lambda s: s)
    monkeypatch.setattr(acl, "reject_reparse", lambda *_: None)
    monkeypatch.setattr(acl, "attributes", lambda text: text)
    monkeypatch.setattr(acl, "verify_private", lambda *args, **kwargs: None)
    monkeypatch.setattr(keys, "current_sid", lambda: "synthetic-owner")
    def create(path, _):
        created.append(path)
        (tmp_path/"missing").mkdir()
    monkeypatch.setitem(sys.modules, "win32file", SimpleNamespace(CreateDirectory=create))
    with pytest.raises(ValueError):
        keys.load_key(tmp_path/"missing", "activity", initialize=False)
    assert not created and not (tmp_path/"missing").exists()

def test_claimed_legacy_runtime_cannot_acquire_missing_provisioned_key(saved):
    vault = saved.core.credentials.vault
    before = sealed(vault)
    with pytest.raises(ValueError, match="protected policy key missing"):
        vault.policy_key(vault.read())
    with pytest.raises(ValueError, match="protected policy key missing"):
        vault.save_policy_key(vault.read(), b"x"*32)
    assert sealed(vault) == before
