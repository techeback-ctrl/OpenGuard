using System;
using System.IO;
using System.Reflection;

internal static class MenuLink {
    const string LinkName = "OpenGuard Kids (Railway Lab).lnk";

    internal static bool Saved(string folder) {
        return File.Exists(Path.Combine(folder, LinkName));
    }

    static string Target() {
        string programs = Environment.GetFolderPath(Environment.SpecialFolder.Programs);
        CloudPackage.LocalFolder(programs);
        return Path.Combine(programs, LinkName);
    }

    static void Set(object shortcut, string key, string value) {
        shortcut.GetType().InvokeMember(key, BindingFlags.SetProperty, null, shortcut, new object[]{value});
    }

    static string Digest(string path) {
        var info = new FileInfo(path);
        if (!info.Exists || info.Length > 65536 || (info.Attributes & FileAttributes.ReparsePoint) != 0)
            throw new IOException();
        using (var file = File.OpenRead(path)) return CloudPackage.Hash(file);
    }

    internal static bool Create(string folder, string name) {
        try {
            string saved = Path.Combine(folder, LinkName);
            string menu = Target();
            if (File.Exists(saved) || File.Exists(menu)) return Digest(saved) == Digest(menu);
            object shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell", true));
            object link = shell.GetType().InvokeMember("CreateShortcut", BindingFlags.InvokeMethod,
                null, shell, new object[]{saved});
            Set(link, "TargetPath", Path.Combine(folder, "python", "pythonw.exe"));
            Set(link, "Arguments", "-I -B \"" + Path.Combine(folder, "ui.pyz") + "\" open " + name);
            Set(link, "Description", "Mở Trạng thái OpenGuard Kids");
            Set(link, "WorkingDirectory", folder);
            link.GetType().InvokeMember("Save", BindingFlags.InvokeMethod, null, link, null);
            File.Copy(saved, menu, false);
            return Digest(saved) == Digest(menu);
        } catch (Exception) { return false; }
    }

    internal static void Remove(string folder) {
        string saved = Path.Combine(folder, LinkName);
        if (!File.Exists(saved)) return;
        string menu = Target();
        string expected = Digest(saved);
        if (File.Exists(menu) && expected == Digest(menu)) File.Delete(menu);
        File.Delete(saved);
    }
}
