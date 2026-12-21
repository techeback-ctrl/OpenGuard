"""Reviewed ordinary desktop targets shared by Status and Core."""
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
