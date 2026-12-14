"""Synthetic lifecycle cases; accelerated one-hour independent usage reference."""
from dataclasses import replace

import pytest

from agent.service.quota_ipc import quota_request
from agent.time.native_runtime import NativeQuota,LEASE_NS,valid_sample
from agent.time.quota import safe_stop
from agent.time.windows_session import idle_seconds
from agent.tray.quota import countdown,quota_text
from agent.sync.heartbeat import Heartbeat
from agent.sync.policy_sync import PolicySync,SyncCycle
from agent.time.runtime import QuotaRuntime
from test_quota_engine import make,Clock,BASE,SECOND


class Recorder:
    def __init__(self):
        self.last = None
        self.invalidated = False

    def observe(self,sample):
        self.last = sample
        return {**safe_stop("fixture"),"mode":"allowed" if sample.active else "safe_stop"}

    def invalidate(self,reason):
        self.invalidated = True


def signal(stamp,**changes):
    return {"visible":True,"locked":False,"foreground":True,"idle_sec":0,
            "sampled_ns":stamp,**changes}


@pytest.mark.parametrize("change",[{"idle_sec":301},{"idle_sec":True},{"foreground":1},
    {"managed":True},{"nt6":True},{"sampled_ns":-1}])
def test_strict_observation_allowlist(change):
    assert not valid_sample(signal(100,**change),100)


def test_idle_dword_wrap_and_threshold():
    assert idle_seconds(1000,0)==1
    assert idle_seconds(299999,0)==299
    assert idle_seconds(300000,0)==300
    assert idle_seconds(0x100000064,0xffffff00)==0
    assert idle_seconds(0x100001000,0xfffff000)==8


def test_lease_replay_and_missing_visibility():
    now = [1_000_000_000]
    runtime = Recorder()
    quota = NativeQuota(runtime,1,clock=lambda:now[0],active=lambda _:True)
    quota.observe(signal(now[0]))
    quota.tick()
    assert runtime.last.active
    now[0]+=LEASE_NS
    assert quota.status()["mode"]=="safe_stop"
    quota.tick()
    assert not runtime.last.active
    assert quota.observe(signal(now[0]-LEASE_NS))["mode"]=="safe_stop"
    now[0]+=1
    quota.observe(signal(now[0],visible=False))
    quota.tick()
    assert not runtime.last.active


def test_session_lock_resume_and_foreign_session():
    now = [100]
    runtime = Recorder()
    quota = NativeQuota(runtime,2,clock=lambda:now[0],active=lambda _:True)
    quota.observe(signal(now[0]))
    quota.session_event(3,7)
    quota.tick()
    assert runtime.last.active
    quota.session_event(2,7)
    now[0]+=1
    quota.observe(signal(now[0]))
    quota.tick()
    assert not runtime.last.active
    quota.session_event(2,8)
    assert quota.observe(signal(now[0]))["mode"]=="safe_stop"
    now[0]+=1
    quota.observe(signal(now[0]))
    quota.tick()
    assert runtime.last.active


def test_suspend_resume_needs_fresh_sample_and_time():
    now = [100]
    runtime = Recorder()
    quota = NativeQuota(runtime,2,clock=lambda:now[0],active=lambda _:True)
    quota.observe(signal(now[0]))
    quota.power_event(4)
    now[0]+=1
    quota.observe(signal(now[0]))
    quota.tick()
    assert runtime.last.sleeping and not runtime.last.active
    quota.power_event(18)
    assert runtime.invalidated and quota.status()["mode"]=="safe_stop"
    quota.tick()
    assert not runtime.last.active
    now[0]+=1
    quota.observe(signal(now[0]))
    quota.tick()
    assert runtime.last.active


def test_no_ipc_command_or_foreign_session():
    called = []
    observer = lambda data:called.append(data) or safe_stop("fixture")
    valid = {"operation":"quota_observe","sample":signal(1)}
    for request,identity in [(valid,("sid",2)),({"operation":"unlock"},("sid",1)),
                            ({**valid,"device_id":"other"},("sid",1))]:
        assert quota_request(request,identity,("sid",1),observer)["mode"]=="safe_stop"
    assert not called
    quota_request(valid,("sid",1),("sid",1),observer)
    assert called==[valid["sample"]]


def test_countdown_and_warning_text():
    assert countdown(3661)=="01:01:01" and countdown(None)=="--:--"
    assert quota_text(safe_stop("offline"))[0]=="--:--"
    view = {**safe_stop("quota_available"),"mode":"allowed","remaining_sec":60,"warning_sec":60}
    assert quota_text(view)[0]=="01:00" and "1 phút" in quota_text(view)[2]


def scenario(second,stamp):
    if second<600:
        return signal(stamp,idle_sec=min(second,300))
    if second<1200:
        return signal(stamp,locked=True,foreground=False)
    if second<1800:
        return signal(stamp,visible=False,foreground=False)
    if second<2400 or second>=3000:
        return signal(stamp)
    return signal(stamp,foreground=False)


def test_accelerated_sixty_minute_usage_accuracy(tmp_path):
    clock = Clock()
    engine = make(tmp_path,clock,weekday=7200,weekend=7200)
    transport = object()
    runtime = QuotaRuntime(engine,SyncCycle(Heartbeat(transport),PolicySync(transport,engine.cache)))
    quota = NativeQuota(runtime,1,clock=lambda:clock.tick*1000,active=lambda _:True)
    for second in range(3600):
        quota.observe(scenario(second,clock.tick*1000))
        quota.tick()
        clock.advance()
    # Independent interval lengths: 5 + 10 + 10 minutes; all others excluded.
    reference = 1500
    measured = engine.store.snapshot()["used_sec"]
    print(f"Accelerated 3600s trace: expected={reference}s measured={measured}s absolute_error={abs(measured-reference)}s")
    assert abs(measured-reference)<=30
    assert measured==reference


def test_pre_suspend_network_reply_cannot_reanchor(tmp_path):
    clock = Clock()
    engine = make(tmp_path,clock)
    runtime = None

    class InterruptedTransport:
        def request(self,route,token,payload=None):
            assert route=="/heartbeat"
            runtime.invalidate("power_transition")
            return {"server_time_utc":BASE,"latest_policy_version":1,"pending_commands":[]}

    wire = InterruptedTransport()
    runtime = QuotaRuntime(engine,SyncCycle(Heartbeat(wire),PolicySync(wire,engine.cache)))
    from test_quota_engine import ACTIVE
    assert not runtime.synchronize("synthetic",ACTIVE,"2026-12-07")
    assert engine.clock.read() is None


@pytest.mark.parametrize("before,after",[(False,True),(True,False)])
def test_command_eligibility_checked_at_delivery(tmp_path,before,after):
    import json
    import uuid
    from agent.sync.commands import CommandConnection
    from shared.commands import command_expiry

    clock = Clock()
    engine = make(tmp_path,clock)
    runtime = QuotaRuntime(engine,SyncCycle(Heartbeat(object()),PolicySync(object(),engine.cache)))
    quota = NativeQuota(runtime,1,clock=lambda:clock.tick*1000,active=lambda _:True)
    quota.observe(signal(0,visible=before))
    assert quota.eligible() is before
    checked = []
    command = {"command_id":str(uuid.uuid4()),"device_id":engine.journal.device,
               "kind":"lock","issued_at":BASE,"expires_at":command_expiry("lock",BASE)}

    class Socket:
        def recv(self,timeout):
            clock.advance()
            quota.observe(signal(clock.tick*1000,visible=after))
            return json.dumps({"type":"command","command":command,"server_time_utc":BASE+SECOND})

    def eligible():
        checked.append(quota.eligible())
        return checked[-1]

    channel = CommandConnection(Socket(),engine.journal,lambda:clock.tick/SECOND,0,BASE,0)
    receipt = channel.receive(eligible=eligible)
    assert checked==[after]
    assert receipt["status"]==("applied" if after else "rejected")
    assert engine.journal.state()["manual_locked"] is after


def test_idle_wss_receive_does_not_sample_eligibility():
    from agent.sync.commands import CommandConnection

    class Socket:
        def recv(self,timeout):
            raise TimeoutError

    def forbidden():
        pytest.fail("eligibility checked without an offer")

    channel = CommandConnection(Socket(),None,lambda:0,0,BASE,0)
    assert channel.receive(eligible=forbidden) is None


def test_hidden_panel_drops_inflight_status_after_resume():
    from concurrent.futures import Future
    from types import SimpleNamespace
    from agent.tray.quota import QuotaPanel

    panel = QuotaPanel.__new__(QuotaPanel)
    panel.inactive,panel.generation = False,0
    panel.future_generation,panel.started = 0,10
    panel.future = Future()
    seen = []
    panel.show = lambda value:seen.append(value)
    sample = signal(0)
    panel.sampler = SimpleNamespace(read=lambda:sample.copy())
    sample["visible"] = False
    panel._sample()
    assert seen[-1]["mode"]=="safe_stop"
    sample["visible"] = True
    panel._sample()
    panel.future.set_result({**safe_stop("fixture"),"mode":"allowed","remaining_sec":90})
    panel._complete(10.5)
    assert seen[-1]["mode"]=="safe_stop" and panel.future is None


def test_sampling_session_keeps_transactions_durable(tmp_path):
    from test_quota_engine import ACTIVE,IDLE

    clock = Clock()
    engine = make(tmp_path,clock)
    wire = object()
    runtime = QuotaRuntime(engine,SyncCycle(Heartbeat(wire),PolicySync(wire,engine.cache)))
    with runtime.sampling_session():
        assert runtime.observe(ACTIVE)["used_sec"]==1
        assert runtime.observe(ACTIVE)["used_sec"]==1
        assert engine.store.snapshot()["used_sec"]==1
        clock.advance()
        assert runtime.observe(IDLE)["used_sec"]==1
        clock.advance()
        assert runtime.observe(ACTIVE)["used_sec"]==2
    assert engine.store.snapshot()["used_sec"]==2
    from agent.time.quota import QuotaEngine
    restored = QuotaEngine(engine.journal,engine.cache,clock.make(),synthetic=True)
    assert restored.tick(ACTIVE)["mode"]=="safe_stop"
    assert restored.store.snapshot()["used_sec"]==2


def test_delayed_policy_fetch_preserves_authenticated_receipt_clock(tmp_path):
    from test_quota_engine import ACTIVE,command,policy,SIGN
    from shared.policy import sign_policy

    clock = Clock()
    engine = make(tmp_path,clock,weekday=180)
    engine.clock.invalidate()

    class DelayedPolicy:
        def request(self,route,token,payload=None):
            if route=="/heartbeat":
                return {"server_time_utc":BASE,"latest_policy_version":2,"pending_commands":[]}
            assert route=="/policy"
            clock.advance(6)
            return sign_policy(policy(version=2,weekday=180),SIGN)

    wire=DelayedPolicy()
    runtime=QuotaRuntime(engine,SyncCycle(Heartbeat(wire,lambda:clock.tick/SECOND),
                                         PolicySync(wire,engine.cache)))
    assert runtime.synchronize("synthetic",ACTIVE,"2026-12-07")
    # The authenticated server timestamp belongs to the receipt, not the
    # completion of the six-second policy download. Do not advance to a
    # guessed command timestamp or weaken the durable floor.
    assert engine.clock.read()==(BASE+6*SECOND,2)
    quota=NativeQuota(runtime,1,clock=lambda:clock.tick*1000,active=lambda _:True)
    quota.observe(signal(clock.tick*1000))
    before=quota.tick()["remaining_sec"]
    _,lock=command(engine,"lock",BASE+clock.tick)
    assert lock["status"]=="applied"
    assert quota.tick()["reason"]=="manual"
    clock.advance()
    quota.observe(signal(clock.tick*1000))
    data,ack=command(engine,"add15",BASE+clock.tick)
    assert ack["added_sec"]==900 and ack["manual_locked"]
    view=quota.tick()
    assert view["reason"]=="manual" and view["remaining_sec"]==before+900
    assert engine.journal.apply(data,BASE+clock.tick,eligible=True)==ack
    assert engine.journal.state()["bonus_sec"]==900

@pytest.fixture
def lease_lab(tmp_path):
    clock = Clock()
    engine = make(tmp_path,clock,weekday=180)
    wire = object()
    runtime = QuotaRuntime(engine,SyncCycle(Heartbeat(wire),PolicySync(wire,engine.cache)))
    quota = NativeQuota(runtime,1,clock=lambda:clock.tick*1000,active=lambda _:True)
    quota.observe(signal(0))
    assert quota.tick()["used_sec"] == 1
    return quota,clock,engine


@pytest.mark.parametrize("method",["eligible","command_lease"])
def test_command_read_does_not_starve_fresh_observation(lease_lab,monkeypatch,method):
    """A delayed SQLite eligibility read must not hold the native sample lock."""
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    quota,clock,engine = lease_lab
    entered,release = Event(),Event()
    original = quota.runtime.eligible

    def delayed(sample):
        entered.set()
        assert release.wait(8), "controlled eligibility read was not released"
        return original(sample)

    monkeypatch.setattr(quota.runtime,"eligible",delayed)
    with ThreadPoolExecutor(max_workers=2) as worker:
        result = worker.submit(getattr(quota,method))
        try:
            assert entered.wait(5)
            clock.advance()  # original sample is now older than the 900ms lease
            observation = worker.submit(quota.observe,signal(clock.tick*1000))
            # No new command, fake lease or clock refresh. Require the actual
            # newer sample to be accepted while the eligibility read is held.
            from concurrent.futures import TimeoutError as FutureTimeout
            try:
                observation.result(timeout=2)
            except FutureTimeout:
                pytest.fail("RED: eligibility read blocks fresh native observation",pytrace=False)
        finally:
            release.set()
        value = result.result(timeout=5)
    from agent.sync.command_journal import CommandLease
    assert value is True if method=="eligible" else isinstance(value,CommandLease) and value.current()
    assert engine.store.snapshot()["used_sec"] == 1  # read-only, no new quota


@pytest.mark.parametrize("change",["hidden","transition","power","epoch","anchor","stale"])
def test_command_read_rechecks_scope_before_lease(lease_lab,monkeypatch,change):
    """A read that overlapped a trust change cannot authorize a later effect."""
    from test_quota_engine import confirm

    quota,clock,engine = lease_lab
    original = quota.runtime.eligible

    def changed(sample):
        allowed = original(sample)
        assert allowed
        clock.advance()
        if change=="hidden":
            quota.observe(signal(clock.tick*1000,visible=False))
        elif change=="transition":
            quota.session_event(1,7)
            quota.session_event(1,8)
            clock.tick += 1
            quota.observe(signal(clock.tick*1000))
        elif change=="power":
            quota.power_event(4)
            quota.power_event(18)
            confirm(engine,BASE+clock.tick)
            clock.tick += 1
            quota.observe(signal(clock.tick*1000))
        elif change=="epoch":
            quota.runtime.invalidate("fixture")
            confirm(engine,BASE+clock.tick)
            quota.observe(signal(clock.tick*1000))
        elif change=="anchor":
            confirm(engine,BASE+clock.tick)
            quota.observe(signal(clock.tick*1000))
        return allowed

    monkeypatch.setattr(quota.runtime,"eligible",changed)
    assert quota.command_lease() is False
    assert not engine.journal.state()["manual_locked"]
    assert engine.store.snapshot()["used_sec"] == 1


def test_expired_native_lease_rejects_unlock_without_quota_reset(lease_lab):
    import uuid
    from agent.sync.command_journal import CommandLease
    from shared.commands import command_expiry

    quota,clock,engine = lease_lab
    from test_quota_engine import command
    _,locked = command(engine,"lock",BASE)
    assert locked["manual_locked"]
    lease = quota.command_lease()
    assert isinstance(lease,CommandLease) and lease.current()
    clock.advance()
    now = BASE+clock.tick
    data = {"command_id":str(uuid.uuid4()),"device_id":engine.journal.device,
            "kind":"unlock","issued_at":now,"expires_at":command_expiry("unlock",now)}
    receipt = engine.journal.apply(data,now,eligible=lease)
    assert receipt["status"]=="rejected" and receipt["manual_locked"]
    quota.observe(signal(clock.tick*1000))
    fresh = quota.command_lease()
    assert fresh.current()
    assert engine.journal.apply(data,now,eligible=fresh)==receipt
    assert engine.journal.state()["manual_locked"] and engine.store.snapshot()["used_sec"]==1
