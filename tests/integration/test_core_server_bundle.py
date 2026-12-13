"""T009/T020, T010/T021, T014/T025, T016/T027. Core-owned public files and real TLS."""
import socket
from pathlib import Path
from types import SimpleNamespace

import pytest

from agent.tray.server_check import verify_fields
from server.runtime import policy_key
from test_product_lan import composition_only, compose, lab_ca, lan, product, round_trip
from test_server_lan import HOST
from test_server_bundle_preflight import issue_public_leaf
from tools.lab_tls import certificate_pin


def public_copy(root, folder):
    folder.mkdir()
    for name in ("ca.pem", "server.pem"):
        (folder/name).write_bytes((root/name).read_bytes())
    return folder


def fixture(root, tmp_path):
    folder = public_copy(root, tmp_path/"Cấu hình Lab")
    return SimpleNamespace(root=root, folder=folder, state=tmp_path/"new-client", calls=[])


@pytest.mark.parametrize("fault", ["pin", "host", "missing", "private", "reserve-missing"])
def test_rejects_invalid_leaf_inputs_before_any_vault(lab_ca, tmp_path, synthetic_agent_storage, fault):
    machine = fixture(lab_ca.parent, tmp_path)
    leaf = machine.folder/"server.pem"
    pin = certificate_pin(machine.root).hex()
    change = {}
    if fault == "missing":
        leaf.rename(machine.folder/"held.pem")
    elif fault == "private":
        leaf.write_bytes(leaf.read_bytes() + (machine.root/"server.key").read_bytes())
    elif fault == "host":
        change["host"] = "192.168.37.19"
    else:
        change["pin"] = "0"*64 if fault == "pin" else (pin, "0"*64)
    with pytest.raises(ValueError, match="^invalid public Server bundle$"):
        product(machine, cafile=machine.folder/"ca.pem", **change)
    assert not machine.state.exists() and not machine.calls and not synthetic_agent_storage


def test_ui_success_cannot_authorize_wrong_core_pin_or_consume_the_code(lan, tmp_path):
    folder = public_copy(lan.root, tmp_path/"public")
    pin = certificate_pin(lan.root).hex()
    verify_fields({"host": HOST, "port": "8443", "folder": str(folder), "pin": pin})
    with pytest.raises(ValueError):
        product(lan, cafile=folder/"ca.pem", pin="0"*64)
    assert not lan.state.exists() and not lan.calls and not lan.visits
    core = product(lan, cafile=folder/"ca.pem")
    original = (folder/"server.pem").read_bytes()
    (folder/"server.pem").write_bytes(original + original)
    assert not core.pair(lan.code, False)["paired"]
    assert core.pair(lan.code, True)["state"] == "untrusted"
    assert not lan.visits and not lan.calls and not (lan.state/"runtime").exists()
    (folder/"server.pem").write_bytes(original)
    identity = core.pair(lan.code, True)
    assert identity["paired"] and lan.visits == [("http", "/enroll")]
    key = (identity["device_id"], lan.child)
    lan.keys[key] = policy_key(lan.server_root, key[0])
    service, token = compose(lan, core, 1)
    round_trip(lan, core, service, token, "lock")
    (folder/"server.pem").rename(folder/"retired.pem")
    resumed = product(lan, cafile=folder/"ca.pem", initialize=False)
    service, token = compose(lan, resumed, 2)
    assert service.command_client.journal.state()["manual_locked"]
    round_trip(lan, resumed, service, token, "unlock")
    assert lan.visits.count(("http", "/enroll")) == 1
    assert lan.visits.count(("websocket", "/commands")) == 2


@pytest.mark.parametrize("fault", ["duplicate", "expired", "client", "wrong-pin", "other-ca"])
def test_both_configured_pins_need_distinct_valid_leaves(lab_ca, tmp_path, synthetic_agent_storage, fault):
    from tools.lab_tls import generate

    machine = fixture(lab_ca.parent, tmp_path)
    first = certificate_pin(machine.root).hex()
    backup = machine.folder/"server-next.pem"
    issuer = generate(tmp_path/"different", lan_ip=HOST) if fault == "other-ca" else machine.root
    second = issue_public_leaf(issuer, backup, kind=fault)
    if fault == "duplicate":
        backup.write_bytes((machine.folder/"server.pem").read_bytes())
    elif fault == "wrong-pin":
        second = "0"*64
    with pytest.raises(ValueError, match="^invalid public Server bundle$"):
        product(machine, cafile=machine.folder/"ca.pem", pin=(first, second))
    assert not machine.state.exists() and not synthetic_agent_storage and not machine.calls


def test_two_pins_verified_once_per_file_then_rechecked_at_consent(lan, tmp_path, monkeypatch):
    folder = public_copy(lan.root, tmp_path/"public")
    backup = folder/"server-next.pem"
    pins = (issue_public_leaf(lan.root, backup), certificate_pin(lan.root).hex())
    reads = []
    original = Path.open
    def record(path, *args, **kwargs):
        if path.parent == folder:
            reads.append(path.name)
        return original(path, *args, **kwargs)
    with monkeypatch.context() as patch:
        patch.setattr(Path, "open", record)
        patch.setattr(socket, "socket", lambda *_: pytest.fail("unexpected socket"))
        patch.setattr(socket, "getaddrinfo", lambda *_: pytest.fail("unexpected DNS"))
        core = product(lan, cafile=folder/"ca.pem", pin=pins)
    assert sorted(reads) == ["ca.pem", "server-next.pem", "server.pem"]
    saved = backup.read_bytes()
    backup.write_bytes((folder/"server.pem").read_bytes())
    assert core.credentials.pair(lan.code, True)["state"] == "untrusted"
    assert not lan.visits and not lan.calls
    backup.write_bytes(saved)
    assert core.pair(lan.code, True)["paired"]
    backup.rename(folder/"held.pem")
    resumed = product(lan, cafile=folder/"ca.pem", pin=pins[::-1], initialize=False)
    assert resumed.credentials.scope() == core.credentials.scope()
    assert resumed.credentials() and lan.visits == [("http", "/enroll"), ("http", "/auth/device/refresh")]
