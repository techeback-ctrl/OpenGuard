using System;
using System.IO;
using System.Text;

internal sealed class UserActions {
    readonly WindowsUser user;
    readonly string root, runtime, view, marker, bridge;
    readonly Action<string> progress;

    internal UserActions(WindowsUser user, Action<string> progress) {
        this.user = user;
        this.progress = progress;
        string local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
        CloudPackage.LocalFolder(local);
        root = Path.Combine(local, CloudPackage.Product);
        runtime = Path.Combine(root, "python");
        view = Path.Combine(root, "View");
        marker = Path.Combine(root, "service.txt");
        bridge = Path.Combine(root, "ui.pyz");
    }

    internal bool Exists { get { return File.Exists(marker); } }

    // Interrupted extraction folders have no device binding. Never reuse or remove their contents.
    internal static bool CanInitialize(string folder) {
        CloudPackage.LocalFolder(folder);
        foreach (string entry in Directory.GetFileSystemEntries(folder)) {
            if (!System.Text.RegularExpressions.Regex.IsMatch(Path.GetFileName(entry),
                @"\AOGK-runtime-stage-[a-fA-F0-9]{32}\z")) return false;
            CloudPackage.LocalFolder(entry);
        }
        return true;
    }
    internal bool Installed { get { return MenuLink.Saved(root); } }

    string Name() {
        CloudPackage.LocalFolder(root);
        var file = new FileInfo(marker);
        if (!file.Exists || file.Length > 100 || (file.Attributes & FileAttributes.ReparsePoint) != 0)
            throw new SetupIssue("Chưa xác minh được bản cài cho người dùng này.");
        string name = File.ReadAllText(marker, Encoding.ASCII);
        if (!CloudPackage.ValidName(name)) throw new InvalidDataException();
        return name;
    }

    string Prepare() {
        if (!Exists) {
            Directory.CreateDirectory(root);
            if (!CanInitialize(root)) throw new SetupIssue("Thư mục cài đặt chứa tệp chưa xác minh. Hãy nhờ quản trị viên kiểm tra.");
            using (var stream = new FileStream(marker, FileMode.CreateNew, FileAccess.Write, FileShare.None))
            using (var writer = new StreamWriter(stream, Encoding.ASCII))
                writer.Write(CloudPackage.ServicePrefix + Guid.NewGuid().ToString("N"));
        }
        string name = Name();
        if (!File.Exists(bridge)) CloudPackage.Write(root, "ui.pyz", "ui.pyz");
        if (!Directory.Exists(runtime)) RuntimePack.Prepare(runtime);
        progress("view");
        View(Directory.Exists(view) ? "check" : "install", name,
            "Chưa cài hoặc kiểm tra được giao diện. Đóng các cửa sổ OpenGuard Kids rồi thử lại. " +
            "Nếu vẫn lỗi, giữ nguyên thư mục của bản cài hiện tại.");
        return name;
    }

    void View(string action, string name, string message) {
        CloudPackage.CheckFile(bridge, "ui.pyz");
        RuntimePack.Check(runtime);
        CloudPackage.Python(Path.Combine(runtime, "python.exe"), root, bridge, action + " " + name, message);
    }

    internal static bool MatchingBridge(string path) {
        if (!File.Exists(path)) return false;
        try { CloudPackage.CheckFile(path, "ui.pyz"); return true; }
        catch (InvalidDataException) { return false; }
    }

    string Remove(string name) {
        bool matching = MatchingBridge(bridge);
        if (matching && Directory.Exists(view)) View("check", name, "Đóng Trạng thái và Góc của em trước khi gỡ.");
        progress("uac");
        CoreActions.Request("remove", user, name, progress);
        progress("cleanup");
        if (Name() != name) throw new IOException();
        MenuLink.Remove(root);
        if (!matching) {
            // Never execute or delete another build's user-writable bridge.
            Directory.Move(root, root + "-Previous-" + Guid.NewGuid().ToString("N"));
            return "Đã gỡ dịch vụ và lối tắt. Tệp giao diện cũ được lưu riêng trong LocalAppData. Dữ liệu vẫn được giữ.";
        }
        if (Directory.Exists(view)) View("remove", name, "Gỡ giao diện chưa hoàn tất. Giữ nguyên tệp còn lại.");
        if (Directory.Exists(runtime)) RuntimePack.RemoveCloudUser(runtime);
        if (File.Exists(bridge)) {
            CloudPackage.CheckFile(bridge, "ui.pyz");
            File.Delete(bridge);
        }
        if (Name() != name) throw new IOException();
        File.Delete(marker);
        if (Directory.GetFileSystemEntries(root).Length == 0) Directory.Delete(root, false);
        return "Đã gỡ giao diện và xác nhận dịch vụ không còn đăng ký. Dữ liệu trên máy vẫn được giữ.";
    }

    internal string Run(string action) {
        user.RequireStandard();
        progress("package");
        CloudPackage.Check();
        if (action == "install" || action == "start" || action == "server") {
            progress("server");
            CloudPackage.CheckServer();
            if (action == "server") return "Máy chủ phản hồi bình thường. Chứng chỉ khớp bản cài.";
        }
        progress(action == "install" ? "files" : "check");
        string name = action == "install" ? Prepare() : Name();
        if (action == "remove") return Remove(name);
        if (action != "open") {
            progress("uac");
            CoreActions.Request(action, user, name, progress);
            if (action == "stop") return "Đã dừng dịch vụ. Chỉ khởi động lại khi được phép.";
        }
        progress("open");
        View("open", name, "Chưa mở được ứng dụng. Đóng cửa sổ cũ rồi chọn Mở ứng dụng.");
        if (action != "open") MenuLink.Create(root, name);
        return "Đã mở OpenGuard Kids.";
    }
}
