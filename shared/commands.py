"""Strict, synthetic remote-command wire contract; no OS execution."""
import json
import uuid
from datetime import datetime, timezone, timedelta

from shared.policy import valid_id

TTL_US = 300_000_000
RETENTION_US = 90 * 86400 * 1_000_000
DAY_US = 86400 * 1_000_000
VN_OFFSET_US = 7 * 3600 * 1_000_000
KINDS = ("lock", "unlock", "add15")
PREVIEW_LIMIT = 32
COMMAND_FIELDS = {"command_id", "device_id", "kind", "issued_at", "expires_at"}
ACK_FIELDS = {"command_id", "device_id", "status", "applied_at",
              "manual_locked", "added_sec", "mode"}


def valid_command_id(value):
    if not isinstance(value, str) or len(value) != 36:
        return False
    try:
        parsed = uuid.UUID(value)
        return parsed.version == 4 and str(parsed) == value
    except ValueError:
        return False


def timestamp(value):
    return type(value) is int and 0 <= value < 2**63


def command_expiry(kind, issued):
    ttl = issued + TTL_US
    if kind == "add15":
        midnight = ((issued + VN_OFFSET_US) // DAY_US + 1) * DAY_US - VN_OFFSET_US
        return min(ttl, midnight)
    return ttl


def valid_previews(values, now):
    """Heartbeat hints carry no executable command, receipt or duplicate ID."""
    if not timestamp(now) or not isinstance(values, list) or len(values) > PREVIEW_LIMIT:
        return False
    seen = set()
    for item in values:
        if (not isinstance(item, dict) or set(item) != {"command_id", "kind", "expires_at"}
                or not valid_command_id(item["command_id"]) or item["command_id"] in seen
                or item["kind"] not in KINDS or not timestamp(item["expires_at"])
                or not now < item["expires_at"] <= command_expiry(item["kind"], now)):
            return False
        seen.add(item["command_id"])
    return True


def valid_command(value):
    return (isinstance(value, dict) and set(value) == COMMAND_FIELDS
            and valid_command_id(value["command_id"]) and valid_id(value["device_id"])
            and value["kind"] in KINDS and timestamp(value["issued_at"])
            and timestamp(value["expires_at"])
            and value["issued_at"] < value["expires_at"]
            <= command_expiry(value["kind"], value["issued_at"]))


def valid_ack(value):
    return (isinstance(value, dict) and set(value) == ACK_FIELDS
            and valid_command_id(value["command_id"]) and valid_id(value["device_id"])
            and value["status"] in ("applied", "rejected")
            and timestamp(value["applied_at"]) and type(value["manual_locked"]) is bool
            and type(value["added_sec"]) is int and value["added_sec"] in (0, 900)
            and value["mode"] == "synthetic")


def ack_matches(command, ack):
    if not valid_command(command) or not valid_ack(ack):
        return False
    if (ack["command_id"], ack["device_id"]) != (command["command_id"], command["device_id"]):
        return False
    if not command["issued_at"] <= ack["applied_at"] < command["expires_at"]:
        return False
    if ack["status"] == "rejected":
        return ack["added_sec"] == 0
    kind = command["kind"]
    return (ack["added_sec"] == (900 if kind == "add15" else 0)
            and (kind == "add15" or ack["manual_locked"] == (kind == "lock")))


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate command field")
        result[key] = value
    return result


def decode_message(raw):
    if not isinstance(raw, str) or len(raw) > 16384:
        raise ValueError("invalid command frame")
    try:
        result = json.loads(raw, object_pairs_hook=unique_pairs)
    except (ValueError, RecursionError):
        raise ValueError("invalid command frame") from None
    if not isinstance(result, dict):
        raise ValueError("invalid command frame")
    return result


def local_day(epoch_us):
    return datetime.fromtimestamp(epoch_us / 1_000_000,
                                  timezone(timedelta(hours=7))).date().isoformat()
