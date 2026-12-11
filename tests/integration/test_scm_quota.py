"""Actual LocalSystem quota service, protected state, Standard User IPC.

The separate-user probe supplies only a synthetic idle signal; no real account
activity is collected. Existing SCM security workflow owns disposable cleanup.
"""
import json
import os
import sys

import pytest

from agent.service.ipc import caller
from agent.time.windows_session import session_active
from server.app import create_app
from server.policy import Policies
from tools.scm_lab.security_fixture import configuration,workspace
from tools.scm_lab.standard_account import standard_account,user_process,wait_success
from tools.scm_lab.test_scm_lifecycle import installed,stop_service,assert_removed
from tools.scm_lab.quota_runtime import SIGNING_FIXTURE
from test_enrollment import lab as base_lab,endpoint,enrolled
from test_propagation import candidate

pytestmark = pytest.mark.skipif(sys.platform!="win32" or os.getenv("GITHUB_ACTIONS")!="true"
    or os.getenv("OGK_SCM_SECURITY_LAB")!="1" or os.getenv("OGK_WINDOWS_LAB")!="1",
    reason="explicit disposable hosted SCM security Lab only")


@pytest.fixture
def lab(base_lab):
    path,svc,_ = base_lab
    app = create_app(db_path=path,enrollment_key=svc.key,consent_cipher=svc.cipher,
                     event_storage_key=b"v"*32,event_domains=("school.test",),
                     policy_keys=lambda _:SIGNING_FIXTURE,policy_storage_key=b"s"*32)
    return path,svc,app


def test_local_system_quota_and_standard_user_idle(lab,endpoint,tmp_path):
    import win32service as svc

    device = enrolled(lab,endpoint)
    policy = candidate(device,1)
    policy["quota"] = {"weekday_sec":180,"weekend_sec":180}
    Policies(lab[0],lambda _:SIGNING_FIXTURE,b"s"*32).publish(policy)
    _,session = caller()
    assert session>0 and session_active(session), "interactive active Runner session required"
    with standard_account() as account:
        with workspace(account[2]) as root:
            path,config = configuration(root,endpoint,device,tmp_path,account,session)
            config["network"]["quota_lab"] = True
            path.write_text(json.dumps(config),encoding="utf-8")
            name = config["name"]
            pipe = "ogk-report-"+name.split("-")[-1]
            with installed(name,path) as handle:
                svc.StartService(handle,None)
                args = (root,name,pipe,account[2],session)
                with user_process(account,root/"quota_probe.py",args) as process:
                    wait_success(process)
                stop_service(handle)
            assert_removed(name)
            assert not (path.parent/"service-state").exists()
