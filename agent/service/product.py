"""Visible, explicitly consented Lab bootstrap from unpaired to composed runtime."""
import threading
import time
from pathlib import Path

from agent.service import ipc
from agent.service.components import build_agent
from agent.service.setup_ipc import SetupPipe,UNAVAILABLE
from agent.storage.acl import private_directory
from agent.storage.credential_vault import CredentialVault
from agent.sync.credentials import Credentials
from agent.sync.key_provisioning import ProvisionedPolicyKey
from agent.sync.lab_config import checked_domains, inspect_state, local_path, validate_ca, validate_dns
from agent.sync.lab_server import LabServer, valid_setup
from agent.sync.server_bundle import check_core_bundle
from shared.pinned_https import PinnedHTTPS


def require_interactive_lab(synthetic, identity):
    if (synthetic is not True or not isinstance(identity, tuple) or len(identity) != 2
            or not isinstance(identity[0], str) or not identity[0]
            or type(identity[1]) is not int or identity[1] <= 0):
        raise ValueError("explicit interactive Lab configuration required")


def require_lan_identity(synthetic, identity):
    require_interactive_lab(synthetic, identity)
    if identity[0] in (ipc.SYSTEM, "S-1-5-19", "S-1-5-20"):
        raise ValueError("interactive Lab user required")


class ProductRuntime:
    @classmethod
    def for_lan_lab(cls, state, *, host, port, cafile, pin, service_name, identity, domains,
                    policy_key_for=None, provision_policy_key=False, initialize=False, synthetic=False,
                    dns_upstream=None, public_guard=None, cloud=False):
        """Explicit existing resolver or opted-in authenticated Core-only provisioning."""
        require_lan_identity(synthetic, identity)
        if (type(provision_policy_key) is not bool or
                (policy_key_for is not None if provision_policy_key else not callable(policy_key_for))):
            raise ValueError("one explicit device policy key source required")
        pipe = ipc.service_pipe(service_name)
        ipc.safe_sid(identity[0])
        state = local_path(state)
        transport = LabServer(host, port, cafile, pin, cloud=cloud)
        return cls(state, transport, pipe, identity, policy_key_for, domains, initialize=initialize,
                   synthetic=synthetic, dns_upstream=dns_upstream, public_guard=public_guard,
                   provision_policy_key=provision_policy_key)

    def __init__(self,state,transport,pipe,identity,signing_key,domains,*,dns_upstream=None,
                 initialize=False,synthetic=False,public_guard=None,provision_policy_key=False):
        require_interactive_lab(synthetic, identity)
        if (type(provision_policy_key) is not bool or
                (type(transport) is not LabServer or signing_key is not None if provision_policy_key
                 else not valid_setup(transport, signing_key))):
            raise ValueError("explicit interactive Lab configuration required")
        if public_guard is not None and (type(transport) is not LabServer or not callable(public_guard)):
            raise ValueError("trusted Core public guard required")
        self.public_guard = public_guard
        state = local_path(state) if type(transport) is LabServer else Path(state)
        self.domains = checked_domains(domains)
        self.transport,self.dns_upstream=transport,dns_upstream
        self._runtime_exists, vault_exists = inspect_state(state)
        first_use = initialize is True and not self._runtime_exists and not vault_exists
        self._check_configuration(check_ca=first_use)
        self.root=private_directory(state, create=first_use)
        vault=CredentialVault(self.root/"credentials",transport,initialize=first_use,
                              runtime_exists=self._runtime_exists)
        self.credentials=Credentials(transport,vault,before_pair=self._check_configuration)
        self.pipe,self.identity=pipe,identity
        self.signing_key = ProvisionedPolicyKey(self.credentials) if provision_policy_key else signing_key
        self.runtime=None
        self.phase="waiting"
        self.agent_ready=threading.Event()
        self.setup=SetupPipe(pipe+"-setup",*identity,self)
        self.setup.require_standard = isinstance(transport, LabServer)

    def _check_configuration(self, *, check_ca=True):
        validate_dns(self.dns_upstream)
        if check_ca and isinstance(self.transport, LabServer):
            if self.public_guard is not None:
                self.public_guard(self.transport)
            check_core_bundle(self.transport)
        elif check_ca and isinstance(self.transport, PinnedHTTPS):
            validate_ca(self.transport.cafile)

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
                         dns_ready=runtime.dns is not None and runtime.dns.endpoint is not None
                         and getattr(runtime.dns, "healthy", True) and view["mode"] != "safe_stop")
            route = getattr(runtime.dns, "route", None)
            if route is not None:
                model["dns_routed"] = model["dns_ready"] and route.ready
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
                                 self.pipe,self.identity,self.signing_key,self.domains,self.dns_upstream,
                                 self._runtime_exists)
        self._runtime_exists = True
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
