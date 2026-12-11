"""Protected quota construction for explicitly enabled disposable SCM Lab only."""
from agent.policy.verify import PolicyCache
from agent.storage.acl import private_directory,current_sid,verify_private
from agent.storage.keys import load_key
from agent.sync.command_journal import CommandJournal
from agent.sync.heartbeat import Heartbeat
from agent.sync.policy_sync import PolicySync,SyncCycle
from agent.time.native_runtime import NativeQuota
from agent.time.quota import QuotaEngine
from agent.time.runtime import QuotaRuntime

SIGNING_FIXTURE = b"p"*32


def build_quota(state,network,transport,session,initialize):
    root = private_directory(state/"quota")
    paths = (root/"command.db",root/"policy.db")
    for path in paths:
        if path.exists():
            verify_private(path,current_sid())
        elif not initialize:
            raise ValueError("quota database missing on restart")
    journal_key = load_key(root,"quota-journal",initialize=initialize)
    policy_key = load_key(root,"quota-policy",initialize=initialize)
    device,child = network["device_id"],network["child_id"]
    journal = CommandJournal(paths[0],device,child,journal_key,synthetic=True)
    cache = PolicyCache(paths[1],device,child,SIGNING_FIXTURE,policy_key)
    engine = QuotaEngine(journal,cache,synthetic=True,initialize=initialize)
    for path in paths:
        verify_private(path,current_sid())
    runtime = QuotaRuntime(engine,SyncCycle(Heartbeat(transport),PolicySync(transport,cache)))
    return NativeQuota(runtime,session)
