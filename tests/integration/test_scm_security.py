"""Actual bounded SCM crash recovery and separate standard-user acceptance."""
import json
import os
import sys
import time

import pytest

from agent.service.ipc import caller
from agent.storage.keys import write_new
from agent.tray.scm_client import running_pid
from tools.scm_lab.recovery import configure_recovery
from tools.scm_lab.security_fixture import configuration,workspace
from tools.scm_lab.standard_account import standard_account,user_process,wait_success
from tools.scm_lab.test_scm_lifecycle import installed,status,stop_service,wait_for,assert_removed
from test_enrollment import lab as base_lab,endpoint
from test_offline_sync import lab,device
from test_report_ui import seed

pytestmark = pytest.mark.skipif(sys.platform!="win32" or os.getenv("GITHUB_ACTIONS")!="true"
    or os.getenv("OGK_SCM_SECURITY_LAB")!="1" or os.getenv("OGK_WINDOWS_LAB")!="1",
    reason="explicit disposable hosted SCM security Lab only")


def crash_once(root,path,config,handle,account):
    import win32event
    import win32service as svc

    name = config["name"]
    pipe = "ogk-report-"+name.split("-")[-1]
    configure_recovery(handle,name,True)
    svc.StartService(handle,None)
    old = wait_for(lambda:running_pid(name))
    args = (root,name,pipe,account[2],config["session"])
    with user_process(account,root/"standard_probe.py",args) as process:
        ready = root/"probe-result"/"ready"

        def initial_ready():
            if win32event.WaitForSingleObject(process,0)==0:
                wait_success(process)
                pytest.fail("probe exited before recovery")
            return ready.is_file()

        wait_for(initial_ready)
        config.update(require_existing=True,cleanup=True,recovery=False)
        path.write_text(json.dumps(config),encoding="utf-8")
        write_new(path.parent/"simulate-crash",b"one synthetic fault",config["owner"])
        new = wait_for(lambda:running_pid(name) if running_pid(name)!=old else None)
        assert new!=old and not (path.parent/"simulate-crash").exists()
        wait_success(process)
    stop_service(handle)
    time.sleep(4)
    assert status(handle)["CurrentState"]==svc.SERVICE_STOPPED


def test_local_system_live_network_and_standard_user_reconnect(lab,endpoint,device,tmp_path):
    seed(lab,endpoint,device,tmp_path)
    _,session = caller()
    with standard_account() as account:
        with workspace(account[2]) as root:
            path,config = configuration(root,endpoint,device,tmp_path,account,session)
            name = config["name"]
            with installed(name,path) as handle:
                try:
                    crash_once(root,path,config,handle,account)
                finally:
                    configure_recovery(handle,name,False)
            assert_removed(name)
            assert not (path.parent/"service-state").exists()
