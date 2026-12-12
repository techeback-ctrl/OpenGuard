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


def build_quota(state,scope,transport,session,signing_key):
    root=private_directory(state/"quota")
    paths=(root/"command.db",root/"policy.db")
    exists=[path.exists() for path in paths]
    if any(exists) and not all(exists):
        raise ValueError("incomplete quota storage")
    initialize=not any(exists)
    for path in paths:
        if path.exists():
            verify_private(path,current_sid())
    journal_key=load_key(root,"quota-journal",initialize=initialize)
    cache_key=load_key(root,"quota-policy",initialize=initialize)
    device,child=scope["device_id"],scope["child_id"]
    journal=CommandJournal(paths[0],device,child,journal_key,synthetic=True)
    cache=PolicyCache(paths[1],device,child,signing_key,cache_key)
    if type(transport) is LabServer and not initialize:
        # Verify the saved signature before any network or upload worker can start.
        cache.current()
    engine=QuotaEngine(journal,cache,synthetic=True,initialize=initialize)
    for path in paths:
        verify_private(path,current_sid())
    return ManagedQuota(QuotaRuntime(engine,SyncCycle(Heartbeat(transport),PolicySync(transport,cache))),session)


def build_agent(state,scope,transport,credentials,pipe,identity,signing_key,domains,dns_upstream=None):
    signing_key = scoped_key(transport, credentials, scope, signing_key)
    root=private_directory(state/"runtime")
    path=root/"outbox.db"
    if path.exists():
        verify_private(path,current_sid())
    activity=load_key(root,"activity",initialize=not path.exists())
    outbox=Outbox(path,scope["device_id"],scope["child_id"],activity,domains,synthetic=True)
    verify_private(path,current_sid())
    quota=build_quota(root,scope,transport,identity[1],signing_key)
    quota.activity=ActivityProducer(outbox)
    uri=f"wss://{transport.host}:{transport.port}/commands"
    command=RotatingCommandClient(uri,transport.cafile,transport.pin,quota.runtime.engine.journal)
    dns=None
    if dns_upstream is not None:
        from agent.dns.service import DnsService

        dns=DnsService(dns_upstream,quota.domain_state,synthetic=True)
    return ServiceRuntime(ManagedEventSync(transport,outbox),transport,credentials,pipe,*identity,
                          quota=quota,command_client=command,dns=dns,requests_lab=True)
