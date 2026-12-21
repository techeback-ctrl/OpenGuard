"""Durable one-second synthetic quota decisions, not an OS lock or monitor.

The single trusted sampler reserves an active second before granting it.
No activity history, app identity or input contents are retained here.
"""
from contextlib import closing
import sqlite3

from agent.time.clock import SECOND,TrustedClock
from agent.time.schedule import rule
from agent.time.store import INITIAL,QuotaStore
from agent.time.usage import Sample
from agent.sync.command_journal import CommandJournal
from agent.policy.verify import PolicyCache
from agent.sync.heartbeat import valid_reply

THRESHOLDS = (60,300,600)
GRACE = 60*SECOND


def warning(previous,remaining):
    if remaining<=0:
        return None
    if previous is None:
        return remaining if remaining in THRESHOLDS else None
    return next((n for n in THRESHOLDS if remaining<=n<previous),None)


def safe_stop(reason,anomaly=False):
    return {"mode":"safe_stop","reason":reason,"restricted":False,"collection":False,
            "remaining_sec":None,"used_sec":None,"quota_period":None,"warning_sec":None,
            "grace_sec":0,"clock_anomaly":anomaly,"valid_until_us":None}


def advance_day(state,day):
    if state["day"] is not None and day<state["day"]:
        raise ValueError("quota day regressed")
    if day!=state["day"]:
        floor,anomaly = state["floor_us"],state["clock_anomaly"]
        state.update(INITIAL,day=day,floor_us=floor,clock_anomaly=anomaly)


def balance(state,commands,limit):
    credit = commands["bonus_sec"] if commands["day"]==state["day"] else 0
    return max(0,limit+credit-state["used_sec"])


def reserve(state,commands,limit,now,sample,allowed):
    remaining = balance(state,commands,limit)
    if remaining>0:
        state["grace_until"] = None
    if allowed and sample.active and remaining>0 and state["paid_second"]<now//SECOND:
        state["used_sec"] += 1
        state["paid_second"] = now//SECOND
        if remaining==1:
            state["grace_until"] = (now//SECOND+1)*SECOND+GRACE
    return balance(state,commands,limit)


def decision(state,commands,limit,now,sample,schedule,remaining):
    grace = state["grace_until"]
    paid = state["paid_second"]==now//SECOND
    if not sample.managed or sample.nt6:
        return "exempt","scope_or_nt6",0
    if commands["manual_locked"]:
        return "restricted","manual",0
    if not schedule:
        return "restricted","schedule",0
    if remaining>0:
        return "allowed","quota_available",0
    credit = commands["bonus_sec"] if commands["day"]==state["day"] else 0
    if limit+credit>0 and state["used_sec"]==limit+credit and grace is not None:
        if paid:
            return "allowed","reserved_second",0
        if now<grace:
            return "grace","quota_exhausted",(grace-now+SECOND-1)//SECOND
    return "restricted","quota_exhausted",0


class QuotaEngine:
    def __init__(self,journal,cache,clock=None,*,synthetic=False,initialize=False):
        if (synthetic is not True or not isinstance(journal,CommandJournal)
                or not isinstance(cache,PolicyCache)):
            raise ValueError("explicit synthetic quota scope required")
        if (journal.device,journal.child)!=(cache.device,cache.child):
            raise ValueError("quota and verified policy scopes differ")
        self.journal,self.cache = journal,cache
        self.clock = TrustedClock() if clock is None else clock
        self.store = QuotaStore(journal,initialize=initialize)

    def confirm(self,reply,*,received_ns=None):
        """Caller must supply only the pinned authenticated SyncCycle reply."""
        policy = self.cache.current()
        if not valid_reply(reply) or policy is None or reply["latest_policy_version"]!=policy["version"]:
            self.clock.invalidate()
            raise ValueError("current authenticated policy required")
        floor = self.store.snapshot()["floor_us"]
        self.clock.confirm(reply["server_time_utc"],policy["version"],floor=floor,received_ns=received_ns)

    def command_eligible(self,sample):
        """Only a trusted managed/visible session and confirmed policy allow commands."""
        if (not isinstance(sample,Sample) or not sample.managed or not sample.visible
                or sample.locked or sample.sleeping or sample.nt6):
            return False
        try:
            policy = self.cache.current()
            floor = self.store.snapshot()["floor_us"]
            stamp = self.clock.read()
            return (stamp is not None and policy is not None and stamp[1]==policy["version"]
                    and stamp[0]>=floor)
        except (ValueError,OverflowError,sqlite3.Error,OSError,RuntimeError):
            return False

    def tick(self,sample):
        if not isinstance(sample,Sample):
            raise ValueError("trusted synthetic observation required")
        try:
            return self._tick(sample)
        except (ValueError,OverflowError,sqlite3.Error,OSError):
            self.clock.invalidate()
            return safe_stop("untrusted_state",self.clock.anomaly)

    def tick_current(self,current):
        """Native provider supplies a fresh minimal sample at the writer boundary."""
        if not callable(current):
            raise ValueError("trusted native sample provider required")
        try:
            return self._tick(None,current=current)
        except (ValueError,OverflowError,sqlite3.Error,OSError):
            self.clock.invalidate()
            return safe_stop("untrusted_state",self.clock.anomaly)

    def _tick(self,sample,*,current=None):
        stamp = self.clock.read()
        if stamp is None or (current is None and not sample.visible):
            return safe_stop("time_or_visibility_unavailable",self.clock.anomaly)
        now,version = stamp
        policy = self.cache.current()
        if policy is None or policy["version"]!=version:
            return safe_stop("policy_unconfirmed",self.clock.anomaly)
        with closing(self.journal._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            state,commands = self.store.read(db),self.journal._state(db)
            if current is not None:
                stamp = self.clock.read()
                sample = current()
                if (stamp is None or stamp[1]!=version or not isinstance(sample,Sample)
                        or not sample.visible or not sample.managed):
                    return safe_stop("time_or_visibility_unavailable",self.clock.anomaly)
                now = stamp[0]
            if now<state["floor_us"] or now<commands["last_time"]:
                return safe_stop("trusted_time_not_caught_up",self.clock.anomaly)
            result = self._step(state,commands,policy,now,sample)
            self.store.save(db,state)
            db.commit()
            return result

    def _step(self,state,commands,policy,now,sample):
        day,limit,scheduled = rule(policy,now)
        advance_day(state,day)
        state["floor_us"] = now
        state["clock_anomaly"] = state["clock_anomaly"] or self.clock.anomaly
        allowed = scheduled and not commands["manual_locked"]
        previous = state["last_remaining"]
        before = balance(state,commands,limit)
        remaining = reserve(state,commands,limit,now,sample,allowed)
        mode,reason,grace = decision(state,commands,limit,now,sample,scheduled,remaining)
        # Credit or policy increases re-arm thresholds; unchanged values never repeat.
        basis = max(previous,before) if previous is not None else before+1
        notify = warning(basis,remaining) if sample.managed and not sample.nt6 else None
        state["last_remaining"] = remaining
        return {"mode":mode,"reason":reason,"restricted":mode=="restricted",
                "collection":sample.managed and not sample.nt6,"remaining_sec":remaining,
                "used_sec":state["used_sec"],"quota_period":day,"warning_sec":notify,
                "grace_sec":grace,"clock_anomaly":state["clock_anomaly"],
                "valid_until_us":(now//SECOND+1)*SECOND}

    def policy_view(self,sample,*,read_clock=None):
        """Read current app/network rules and command effects without reserving time."""
        if (not isinstance(sample,Sample) or not sample.managed or not sample.visible
                or sample.locked or sample.sleeping or sample.nt6):
            return None,safe_stop("scope_unavailable")
        try:
            read = self.clock.read if read_clock is None else read_clock
            stamp = read()
            policy = self.cache.current()
            if stamp is None or policy is None or stamp[1]!=policy["version"]:
                return None,safe_stop("policy_unconfirmed")
            with closing(self.journal._connect()) as db:
                db.execute("BEGIN")
                state,commands = self.store.read(db),self.journal._state(db)
                current = read()
                if current is None or current[1]!=stamp[1]:
                    return None,safe_stop("policy_unconfirmed")
                now = current[0]
                if now<state["floor_us"] or now<commands["last_time"]:
                    return None,safe_stop("trusted_time_not_caught_up")
                day,limit,scheduled = rule(policy,now)
                advance_day(state,day)  # local copy only, no new persisted allowance
                remaining = balance(state,commands,limit)
                mode,reason,grace = decision(state,commands,limit,now,sample,scheduled,remaining)
                return policy,{"mode":mode,"reason":reason}
        except (ValueError,OverflowError,sqlite3.Error,OSError,RuntimeError):
            return None,safe_stop("untrusted_state")
