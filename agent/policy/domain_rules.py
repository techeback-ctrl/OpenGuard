"""Q3 host decisions for managed sessions and the loopback Lab resolver."""
from dataclasses import dataclass

from shared.domain_categories import normalize,matches,classify,DEFAULT_BLOCK
from shared.policy import valid_rules,valid_domain_rule
from shared.nt6 import REVIEWED_HOSTS

SAFETY = ("school.test","emergency.test","ogk-server.test","ogk-status.test")
SEARCH = {"www.google.com":"forcesafesearch.google.com",
          "www.bing.com":"strict.bing.com",
          "edgeservices.bing.com":"strict.bing.com"}


def lab_domain(name):
    return name.endswith(".test") or name in SEARCH or name in SEARCH.values()


@dataclass(frozen=True)
class DomainState:
    version: int
    mode: str
    rules: tuple
    lock_reason: str | None = None

    def __post_init__(self):
        if (type(self.version) is not int or self.version<0
                or self.mode not in ("allowed","grace","restricted","safe_stop")
                or (self.mode=="safe_stop")!=(self.version==0)
                or (self.lock_reason is not None and (self.mode!="restricted" or self.lock_reason not in ("manual","schedule","quota_exhausted")))
                or not isinstance(self.rules,tuple)
                or any(not isinstance(row,tuple) or len(row)!=3 for row in self.rules)):
            raise ValueError("invalid DNS policy snapshot")
        values = [{"domain":name,"include_subdomains":sub,"action":action}
                  for name,sub,action in self.rules]
        if not valid_rules(values,valid_domain_rule) or (self.mode=="safe_stop" and self.rules):
            raise ValueError("invalid DNS rule snapshot")

    @classmethod
    def verified(cls,policy,view):
        if (not policy or not view or view.get("mode") not in ("allowed","grace","restricted")
                or not valid_rules(policy["domain_rules"],valid_domain_rule)):
            return cls(0,"safe_stop",())
        return cls(policy["version"],view["mode"],
                   tuple((r["domain"],r["include_subdomains"],r["action"])
                         for r in policy["domain_rules"]),
                   view.get("reason") if view["mode"]=="restricted" and view.get("reason") in
                   ("manual","schedule","quota_exhausted") else None)


def lock_exception(name, state):
    """Exact safety entries always win. A parent deny outranks other exceptions."""
    if name in REVIEWED_HOSTS or any(matches(name,base) for base in SAFETY):
        return "safety"
    actions = {action for base,sub,action in state.rules if matches(name,base,sub)}
    if "block" in actions:
        return "block_parent"
    if "allow" in actions:
        return "allow_parent"
    if name.endswith((".edu", ".edu.vn")):
        return "allow_education"
    return None


def evaluate(name,state,catalog):
    name = normalize(name)
    decision = lock_exception(name, state)
    if state.mode=="restricted":
        return decision or "block_lock"
    if not lab_domain(name):
        return "outside_lab"
    if decision == "safety":
        return decision
    if state.mode=="safe_stop":
        return "safe_stop"
    if decision:
        return decision
    if classify(name,catalog) in DEFAULT_BLOCK:
        return "block_category"
    return "allow_default"


def blocked(reason):
    return reason.startswith("block_") or reason=="outside_lab"
