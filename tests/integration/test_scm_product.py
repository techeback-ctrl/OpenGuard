"""Disposable LocalSystem product host: pair, restart, rotate, remove cleanly."""
import json
import os
import sys
import uuid
from contextlib import closing

import pytest

from agent.service.ipc import caller
from agent.storage.acl import private_directory
from agent.storage.keys import write_new
from agent.tray.scm_client import ScmSetupClient,ScmRequestClient,running_pid
from server.db import connect
from test_enrollment import lab as base_lab,endpoint,issue
from test_requests import lab
from tools.lab_tls import certificate_pin
from tools.scm_lab.host import PRODUCT_MARKER
from tools.scm_lab.test_scm_lifecycle import installed,stop_service,assert_removed,wait_for

pytestmark=pytest.mark.skipif(sys.platform!="win32" or os.getenv("GITHUB_ACTIONS")!="true"
    or os.getenv("OGK_SCM_SECURITY_LAB")!="1" or os.getenv("OGK_WINDOWS_LAB")!="1",
    reason="explicit hosted disposable SCM product Lab only")


def make_config(endpoint,tmp_path):
    sid,session=caller()
    ident=uuid.uuid4().hex
    root=private_directory(tmp_path/("ogk-security-"+ident))
    folder=private_directory(root/"fixture")
    name="OpenGuardKidsLab-"+ident
    config={"marker":PRODUCT_MARKER,"name":name,"sid":sid,"owner":sid,"session":session,
            "require_existing":False,"cleanup":False,
            "network":{"port":endpoint[0],"pin":certificate_pin(tmp_path/"certs").hex()}}
    path=folder/"fixture.json"
    write_new(folder/"ca.pem",(tmp_path/"certs"/"ca.pem").read_bytes(),sid)
    write_new(path,json.dumps(config).encode("utf-8"),sid)
    return path,config,"ogk-report-"+ident


def refresh_digest(lab,device):
    with closing(connect(lab[0])) as db:
        row=db.execute("SELECT refresh_digest FROM device_credential WHERE device_id=?",(device,)).fetchone()
        assert db.execute("SELECT count(*) FROM device").fetchone()==(1,)
        return row[0]


def test_scm_product_pair_restart_and_remove(lab,endpoint,tmp_path):
    import win32service as svc

    path,config,pipe=make_config(endpoint,tmp_path)
    name=config["name"]
    client=ScmSetupClient(name,pipe)
    requests=ScmRequestClient(name,pipe)
    _,code=issue(lab,endpoint)
    with installed(name,path) as handle:
        svc.StartService(handle,None)
        old=wait_for(lambda:running_pid(name))
        wait_for(lambda:client.status()["state"]=="unpaired")
        assert client.pair(code["pairing_code"],False)["state"]=="unavailable"
        assert client.status()["state"]=="unpaired"
        value=client.pair(code["pairing_code"],True)
        assert value["paired"] and value["device_id"]
        device=value["device_id"]
        wait_for(lambda:client.status()["runtime"]=="running")
        wait_for(lambda:requests.list()["status"]=="online")
        digest=refresh_digest(lab,device)
        stop_service(handle)
        assert client.status()["state"]=="unavailable"
        config.update(require_existing=True,cleanup=True)
        path.write_text(json.dumps(config),encoding="utf-8")
        svc.StartService(handle,None)
        new=wait_for(lambda:running_pid(name))
        assert old!=new
        wait_for(lambda:client.status()["state"]=="connected" and client.status()["runtime"]=="running")
        assert client.status()["device_id"]==device
        assert refresh_digest(lab,device)!=digest
        wait_for(lambda:requests.list()["status"]=="online")
        stop_service(handle)
        assert not (path.parent/"service-state").exists()
    assert_removed(name)
    assert client.status()["state"]=="unavailable"
    print("Product SCM: unpaired UI protocol, protected restart rotation and normal removal verified",flush=True)
