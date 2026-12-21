"""Scoped, consent-bound usage segments and DNS counts."""
import sqlite3
import time
import uuid
from threading import RLock

from agent.policy.app_rules import AppIdentity
from shared.events import APP
from shared.request_domains import valid_request_domain
from shared.policy import valid_id

MAX_GAP=.9
MAX_SEGMENT=60


def ordinary_name(identity):
    if not isinstance(identity,AppIdentity) or identity.role!="ordinary":
        return None
    name=identity.name.lower()
    return name if APP.fullmatch(name) else None


class ActivityProducer:
    def __init__(self,outbox,clock=time.monotonic):
        self.outbox,self.clock=outbox,clock
        self.lock=RLock()
        self.interval=None
        self.warning,self.restricted=None,False

    def _emit(self,policy,kind,subject,stamp,*,start=None,duration=None,current=None):
        if stamp is None or not valid_id(policy):
            return False
        generation,ts=stamp
        value={"ts":ts,"device_id":self.outbox.device,"child_id":self.outbox.child,
               "type":kind,"subject":subject,"duration_sec":duration,"policy_id":policy}
        try:
            options={} if current is None else {"current":current}
            return self.outbox.enqueue_observed(str(uuid.uuid4()),value,ts if start is None else start,
                                                generation,**options)
        except (ValueError,sqlite3.Error,OSError,RuntimeError):
            # Never change enforcement or invent an event on collection failure.
            return False

    def _finish(self,current,guard=None):
        segment,self.interval=self.interval,None
        if segment is None or current is None or segment["generation"]!=current[0]:
            return
        duration=int(segment["last_tick"]-segment["first_tick"])
        duration=min(duration,(segment["last_ts"]-segment["first_ts"])//1_000_000)
        if duration>0:
            self._emit(segment["policy"],"app_stop",segment["name"],
                       (segment["generation"],segment["last_ts"]),
                       start=segment["first_ts"],duration=duration,current=guard)

    def foreground(self,policy,identity,active):
        """Trusted owned-app observation, not a process-start event or client IPC."""
        self.observe_name(policy, ordinary_name(identity) if active is True else None)

    def observe_name(self, policy, name, *, guard=None):
        with self.lock,self.outbox.collection() as stamp:
            if guard is not None and not guard():
                self.interval = None
                return
            if not valid_id(policy) or not isinstance(name, str) or not APP.fullmatch(name):
                name = None
            tick=self.clock()
            old=self.interval
            if stamp is None or old is not None and tick<old["last_tick"]:
                self.interval=None
                return
            if old is not None:
                same=(name,policy,stamp[0])==(old["name"],old["policy"],old["generation"])
                fresh=0<=tick-old["last_tick"]<=MAX_GAP and stamp[1]>=old["last_ts"]
                if same and fresh:
                    old.update(last_tick=tick,last_ts=stamp[1])
                    if tick-old["first_tick"]<MAX_SEGMENT:
                        return
                self._finish(stamp,guard)
            if name is not None and self._emit(policy,"app_start",name,stamp,current=guard):
                self.interval={"name":name,"policy":policy,"generation":stamp[0],
                               "first_ts":stamp[1],"last_ts":stamp[1],
                               "first_tick":tick,"last_tick":tick}

    def discard(self):
        with self.lock:
            self.interval=None
            self.warning,self.restricted=None,False

    def quota(self,policy,view):
        with self.lock:
            if view.get("collection") is not True or not valid_id(policy):
                self.discard()
                return
            warning=view.get("warning_sec")
            restricted=view.get("restricted") is True
            with self.outbox.collection() as stamp:
                if warning in (60,300,600) and warning!=self.warning:
                    self._emit(policy,"quota_warning",None,stamp)
                if restricted and not self.restricted:
                    self._emit(policy,"locked",None,stamp)
            self.warning,self.restricted=warning,restricted

    def blocked_app(self,policy,identity,*,expected_generation=None,current=None):
        name=ordinary_name(identity)
        if name is not None:
            with self.outbox.collection() as stamp:
                if stamp is None or expected_generation is not None and stamp[0]!=expected_generation:
                    return False
                return self._emit(policy,"blocked_app",name,stamp,current=current)
        return False

    def dns(self,policy,name,blocked,*,expected_generation=None,current=None):
        if not valid_request_domain(name, self.outbox.domains) or type(blocked) is not bool:
            return False
        with self.outbox.collection() as stamp:
            if stamp is None or expected_generation is not None and stamp[0]!=expected_generation:
                return False
            if current is not None and current() is not True:
                return False
            return self._emit(policy,"blocked_domain" if blocked else "domain_query",name,stamp,current=current)
