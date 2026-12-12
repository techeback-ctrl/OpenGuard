"""Deterministic synthetic quota decisions with real signed policy and SQLite."""
import sqlite3
import uuid
from contextlib import closing
from dataclasses import replace
from datetime import datetime

import pytest

from agent.policy.verify import PolicyCache
from agent.sync.command_journal import CommandJournal
from agent.time.clock import TrustedClock,SECOND,MAX_AGE
from agent.time.quota import QuotaEngine,warning
from agent.time.schedule import rule
from agent.time.usage import Sample
from shared.commands import command_expiry
from shared.policy import sign_policy

BASE = int(datetime.fromisoformat("2026-12-07T00:00:00+07:00").timestamp())*SECOND
ACTIVE = Sample(True,True,False,False,True,0)
IDLE = replace(ACTIVE,idle_sec=300)
SIGN,STORE,KEY = b"p"*32,b"s"*32,b"j"*32


class Clock:
    def __init__(self):
        self.tick,self.offset = 0,0

    def make(self):
        return TrustedClock(lambda:self.tick*1000,lambda:(BASE+self.tick+self.offset)*1000)

    def advance(self,seconds=1):
        self.tick += seconds*SECOND


def policy(device="device",version=1,weekday=180,weekend=360,schedule="1"*336):
    return {"policy_id":"policy","version":version,"scope":{"device_id":device,"child_id":"child"},
            "quota":{"weekday_sec":weekday,"weekend_sec":weekend},"schedule":schedule,
            "app_rules":[],"domain_rules":[],"safety_constraints":{"nt6_required":True}}


def make(tmp_path,clock,device="device",**rules):
    journal = CommandJournal(tmp_path/(device+"-commands.db"),device,"child",KEY,synthetic=True)
    cache = PolicyCache(tmp_path/(device+"-policy.db"),device,"child",SIGN,STORE)
    cache.accept(sign_policy(policy(device,**rules),SIGN))
    engine = QuotaEngine(journal,cache,clock.make(),synthetic=True,initialize=True)
    confirm(engine,BASE+clock.tick)
    return engine


def confirm(engine,now,version=1):
    engine.confirm({"server_time_utc":now,"latest_policy_version":version,"pending_commands":[]})


def command(engine,kind,now):
    value = {"command_id":str(uuid.uuid4()),"device_id":engine.journal.device,"kind":kind,
             "issued_at":now,"expires_at":command_expiry(kind,now)}
    return value,engine.journal.apply(value,now,eligible=engine.command_eligible(ACTIVE))


@pytest.fixture
def engine(tmp_path):
    clock = Clock()
    return make(tmp_path,clock),clock


def test_independent_device_and_duplicate_sampling(tmp_path):
    clock = Clock()
    one,two = make(tmp_path,clock,"one"),make(tmp_path,clock,"two")
    for _ in range(3):
        assert one.tick(ACTIVE)["used_sec"]==1
    assert two.tick(IDLE)["used_sec"]==0
    clock.advance()
    assert one.tick(ACTIVE)["used_sec"]==2
    assert two.tick(ACTIVE)["used_sec"]==1


@pytest.mark.parametrize("sample",[IDLE,replace(ACTIVE,foreground=False),
    replace(ACTIVE,locked=True),replace(ACTIVE,sleeping=True),
    replace(ACTIVE,managed=False),replace(ACTIVE,visible=False),replace(ACTIVE,nt6=True)])
def test_excluded_samples_do_not_charge(engine,sample):
    quota,clock = engine
    quota.tick(sample)
    assert quota.store.snapshot()["used_sec"]==0
    clock.advance()
    assert quota.tick(ACTIVE)["used_sec"]==1


def test_idle_exact_boundary(engine):
    quota,clock = engine
    assert quota.tick(replace(ACTIVE,idle_sec=299))["used_sec"]==1
    clock.advance()
    assert quota.tick(IDLE)["used_sec"]==1


def test_warning_thresholds_and_short_quota():
    assert [warning(a,b) for a,b in [(601,600),(301,300),(61,60)]]==[600,300,60]
    assert warning(180,179) is None
    assert warning(600,600) is None
    assert warning(900,55)==60
    assert warning(61,0) is None


def test_full_15_minute_threshold_math():
    # Check every one-second crossing without thousands of fsyncs.
    notices = [warning(n,n-1) for n in range(900,0,-1)]
    assert [n for n in notices if n is not None]==[600,300,60]


def test_grace_exact_60_seconds_and_restart(tmp_path):
    clock = Clock()
    quota = make(tmp_path,clock,weekday=1)
    assert quota.tick(ACTIVE)["used_sec"]==1
    clock.advance()
    view = quota.tick(ACTIVE)
    assert view["mode"]=="grace" and view["grace_sec"]==60
    clock.advance(20)
    restored = QuotaEngine(quota.journal,quota.cache,clock.make(),synthetic=True)
    assert restored.tick(ACTIVE)["mode"]=="safe_stop"
    confirm(restored,BASE+clock.tick)
    assert restored.tick(ACTIVE)["grace_sec"]==40
    clock.advance(40)
    view = restored.tick(ACTIVE)
    assert view["restricted"] and view["used_sec"]==1 and view["grace_sec"]==0


def test_manual_lock_and_add15_no_bypass_schedule(tmp_path):
    clock = Clock()
    quota = make(tmp_path,clock,weekday=0,schedule="0"+"1"*335)
    command(quota,"lock",BASE)
    assert quota.tick(ACTIVE)["reason"]=="manual"
    clock.advance()
    command(quota,"unlock",BASE+clock.tick)
    assert quota.tick(ACTIVE)["reason"]=="schedule"
    clock.advance()
    data,receipt = command(quota,"add15",BASE+clock.tick)
    assert receipt["added_sec"]==900
    assert quota.journal.apply(data,BASE+clock.tick,eligible=True)==receipt
    assert quota.tick(ACTIVE)["reason"]=="schedule"
    clock.advance(1798)
    assert quota.tick(ACTIVE)["remaining_sec"]==899
    assert quota.journal.state()["bonus_sec"]==900


def test_nt6_not_restricted_even_manual(engine):
    quota,clock = engine
    command(quota,"lock",BASE)
    assert quota.tick(replace(ACTIVE,nt6=True))["mode"]=="exempt"
    assert quota.store.snapshot()["used_sec"]==0


def test_midnight_weekday_weekend_and_no_credit_carry(tmp_path):
    clock = Clock()
    clock.advance(5*86400-2)
    quota = make(tmp_path,clock,weekday=3,weekend=10)
    command(quota,"add15",BASE+clock.tick)
    assert quota.tick(ACTIVE)["remaining_sec"]==902
    clock.advance(2)
    result = quota.tick(ACTIVE)
    assert result["quota_period"]=="2026-12-12"
    assert result["remaining_sec"]==9 and result["used_sec"]==1


def test_wall_clock_rollback_and_monotonic_reset(engine):
    quota,clock = engine
    assert quota.tick(ACTIVE)["remaining_sec"]==179
    clock.advance()
    clock.offset -= 3*3600*SECOND
    result = quota.tick(ACTIVE)
    assert result["remaining_sec"]==178 and result["clock_anomaly"]
    clock.tick = 0
    assert quota.tick(ACTIVE)["mode"]=="safe_stop"
    with pytest.raises(ValueError):
        confirm(quota,BASE)
    assert quota.store.snapshot()["used_sec"]==2


def test_offline_expiry_and_restart_without_fresh_time(engine):
    quota,clock = engine
    quota.tick(ACTIVE)
    clock.advance(1)
    assert quota.tick(ACTIVE)["used_sec"]==2
    restored = QuotaEngine(quota.journal,quota.cache,clock.make(),synthetic=True)
    assert restored.tick(ACTIVE)["mode"]=="safe_stop"
    confirm(restored,BASE+clock.tick)
    assert restored.tick(ACTIVE)["used_sec"]==2
    clock.advance(MAX_AGE//SECOND)
    assert restored.tick(ACTIVE)["mode"]=="safe_stop"
    assert restored.store.snapshot()["used_sec"]==2


def test_policy_change_keeps_consumed_and_zero_no_grace(engine):
    quota,clock = engine
    quota.tick(ACTIVE)
    quota.cache.accept(sign_policy(policy(version=2,weekday=0),SIGN))
    assert quota.tick(ACTIVE)["mode"]=="safe_stop"
    clock.advance()
    confirm(quota,BASE+clock.tick,2)
    view = quota.tick(ACTIVE)
    assert view["used_sec"]==1 and view["restricted"] and view["grace_sec"]==0


def test_add15_rearms_warning_and_cannot_unlock_manual(engine):
    quota,clock = engine
    quota.tick(ACTIVE)
    clock.advance()
    command(quota,"lock",BASE+clock.tick)
    clock.advance()
    command(quota,"add15",BASE+clock.tick)
    assert quota.tick(ACTIVE)["reason"]=="manual"
    clock.advance()
    command(quota,"unlock",BASE+clock.tick)
    assert quota.tick(ACTIVE)["remaining_sec"]==1078


def test_tamper_and_missing_state_fail_safe(engine):
    quota,clock = engine
    quota.tick(ACTIVE)
    with closing(sqlite3.connect(quota.journal.path,isolation_level=None)) as db:
        db.execute("UPDATE lab_quota_state SET sealed=?", (b"x"*40,))
    assert quota.tick(ACTIVE)["mode"]=="safe_stop"
    with pytest.raises(ValueError):
        QuotaEngine(quota.journal,quota.cache,clock.make(),synthetic=True)


def test_failed_counter_commit_is_not_a_grant(engine):
    quota,clock = engine
    with closing(sqlite3.connect(quota.journal.path,isolation_level=None)) as db:
        db.execute("""CREATE TRIGGER quota_fault BEFORE UPDATE ON lab_quota_state
                      BEGIN SELECT RAISE(ABORT,'synthetic fault'); END""")
    assert quota.tick(ACTIVE)["mode"]=="safe_stop"
    assert quota.store.snapshot()["used_sec"]==0


def test_schedule_slot_boundary_and_weekend():
    value = policy(schedule="1"+"0"*335)
    assert rule(value,BASE)==("2026-12-07",180,True)
    assert rule(value,BASE+1800*SECOND-1)[2]
    assert not rule(value,BASE+1800*SECOND)[2]
    assert rule(value,BASE+5*86400*SECOND)==("2026-12-12",360,False)


def test_persisted_warning_rearmed_after_add15(tmp_path):
    clock = Clock()
    quota = make(tmp_path,clock,weekday=61)
    assert quota.tick(ACTIVE)["warning_sec"]==60
    assert quota.tick(ACTIVE)["warning_sec"] is None
    clock.advance()
    _,ack = command(quota,"add15",BASE+clock.tick)
    assert ack["added_sec"]==900
    assert quota.tick(ACTIVE)["remaining_sec"]==959
    # Consume only reserved seconds; clock jumps alone cannot invent usage.
    for _ in range(359):
        clock.advance()
        view = quota.tick(ACTIVE)
    assert view["remaining_sec"]==600 and view["warning_sec"]==600
    assert quota.tick(ACTIVE)["warning_sec"] is None


def test_three_minute_quota_full_countdown(tmp_path):
    clock = Clock()
    quota = make(tmp_path,clock)
    notices = []
    for i in range(180):
        view = quota.tick(ACTIVE)
        assert view["used_sec"]==i+1 and view["mode"]=="allowed"
        if view["warning_sec"] is not None:
            notices.append(view["warning_sec"])
        clock.advance()
    assert notices==[60]
    assert quota.tick(ACTIVE)["grace_sec"]==60
    clock.advance(60)
    assert quota.tick(ACTIVE)["restricted"]


def test_untrusted_visibility_never_reserves(engine):
    quota,clock = engine
    view = quota.tick(replace(ACTIVE,visible=False))
    assert view["mode"]=="safe_stop" and not view["collection"]
    assert view["valid_until_us"] is None
    assert not quota.command_eligible(replace(ACTIVE,visible=False))


def test_receipt_anchor_rejects_future_and_expired_ticks():
    clock=Clock()
    trusted=clock.make()
    for received in (1,-1):
        with pytest.raises(ValueError):
            trusted.confirm(BASE,1,received_ns=received)
        assert trusted.read() is None
    clock.advance(MAX_AGE//SECOND)
    with pytest.raises(ValueError):
        trusted.confirm(BASE,1,received_ns=0)
    assert trusted.read() is None


def test_receipt_anchor_respects_projected_durable_floor():
    clock=Clock()
    trusted=clock.make()
    clock.advance(6)
    trusted.confirm(BASE,1,floor=BASE+5*SECOND,received_ns=0)
    assert trusted.read()==(BASE+6*SECOND,1)
    with pytest.raises(ValueError):
        trusted.confirm(BASE,1,floor=BASE+7*SECOND,received_ns=0)
    assert trusted.read() is None
