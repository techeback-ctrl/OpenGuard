using System;
using System.IO;
using System.Text.RegularExpressions;

// Only fixed product components, never a caller-provided deletion path or a link target.
internal static class RemovalFiles {
    static void Plain(string path) {
        if ((File.GetAttributes(path) & FileAttributes.ReparsePoint) != 0)
            throw new SetupIssue("Phát hiện liên kết thư mục hoặc tệp. Đã dừng để bảo vệ dữ liệu ngoài OpenGuard Kids.");
    }

    static void Empty(string folder) {
        Plain(folder);
        foreach (string item in Directory.GetFileSystemEntries(folder)) {
            Plain(item);
            if (Directory.Exists(item)) Empty(item);
            else File.Delete(item);
        }
        Directory.Delete(folder, false);
    }

    static void Folder(string root, string part) {
        string path = Path.Combine(root, part);
        if (Directory.Exists(path)) Empty(path);
        else if (File.Exists(path)) throw new IOException();
    }

    internal static void User(string root) {
        CloudPackage.LocalFolder(root);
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
        foreach (var part in new[]{"Installer","Delivery","Core","Config"}) Folder(root, part);
        Directory.Delete(root, false);
    }
}
