"""Pure application policy evaluation; no process enumeration or OS effects."""
from dataclasses import dataclass
import re

from shared.policy import valid_hash, valid_rules, valid_app
from shared.safety import ROLES, exempt_role, eligible_role

NAME = re.compile(r'[^<>:"/\\|?*\x00-\x1f]{1,124}\.exe', re.IGNORECASE)
LIMIT_REASONS = ("manual", "schedule", "quota_exhausted")


@dataclass(frozen=True)
class AppIdentity:
    name: str
    sha256: str
    role: str = "unknown"

    def __post_init__(self):
        if (not isinstance(self.name,str) or not self.name.isprintable() or not NAME.fullmatch(self.name)
                or not valid_hash(self.sha256) or self.role not in ROLES):
            raise ValueError("explicit scoped executable identity required")


@dataclass(frozen=True)
class AppDecision:
    mode: str
    reason: str


def match(identity,rules):
    """Hash is authoritative; name is a diagnostic only for unknown bytes."""
    if not valid_rules(rules,valid_app):
        return "invalid"
    actions = {r["action"] for r in rules if r["sha256"]==identity.sha256}
    if len(actions)>1:
        return "conflict"
    if actions:
        return next(iter(actions))
    if any(r["name"].casefold()==identity.name.casefold() for r in rules):
        return "unverified_name"
    return "unlisted"


def evaluate(identity,rules,view,*,authorized):
    if not isinstance(identity,AppIdentity):
        raise ValueError("verified identity required")
    if exempt_role(identity.role):
        return AppDecision("exempt","nt6_or_safety")
    if not eligible_role(identity.role) or authorized is not True:
        return AppDecision("safe_stop","scope_unavailable")
    if not isinstance(view,dict) or view.get("mode") not in ("allowed","grace","restricted"):
        return AppDecision("safe_stop","quota_unavailable")
    result = match(identity,rules)
    if result in ("invalid","conflict"):
        return AppDecision("safe_stop","policy_conflict")
    if view.get("mode")=="restricted":
        reason = view.get("reason")
        if reason not in LIMIT_REASONS:
            return AppDecision("safe_stop","invalid_quota_reason")
        if reason == "quota_exhausted" and result == "allow" and any(
                rule["name"].casefold() == identity.name.casefold() and rule["sha256"] == identity.sha256
                for rule in rules):
            return AppDecision("allow", "app_allowed")
        return AppDecision("block",reason)
    if result=="block":
        return AppDecision("block","app_rule")
    if result=="unverified_name":
        return AppDecision("safe_stop","identity_unverified")
    return AppDecision("allow","app_allowed" if result=="allow" else "ordinary_allowed")
