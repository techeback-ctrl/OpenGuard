"""Disposable hosted SCM fixture: actual adapter, DPAPI, Outbox and read-only IPC.

No real enrollment, network access, enforcement, persistent service or autostart.
Only the separate, explicitly authorized GitHub Windows Lab test invokes this.
"""
import json
import os
import threading
import re
import shutil
import sys
from pathlib import Path

# The SCM starts Python with -I and a different working directory.
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))

from agent.service.runtime import ServiceRuntime
from agent.service.scm import service_class
from agent.storage.acl import SYSTEM, current_sid, private_directory, verify_private
from agent.storage.keys import load_key
from agent.storage.crypto import protect_key
from tools.scm_lab.live_runtime import live_runtime, validate_network
from tools.windows_lab_pytest import guard
from agent.sync.outbox import Outbox

FIELDS = {"marker","name","sid","session","require_existing","cleanup"}
MARKER = "OGK-disposable-SCM-lab-v1"
LIVE_FIELDS = FIELDS | {"owner","network","recovery"}
LIVE_MARKER = "OGK-disposable-SCM-lab-v2"


class OfflineTransport:
    def request(self,*args,**kwargs):
        raise OSError("network intentionally unavailable in SCM fixture")


class OfflineSync:
    def __init__(self,outbox):
        self.outbox = outbox

    def run(self,stop,credentials):
        stop.wait()
        return "stopped"


class FixtureRuntime:
    def __init__(self,root,config):
        self.config = config
        self.state = private_directory(root/"service-state")
        if config["marker"]==LIVE_MARKER:
            self.runtime = live_runtime(root,self.state,config)
            self.root = root
            self._canary(root)
            return
        key = load_key(self.state,"activity",initialize=not config["require_existing"])
        outbox = Outbox(self.state/"outbox.db","synthetic-device","synthetic-child",key,(),
                        synthetic=True)
        transport = OfflineTransport()
        pipe = "ogk-report-"+config["name"].split("-")[-1]
        self.runtime = ServiceRuntime(OfflineSync(outbox),transport,lambda:None,pipe,
                                      config["sid"],config["session"],0.1)

    def _canary(self,root):
        path = root.parent/"system-canary.dpapi"
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(protect_key(b"z"*32,"lab-canary"))

    def _fault(self,stop,ready):
        # Private, one-shot fault injection for this disposable test host only.
        if not ready.wait(10):
            return
        path = self.root/"simulate-crash"
        while not stop.wait(0.05):
            if path.is_file():
                verify_private(path,self.config["owner"])
                path.unlink()
                os._exit(23)

    def run(self,stop,ready):
        worker = None
        if self.config.get("recovery") is True:
            worker = threading.Thread(target=self._fault,args=(stop,ready),daemon=True)
            worker.start()
        try:
            return self.runtime.run(stop,ready)
        finally:
            stop.set()
            if worker is not None:
                worker.join(2)
            if self.config["cleanup"]:
                verify_private(self.state,SYSTEM,directory=True)
                shutil.rmtree(self.state)


def read_fixture(path):
    if sys.platform!="win32" or current_sid()!=SYSTEM or path.name!="fixture.json":
        raise ValueError("explicit SYSTEM SCM Lab fixture required")
    if not path.is_absolute() or path.stat().st_size>4096:
        raise ValueError("invalid fixture location")
    value = json.loads(path.read_text(encoding="utf-8"))
    live = isinstance(value,dict) and value.get("marker")==LIVE_MARKER
    expected = LIVE_FIELDS if live else FIELDS
    if (not isinstance(value,dict) or set(value)!=expected or value["marker"] not in (MARKER,LIVE_MARKER)
            or not isinstance(value["name"],str)
            or not re.fullmatch(r"OpenGuardKidsLab-[a-f0-9]{32}",value["name"])
            or type(value["session"]) is not int or value["session"]<0
            or type(value["require_existing"]) is not bool or type(value["cleanup"]) is not bool
            or value["sid"]==SYSTEM):
        raise ValueError("invalid SCM fixture")
    owner = value["owner"] if live else value["sid"]
    if live:
        validate_network(value["network"])
        if type(value["recovery"]) is not bool or not path.parent.parent.name.startswith("ogk-security-"):
            raise ValueError("invalid recovery fixture")
    verify_private(path.parent,owner,directory=True)
    verify_private(path,owner)
    return value


def main():
    import servicemanager

    if len(sys.argv)!=3 or sys.argv[1]!="--host":
        raise ValueError("explicit fixture host required")
    path = Path(sys.argv[2])
    sys.addaudithook(guard)
    config = read_fixture(path)
    cls = service_class(lambda:FixtureRuntime(path.parent,config))
    cls._svc_name_ = config["name"]
    servicemanager.Initialize()
    servicemanager.PrepareToHostSingle(cls)
    servicemanager.StartServiceCtrlDispatcher()


if __name__=="__main__":
    main()
