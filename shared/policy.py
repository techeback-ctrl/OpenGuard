"""Canonical, typed policy envelope and per-device HMAC-SHA256.

The v1 lab subset has quota, schedule, app/domain rules and the NT6 invariant.
It cannot activate restrictions or substitute for the full policy contract.
"""
import hmac
import json
import re

FIELDS = {"policy_id", "version", "scope", "quota", "schedule",
          "app_rules", "domain_rules", "safety_constraints"}
ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
HASH = re.compile(r"[a-f0-9]{64}")
DOMAIN = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
PREFIX = b"OGK-POLICY-V1\0"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def valid_key(key):
    return isinstance(key, bytes) and len(key) == 32


def valid_id(value):
    return isinstance(value, str) and ID.fullmatch(value) is not None


def valid_hash(value):
    return isinstance(value, str) and HASH.fullmatch(value) is not None


def valid_quota(value):
    return (isinstance(value, dict) and set(value) == {"weekday_sec", "weekend_sec"}
            and all(type(v) is int and 0 <= v <= 86400 for v in value.values()))


def valid_domain(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 253:
        return False
    labels = value.split(".")
    return len(labels) >= 2 and all(DOMAIN.fullmatch(label) for label in labels)


def valid_app(rule):
    if not isinstance(rule, dict) or set(rule) != {"name", "sha256", "action"}:
        return False
    name = rule["name"]
    return (isinstance(name, str) and 1 <= len(name) <= 128 and name.isprintable()
            and "/" not in name and "\\" not in name and valid_hash(rule["sha256"])
            and rule["action"] in ("allow", "block"))


def valid_domain_rule(rule):
    return (isinstance(rule, dict) and set(rule) == {"domain", "include_subdomains", "action"}
            and valid_domain(rule["domain"]) and type(rule["include_subdomains"]) is bool
            and rule["action"] in ("allow", "block"))


def valid_rules(value, validator):
    return isinstance(value, list) and len(value) <= 256 and all(validator(v) for v in value)


def validate_policy(value):
    if not isinstance(value, dict) or set(value) != FIELDS:
        raise ValueError("invalid policy fields")
    scope, version, schedule = value["scope"], value["version"], value["schedule"]
    if (not valid_id(value["policy_id"]) or type(version) is not int or not 1 <= version < 2**63
            or not isinstance(scope, dict) or set(scope) != {"device_id", "child_id"}
            or not all(valid_id(v) for v in scope.values()) or not valid_quota(value["quota"])
            or not isinstance(schedule, str) or len(schedule) != 336 or set(schedule) - {"0", "1"}
            or not valid_rules(value["app_rules"], valid_app)
            or not valid_rules(value["domain_rules"], valid_domain_rule)
            or not isinstance(value["safety_constraints"], dict)
            or set(value["safety_constraints"]) != {"nt6_required"}
            or value["safety_constraints"]["nt6_required"] is not True):
        raise ValueError("invalid policy values")
    if len(canonical(value)) > 120000:
        raise ValueError("policy too large")


def sign_policy(value, key):
    if not valid_key(key):
        raise ValueError("explicit 256-bit device policy key required")
    validate_policy(value)
    return {**value, "integrity_marker": hmac.digest(key, PREFIX + canonical(value), "sha256").hex()}


def verify_policy(envelope, key, device_id, child_id):
    if not isinstance(envelope, dict) or set(envelope) != FIELDS | {"integrity_marker"}:
        raise ValueError("invalid signed policy")
    if not valid_hash(envelope["integrity_marker"]):
        raise ValueError("invalid policy marker")
    value = {k: envelope[k] for k in FIELDS}
    signed = sign_policy(value, key)
    if not hmac.compare_digest(envelope["integrity_marker"], signed["integrity_marker"]):
        raise ValueError("policy integrity check failed")
    if value["scope"] != {"device_id": device_id, "child_id": child_id}:
        raise ValueError("policy scope mismatch")
    return value


def binding(value):
    return PREFIX + canonical({k: value[k] for k in ("policy_id", "version", "scope")})
