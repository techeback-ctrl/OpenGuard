"""Compose synthetic Agent components with explicit Server trust and private state."""
from agent.policy.verify import PolicyCache
from agent.service.runtime import ServiceRuntime
from agent.storage.acl import current_sid,private_directory,verify_private
from agent.storage.keys import load_key
from agent.sync.command_journal import CommandJournal
from agent.sync.heartbeat import Heartbeat
from agent.sync.lab_server import LabServer, scoped_key
from agent.sync.managed import ManagedEventSync,RotatingCommandClient
from agent.sync.outbox import Outbox
from agent.sync.activity import ActivityProducer
from agent.sync.policy_sync import PolicySync,SyncCycle
from agent.time.managed_quota import ManagedQuota
from agent.time.quota import QuotaEngine
from agent.time.runtime import QuotaRuntime


def build_quota(state,scope,transport,session,signing_key,*,initialize):
    if not initialize and not (state/"quota").is_dir():
        raise ValueError("missing quota storage")
    root=private_directory(state/"quota", create=initialize)
    paths=(root/"command.db",root/"policy.db")
    for path in paths:
        if not initialize:
            if not path.is_file():
                raise ValueError("incomplete quota storage")
            verify_private(path,current_sid())
    journal_key=load_key(root,"quota-journal",initialize=initialize)
    cache_key=load_key(root,"quota-policy",initialize=initialize)
    device,child=scope["device_id"],scope["child_id"]
    journal=CommandJournal(paths[0],device,child,journal_key,synthetic=True,initialize=initialize)
    cache=PolicyCache(paths[1],device,child,signing_key,cache_key,initialize=initialize)
    engine=QuotaEngine(journal,cache,synthetic=True,initialize=initialize)
    if not initialize and cache.current() is None and engine.store.snapshot()["day"] is not None:
        # The first verified quota tick can only occur after storing a policy.
        raise ValueError("missing previously active policy")
    for path in paths:
        verify_private(path,current_sid())
    return ManagedQuota(QuotaRuntime(engine,SyncCycle(Heartbeat(transport),PolicySync(transport,cache))),session)


def build_agent(state,scope,transport,credentials,pipe,identity,signing_key,domains,dns_upstream=None,
                require_existing=False):
    if (credentials.vault.root != state/"credentials" or credentials.transport is not transport
            or scope is None or scope != credentials.scope()):
        raise ValueError("paired runtime binding required")
    signing_key = scoped_key(transport, credentials, scope, signing_key)
    initialize = not (state/"runtime").exists()
    if require_existing and initialize:
        raise ValueError("existing runtime missing")
    credentials.vault.authorize_runtime(credentials.record, initialize=initialize)
    root=private_directory(state/"runtime", create=initialize)
    path=root/"outbox.db"
    if not initialize:
        if not path.is_file():
            raise ValueError("incomplete runtime storage")
        verify_private(path,current_sid())
    activity=load_key(root,"activity",initialize=initialize)
    quota=build_quota(root,scope,transport,identity[1],signing_key,initialize=initialize)
    outbox=Outbox(path,scope["device_id"],scope["child_id"],activity,domains,
                  synthetic=True,initialize=initialize)
    verify_private(path,current_sid())
    quota.activity=ActivityProducer(outbox)
    uri=f"wss://{transport.host}:{transport.port}/commands"
    command=RotatingCommandClient(uri,transport.cafile,transport.pin,quota.runtime.engine.journal,
                                  ready_for_offers=quota.eligible,confirm_reconnect=quota.confirm_reconnect,
                                  ready_for_recheck=quota.ready_for_recheck)
    dns=None
    if dns_upstream == ("windows", 53):
        from agent.dns.windows import WindowsDns
        if not isinstance(transport, LabServer) or not transport.cloud:
            raise ValueError("Windows DNS requires Cloud Core")
        dns = WindowsDns(quota.domain_state, control_host=transport.host)
        from agent.dns.cloud_route import installed_route
        dns.route = installed_route(state, pipe, identity[1], dns.proxy)
    elif dns_upstream is not None:
        from agent.dns.service import DnsService

        dns=DnsService(dns_upstream,quota.domain_state,synthetic=True,dual_stack=True)
    service = ServiceRuntime(ManagedEventSync(transport,outbox),transport,credentials,pipe,*identity,
                             quota=quota,command_client=command,dns=dns,requests_lab=True,
                             application_picker=isinstance(transport, LabServer))
    if isinstance(transport, LabServer):
        service.pipe.require_standard = service.quota_pipe.require_standard = True
    return service
