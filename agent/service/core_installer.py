"""Explicit administrator-only registration of an already staged Lab Core.

No elevation request, auto-start, process termination, broad cleanup, network
changes or deletion of credentials. Remove only the exact owned SCM record.
"""
import argparse
import ctypes
import platform
import stat
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

from agent.service import core_host, ipc, scm
from agent.storage.acl import verify_private
from agent.sync.lab_config import checked_stat, validate_dns
from agent.sync.lab_server import LabServer
from agent.sync.server_bundle import check_core_bundle

DISPLAY = "OpenGuard Kids - authorized Lab Core"
WAIT_SECONDS = 45


def require_admin():
    windows = sys.getwindowsversion() if sys.platform == "win32" else None
    if (windows is None or windows.major != 10 or windows.product_type != 1 or windows.build < 10240
            or sys.maxsize <= 2**32 or platform.machine().lower() not in ("amd64", "x86_64")
            or ipc.caller()[1] <= 0 or ipc.caller()[0] == ipc.SYSTEM
            or not ctypes.windll.shell32.IsUserAnAdmin()):
        raise PermissionError("explicit elevated Windows Client Lab administrator required")


def command_line(root, executable):
    return subprocess.list2cmdline([str(executable), "-I", "-B", "-m",
                                  "agent.service.core_host", "--config", str(root/core_host.CONFIG)])


def verify_runtime_tree(root):
    """Every staged executable/import is in the protected, dedicated Python tree."""
    pending = [root/"python"]
    while pending:
        directory = pending.pop()
        if not stat.S_ISDIR(checked_stat(directory).st_mode):
            raise ValueError("invalid staged Core directory")
        verify_private(directory, ipc.ADMINISTRATORS)
        for path in directory.iterdir():
            info = checked_stat(path)
            if stat.S_ISDIR(info.st_mode):
                pending.append(path)
            elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                verify_private(path, ipc.ADMINISTRATORS)
            else:
                raise ValueError("unexpected staged Core file")


def check_initial(root, config):
    if core_host.present(root/core_host.RECEIPT) or core_host.present(root/"state"):
        raise ValueError("existing Core state must be preserved, not reinstalled")
    server = LabServer(config["host"], config["port"], config["cafile"], config["pin"], cloud=config.get("cloud", False))
    scm._guard_public_bundle(server)
    check_core_bundle(server)
    validate_dns(config["dns_upstream"])


def require_owned(svc, handle, command, *, allow_disabled=False):
    value = svc.QueryServiceConfig(handle)
    starts = (svc.SERVICE_DEMAND_START, svc.SERVICE_DISABLED) if allow_disabled else (svc.SERVICE_DEMAND_START,)
    if (value[0] != svc.SERVICE_WIN32_OWN_PROCESS or value[1] not in starts
            or value[2] != svc.SERVICE_ERROR_NORMAL or value[3] != command
            or value[7].lower() not in ("localsystem", "nt authority\\system") or value[8] != DISPLAY):
        raise ValueError("SCM record does not match this Core installation")


def recovery(svc, handle, enabled):
    actions = ((1, 3000), (0, 0)) if enabled else ((0, 0),)
    spec = {"ResetPeriod": 3600, "RebootMsg": "", "Command": "", "Actions": actions}
    svc.ChangeServiceConfig2(handle, svc.SERVICE_CONFIG_FAILURE_ACTIONS, spec)
    svc.ChangeServiceConfig2(handle, svc.SERVICE_CONFIG_FAILURE_ACTIONS_FLAG, False)
    actual = svc.QueryServiceConfig2(handle, svc.SERVICE_CONFIG_FAILURE_ACTIONS)
    flag = svc.QueryServiceConfig2(handle, svc.SERVICE_CONFIG_FAILURE_ACTIONS_FLAG)
    if (tuple(map(tuple, actual["Actions"])) != actions or actual["ResetPeriod"] != 3600
            or actual["Command"] or actual["RebootMsg"] or flag):
        raise RuntimeError("SCM recovery policy mismatch")


@contextmanager
def manager(svc, *, create=False):
    rights = svc.SC_MANAGER_CONNECT | (svc.SC_MANAGER_CREATE_SERVICE if create else 0)
    handle = svc.OpenSCManager(None, None, rights)
    try:
        yield handle
    finally:
        svc.CloseServiceHandle(handle)


def register(svc, name, command):
    """Create only a new record. Roll back only that handle if validation fails."""
    if not isinstance(name, str) or not core_host.NAME.fullmatch(name):
        raise ValueError("explicit Lab Service name required")
    with manager(svc, create=True) as db:
        rights = (svc.SERVICE_QUERY_CONFIG | svc.SERVICE_QUERY_STATUS | svc.SERVICE_CHANGE_CONFIG
                  | svc.SERVICE_START | 0x10000)
        handle = svc.CreateService(db, name, DISPLAY, rights, svc.SERVICE_WIN32_OWN_PROCESS,
                                   svc.SERVICE_DEMAND_START, svc.SERVICE_ERROR_NORMAL,
                                   command, None, 0, None, None, None)
        try:
            require_owned(svc, handle, command)
            recovery(svc, handle, True)
        except Exception:
            try:
                svc.DeleteService(handle)
            except Exception:
                raise RuntimeError("registration rollback incomplete; inspect SCM") from None
            raise
        finally:
            svc.CloseServiceHandle(handle)


@contextmanager
def opened(svc, name, command, rights, *, allow_disabled=False):
    with manager(svc) as db:
        handle = svc.OpenService(db, name, rights | svc.SERVICE_QUERY_CONFIG | svc.SERVICE_QUERY_STATUS)
        try:
            require_owned(svc, handle, command, allow_disabled=allow_disabled)
            yield handle
        finally:
            svc.CloseServiceHandle(handle)


def state(svc, handle):
    return svc.QueryServiceStatusEx(handle)["CurrentState"]


def wait_state(svc, handle, expected):
    until = time.monotonic() + WAIT_SECONDS
    while time.monotonic() < until:
        if state(svc, handle) == expected:
            return
        time.sleep(0.1)
    raise RuntimeError("SCM transition not confirmed")


def start(svc, handle):
    if state(svc, handle) == svc.SERVICE_STOPPED:
        svc.StartService(handle, None)
    wait_state(svc, handle, svc.SERVICE_RUNNING)


def stop(svc, handle):
    current = state(svc, handle)
    if current not in (svc.SERVICE_STOPPED, svc.SERVICE_STOP_PENDING):
        svc.ControlService(handle, svc.SERVICE_CONTROL_STOP)
    wait_state(svc, handle, svc.SERVICE_STOPPED)


def disable_for_removal(svc, handle, command):
    # Windows may already have queued a crash-restart. Disabling the owned
    # service prevents that action from restarting it during normal removal.
    require_owned(svc, handle, command, allow_disabled=True)
    if svc.QueryServiceConfig(handle)[1] != svc.SERVICE_DISABLED:
        svc.ChangeServiceConfig(handle, svc.SERVICE_NO_CHANGE, svc.SERVICE_DISABLED,
                                svc.SERVICE_NO_CHANGE, None, None, 0, None, None, None, None)
    require_owned(svc, handle, command, allow_disabled=True)
    if svc.QueryServiceConfig(handle)[1] != svc.SERVICE_DISABLED:
        raise RuntimeError("SCM disable not confirmed")


def removed(svc, name):
    import pywintypes

    with manager(svc) as db:
        until = time.monotonic() + WAIT_SECONDS
        while time.monotonic() < until:
            try:
                handle = svc.OpenService(db, name, svc.SERVICE_QUERY_STATUS)
            except pywintypes.error as error:
                if error.winerror == 1060:
                    return
                if error.winerror != 1072:
                    raise
            else:
                svc.CloseServiceHandle(handle)
            time.sleep(0.1)
    raise RuntimeError("SCM removal not confirmed")


def lifecycle(svc, name, command, action):
    if not isinstance(name, str) or not core_host.NAME.fullmatch(name):
        raise ValueError("explicit Lab Service name required")
    rights = {"status": 0, "start": svc.SERVICE_START, "stop": svc.SERVICE_STOP,
              "restart": svc.SERVICE_START | svc.SERVICE_STOP,
              "remove": svc.SERVICE_STOP | svc.SERVICE_CHANGE_CONFIG | 0x10000}[action]
    with opened(svc, name, command, rights, allow_disabled=action in ("remove", "stop", "status")) as handle:
        if action == "remove":
            disable_for_removal(svc, handle, command)
        if action in ("stop", "restart", "remove"):
            stop(svc, handle)
        if action in ("start", "restart"):
            start(svc, handle)
        elif action == "remove":
            require_owned(svc, handle, command, allow_disabled=True)
            recovery(svc, handle, False)
            svc.DeleteService(handle)
        elif action == "status":
            return state(svc, handle)
    if action == "remove":
        removed(svc, name)
    return action


def operate(path, action):
    require_admin()
    root, config = core_host.configuration(path)
    command = command_line(root, core_host.require_runtime(root))
    import win32service as svc

    if action in ("install", "start", "restart"):
        verify_runtime_tree(root)
        core_host.verify_stage(root)
    if action == "install":
        check_initial(root, config)
        register(svc, config["service_name"], command)
        return "registered (manual start; no runtime created)"
    return lifecycle(svc, config["service_name"], command, action)


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("action", choices=("install", "start", "stop", "restart", "status", "remove"))
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--authorized-lab", action="store_true", required=True)
    args = parser.parse_args(argv)
    try:
        result = operate(args.config, args.action)
        print(f"Core SCM operation: {result}. No acceptance of management or data deletion implied.")
    except Exception as error:
        if isinstance(error, RuntimeError) and str(error) == "registration rollback incomplete; inspect SCM":
            print("Core SCM registration rollback incomplete; inspect the owned record.")
        else:
            print("Core SCM operation not confirmed. Preserve configuration and state.")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
