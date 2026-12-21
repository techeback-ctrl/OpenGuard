"""Authenticated UTC anchor; monotonic elapsed, OS wall clock only diagnostic."""
import time
from shared.commands import timestamp

SECOND = 1_000_000
MAX_AGE = 72*3600*SECOND
SAMPLE_US = SECOND//5


class TrustedClock:
    def __init__(self,monotonic_ns=time.monotonic_ns,wall_ns=time.time_ns):
        self.mono,self.wall = monotonic_ns,wall_ns
        self.anchor,self.last = None,None
        self.anomaly = False

    def invalidate(self):
        self.anchor = None

    def read(self):
        tick,wall = self.mono(),self.wall()
        if self.last is not None:
            old_tick,old_wall = self.last
            if tick<old_tick:
                self.invalidate()
                self.anomaly = True
            if wall<old_wall or abs((wall-old_wall)-(tick-old_tick))>5_000_000_000:
                self.anomaly = True
        self.last = tick,wall
        if self.anchor is None:
            return None
        server,received,version = self.anchor
        elapsed = (tick-received)//1000
        if not 0<=elapsed<MAX_AGE:
            self.invalidate()
            return None
        return server+elapsed,version

    def confirm(self,server,version,*,floor=-1,received_ns=None):
        """Keep the receipt's monotonic origin, even after policy verification."""
        current = self.read()
        now = self.last[0]
        received = now if received_ns is None else received_ns
        prior_server,prior_tick = self.anchor[:2] if self.anchor is not None else (-1,-1)
        elapsed = (now-received)//1000 if type(received) is int and 0<=received<=now else -1
        if (not timestamp(server) or type(version) is not int or version<1
                or not 0<=elapsed<MAX_AGE or received<prior_tick
                or server<prior_server or not timestamp(server+elapsed)):
            self._reject()
        # A heartbeat can arrive one sampler tick behind a concurrent debit.
        # Discard that correction. The original anchor, expiry and signed scope
        # remain unchanged, including across repeated late confirmations.
        if (received_ns is not None and current and not self.anomaly
                and version == current[1] and received > prior_tick and server > prior_server
                and current[0] >= floor and 0 < current[0]-(server+elapsed) <= SAMPLE_US):
            return
        if server+elapsed < floor:
            self._reject()
        self.anchor = server,received,version

    def _reject(self):
        self.invalidate()
        self.anomaly = True
        raise ValueError("regressed or invalid authenticated time")
