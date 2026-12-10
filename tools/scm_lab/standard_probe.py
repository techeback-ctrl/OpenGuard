"""Runs in the separate non-admin process. Exit codes only, no secret output."""
import sys
import time
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))

from agent.service.ipc import caller
from agent.storage.crypto import protect_key,unprotect_key
from agent.tray.scm_client import ScmReportClient,running_pid
from tools.windows_lab_pytest import guard


def require(condition,stage):
    if not condition:
        raise SystemExit(stage)


def verify_access(root,name):
    import pywintypes
    import win32file
    import win32service as svc

    for file in ("activity.dpapi","outbox.db"):
        for access in (0x80000000,0x40000000):
            try:
                handle = win32file.CreateFile(str(root/"fixture"/"service-state"/file),
                                                access,7,None,3,0,None)
            except pywintypes.error as error:
                require(error.winerror==5,13)
            else:
                handle.Close()
                raise SystemExit(14)
    manager = svc.OpenSCManager(None,None,svc.SC_MANAGER_CONNECT)
    try:
        for access in (svc.SERVICE_STOP,svc.SERVICE_CHANGE_CONFIG):
            try:
                handle = svc.OpenService(manager,name,access)
            except pywintypes.error as error:
                require(error.winerror==5,15)
            else:
                svc.CloseServiceHandle(handle)
                raise SystemExit(16)
    finally:
        svc.CloseServiceHandle(manager)


def verify_dpapi(root):
    # Positive control under this user's loaded profile prevents false denial
    # caused merely by a missing DPAPI profile.
    blob = protect_key(b"p"*32,"lab-canary")
    require(unprotect_key(blob,"lab-canary")==b"p"*32,17)
    try:
        unprotect_key((root/"system-canary.dpapi").read_bytes(),"lab-canary")
    except ValueError:
        return
    raise SystemExit(18)


def online(client,stage):
    end = time.monotonic()+30
    while time.monotonic()<end:
        data = client.read("day")
        if data["status"]=="online":
            report = data["report"]
            require(report["app_duration_sec"]==180 and report["domain_query_count"]==2,stage)
            return
        time.sleep(0.1)
    raise SystemExit(stage)


def main():
    import win32security

    root,name,pipe,sid,session = sys.argv[1:]
    root = Path(root)
    require(caller()==(sid,int(session)),11)
    admins = win32security.ConvertStringSidToSid("S-1-5-32-544")
    require(not win32security.CheckTokenMembership(None,admins),12)
    verify_access(root,name)
    verify_dpapi(root)
    client = ScmReportClient(name,pipe)
    old = running_pid(name)
    require(type(old) is int and old>0,19)
    online(client,20)
    (root/"probe-result"/"ready").write_text("ready",encoding="ascii")
    end = time.monotonic()+45
    while time.monotonic()<end:
        new = running_pid(name)
        if type(new) is int and new!=old:
            online(client,21)
            return
        time.sleep(0.1)
    raise SystemExit(22)


if __name__=="__main__":
    sys.addaudithook(guard)
    main()
