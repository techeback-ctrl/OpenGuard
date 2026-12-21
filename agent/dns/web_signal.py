"""Transient local refusal hints. Never assign a DNS query to a child."""
from time import monotonic


class WebSignal:
    def __init__(self, clock=monotonic):
        self.clock = clock
        self.sites = ()
        self.latest = self.block = None

    def refused(self, state, name, reason):
        from shared.request_domains import registrable_domain
        self.clear()
        subject = registrable_domain(name)
        if subject and state.mode in ("allowed", "grace"):
            self.block = (state.version, self.clock(), subject, reason)

    def appeal(self, state):
        snapshot = self.block
        if (snapshot and snapshot[0] == state.version and state.mode in ("allowed", "grace")
                and 0 <= self.clock() - snapshot[1] < 3):
            return dict(kind="domain", subject=snapshot[2], reason=snapshot[3])
        return None

    def record(self, state):
        self.block = None
        self.latest = (state.version, self.clock())

    def confirm(self, state, subject):
        from shared.request_domains import registrable_domain
        from agent.dns.browser_dns import DELIVERY_SECONDS
        if not self.matches(state, DELIVERY_SECONDS) or not subject or registrable_domain(subject) != subject:
            return
        # Only a newly verified response may refresh the short IPC notification.
        self.record(state)
        rows = [row for row in self.sites if row[0] == state.version and row[2] != subject
                and 0 <= self.clock() - row[1] < 3]
        self.sites = ((state.version, self.clock(), subject), *rows[:2])

    def choices(self, state):
        if not self.matches(state):
            self.sites = ()
            return []
        return [s for version, stamp, s in self.sites
                if version == state.version and 0 <= self.clock() - stamp < 3]

    def clear(self):
        self.sites = ()
        self.latest = self.block = None

    def matches(self, state, lifetime=3):
        snapshot = self.latest
        return bool(snapshot and state.mode == "restricted" and state.lock_reason == "quota_exhausted"
                    and snapshot[0] == state.version and 0 <= self.clock() - snapshot[1] < lifetime)


def web_notice(dns, policy):
    unavailable = {"quota": False, "recent": False}
    if not dns or not dns.endpoint or not dns.healthy or not dns.route or not dns.route.ready:
        return unavailable
    state = policy()
    if state.mode in ("allowed", "grace"):
        notice = dns.proxy.web_signal.appeal(state)
        if notice and dns.healthy and dns.route.ready and policy() == state:
            return {"notice": notice}
        return unavailable
    if state.mode != "restricted" or state.lock_reason != "quota_exhausted":
        return unavailable
    if not dns.healthy or not dns.route.ready:
        return unavailable
    signal = dns.proxy.web_signal
    sites = signal.choices(state)
    if policy() != state:
        return unavailable
    result = {"quota": True, "recent": signal.matches(state)}
    if sites and result["recent"]:
        result["domains"] = sites
    return result
