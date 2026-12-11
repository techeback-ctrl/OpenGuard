"""Independent stopwatch and duration-only Lab diagnostics (no sample contents)."""
from contextlib import closing
from dataclasses import dataclass
import time


@dataclass(frozen=True)
class CounterReading:
    used: int
    opening: float
    read_start: float
    read_end: float
    closed: float

    @property
    def midpoint(self):
        return (self.read_start+self.read_end)/2

    @property
    def uncertainty(self):
        return (self.read_end-self.read_start)/2

    def latencies(self):
        return (f"open={self.read_start-self.opening:.3f}s "
                f"read={self.read_end-self.read_start:.3f}s "
                f"close={self.closed-self.read_end:.3f}s")


def read_counter(store,clock=time.monotonic):
    opening = clock()
    with closing(store.journal._connect()) as db:
        before = clock()
        used = store.read(db)["used_sec"]
        after = clock()
    return CounterReading(used,opening,before,after,clock())


def stopwatch_error(before,after):
    elapsed = after.midpoint-before.midpoint
    measured = after.used-before.used
    # The SELECT/decryption instant lies inside each read interval. Use the
    # upper bound, not a rounded or widened tolerance.
    upper_error = abs(measured-elapsed)+before.uncertainty+after.uncertainty
    return elapsed,measured,upper_error


class Latency:
    """One writer per metric; aggregate timings for diagnostics only."""
    def __init__(self):
        self.calls = 0
        self.previous = None
        self.max_gap = self.max_duration = 0.0

    def wrap(self,operation):
        def invoke(*args,**kwargs):
            start = time.monotonic()
            if self.previous is not None:
                self.max_gap = max(self.max_gap,start-self.previous)
            self.previous = start
            try:
                return operation(*args,**kwargs)
            finally:
                self.calls += 1
                self.max_duration = max(self.max_duration,time.monotonic()-start)
        return invoke

    def summary(self):
        return (f"calls={self.calls} max_gap={self.max_gap:.3f}s "
                f"max_duration={self.max_duration:.3f}s")
