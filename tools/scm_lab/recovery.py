"""Bounded recovery configuration for the disposable SCM fixture only."""
import re


def configure_recovery(handle,name,enabled):
    import win32service as svc

    if not re.fullmatch(r"OpenGuardKidsLab-[a-f0-9]{32}",name) or type(enabled) is not bool:
        raise ValueError("disposable fixture service required")
    if svc.QueryServiceConfig(handle)[1]!=svc.SERVICE_DEMAND_START:
        raise ValueError("demand-start service required")
    # One restart following an unexpected process failure, then no action.
    # Normal stop is not a failure; no command execution or machine reboot.
    actions = ((1,3000),(0,0)) if enabled else ((0,0),)
    spec = {"ResetPeriod":3600,"RebootMsg":"","Command":"","Actions":actions}
    svc.ChangeServiceConfig2(handle,svc.SERVICE_CONFIG_FAILURE_ACTIONS,spec)
    svc.ChangeServiceConfig2(handle,svc.SERVICE_CONFIG_FAILURE_ACTIONS_FLAG,False)
    actual = svc.QueryServiceConfig2(handle,svc.SERVICE_CONFIG_FAILURE_ACTIONS)
    if tuple(map(tuple,actual["Actions"]))!=actions:
        raise RuntimeError("SCM recovery policy mismatch")
