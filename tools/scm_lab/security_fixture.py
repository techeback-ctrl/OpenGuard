"""Narrow ACLs and disposable fixture data for the SCM security test."""
import json
import os
import shutil
import uuid
from contextlib import contextmanager
from pathlib import Path

from agent.storage.acl import SYSTEM, attributes, current_sid, private_directory
from agent.storage.keys import write_new
from tools.lab_tls import certificate_pin
from tools.scm_lab.host import LIVE_MARKER


def create_dir(path,sid,write=False):
    import win32file

    owner = current_sid()
    full = "".join(f"(A;OICI;FA;;;{s})" for s in sorted({owner,SYSTEM}))
    mode = "FA" if write else "GRGX"
    sddl = f"O:{owner}D:P{full}(A;OICI;{mode};;;{sid})"
    win32file.CreateDirectory(str(path),attributes(sddl))


@contextmanager
def workspace(sid):
    path = Path(os.environ["ProgramData"])/("ogk-security-"+uuid.uuid4().hex)
    create_dir(path,sid)
    try:
        create_dir(path/"probe-result",sid,write=True)
        source = Path(__file__).resolve().parents[2]
        for part in ("agent","shared"):
            shutil.copytree(source/part,path/part,ignore=shutil.ignore_patterns("__pycache__"))
        (path/"tools").mkdir()
        shutil.copy2(source/"tools"/"windows_lab_pytest.py",path/"tools"/"windows_lab_pytest.py")
        for probe in ("standard_probe.py","quota_probe.py","dns_probe.py"):
            shutil.copy2(Path(__file__).with_name(probe),path/probe)
        yield path
    except BaseException as error:
        # Preserve the primary acceptance error if protected state remains.
        # Do not take ownership, change ACLs, or suppress cleanup failure.
        try:
            shutil.rmtree(path)
        except OSError:
            error.add_note("Runner cleanup failed; protected SCM fixture retained for inspection")
        raise
    else:
        shutil.rmtree(path)


def configuration(root,endpoint,device,tmp_path,account,session):
    import json

    owner = current_sid()
    private = private_directory(root/"fixture")
    name = "OpenGuardKidsLab-"+root.name.removeprefix("ogk-security-")
    config = {"marker":LIVE_MARKER,"name":name,"sid":account[2],"owner":owner,
              "session":session,"require_existing":False,"cleanup":True,
              "network":{"port":endpoint[0],"pin":certificate_pin(tmp_path/"certs").hex(),
                         "token":device["access_token"],"device_id":device["device_id"],
                         "child_id":device["child_id"],"policy_version":1}}
    write_new(private/"ca.pem",(tmp_path/"certs"/"ca.pem").read_bytes(),owner)
    path = private/"fixture.json"
    write_new(path,json.dumps(config).encode("utf-8"),owner)
    return path,config
