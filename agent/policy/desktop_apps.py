"""Reviewed ordinary desktop targets shared by Status and Core."""
import re

from agent.policy.app_rules import AppDecision, match

GAMES = frozenset({"robloxplayerbeta.exe", "valorant-win64-shipping.exe",
                   "fortniteclient-win64-shipping.exe", "cs2.exe", "dota2.exe", "minecraft.windows.exe"})
ORDINARY = GAMES | frozenset({
    "notepad.exe", "mspaint.exe", "calculatorapp.exe", "calculator.exe", "snippingtool.exe",
    "spotify.exe", "vlc.exe", "wmplayer.exe", "music.ui.exe", "video.ui.exe", "microsoft.media.player.exe",
    "steam.exe", "steamwebhelper.exe", "epicgameslauncher.exe", "riotclientux.exe", "battle.net.exe",
    "minecraftlauncher.exe", "leagueclientux.exe", "genshinimpact.exe",
    "robloxstudiobeta.exe", "terraria.exe", "discord.exe",
    "tiktok.exe", "netflix.exe", "mpc-hc64.exe", "mpv.exe", "potplayermini64.exe",
})


def ordinary(name):
    return name.casefold() in ORDINARY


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
""".lower().split())
SELECTABLE = re.compile(r"[a-z0-9][a-z0-9_.-]{0,95}\.exe", re.ASCII | re.IGNORECASE)


def selectable(name):
    return (isinstance(name, str) and SELECTABLE.fullmatch(name) is not None
            and name.lower() not in PROTECTED and not name.lower().startswith(("openguard", "ogk")))


def parent_rule(target, policy, view):
    """A name can authorize hashing only. Only an exact verified rule can restrict a window."""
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
    if action in ("allow", "unlisted"):
        return AppDecision("allow", "app_allowed")
    return AppDecision("safe_stop", "identity_unverified")
