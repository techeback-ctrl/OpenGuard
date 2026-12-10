"""Disposable hosted SCM fixture: actual adapter, DPAPI, Outbox and read-only IPC.

No real enrollment, network access, enforcement, persistent service or autostart.
Only the separate, explicitly authorized GitHub Windows Lab test invokes this.
"""
import json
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
from agent.sync.outbox import Outbox

FIELDS = {"marker","name","sid","session","require_existing","cleanup"}
MARKER = "OGK-disposable-SCM-lab-v1"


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
        key = load_key(self.state,"activity",initialize=not config["require_existing"])
        outbox = Outbox(self.state/"outbox.db","synthetic-device","synthetic-child",key,(),
                        synthetic=True)
        transport = OfflineTransport()
        pipe = "ogk-report-"+config["name"].split("-")[-1]
        self.runtime = ServiceRuntime(OfflineSync(outbox),transport,lambda:None,pipe,
                                      config["sid"],config["session"],0.1)

    def run(self,stop,ready):
        try:
            return self.runtime.run(stop,ready)
        finally:
            if self.config["cleanup"]:
                verify_private(self.state,SYSTEM,directory=True)
                shutil.rmtree(self.state)


def read_fixture(path):
    if sys.platform!="win32" or current_sid()!=SYSTEM or path.name!="fixture.json":
        raise ValueError("explicit SYSTEM SCM Lab fixture required")
    if not path.is_absolute() or path.stat().st_size>4096:
        raise ValueError("invalid fixture location")
    value = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(value,dict) or set(value)!=FIELDS or value["marker"]!=MARKER
            or not isinstance(value["name"],str)
            or not re.fullmatch(r"OpenGuardKidsLab-[a-f0-9]{32}",value["name"])
            or type(value["session"]) is not int or value["session"]<0
            or type(value["require_existing"]) is not bool or type(value["cleanup"]) is not bool
            or value["sid"]==SYSTEM):
        raise ValueError("invalid SCM fixture")
    verify_private(path.parent,value["sid"],directory=True)
    verify_private(path,value["sid"])
    return value


def main():
    import servicemanager

    if len(sys.argv)!=3 or sys.argv[1]!="--host":
        raise ValueError("explicit fixture host required")
    path = Path(sys.argv[2])
    config = read_fixture(path)
    cls = service_class(lambda:FixtureRuntime(path.parent,config))
    cls._svc_name_ = config["name"]
    servicemanager.Initialize()
    servicemanager.PrepareToHostSingle(cls)
    servicemanager.StartServiceCtrlDispatcher()


if __name__=="__main__":
    main()
