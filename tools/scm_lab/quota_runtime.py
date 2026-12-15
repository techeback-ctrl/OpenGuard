"""Protected quota construction for explicitly enabled disposable SCM Lab only."""
import time

from agent.policy.verify import PolicyCache
from agent.storage.acl import private_directory,current_sid,verify_private
from agent.storage.keys import load_key
from agent.sync.command_journal import CommandJournal
from agent.sync.heartbeat import Heartbeat
from agent.sync.policy_sync import PolicySync,SyncCycle
from agent.time.native_runtime import NativeQuota
from agent.time.quota import QuotaEngine
from agent.time.runtime import QuotaRuntime
from agent.time.usage import Sample
from shared.commands import local_day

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


def confirm_startup(quota, network, stop):
    """Require the advertised policy and authenticated clock before Lab workers.

    No visible sample, grant, clock fallback or bypass of the usual IPC checks.
    Only transport unavailability permits a bounded initial recheck.
    """
    runtime = quota.runtime
    idle = Sample(False, False, True, False, False, 300)
    for attempt in range(3):
        if stop.is_set():
            return False
        confirmed = runtime.synchronize(
            network["token"], idle, local_day(time.time_ns() // 1000),
            reconnect_guard=lambda: not stop.is_set())
        if confirmed:
            stamp = runtime.engine.clock.read()
            policy = runtime.engine.cache.current()
            if (not stop.is_set() and stamp is not None and policy is not None
                    and stamp[1] == policy["version"] == network["policy_version"]):
                return True
            return False
        if (runtime.cycle.heartbeat.state != "offline"
                or runtime.cycle.policy_state != "unavailable"):
            return False
        if attempt < 2 and stop.wait(0.2):
            return False
    return False
