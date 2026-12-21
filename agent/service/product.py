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
        # The existing vault authenticates its original endpoint. Only network
        # clients use the verified replacement, including the command channel.
        if vault_exists and public_guard is not None:
            from agent.service.domain_update import connection_for_update
            self.transport = connection_for_update(state, transport)
        self._check_configuration(check_ca=first_use or self.transport is not transport)
        self.root=private_directory(state, create=first_use)
        vault=CredentialVault(self.root/"credentials",transport,initialize=first_use,
                              runtime_exists=self._runtime_exists)
        self._runtime_exists = vault.runtime_exists
        self.repairing = False
        self.credentials=Credentials(self.transport,vault,before_pair=self._check_configuration)
        self.pipe,self.identity=pipe,identity
        self.signing_key = ProvisionedPolicyKey(self.credentials) if provision_policy_key else signing_key
        self.runtime=None
        self.windows_dns = None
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

    def windows_dns_policy(self):
        """Only an exclusive, verified session may apply the child's rules."""
        from agent.dns.cloud_route import active_session
        from agent.policy.domain_rules import DomainState

        runtime = self.runtime
        if runtime is None or not active_session(self.identity[1]):
            return DomainState.verified(None, None)
        policy = runtime.quota.domain_state()
        if not active_session(self.identity[1]):
            return DomainState.verified(None, None)
        return policy

    def dns_observer(self):
        from agent.dns.cloud_route import active_session

        service = self.runtime
        if self.phase != "running" or not self.agent_ready.is_set() or service is None:
            return None
        quota = service.quota
        producer = quota.activity
        context = quota.dns_activity_context()
        if producer is None or context is None:
            return None
        stamp = producer.outbox.collection_stamp()
        if stamp is None:
            return None

        def live():
            dns = self.windows_dns
            return (self.phase == "running" and self.agent_ready.is_set() and service is self.runtime
                    and service.running.is_set() and service._stop is not None and not service._stop.is_set()
                    and quota is service.quota and quota.activity is producer
                    and dns.healthy and dns.route is not None and dns.route.ready
                    and active_session(self.identity[1]))

        def publish(subject, denied, snapshot):
            if live() and self.windows_dns_policy() == snapshot:
                return quota.collect_dns_activity(context, stamp[0], subject, denied, snapshot, live=live)

        return (self.identity, publish) if live() else None

    def start_windows_dns(self, stop):
        if self.dns_upstream != ("windows", 53):
            return None
        from agent.dns.cloud_route import installed_route
        from agent.dns.windows import WindowsDns

        if not isinstance(self.transport, LabServer) or not self.transport.cloud:
            raise ValueError("Windows DNS requires Cloud Core")
        self.windows_dns = WindowsDns(self.windows_dns_policy, control_host=self.transport.host)
        self.windows_dns.browser_only = True
        self.windows_dns.observer = self.dns_observer
        self.windows_dns.route = installed_route(self.root, self.pipe)
        worker = threading.Thread(target=self.windows_dns.run, args=(stop, threading.Event()),
                                  name="ogk-windows-dns")
        worker.start()
        return worker

    def web_notice(self):
        from agent.dns.web_signal import web_notice

        if self.phase != "running" or not self.agent_ready.is_set():
            return {"quota": False, "recent": False}
        return web_notice(self.windows_dns, self.windows_dns_policy)

    def update_dns_status(self, model):
        dns = self.windows_dns
        if dns is None and self.runtime is not None:
            dns = self.runtime.dns
        if dns is None:
            return
        model["dns_ready"] = dns.endpoint is not None and getattr(dns, "healthy", True)
        route = getattr(dns, "route", None)
        if route is not None:
            model["dns_routed"] = model["dns_ready"] and route.ready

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
                         policy_version=quota.applied_version() if heartbeat=="online" and view["mode"]!="safe_stop" else None)
        else:
            model["reason"]="waiting_for_pairing" if self.phase=="waiting" else "runtime_unavailable"
        if self.phase == "waiting" and getattr(self, "repairing", False) and not model["paired"]:
            model["reason"] = "waiting_for_repair"
        self.update_dns_status(model)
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
                                 self.pipe,self.identity,self.signing_key,self.domains,
                                 None if self.windows_dns is not None else self.dns_upstream,
                                 self._runtime_exists)
        self._runtime_exists = True
        self.phase="running"
        return self.runtime.run(stop,self.agent_ready)

    def _session(self, stop):
        # A revoked session must end without stopping the SCM service or the setup pipe.
        local = threading.Event()
        rejected = threading.Event()

        def watch():
            while not local.wait(.1):
                if stop.is_set():
                    local.set()
                elif self.agent_ready.is_set() and self.credentials.state == "reauthorize":
                    rejected.set()
                    local.set()

        watcher = threading.Thread(target=watch, name="ogk-session-stop")
        watcher.start()
        try:
            result = self._run_agent(local)
        finally:
            local.set()
            watcher.join()
        if stop.is_set() or not rejected.is_set():
            return result
        self.agent_ready.clear()
        self.runtime = None
        if self.windows_dns is not None:
            with self.windows_dns.proxy.lock:
                self.windows_dns.proxy.cache.clear()
                self.windows_dns.proxy.web_signal.clear()
        self.credentials = self.credentials.pairing_after_rejection()
        self.signing_key = ProvisionedPolicyKey(self.credentials)
        self._runtime_exists = False
        self.repairing = True
        self.phase = "waiting"
        return "wait_for_pairing"

    def _sessions(self, stop):
        while not stop.is_set():
            if self.credentials.scope() is None:
                stop.wait(.2)
                continue
            if not isinstance(self.signing_key, ProvisionedPolicyKey):
                return self._run_agent(stop)
            result = self._session(stop)
            if result != "wait_for_pairing":
                return result
        return "stopped"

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
        dns_worker = None
        worker.start()
        try:
            if not pipe_ready.wait(5) or errors or stop.is_set():
                raise RuntimeError("setup pipe unavailable")
            dns_worker = self.start_windows_dns(stop)
            ready.set()
            return self._sessions(stop)
        except Exception:
            self.phase="failed"
            raise
        finally:
            if self.phase!="failed":
                self.phase="stopped"
            stop.set()
            worker.join(15)
            if dns_worker is not None:
                dns_worker.join(15)
                if dns_worker.is_alive():
                    raise RuntimeError("Windows DNS shutdown incomplete")
            if worker.is_alive() or errors:
                raise RuntimeError("setup pipe shutdown incomplete")
