"""Visible, explicitly consented Lab bootstrap from unpaired to composed runtime."""
import threading
import time

from agent.service.components import build_agent
from agent.service.setup_ipc import SetupPipe,UNAVAILABLE
from agent.storage.acl import private_directory
from agent.storage.credential_vault import CredentialVault
from agent.sync.credentials import Credentials
from shared.policy import valid_key


class ProductRuntime:
    def __init__(self,state,transport,pipe,identity,signing_key,domains,*,dns_upstream=None,
                 initialize=False,synthetic=False):
        if (synthetic is not True or transport.host not in ("localhost","127.0.0.1")
                or not valid_key(signing_key) or type(identity[1]) is not int or identity[1]<=0):
            raise ValueError("explicit loopback interactive Lab required")
        self.root=private_directory(state)
        self.credentials=Credentials(transport,CredentialVault(self.root/"credentials",transport,initialize=initialize))
        self.transport,self.pipe,self.identity=transport,pipe,identity
        self.signing_key,self.domains,self.dns_upstream=signing_key,tuple(domains),dns_upstream
        self.runtime=None
        self.phase="waiting"
        self.agent_ready=threading.Event()
        self.setup=SetupPipe(pipe+"-setup",*identity,self)

    def status(self):
        model={**UNAVAILABLE,**self.credentials.status(),"runtime":self.phase}
        runtime=self.runtime
        if self.phase=="running" and not self.agent_ready.is_set():
            model["runtime"]="starting"
        if self.phase=="running" and runtime is not None and self.agent_ready.is_set():
            quota=runtime.quota
            with quota.runtime.lock:
                channel=quota.runtime.cycle.heartbeat
                heartbeat=channel.state
                if heartbeat=="online" and (channel.anchor is None or not 0<=time.monotonic()-channel.anchor[1]<=65):
                    heartbeat="offline"
            if model["state"]!="connected":
                heartbeat={"untrusted":"untrusted","reauthorize":"unauthorized"}.get(model["state"],"offline")
            view=quota.status()
            model.update(heartbeat=heartbeat,reason=view["reason"],
                         policy_version=quota.runtime.latest_version if heartbeat=="online" and view["mode"]!="safe_stop" else None,
                         dns_ready=runtime.dns is not None and runtime.dns.endpoint is not None)
        else:
            model["reason"]="waiting_for_pairing" if self.phase=="waiting" else "runtime_unavailable"
        return model

    def pair(self,code,consent):
        if self.phase=="waiting":
            self.credentials.pair(code,consent)
        return self.status()

    def on_session_event(self,session,event):
        if self.runtime is not None:
            self.runtime.on_session_event(session,event)

    def on_power_event(self,event):
        if self.runtime is not None:
            self.runtime.on_power_event(event)

    def _run_agent(self,stop):
        self.phase="starting"
        self.runtime=build_agent(self.root,self.credentials.scope(),self.transport,self.credentials,
                                 self.pipe,self.identity,self.signing_key,self.domains,self.dns_upstream)
        self.phase="running"
        return self.runtime.run(stop,self.agent_ready)

    def run(self,stop,ready):
        pipe_ready=threading.Event()
        errors=[]

        def serve():
            try:
                self.setup.serve(stop,pipe_ready)
            except Exception:
                errors.append("setup")
                pipe_ready.set()
                stop.set()

        worker=threading.Thread(target=serve,name="ogk-setup-ipc")
        worker.start()
        try:
            if not pipe_ready.wait(5) or errors or stop.is_set():
                raise RuntimeError("setup pipe unavailable")
            ready.set()
            while not stop.is_set() and self.credentials.scope() is None:
                stop.wait(0.2)
            if not stop.is_set():
                return self._run_agent(stop)
            return "stopped"
        except Exception:
            self.phase="failed"
            raise
        finally:
            if self.phase!="failed":
                self.phase="stopped"
            stop.set()
            worker.join(15)
            if worker.is_alive() or errors:
                raise RuntimeError("setup pipe shutdown incomplete")
