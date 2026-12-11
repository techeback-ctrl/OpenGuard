"""Safety categories shared by scoped Lab policy evaluators.

The role comes from the local trusted fixture registry, never a remote rule
or an IPC caller. Unknown targets are outside the enforceable scope.
"""
SAFE_ROLES = frozenset(("school","emergency","os_safety","administration","ogk_status","server_channel"))
ROLES = SAFE_ROLES | {"ordinary","unknown"}


def exempt_role(role):
    return role in SAFE_ROLES


def eligible_role(role):
    return role=="ordinary"
