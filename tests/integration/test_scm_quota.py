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
from tools.scm_lab.test_scm_lifecycle import installed,stop_service,assert_removed,status,wait_for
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


def await_quota_ready(root, handle):
    import win32service as svc

    def ready():
        failure = root / "quota-failure"
        if failure.is_file():
            stage = failure.read_text(encoding="ascii")
            if stage not in ("bootstrap", "policy", "runtime"):
                stage = "unknown"
            pytest.fail("SCM quota startup failed: " + stage, pytrace=False)
        receipt = root / "quota-ready"
        if receipt.is_file():
            assert receipt.read_text(encoding="ascii") == "ready"
            return status(handle)["CurrentState"] == svc.SERVICE_RUNNING
        if status(handle)["CurrentState"] == svc.SERVICE_STOPPED:
            pytest.fail("SCM quota stopped before readiness", pytrace=False)
        return False

    wait_for(ready, timeout=45)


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
                await_quota_ready(path.parent, handle)
                args = (root,name,pipe,account[2],session)
                with user_process(account,root/"quota_probe.py",args) as process:
                    wait_success(process)
                stop_service(handle)
            assert_removed(name)
            assert not (path.parent/"service-state").exists()


def test_failed_quota_bootstrap_cleans_private_state(lab, endpoint, tmp_path):
    """A wrong advertised WSS revision must abort, with no protected leak."""
    import pywintypes
    import win32service as svc

    device = enrolled(lab, endpoint)
    policy = candidate(device, 1)
    Policies(lab[0], lambda _: SIGNING_FIXTURE, b"s"*32).publish(policy)
    _, session = caller()
    assert session > 0 and session_active(session)
    with standard_account() as account, workspace(account[2]) as root:
        path, config = configuration(root, endpoint, device, tmp_path, account, session)
        config["network"].update(quota_lab=True, policy_version=2)
        path.write_text(json.dumps(config), encoding="utf-8")
        name = config["name"]
        with installed(name, path) as handle:
            try:
                svc.StartService(handle, None)
            except pywintypes.error as error:
                if error.winerror != 1067:
                    raise
            wait_for(lambda: (path.parent / "quota-failure").is_file())
            assert (path.parent / "quota-failure").read_text(encoding="ascii") == "bootstrap"
            wait_for(lambda: status(handle)["CurrentState"] == svc.SERVICE_STOPPED)
            assert not (path.parent / "quota-ready").exists()
        assert_removed(name)
        assert not (path.parent / "service-state").exists()
