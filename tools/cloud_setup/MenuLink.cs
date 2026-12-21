using System;
using System.IO;
using System.Reflection;

internal static class MenuLink {
    const string LegacyName = "OpenGuard Kids (Railway Lab).lnk";

    static string LinkName(string folder) {
        return File.Exists(Path.Combine(folder, LegacyName)) ? LegacyName : "OpenGuard Kids.lnk";
    }

    internal static bool Saved(string folder) {
        return File.Exists(Path.Combine(folder, LinkName(folder)));
    }

    static string Target(string saved) {
        string programs = Environment.GetFolderPath(Environment.SpecialFolder.Programs);
        CloudPackage.LocalFolder(programs);
        return Path.Combine(programs, Path.GetFileName(saved));
    }

    static void Set(object shortcut, string key, string value) {
        shortcut.GetType().InvokeMember(key, BindingFlags.SetProperty, null, shortcut, new object[]{value});
    }

    static string Get(object shortcut, string key) {
        return shortcut.GetType().InvokeMember(key, BindingFlags.GetProperty, null, shortcut, null) as string;
    }

    static object Shortcut(string path) {
        object shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell", true));
        return shell.GetType().InvokeMember("CreateShortcut", BindingFlags.InvokeMethod,
            null, shell, new object[]{path});
    }

    static string Arguments(string folder) {
        return "-I -B \"" + Path.Combine(folder, "ui.pyz") + "\" open ";
    }

    static void Write(string folder, string name, string path) {
        object link = Shortcut(path);
        Set(link, "TargetPath", Path.Combine(folder, "python", "pythonw.exe"));
        Set(link, "Arguments", Arguments(folder) + name);
        Set(link, "Description", "Mở Trạng thái OpenGuard Kids");
        Set(link, "WorkingDirectory", folder);
        link.GetType().InvokeMember("Save", BindingFlags.InvokeMethod, null, link, null);
    }

    static bool Owned(string folder, string path) {
        object link = Shortcut(path);
        string target = Get(link, "TargetPath"), args = Get(link, "Arguments");
        string prefix = Arguments(folder);
        return String.Equals(target, Path.Combine(folder, "python", "pythonw.exe"), StringComparison.OrdinalIgnoreCase)
            && args != null && args.StartsWith(prefix, StringComparison.OrdinalIgnoreCase)
            && CloudPackage.ValidName(args.Substring(prefix.Length));
    }

    static string Digest(string path) {
        var info = new FileInfo(path);
        if (!info.Exists || info.Length > 65536 || (info.Attributes & FileAttributes.ReparsePoint) != 0)
            throw new IOException();
        using (var file = File.OpenRead(path)) return CloudPackage.Hash(file);
    }

    internal static bool Create(string folder, string name) {
        try {
            string saved = Path.Combine(folder, LinkName(folder));
            string menu = Target(saved);
            if (File.Exists(menu)) return Owned(folder, menu);
            if (!File.Exists(saved)) Write(folder, name, saved);
            if (!Owned(folder, saved)) return false;
            File.Copy(saved, menu, false);
            return Digest(saved) == Digest(menu);
        } catch (Exception) { return false; }
    }

    static void CleanLink(string folder, string path) {
        if (!File.Exists(path)) return;
        string hash = Digest(path);
        if (Owned(folder, path) && Digest(path) == hash) File.Delete(path);
    }

    internal static void Remove(string folder) {
        foreach (string file in new[]{LegacyName, "OpenGuard Kids.lnk"}) {
            string saved = Path.Combine(folder, file);
            CleanLink(folder, Target(saved));
            File.Delete(saved);
        }
    }
}
