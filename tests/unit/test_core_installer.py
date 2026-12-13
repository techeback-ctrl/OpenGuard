"""Explicit installer state machine with simulated SCM/ACL; no service on host."""
import json
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from agent.service import core_host as host, core_installer as installer, ipc
from tools import core_stage

NAME = "OpenGuardKidsLab-" + "1"*32
COMMAND = "verified core command"
REVISION = "a"*40
SHA = "b"*64


def config():
    return {"version": 1, "service_name": NAME, "host": "192.168.37.8", "port": 8443,
            "pin": "a"*64, "sid": "fixture", "session": 1, "domains": ["school.test"], "dns_port": None}


@pytest.mark.parametrize("fault", [{"version": True}, {"service_name": "other"}, {"sid": ipc.SYSTEM},
                                    {"session": 0}, {"port": 443}, {"host": "8.8.8.8"},
                                    {"policy_key": "a"*64}, {"dns_port": 53}, {"domains": "school.test"}])
def test_config_only_accepts_explicit_lab_without_key_or_arbitrary_command(tmp_path, monkeypatch, fault):
    monkeypatch.setattr(ipc, "safe_sid", lambda sid: sid)
    with pytest.raises(ValueError):
        host.options(tmp_path, {**config(), **fault})
    assert not list(tmp_path.iterdir())


def test_config_binds_fixed_state_and_public_paths(tmp_path, monkeypatch):
    monkeypatch.setattr(ipc, "safe_sid", lambda sid: sid)
    options = host.options(tmp_path, config())
    assert options["state"] == tmp_path/"state" and options["cafile"] == tmp_path/"public"/"ca.pem"
    assert options["provision_policy_key"] is True and options["synthetic"] is True
    assert "policy_key_for" not in options


def test_first_start_receipt_cannot_be_reissued_after_state_loss(tmp_path, monkeypatch):
    monkeypatch.setattr(host, "protected_file", lambda path, *_: path)
    monkeypatch.setattr(host, "write_new", lambda path, data, owner: path.write_bytes(data))
    assert host.claim_first_start(tmp_path) is False
    with pytest.raises(ValueError, match="original"):
        host.claim_first_start(tmp_path)
    root = tmp_path/"state"/"credentials"
    root.mkdir(parents=True)
    (root/"credentials.db").write_bytes(b"fixture")
    assert host.claim_first_start(tmp_path) is True
    (root/"credentials.db").unlink()
    with pytest.raises(ValueError, match="original"):
        host.claim_first_start(tmp_path)
    assert (tmp_path/host.RECEIPT).read_bytes() == host.MARKER


def test_unclaimed_state_never_gets_a_new_receipt(tmp_path):
    (tmp_path/"state").mkdir()
    with pytest.raises(ValueError, match="unclaimed"):
        host.claim_first_start(tmp_path)
    assert not (tmp_path/host.RECEIPT).exists()


@pytest.fixture
def svc():
    api = SimpleNamespace(SC_MANAGER_CONNECT=1, SC_MANAGER_CREATE_SERVICE=2,
                          SERVICE_QUERY_CONFIG=1, SERVICE_QUERY_STATUS=4, SERVICE_CHANGE_CONFIG=2,
                          SERVICE_START=16, SERVICE_STOP=32, SERVICE_CONTROL_STOP=1,
                          SERVICE_WIN32_OWN_PROCESS=16, SERVICE_DEMAND_START=3, SERVICE_ERROR_NORMAL=1,
                          SERVICE_DISABLED=4, SERVICE_NO_CHANGE=-1,
                          SERVICE_STOPPED=1, SERVICE_RUNNING=4, SERVICE_STOP_PENDING=3,
                          SERVICE_CONFIG_FAILURE_ACTIONS=2, SERVICE_CONFIG_FAILURE_ACTIONS_FLAG=4)
    api.OpenSCManager = Mock(return_value="manager")
    api.CreateService = Mock(return_value="service")
    api.OpenService = Mock(return_value="service")
    api.CloseServiceHandle = Mock()
    api.DeleteService = Mock()
    values = {"state": api.SERVICE_STOPPED, "start": api.SERVICE_DEMAND_START}
    api.QueryServiceConfig = Mock(side_effect=lambda _: (16, values["start"], 1, COMMAND, None, 0, (),
                                                           "LocalSystem", installer.DISPLAY))
    api.ChangeServiceConfig = Mock(side_effect=lambda handle, typ, start, *rest: values.update(start=start))
    api.QueryServiceStatusEx = Mock(side_effect=lambda _: {"CurrentState": values["state"]})
    api.StartService = Mock(side_effect=lambda *_: values.update(state=api.SERVICE_RUNNING))
    api.ControlService = Mock(side_effect=lambda *_: values.update(state=api.SERVICE_STOPPED))
    recovery = {}
    api.ChangeServiceConfig2 = Mock(side_effect=lambda _, key, value: recovery.update({key: value}))
    api.QueryServiceConfig2 = Mock(side_effect=lambda _, key: recovery[key])
    return api


def test_register_manual_start_recovery_restart_and_normal_remove(svc, monkeypatch):
    confirm = Mock()
    monkeypatch.setattr(installer, "removed", confirm)
    installer.register(svc, NAME, COMMAND)
    args = svc.CreateService.call_args.args
    assert args[5] == svc.SERVICE_DEMAND_START and args[7] == COMMAND
    assert args[3] & svc.SERVICE_START
    assert args[-2:] == (None, None)  # LocalSystem, no password
    assert svc.QueryServiceConfig2("service", 2)["Actions"] == ((1, 3000), (0, 0))
    assert not svc.StartService.called
    installer.lifecycle(svc, NAME, COMMAND, "start")
    installer.lifecycle(svc, NAME, COMMAND, "restart")
    installer.lifecycle(svc, NAME, COMMAND, "remove")
    assert svc.StartService.call_count == 2 and svc.ControlService.call_count == 2
    assert svc.QueryServiceConfig2("service", 2)["Actions"] == ((0, 0),)
    svc.DeleteService.assert_called_once_with("service")
    assert svc.QueryServiceConfig("service")[1] == svc.SERVICE_DISABLED
    confirm.assert_called_once_with(svc, NAME)


def test_registration_failure_rolls_back_only_new_handle(svc):
    svc.ChangeServiceConfig2.side_effect = OSError("fixture")
    with pytest.raises(OSError):
        installer.register(svc, NAME, COMMAND)
    svc.DeleteService.assert_called_once_with("service")
    assert not svc.StartService.called


def test_conflicting_service_name_never_overwrites_or_deletes(svc):
    svc.CreateService.side_effect = OSError("already exists")
    with pytest.raises(OSError):
        installer.register(svc, NAME, COMMAND)
    svc.DeleteService.assert_not_called()
    svc.ChangeServiceConfig2.assert_not_called()


def test_remove_refuses_foreign_record_before_stop(svc):
    with pytest.raises(ValueError, match="SCM record"):
        installer.lifecycle(svc, NAME, "foreign command", "remove")
    svc.ControlService.assert_not_called()
    svc.DeleteService.assert_not_called()


def test_unconfirmed_stop_never_deletes(svc, monkeypatch):
    svc.QueryServiceStatusEx.side_effect = lambda _: {"CurrentState": svc.SERVICE_RUNNING}
    monkeypatch.setattr(installer, "WAIT_SECONDS", 0)
    with pytest.raises(RuntimeError, match="transition"):
        installer.lifecycle(svc, NAME, COMMAND, "remove")
    svc.DeleteService.assert_not_called()
    assert svc.QueryServiceConfig("service")[1] == svc.SERVICE_DISABLED


def test_unprivileged_caller_does_not_read_config(tmp_path, monkeypatch):
    monkeypatch.setattr(installer, "require_admin", Mock(side_effect=PermissionError("no")))
    read = Mock()
    monkeypatch.setattr(host, "configuration", read)
    with pytest.raises(PermissionError):
        installer.operate(tmp_path/"core.json", "install")
    read.assert_not_called()


@pytest.fixture
def staged(tmp_path, monkeypatch):
    root = tmp_path/"install"
    site = root/host.SITE
    site.mkdir(parents=True)
    (root/"python"/"python.exe").write_bytes(b"inert")
    sources = {name: b"# fixture" for name in host.REQUIRED_SOURCE}
    sources["agent/__init__.py"] = b""
    monkeypatch.setattr(installer, "require_admin", lambda: None)
    monkeypatch.setattr(installer, "verify_runtime_tree", lambda _: None)
    monkeypatch.setattr(host, "protected_directory", lambda path: path)
    monkeypatch.setattr(host, "protected_file", lambda path, *_: path)
    monkeypatch.setattr(host, "verify_private", lambda *_: None)
    monkeypatch.setattr(core_stage, "verify_private", lambda *_: None)
    monkeypatch.setattr(core_stage, "write_new", lambda path, raw, owner: path.write_bytes(raw))
    monkeypatch.setattr(core_stage, "package_data", lambda *_: (sources, {"wheels/test.whl": b"wheel"}, b"lock"))
    calls = []
    return root, site, sources, calls


def test_stage_uses_offline_hash_lock_then_receipt_and_detects_changes(staged):
    root, site, sources, calls = staged
    value = core_stage.stage(root, root/"package.zip", SHA, REVISION, runner=lambda args, _: calls.append(args))
    assert len(calls) == 3 and "--no-index" in calls[1] and "--require-hashes" in calls[1]
    assert value == host.verify_stage(root) and value["revision"] == REVISION
    assert not (root/"state").exists()
    with pytest.raises(ValueError, match="fresh"):
        core_stage.stage(root, root/"package.zip", SHA, REVISION, runner=lambda *_: pytest.fail("unexpected write"))
    (site/"agent/service/core_host.py").write_bytes(b"changed")
    with pytest.raises(ValueError, match="source changed"):
        host.verify_stage(root)


def test_failed_staging_does_not_issue_a_receipt(staged):
    root, _, _, calls = staged
    def runner(args, _):
        calls.append(args)
        if len(calls) == 2:
            raise RuntimeError("fixture wheel failure")
    with pytest.raises(RuntimeError):
        core_stage.stage(root, root/"package.zip", SHA, REVISION, runner=runner)
    assert not (root/host.STAGE_RECEIPT).exists() and not (root/"state").exists()
