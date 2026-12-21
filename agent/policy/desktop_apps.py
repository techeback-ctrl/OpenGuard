"""Safety exclusions and verified policy decisions shared by Status and Core."""
from agent.policy.app_rules import AppDecision, NAME, evaluate, match


# Never offer browser, service, administration or accessibility hosts as game targets.
PROTECTED = frozenset("""
    explorer.exe cmd.exe powershell.exe powershell_ise.exe pwsh.exe wt.exe windowsterminal.exe
    conhost.exe mmc.exe taskmgr.exe regedit.exe control.exe msconfig.exe runas.exe consent.exe
    wininit.exe winlogon.exe logonui.exe lsass.exe svchost.exe services.exe csrss.exe smss.exe
    userinit.exe rundll32.exe dllhost.exe msiexec.exe dwm.exe sihost.exe systemsettings.exe
    applicationframehost.exe securityhealthsystray.exe secHealthUI.exe wscript.exe cscript.exe
    magnify.exe narrator.exe osk.exe utilman.exe sethc.exe tabtip.exe textinputhost.exe
    msedge.exe msedgewebview2.exe chrome.exe firefox.exe brave.exe opera.exe vivaldi.exe
    coccoc.exe browser.exe iexplore.exe chromium.exe waterfox.exe librewolf.exe arc.exe
    python.exe pythonw.exe py.exe pythonservice.exe mstsc.exe quickassist.exe
    shellhost.exe shellexperiencehost.exe startmenuexperiencehost.exe searchhost.exe
    searchapp.exe runtimebroker.exe lockapp.exe credentialuibroker.exe useroobebroker.exe
    securityhealthhost.exe windowssecurity.exe windowsdefender.exe smartscreen.exe
    taskhostw.exe openwith.exe systemsettingsadminflows.exe ctfmon.exe
    voiceaccess.exe narratorquickstart.exe msra.exe msedge_proxy.exe
    phoneexperiencehost.exe yourphone.exe microsoft.quickassist.exe
""".lower().split())


def selectable(name):
    return (isinstance(name, str) and name.isprintable() and NAME.fullmatch(name) is not None
            and name.lower() not in PROTECTED and not name.lower().startswith(("openguard", "ogk")))


def parent_rule(target, policy, view):
    """Name probes authorize hashing only. Full identities distinguish quota from explicit blocks."""
    name = target if isinstance(target, str) else target.name
    if not policy or view.get("mode") not in ("allowed", "grace", "restricted") or not selectable(name):
        return AppDecision("safe_stop", "scope_unavailable")
    rules = policy["app_rules"]
    named = [rule for rule in rules if rule["name"].casefold() == name.casefold()]
    if isinstance(target, str):
        if any(rule["action"] == "block" for rule in named):
            return AppDecision("candidate", "app_rule")
        return AppDecision("allow", "ordinary_allowed")
    if target.role != "ordinary":
        return AppDecision("safe_stop", "scope_unavailable")
    action = match(target, rules)
    if action == "block" and any(rule["sha256"] == target.sha256 for rule in named):
        return AppDecision("block", "app_rule")
    if action == "block" and view.get("mode") != "restricted":
        return AppDecision("safe_stop", "identity_unverified")
    return evaluate(target, rules, view, authorized=True)
