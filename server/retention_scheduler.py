"""Server UTC guard and ASGI lifespan-owned independent cleanup."""
import asyncio
import math
import time
from contextlib import asynccontextmanager

from shared.commands import timestamp
from shared.retention_scheduler import RetentionScheduler, DEFAULT_INTERVAL

CLOCK_SKEW_US = 5_000_000


class ServerRetention:
    def __init__(self, events, monotonic=time.monotonic):
        self.events, self.monotonic = events, monotonic
        self.anchor, self.previous = None, None

    def cleanup(self):
        now, tick = self.events.clock(), self.monotonic()
        if not timestamp(now) or not math.isfinite(tick):
            return "deferred"
        if self.anchor is None:
            self.anchor = (now, tick)
        utc, start = self.anchor
        elapsed = int((tick-start)*1_000_000)
        if (elapsed < 0 or abs(now-utc-elapsed) > CLOCK_SKEW_US
                or self.previous is not None
                and (now < self.previous[0] or tick < self.previous[1])):
            return "deferred"
        self.events.cleanup(now=now)
        self.previous = (now, tick)
        return "ok"


def server_retention(events, interval=DEFAULT_INTERVAL):
    return RetentionScheduler(ServerRetention(events).cleanup, interval)


@asynccontextmanager
async def retention_lifespan(app):
    worker = getattr(app.state, "retention_scheduler", None)
    if worker is not None:
        await asyncio.to_thread(worker.start)
    try:
        yield
    finally:
        if worker is not None:
            await asyncio.to_thread(worker.stop)
