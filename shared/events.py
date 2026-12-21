"""Strict seven-field F3 events and separate, minimal Lab retry metadata."""
import re

from pydantic import BaseModel, ConfigDict, ValidationError

from shared.commands import timestamp, valid_command_id
from shared.policy import canonical, valid_domain, valid_id
from shared.request_domains import valid_request_domain

DAY_US = 86400 * 1_000_000
RETENTION_US = 90 * DAY_US
ANCHOR_US = 3 * DAY_US
BATCH_MAX = 64
QUEUE_MAX = 4096
EVENT_TYPES = ("app_start", "app_stop", "domain_query", "blocked_app",
               "blocked_domain", "quota_warning", "locked", "unlock_request", "override_granted")
APP_TYPES = ("app_start", "app_stop", "blocked_app")
DOMAIN_TYPES = ("domain_query", "blocked_domain")
APP = re.compile(r"[a-z0-9][a-z0-9_.-]{0,95}\.exe")
STATE_FIELDS = {"device_id", "child_id", "server_time_utc", "current_generation", "deleted_through"}
BATCH_FIELDS = {"idempotency_key", "deletion_generation", "events", "reconciliation_context"}


class ActivityEvent(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    ts: int
    device_id: str
    child_id: str
    type: str
    subject: str | None
    duration_sec: int | None
    policy_id: str


def domain_allowlist(domains):
    """Only these synthetic names may bypass public suffix validation."""
    if not isinstance(domains, (set, frozenset, tuple)):
        raise ValueError("explicit Lab domain allowlist required")
    if any(not valid_domain(d) or len(d.split(".")) != 2 or not d.endswith((".test", ".example"))
           for d in domains):
        raise ValueError("invalid synthetic domain")
    return frozenset(domains)


def valid_subject(kind, subject, domains):
    app = isinstance(subject, str) and APP.fullmatch(subject) is not None
    domain = isinstance(subject, str) and subject in domains
    if kind in APP_TYPES:
        return app
    if kind in DOMAIN_TYPES:
        return valid_request_domain(subject, domains)
    if kind == "override_granted":
        return subject is None or app or domain
    return subject is None


def validate_event(event, start, domains, device, child):
    try:
        value = ActivityEvent.model_validate(event).model_dump()
    except (ValidationError, TypeError, ValueError):
        raise ValueError("invalid activity fields") from None
    kind, ts, duration = value["type"], value["ts"], value["duration_sec"]
    if (not timestamp(ts) or not timestamp(start) or start > ts
            or value["device_id"] != device or value["child_id"] != child
            or not valid_id(device) or not valid_id(child) or not valid_id(value["policy_id"])
            or kind not in EVENT_TYPES or not valid_subject(kind, value["subject"], domains)):
        raise ValueError("invalid activity scope, subject or interval")
    if kind == "app_stop":
        if type(duration) is not int or not 0 <= duration <= min(86400, (ts-start)//1_000_000):
            raise ValueError("invalid measured duration")
    elif duration is not None or start != ts:
        raise ValueError("unexpected duration or interval")
    return value


def event_eligible(event, start, now, cutoff):
    return (timestamp(now) and now-RETENTION_US < event["ts"] <= now
            and (cutoff is None or start > cutoff))


def validate_state(state, device, child):
    if not isinstance(state, dict) or set(state) != STATE_FIELDS:
        raise ValueError("invalid event sync state")
    gen, cutoff, now = (state[k] for k in ("current_generation", "deleted_through", "server_time_utc"))
    if (state["device_id"] != device or state["child_id"] != child or not timestamp(gen)
            or not timestamp(now) or (gen == 0 and cutoff is not None)
            or (gen > 0 and (not timestamp(cutoff) or cutoff > now))):
        raise ValueError("invalid event scope or deletion state")
    return state


def validate_batch(batch, domains, device, child):
    if not isinstance(batch, dict) or set(batch) != BATCH_FIELDS:
        raise ValueError("invalid batch envelope")
    if not valid_command_id(batch["idempotency_key"]) or not timestamp(batch["deletion_generation"]):
        raise ValueError("invalid batch identity")
    events, proof = batch["events"], batch["reconciliation_context"]
    if not isinstance(events, list) or not 1 <= len(events) <= BATCH_MAX:
        raise ValueError("invalid batch size")
    if not isinstance(proof, list) or len(proof) != len(events):
        raise ValueError("invalid reconciliation context")
    keys, checked = set(), []
    for event, meta in zip(events, proof):
        if not isinstance(meta, dict) or set(meta) != {"event_key", "interval_start"}:
            raise ValueError("invalid retry metadata")
        key, start = meta["event_key"], meta["interval_start"]
        if not valid_command_id(key) or key in keys:
            raise ValueError("duplicate or invalid event key")
        keys.add(key)
        checked.append((key, start, validate_event(event, start, domains, device, child)))
    if len(canonical(batch)) > 65536:
        raise ValueError("batch too large")
    return checked


def receipt_for(batch):
    return {"receipt_status": "accepted", "idempotency_key": batch["idempotency_key"],
            "deletion_generation": batch["deletion_generation"],
            "accepted_count": len(batch["events"])}
