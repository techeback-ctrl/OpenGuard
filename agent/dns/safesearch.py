"""Official DNS aliases, resolved only against the configured Lab resolver."""
from agent.policy.domain_rules import SEARCH


def safe_target(name,state):
    # Do not enforce SafeSearch after consent/visibility/time proof is lost.
    return SEARCH.get(name) if state.mode in ("allowed","grace","restricted") else None
