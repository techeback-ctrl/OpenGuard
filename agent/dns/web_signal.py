"""An anonymous recent quota refusal, never an activity or identity observation."""
from time import monotonic


class WebSignal:
    def __init__(self, clock=monotonic):
        self.clock = clock
        self.latest = None

    def record(self, state):
        self.latest = (state.version, self.clock())

    def clear(self):
        self.latest = None

    def matches(self, state):
        snapshot = self.latest
        return bool(snapshot and state.mode == "restricted" and state.lock_reason == "quota_exhausted"
                    and snapshot[0] == state.version and 0 <= self.clock() - snapshot[1] < 3)


def web_notice(dns, policy):
    unavailable = {"quota": False, "recent": False}
    if not dns or not dns.endpoint or not dns.healthy or not dns.route or not dns.route.ready:
        return unavailable
    state = policy()
    if state.mode != "restricted" or state.lock_reason != "quota_exhausted":
        return unavailable
    if not dns.healthy or not dns.route.ready:
        return unavailable
    return {"quota": True, "recent": dns.proxy.web_signal.matches(state)}
