"""Short-lived, local-only explanations for verified owned restrictions."""
from threading import Lock
from time import monotonic

from agent.policy.app_controller import AppOutcome
from shared.events import APP
from shared.request_domains import registrable_domain, valid_request_domain

APP_REASONS = frozenset(("manual", "schedule", "quota_exhausted", "app_rule"))
DNS_REASONS = frozenset(("block_parent", "block_category", "block_lock",
                        "manual", "schedule", "quota_exhausted"))
TTL = 15


def app_notice(name, outcome):
    if (not isinstance(outcome, AppOutcome) or outcome.state not in ("closed", "launch_denied")
            or outcome.reason not in APP_REASONS or not isinstance(name, str) or not APP.fullmatch(name)):
        return None
    return {"kind": "app", "subject": name, "reason": outcome.reason}


def domain_notice(name, reason, domains):
    if reason not in DNS_REASONS or not isinstance(name, str):
        return None
    subject = registrable_domain(name)
    if subject is None and name.endswith(".test"):
        subject = ".".join(name.split(".")[-2:])
    if not valid_request_domain(subject, domains):
        return None
    return {"kind": "domain", "subject": subject, "reason": reason}


def valid_notice(value):
    if not isinstance(value, dict) or set(value) != {"kind", "subject", "reason"}:
        return False
    kind, subject, reason = value["kind"], value["subject"], value["reason"]
    if not all(isinstance(x, str) for x in (kind, subject, reason)):
        return False
    if kind == "app":
        return reason in APP_REASONS and APP.fullmatch(subject) is not None
    return kind == "domain" and reason in DNS_REASONS and valid_request_domain(subject, (subject,))


class NoticeStore:
    """A single transient slot, not activity history or durable telemetry."""
    def __init__(self, clock=monotonic):
        self.clock, self.lock = clock, Lock()
        self.item = None

    def _current(self, scope, now):
        if self.item is not None:
            previous, at, _ = self.item
            if scope is None or previous != scope or not 0 <= now-at < TTL:
                self.item = None
        return self.item

    def publish(self, value, scope):
        if scope is None or not valid_notice(value):
            return False
        with self.lock:
            now = self.clock()
            item = self._current(scope, now)
            if item and (item[2] == value or now-item[1] < 2):
                return False
            self.item = (scope, now, value.copy())
            return True

    def read(self, scope):
        with self.lock:
            item = self._current(scope, self.clock())
            return item[2].copy() if item else None

    def clear(self):
        with self.lock:
            self.item = None


def notice_dispatch(message, actual, expected, read):
    if actual != expected or message != {"operation": "block_notice"}:
        return {"notice": None}
    value = read()
    return {"notice": value if valid_notice(value) else None}
