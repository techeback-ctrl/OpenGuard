using System;
using System.IO;
using System.Diagnostics;
using System.Security.AccessControl;
using System.Security.Principal;
using System.Text.RegularExpressions;

// Only fixed product components, never a caller-provided deletion path or a link target.
internal static class RemovalFiles {
    static void Plain(string path) {
        if ((File.GetAttributes(path) & FileAttributes.ReparsePoint) != 0)
            throw new SetupIssue("Phát hiện liên kết thư mục hoặc tệp. Đã dừng để bảo vệ dữ liệu ngoài OpenGuard Kids.");
    }

    internal static bool StateDirectory(string path) {
        string root = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles),
            CloudPackage.Product, "Core", "state");
        return Path.GetFullPath(path) == path && (path == root ||
            path.StartsWith(root + Path.DirectorySeparatorChar, StringComparison.Ordinal));
    }

    // Only after the service is gone. No recursive ownership tools, file reads or inherited grants.
    static void PermitCleanup(string folder) {
        if (!StateDirectory(folder) || !WindowsUser.Elevated()) throw new UnauthorizedAccessException();
        CloudPackage.LocalFolder(folder);
        var start = new ProcessStartInfo(Path.Combine(Environment.SystemDirectory, "takeown.exe"),
            "/A /F \"" + folder + "\"") {
            WorkingDirectory = Environment.SystemDirectory, UseShellExecute = false, CreateNoWindow = true
        };
        using (var child = Process.Start(start)) {
            if (child == null || !child.WaitForExit(15000) || child.ExitCode != 0)
                throw new SetupIssue("Windows chưa cấp quyền dọn thư mục trạng thái của Core.");
        }
        CloudPackage.LocalFolder(folder);
        var acl = Directory.GetAccessControl(folder);
        var admins = new SecurityIdentifier(WellKnownSidType.BuiltinAdministratorsSid, null);
        if (!admins.Equals(acl.GetOwner(typeof(SecurityIdentifier)))) throw new UnauthorizedAccessException();
        acl.AddAccessRule(new FileSystemAccessRule(admins, FileSystemRights.ListDirectory |
            FileSystemRights.ReadAttributes | FileSystemRights.Traverse |
            FileSystemRights.DeleteSubdirectoriesAndFiles | FileSystemRights.Delete,
            InheritanceFlags.None, PropagationFlags.None, AccessControlType.Allow));
        Directory.SetAccessControl(folder, acl);
    }

    static string[] Entries(string folder) {
        try { return Directory.GetFileSystemEntries(folder); }
        catch (UnauthorizedAccessException) {
            if (!StateDirectory(folder)) throw;
            PermitCleanup(folder);
            return Directory.GetFileSystemEntries(folder);
        }
    }

    static void Empty(string folder) {
        Plain(folder);
        foreach (string item in Entries(folder)) {
            Plain(item);
            if (Directory.Exists(item)) Empty(item);
            else File.Delete(item);
        }
        Directory.Delete(folder, false);
    }

    internal static void Folder(string root, string part) {
        string path = Path.Combine(root, part);
        if (Directory.Exists(path)) Empty(path);
        else if (File.Exists(path)) throw new IOException();
    }

    static void Temporary(string root, string wheelPrefix) {
        Folder(root, "Update.previous");
        Folder(root, "Update.done");
        foreach (string path in Directory.GetDirectories(root, "OGK-runtime-stage-*")) {
            if (Regex.IsMatch(Path.GetFileName(path), @"\AOGK-runtime-stage-[a-fA-F0-9]{32}\z"))
                Empty(path);
        }
        foreach (string path in Directory.GetDirectories(root, wheelPrefix + "*")) {
            if (Regex.IsMatch(Path.GetFileName(path), @"\A" + Regex.Escape(wheelPrefix) + @"[a-z0-9_]{8}\z"))
                Empty(path);
        }
    }

    internal static void User(string root) {
        CloudPackage.LocalFolder(root);
        Temporary(root, ".ogk-wheels-");
        Folder(root, "View");
        Folder(root, "python");
        File.Delete(Path.Combine(root, "ui.pyz"));
        File.Delete(Path.Combine(root, "service.txt"));
        if (Directory.GetFileSystemEntries(root).Length == 0) Directory.Delete(root, false);
    }

    internal static string RegisteredName(string root, string sid) {
        foreach (string part in new[]{"Core", "Config"}) {
            string dir = Path.Combine(root, part);
            if (!Directory.Exists(dir)) continue;
            CloudPackage.LocalFolder(dir);
            string file = Path.Combine(dir, "core.json");
            if (!File.Exists(file)) continue;
            Plain(file);
            if (new FileInfo(file).Length > 65536) throw new IOException();
            string json = File.ReadAllText(file);
            var names = Regex.Matches(json, @"""service_name""\s*:\s*""([^""]+)""");
            var owners = Regex.Matches(json, @"""sid""\s*:\s*""([^""]+)""");
            if (owners.Count != 1 || owners[0].Groups[1].Value != sid)
                throw new SetupIssue("Core thuộc tài khoản Windows khác hoặc thiếu thông tin tài khoản. Chưa gỡ dịch vụ.");
            if (names.Count == 1 && CloudPackage.ValidName(names[0].Groups[1].Value))
                return names[0].Groups[1].Value;
            throw new SetupIssue("Cấu hình Core thiếu tên dịch vụ hợp lệ.");
        }
        return null;
    }

    internal static void Core(string root) {
        CloudPackage.LocalFolder(root);
        Temporary(root, "wheels-");
        foreach (var part in new[]{"Installer","Delivery","Core","Config"}) {
            try { Folder(root, part); }
            catch (UnauthorizedAccessException) {
                throw new SetupIssue("Windows từ chối dọn thư mục " + part + " của OpenGuard Kids.");
            }
        }
        Directory.Delete(root, false);
    }
}
