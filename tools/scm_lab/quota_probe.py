"""Disposable separate-account quota IPC test, with a synthetic idle signal only."""
import sys
import time
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))

from agent.service.ipc import caller
from agent.tray.scm_client import ScmQuotaClient
from tools.windows_lab_pytest import guard


def require(ok,stage):
    if not ok:
        raise SystemExit(stage)


def denied(root):
    import pywintypes
    import win32file

    for file in ("quota-journal.dpapi","quota-policy.dpapi","command.db","policy.db"):
        try:
            handle = win32file.CreateFile(str(root/"fixture"/"service-state"/"quota"/file),
                                          0x80000000,7,None,3,0,None)
        except pywintypes.error as error:
            require(error.winerror==5,31)
        else:
            handle.Close()
            raise SystemExit(32)


def signal(visible):
    return {"visible":visible,"locked":False,"foreground":False,"idle_sec":300,
            "sampled_ns":time.monotonic_ns()}


def main():
    import win32security

    root,name,pipe,sid,session = sys.argv[1:]
    root = Path(root)
    require(caller()==(sid,int(session)),30)
    require(not win32security.CheckTokenMembership(None,win32security.ConvertStringSidToSid("S-1-5-32-544")),30)
    client = ScmQuotaClient(name,pipe)
    end = time.monotonic()+30
    while time.monotonic()<end:
        view = client.observe(signal(True))
        if view["mode"]=="allowed":
            require(view["used_sec"]==0 and view["remaining_sec"]==180,33)
            break
        time.sleep(0.15)
    else:
        raise SystemExit(34)
    denied(root)
    require(client.observe(signal(False))["mode"]=="safe_stop",35)


if __name__=="__main__":
    sys.addaudithook(guard)
    main()
