"""Actual disposable LocalSystem DNS + quota lifecycle with separate Standard User."""
import json
import os
import subprocess
import sys

import pytest

from agent.service.ipc import caller
from agent.time.windows_session import session_active
from agent.tray.scm_client import running_pid
from agent.dns.listener import listening
from server.policy import Policies
from tools.scm_lab.security_fixture import configuration,workspace
from tools.scm_lab.recovery import configure_recovery,terminate_fixture
from tools.scm_lab.standard_account import standard_account,user_process,wait_success
from tools.scm_lab.test_scm_lifecycle import installed,stop_service,assert_removed,wait_for
from tools.scm_lab.quota_runtime import SIGNING_FIXTURE
from test_enrollment import lab as base_lab,endpoint,enrolled
from test_propagation import candidate
from test_scm_quota import lab
from test_dns_service import assert_closed
from dns_fixture import Resolver

pytestmark = pytest.mark.skipif(sys.platform!="win32" or os.getenv("GITHUB_ACTIONS")!="true"
    or os.getenv("OGK_SCM_SECURITY_LAB")!="1" or os.getenv("OGK_WINDOWS_LAB")!="1",
    reason="explicit disposable hosted SCM security Lab only")


def dns_configuration():
    # Read-only OS snapshot; do not log actual host DNS addresses.
    script = ("Get-DnsClientServerAddress | Sort-Object InterfaceIndex,AddressFamily | "
              "Select-Object InterfaceIndex,AddressFamily,ServerAddresses | ConvertTo-Json -Depth 4 -Compress")
    value = subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",script],
                           check=True,capture_output=True,text=True,timeout=30)
    return json.loads(value.stdout)


def start_probe(handle,root,config,account):
    import win32service as svc

    svc.StartService(handle,None)
    receipt = root/"dns-endpoint.json"
    wait_for(receipt.is_file)
    address = tuple(json.loads(receipt.read_text(encoding="utf-8")))
    name = config["name"]
    pipe = "ogk-report-"+name.split("-")[-1]
    with user_process(account,root/"dns_probe.py",(root,name,pipe,account[2],config["session"])) as process:
        wait_success(process)
    stop_service(handle)
    assert not receipt.exists()
    assert_closed(address)


def test_local_system_dns_start_stop_restart(lab,endpoint,tmp_path):
    device = enrolled(lab,endpoint)
    policy = candidate(device,1)
    policy["quota"] = {"weekday_sec":180,"weekend_sec":180}
    Policies(lab[0],lambda _:SIGNING_FIXTURE,b"s"*32).publish(policy)
    _,session = caller()
    assert session>0 and session_active(session)
    baseline = dns_configuration()
    resolver = Resolver()
    with listening(resolver.handle) as upstream,standard_account() as account:
        with workspace(account[2]) as root:
            path,config = configuration(root,endpoint,device,tmp_path,account,session)
            config["network"].update(quota_lab=True,dns_lab_port=upstream[1])
            config["cleanup"] = False
            path.write_text(json.dumps(config),encoding="utf-8")
            with installed(config["name"],path) as handle:
                start_probe(handle,root,config,account)
                assert (path.parent/"service-state").is_dir()
                config.update(require_existing=True,cleanup=True)
                path.write_text(json.dumps(config),encoding="utf-8")
                start_probe(handle,root,config,account)
            assert_removed(config["name"])
            assert not (path.parent/"service-state").exists()
    assert sum(row[0]=="ordinary.test" for row in resolver.received)==2
    assert dns_configuration()==baseline
    print("SCM DNS restart: two fresh resolutions, listener release and unchanged Windows DNS configuration",flush=True)


def active_endpoint(root,config,account):
    receipt = root/"dns-endpoint.json"
    wait_for(receipt.is_file)
    address = tuple(json.loads(receipt.read_text(encoding="utf-8")))
    name = config["name"]
    pipe = "ogk-report-"+name.split("-")[-1]
    with user_process(account,root/"dns_probe.py",(root,name,pipe,account[2],config["session"])) as process:
        wait_success(process)
    return address


def recover_dns_process(root,path,config,handle,account):
    import win32service as svc

    name = config["name"]
    configure_recovery(handle,name,True)
    try:
        svc.StartService(handle,None)
        old = wait_for(lambda:running_pid(name))
        first = active_endpoint(root,config,account)
        assert (path.parent/"service-state").is_dir()
        config.update(require_existing=True,cleanup=True)
        path.write_text(json.dumps(config),encoding="utf-8")
        # Remove only the owned readiness receipt; the restarted process must
        # publish a new receipt. No host DNS settings or other services touched.
        (root/"dns-endpoint.json").unlink()
        terminate_fixture(handle,name,old)
        def restarted():
            pid = running_pid(name)
            return pid if pid and pid!=old else None
        new = wait_for(restarted)
        assert new!=old
        second = active_endpoint(root,config,account)
        stop_service(handle)
        assert not (root/"dns-endpoint.json").exists()
        for address in {first,second}:
            assert_closed(address)
        print("SCM active DNS process crash: automatic new PID, Standard User DNS re-probe and listener release",flush=True)
    finally:
        configure_recovery(handle,name,False)


def test_local_system_dns_process_crash_recovery(lab,endpoint,tmp_path):
    device = enrolled(lab,endpoint)
    policy = candidate(device,1)
    policy["quota"] = {"weekday_sec":180,"weekend_sec":180}
    Policies(lab[0],lambda _:SIGNING_FIXTURE,b"s"*32).publish(policy)
    _,session = caller()
    assert session>0 and session_active(session)
    baseline = dns_configuration()
    resolver = Resolver()
    with listening(resolver.handle) as upstream,standard_account() as account:
        with workspace(account[2]) as root:
            path,config = configuration(root,endpoint,device,tmp_path,account,session)
            config["network"].update(quota_lab=True,dns_lab_port=upstream[1])
            config["cleanup"] = False
            path.write_text(json.dumps(config),encoding="utf-8")
            with installed(config["name"],path) as handle:
                recover_dns_process(root,path,config,handle,account)
            assert_removed(config["name"])
            assert not (path.parent/"service-state").exists()
    assert sum(row[0]=="ordinary.test" for row in resolver.received)==2
    if dns_configuration()!=baseline:
        pytest.fail("Windows DNS configuration changed",pytrace=False)
    print("SCM crash recovery: fresh upstream resolution after restart; baseline DNS unchanged",flush=True)
