"""Actual demand-start LocalSystem SCM lifecycle, separate from network acceptance."""
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path
from contextlib import contextmanager

import pytest

from agent.service.ipc import ReportPipeClient, caller, UNAVAILABLE
from agent.storage.acl import private_directory, SYSTEM
from agent.storage.keys import write_new

pytestmark = pytest.mark.skipif(sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1"
                               or os.getenv("GITHUB_ACTIONS")!="true",
                               reason="authorized disposable GitHub Windows Lab only")


def wait_for(predicate,timeout=45):
    end = time.monotonic()+timeout
    while time.monotonic()<end:
        result = predicate()
        if result:
            return result
        time.sleep(0.1)
    pytest.fail("SCM fixture did not reach expected state",pytrace=False)


def status(handle):
    import win32service

    return win32service.QueryServiceStatusEx(handle)


def stop_service(handle):
    import win32service as svc

    current = status(handle)["CurrentState"]
    if current==svc.SERVICE_STOPPED:
        return
    if current!=svc.SERVICE_STOP_PENDING:
        svc.ControlService(handle,svc.SERVICE_CONTROL_STOP)
    wait_for(lambda:status(handle)["CurrentState"]==svc.SERVICE_STOPPED)


@contextmanager
def installed(name,path):
    import win32service as svc

    manager = svc.OpenSCManager(None,None,svc.SC_MANAGER_CREATE_SERVICE|svc.SC_MANAGER_CONNECT)
    handle = None
    try:
        host = Path(__file__).with_name("host.py").resolve()
        command = subprocess.list2cmdline([sys.executable,"-I",str(host),"--host",str(path)])
        handle = svc.CreateService(manager,name,"OGK disposable SCM Lab",svc.SERVICE_ALL_ACCESS,
                                   svc.SERVICE_WIN32_OWN_PROCESS,svc.SERVICE_DEMAND_START,
                                   svc.SERVICE_ERROR_NORMAL,command,None,0,None,None,None)
        yield handle
    finally:
        try:
            if handle is not None:
                try:
                    stop_service(handle)
                finally:
                    try:
                        svc.DeleteService(handle)
                    finally:
                        svc.CloseServiceHandle(handle)
        finally:
            svc.CloseServiceHandle(manager)


def start_and_read(handle,pipe):
    import win32service as svc

    svc.StartService(handle,None)
    wait_for(lambda:status(handle)["CurrentState"]==svc.SERVICE_RUNNING)
    pid = status(handle)["ProcessId"]
    assert pid>0 and pid!=os.getpid()
    client = ReportPipeClient(pipe,pid)

    def read():
        value = client.read("day")
        return value if value.get("status")=="offline" else None

    view = wait_for(read)
    assert view=={**UNAVAILABLE,"status":"offline","local_pending":0}
    assert ReportPipeClient(pipe,os.getpid()).read("day")==UNAVAILABLE


def assert_removed(name):
    import pywintypes
    import win32service as svc

    manager = svc.OpenSCManager(None,None,svc.SC_MANAGER_CONNECT)
    try:
        def absent():
            try:
                handle = svc.OpenService(manager,name,svc.SERVICE_QUERY_STATUS)
            except pywintypes.error as error:
                if error.winerror==1060:
                    return True
                if error.winerror==1072:
                    return False
                raise
            svc.CloseServiceHandle(handle)
            return False

        wait_for(absent)
    finally:
        svc.CloseServiceHandle(manager)


def test_local_system_scm_start_stop_restart_uninstall(tmp_path):
    import win32service as svc

    sid,session = caller()
    assert sid!=SYSTEM
    root = private_directory(tmp_path/"scm-fixture")
    ident = uuid.uuid4().hex
    name,pipe = "OpenGuardKidsLab-"+ident,"ogk-report-"+ident
    config = {"marker":"OGK-disposable-SCM-lab-v1","name":name,"sid":sid,
              "session":session,"require_existing":False,"cleanup":False}
    path = root/"fixture.json"
    write_new(path,json.dumps(config).encode("utf-8"),sid)
    try:
        with installed(name,path) as handle:
            assert svc.QueryServiceConfig(handle)[1]==svc.SERVICE_DEMAND_START
            start_and_read(handle,pipe)
            stop_service(handle)
            assert (root/"service-state").is_dir()
            config.update(require_existing=True,cleanup=True)
            path.write_text(json.dumps(config),encoding="utf-8")
            start_and_read(handle,pipe)
            stop_service(handle)
            assert not (root/"service-state").exists()
        assert_removed(name)
    finally:
        path.unlink(missing_ok=True)


def test_new_installer_scm_operations_on_owned_disposable_host(tmp_path):
    """Actual new SCM registration API, existing loopback-only fixture host.

    Does not bypass the Windows Client guard or exercise a LAN installation.
    """
    import win32service as svc
    from agent.service import core_installer as installer

    sid, session = caller()
    root = private_directory(tmp_path/"installer-scm")
    ident = uuid.uuid4().hex
    name, pipe = "OpenGuardKidsLab-"+ident, "ogk-report-"+ident
    config = {"marker": "OGK-disposable-SCM-lab-v1", "name": name, "sid": sid,
              "session": session, "require_existing": False, "cleanup": False}
    path = root/"fixture.json"
    write_new(path, json.dumps(config).encode("utf-8"), sid)
    host = Path(__file__).with_name("host.py").resolve()
    command = subprocess.list2cmdline([sys.executable, "-I", str(host), "--host", str(path)])
    installer.register(svc, name, command)
    try:
        with installer.opened(svc, name, command, 0) as handle:
            assert status(handle)["CurrentState"] == svc.SERVICE_STOPPED
            assert tuple(map(tuple, svc.QueryServiceConfig2(
                handle, svc.SERVICE_CONFIG_FAILURE_ACTIONS)["Actions"])) == ((1, 3000), (0, 0))
        installer.lifecycle(svc, name, command, "start")
        with installer.opened(svc, name, command, 0) as handle:
            pid = status(handle)["ProcessId"]
            client = ReportPipeClient(pipe, pid)
            assert wait_for(lambda: client.read("day")["status"] == "offline")
        config.update(require_existing=True, cleanup=True)
        path.write_text(json.dumps(config), encoding="utf-8")
        installer.lifecycle(svc, name, command, "restart")
        with installer.opened(svc, name, command, 0) as handle:
            pid = status(handle)["ProcessId"]
            client = ReportPipeClient(pipe, pid)
            assert wait_for(lambda: client.read("day")["status"] == "offline")
    finally:
        installer.lifecycle(svc, name, command, "remove")
    assert_removed(name)
    assert not (root/"service-state").exists()
