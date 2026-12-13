"""T010/T021 and T015/T026. Keep an unusable enrollment out of the protected vault."""
from contextlib import closing
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from agent.service.setup_ipc import SetupClient, UNAVAILABLE, setup_dispatch
from agent.service.runtime import ServiceRuntime
from agent.sync.credentials import Credentials
from agent.sync.lab_server import LabServer
from server.runtime import policy_key
from shared.policy_crypto import seal_json
from test_agent_credentials import MemoryVault
from test_product_lan import compose, lan, product, round_trip

DEVICE = "45dd51c5-4573-4477-955b-363bc709a55a"
ALTERNATE = "b3ea94fd-d656-4171-ac44-fcc7746897cd"
INVALID = ["device-1", DEVICE.upper(), DEVICE.replace("-", ""), DEVICE.replace("-4477", "-1477"),
           DEVICE.replace("-955b", "-055b"), "00000000-0000-0000-0000-000000000000"]


def record(device):
    return dict(device_id=device, child_id="child-1", refresh_token="r" * 43)


@pytest.mark.parametrize("device", INVALID)
def test_invalid_pair_does_not_write_or_authorize_a_refresh(device):
    wire, vault = Mock(), MemoryVault()
    vault.save = Mock(wraps=vault.save)
    wire.enrollment.return_value = dict(record(device), access_token="a" * 43, expires_in=900)
    manager = Credentials(wire, vault)
    state = manager.pair("ABCD2345", True)
    assert state == dict(state="untrusted", paired=False, device_id=None)
    assert manager.scope() is None and manager() is None and vault.read() is None
    vault.save.assert_not_called()
    assert Credentials(wire, vault)() is None and wire.enrollment.call_count == 1


@pytest.mark.parametrize("device", INVALID + [ALTERNATE])
def test_refresh_cannot_change_device_or_overwrite_the_record(device):
    wire, vault = Mock(), MemoryVault()
    vault.value = record(DEVICE)
    wire.enrollment.return_value = dict(device_id=device, refresh_token="n" * 43,
                                        access_token="a" * 43, expires_in=900)
    manager = Credentials(wire, vault)
    assert manager() is None and manager.status()["state"] == "untrusted"
    assert manager.scope() == dict(device_id=DEVICE, child_id="child-1")
    assert vault.read() == record(DEVICE) and wire.enrollment.call_count == 1


@pytest.mark.parametrize("device", INVALID + [DEVICE])
def test_setup_must_not_report_a_malformed_paired_identity(device):
    result = dict(UNAVAILABLE, runtime="running", state="connected", paired=True, device_id=device)
    provider = SimpleNamespace(status=lambda: result, pair=lambda *_: result)
    expected = result if device == DEVICE else UNAVAILABLE
    identity = ("fixture-user", 1)
    client = SetupClient("ogk-report-fixture-setup", 23)
    client.exchange = lambda _: result
    assert client.status() == client.pair("ABCD2345", True) == expected
    for request in ({"operation": "setup_status"}, dict(operation="pair", code="ABCD2345", consent=True)):
        assert setup_dispatch(request, identity, identity, provider) == expected


@pytest.mark.parametrize("state,paired,phase", [
    ("connected", False, "waiting"), ("paired", False, "waiting"),
    ("reauthorize", False, "waiting"), ("unpaired", True, "waiting"),
    ("unavailable", True, "unavailable"), ("offline", False, "running"), ("unpaired", False, "starting"),
])
def test_inconsistent_setup_cannot_confirm_the_core(state, paired, phase):
    from agent.tray.scm_client import ScmSetupClient

    value = dict(UNAVAILABLE, state=state, paired=paired, runtime=phase, device_id=DEVICE if paired else None)
    channel = SetupClient("ogk-report-lab-setup", 17)
    channel.exchange = lambda _: value
    setup = ScmSetupClient("OpenGuardKidsLab", "ogk-report-lab", lookup=lambda _: 17,
                           client=lambda *args, **kwargs: channel)
    assert setup.status() == UNAVAILABLE
    assert setup.verified_pid is None and setup.quota_pid() is None


@pytest.mark.parametrize("state", ["offline", "untrusted"])
@pytest.mark.parametrize("paired", [True, False])
def test_loss_of_connectivity_is_independent_of_vault_presence(state, paired):
    value = dict(UNAVAILABLE, state=state, runtime="running" if paired else "waiting",
                 paired=paired, device_id=DEVICE if paired else None)
    client = SetupClient("ogk-report-lab-setup", 17)
    client.exchange = lambda _: value
    assert client.status() == value


def test_previous_invalid_private_record_is_preserved_without_using_it(lan):
    core = product(lan)
    vault = core.credentials.vault
    value = record("old-device-name")
    with pytest.raises(ValueError, match="invalid credential record"):
        vault.save(None, value)
    assert vault.read() is None
    raw = seal_json(dict(fingerprint=vault.fingerprint, record=value), vault.key, vault.aad)
    with closing(vault._connect()) as db:
        db.execute("UPDATE credential_state SET sealed=?", (raw,))
        db.commit()
    for initialize in (False, True):
        with pytest.raises(ValueError, match="invalid credential state"):
            product(lan, initialize=initialize)
        with closing(vault._connect()) as db:
            assert db.execute("SELECT sealed FROM credential_state").fetchone() == (raw,)
    assert not lan.visits and not lan.calls and not (lan.state / "runtime").exists()


@pytest.mark.parametrize("failure", ["malformed", "lost"])
def test_committed_pair_requires_parent_reconciliation_before_a_new_code(lan, monkeypatch, failure):
    original = LabServer.enrollment

    def interrupt(transport, route, data):
        response = original(transport, route, data)
        if failure == "lost":
            raise ConnectionResetError("synthetic interruption after commit")
        return dict(response, device_id="device-1")

    core = product(lan)
    with monkeypatch.context() as patch:
        patch.setattr(LabServer, "enrollment", interrupt)
        result = core.pair(lan.code, True)
    assert not result["paired"] and result["device_id"] is None
    assert result["state"] == ("offline" if failure == "lost" else "untrusted")
    assert core.credentials.vault.read() is None and core.runtime is None
    retry = product(lan, initialize=False)
    assert retry.credentials() is None and not (lan.state / "runtime").exists()
    assert not lan.calls and lan.visits == [("http", "/enroll")]
    old, = lan.parent.send("/parent/dashboard")["children"][0]["devices"]
    form = {"csrf": lan.headers["X-CSRF-Token"], "confirmation": "revoke"}
    lan.parent.send("/parent/devices/" + old["device_id"] + "/revoke", form=form, expected=303)
    data = {"child_id": lan.child, "consent_confirmation": True}
    code = lan.parent.send("/enroll/code", data=data, headers=lan.headers)["pairing_code"]
    assert not retry.pair(code, False)["paired"] and len(lan.visits) == 1
    state = retry.pair(code, True)
    assert state["paired"] and state["device_id"] != old["device_id"]
    assert not lan.calls and lan.visits == [("http", "/enroll")] * 2
    check_reopened(lan, old["device_id"], state["device_id"], monkeypatch)


def check_reopened(lan, old, device, monkeypatch):
    monkeypatch.setattr(ServiceRuntime, "run", lambda *_: "composed")
    lan.keys[(device, lan.child)] = policy_key(lan.server_root, device)
    started = product(lan, initialize=False)
    service, token = compose(lan, started, 1)
    assert started.credentials.scope() == {"device_id": device, "child_id": lan.child}
    assert lan.calls == [(device, lan.child)] and lan.visits.count(("http", "/auth/device/refresh")) == 1
    round_trip(lan, started, service, token, "lock")
    round_trip(lan, started, service, token, "unlock")
    devices = lan.parent.send("/parent/dashboard")["children"][0]["devices"]
    assert {row["device_id"]: row["presence"] for row in devices} == {old: "revoked", device: "online"}
    audit = lan.parent.send(f"/parent/{lan.child}/audit/1")["entries"]
    assert [row["target_scope"]["device_id"] for row in audit if row["kind"] == "revocation"] == [old]
    assert [row["target_scope"]["device_id"] for row in audit if row["kind"] == "command"] == [device] * 2
