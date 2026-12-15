"""Disposable hosted SCM fixture: actual adapter, DPAPI, Outbox and read-only IPC.

No real enrollment, external network access, enforcement, persistent service or autostart.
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
from agent.storage.crypto import protect_key
from tools.scm_lab.live_runtime import live_runtime, validate_network
from tools.scm_lab.quota_runtime import confirm_startup
from tools.scm_lab.product_runtime import product_runtime,validate_product_network
from tools.windows_lab_pytest import guard
from agent.sync.outbox import Outbox

FIELDS = {"marker","name","sid","session","require_existing","cleanup"}
MARKER = "OGK-disposable-SCM-lab-v1"
LIVE_FIELDS = FIELDS | {"owner","network"}
LIVE_MARKER = "OGK-disposable-SCM-lab-v2"
PRODUCT_MARKER = "OGK-disposable-SCM-lab-v3"


class OfflineTransport:
    def request(self,*args,**kwargs):
        raise OSError("network intentionally unavailable in SCM fixture")


class OfflineSync:
    def __init__(self,outbox):
        self.outbox = outbox

    def run(self,stop,credentials):
        stop.wait()
        return "stopped"


def publish_receipt(path, value):
    """The fixture directory already admits only the runner and SYSTEM."""
    temporary = path.with_suffix(".tmp")
    temporary.write_text(value, encoding="ascii")
    temporary.replace(path)


class FixtureReady:
    """A listener-ready receipt, not an authorization or quota grant."""
    def __init__(self, event, receipt):
        self.event, self.receipt = event, receipt

    def set(self):
        publish_receipt(self.receipt, "ready")
        self.event.set()


class FixtureRuntime:
    def __init__(self,root,config):
        self.config = config
        self.state = private_directory(root/"service-state")
        try:
            if self.quota_lab:
                for name in ("quota-ready", "quota-ready.tmp", "quota-failure", "quota-failure.tmp"):
                    (root / name).unlink(missing_ok=True)
            self._compose(root, config)
        except Exception as error:
            self._failed("bootstrap", error)
            self._cleanup_after_error(error)
            raise

    @property
    def quota_lab(self):
        return self.config.get("network", {}).get("quota_lab") is True

    def _compose(self, root, config):
        if config["marker"]==PRODUCT_MARKER:
            self.runtime=product_runtime(root,self.state,config)
            return
        if config["marker"]==LIVE_MARKER:
            self.runtime = live_runtime(root,self.state,config)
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

    def on_session_event(self,session,event):
        self.runtime.on_session_event(session,event)

    def on_power_event(self,event):
        self.runtime.on_power_event(event)

    def _failed(self, stage, error):
        if self.quota_lab:
            try:
                publish_receipt(self.state.parent / "quota-failure", stage)
            except OSError:
                error.add_note("SCM fixture failure receipt unavailable")

    def _cleanup_after_error(self, error):
        try:
            self.cleanup()
        except Exception:
            error.add_note("SCM fixture secure cleanup failed; protected state retained")

    def cleanup(self):
        if self.quota_lab:
            for name in ("quota-ready", "quota-ready.tmp", "quota-failure.tmp"):
                (self.state.parent / name).unlink(missing_ok=True)
        if self.config.get("network", {}).get("dns_lab_port") is not None:
            (self.state.parent.parent / "dns-endpoint.json").unlink(missing_ok=True)
            (self.state.parent.parent / "dns-endpoint.tmp").unlink(missing_ok=True)
        if self.config["cleanup"] and self.state.exists():
            verify_private(self.state, SYSTEM, directory=True)
            shutil.rmtree(self.state)

    def run(self, stop, ready):
        stage = "policy"
        try:
            if self.quota_lab:
                if not confirm_startup(self.runtime.quota, self.config["network"], stop):
                    if stop.is_set():
                        self.cleanup()
                        return "stopped"
                    raise RuntimeError("authenticated SCM quota startup unavailable")
                ready = FixtureReady(ready, self.state.parent / "quota-ready")
            stage = "runtime"
            result = self.runtime.run(stop, ready)
        except Exception as error:
            self._failed(stage, error)
            self._cleanup_after_error(error)
            raise
        self.cleanup()
        return result


def read_fixture(path):
    if sys.platform!="win32" or current_sid()!=SYSTEM or path.name!="fixture.json":
        raise ValueError("explicit SYSTEM SCM Lab fixture required")
    if not path.is_absolute() or path.stat().st_size>4096:
        raise ValueError("invalid fixture location")
    value = json.loads(path.read_text(encoding="utf-8"))
    live = isinstance(value,dict) and value.get("marker") in (LIVE_MARKER,PRODUCT_MARKER)
    expected = LIVE_FIELDS if live else FIELDS
    if (not isinstance(value,dict) or set(value)!=expected or value["marker"] not in (MARKER,LIVE_MARKER,PRODUCT_MARKER)
            or not isinstance(value["name"],str)
            or not re.fullmatch(r"OpenGuardKidsLab-[a-f0-9]{32}",value["name"])
            or type(value["session"]) is not int or value["session"]<0
            or type(value["require_existing"]) is not bool or type(value["cleanup"]) is not bool
            or value["sid"]==SYSTEM):
        raise ValueError("invalid SCM fixture")
    owner = value["owner"] if live else value["sid"]
    if live:
        if value["marker"]==PRODUCT_MARKER:
            validate_product_network(value["network"])
        else:
            validate_network(value["network"])
        if not path.parent.parent.name.startswith("ogk-security-"):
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
    cls = service_class(lambda:FixtureRuntime(path.parent,config),
                        abort_start=lambda runtime: runtime.cleanup())
    cls._svc_name_ = config["name"]
    servicemanager.Initialize()
    servicemanager.PrepareToHostSingle(cls)
    servicemanager.StartServiceCtrlDispatcher()


if __name__=="__main__":
    main()
