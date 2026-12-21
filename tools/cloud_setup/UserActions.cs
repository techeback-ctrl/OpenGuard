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
    internal static bool DifferentBuild(string folder) {
        if (Directory.Exists(Path.Combine(folder, "Update.previous"))) return true;
        string path = Path.Combine(folder, "ui.pyz");
        if (!File.Exists(path)) return false;
        try { CloudPackage.CheckFile(path, "ui.pyz"); }
        catch (InvalidDataException) { return true; }
        catch (IOException) { return true; }
        catch (UnauthorizedAccessException) { return true; }
        return false;
    }

    // UI evidence selects the wizard only. The elevated updater verifies service, SID and session.
    internal bool NeedsUpdate {
        get {
            if (!Exists) return false;
            if (DifferentBuild(root)) return true;
            return Installed && (!File.Exists(bridge) || !Directory.Exists(view) ||
                !File.Exists(Path.Combine(view, ".ogk-ui-lab.json")) ||
                !File.Exists(Path.Combine(runtime, "python.exe")));
        }
    }

    internal bool Installed {
        get {
            if (!Exists) return false;
            if (MenuLink.Saved(root)) return true;
            string programs = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
            try { return ServiceRemoval.Owned(Name(), Path.Combine(programs, CloudPackage.Product)); }
            catch (IOException) { return false; }
            catch (SetupIssue) { return false; }
            catch (UnauthorizedAccessException) { return false; }
        }
    }

    string Name() {
        CloudPackage.LocalFolder(root);
        var file = new FileInfo(marker);
        if (!file.Exists || file.Length > 100 || (file.Attributes & FileAttributes.ReparsePoint) != 0)
            throw new SetupIssue("Chưa xác minh được bản cài cho người dùng này.");
        string name = File.ReadAllText(marker, Encoding.ASCII);
        if (!CloudPackage.ValidName(name)) throw new SetupIssue("Không xác định được tên dịch vụ OpenGuard Kids.");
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

    void RequireClosed() {
        string receipt = Path.Combine(view, ".ogk-ui-lab.json");
        if (!File.Exists(receipt)) return;
        CloudPackage.LocalFolder(view);
        try {
            using (File.Open(receipt, FileMode.Open, FileAccess.Read, FileShare.None)) { }
        } catch (IOException) {
            throw new SetupIssue("Chọn Thoát ứng dụng trong Trạng thái, đóng Góc của em rồi thử lại.");
        }
    }

    string Update() {
        string name = Name();
        RequireClosed();
        UpdateFiles.Replace(root, false, () => {
            if (Prepare() != name) throw new IOException();
            progress("uac");
            CoreActions.Request("update", user, name, progress);
        }, () => {});
        return name;
    }

    void Remove(string name) {
        RequireClosed();
        progress("uac");
        CoreActions.Request("remove", user, name, progress);
        progress("cleanup");
        if (Name() != name) throw new IOException();
        try {
            MenuLink.Remove(root);
            RemovalFiles.User(root);
        } catch (IOException) {
            throw new SetupIssue("Đã gỡ Core. Đóng Trạng thái và Góc của em rồi chọn Gỡ cài đặt lần nữa để dọn tệp.");
        }
    }

    void RequireFreshInstall() {
        if (Installed || NeedsUpdate)
            throw new SetupIssue("Đã phát hiện bản cài. Hãy chọn Cập nhật hoặc Mở ứng dụng.");
        string programs = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
        if (ServiceRemoval.Installed(Path.Combine(programs, CloudPackage.Product)).Length != 0)
            throw new SetupIssue("Đã có Core. Dùng tài khoản đã cài để cập nhật. Không gỡ ứng dụng.");
    }

    internal string Run(string action) {
        user.RequireStandard();
        if (action == "remove") {
            progress("target");
            Remove(Name());
            return "Đã gỡ dịch vụ, giao diện và dữ liệu cục bộ của bản cài này. Dữ liệu trên máy chủ vẫn được giữ.";
        }
        if (action == "install") RequireFreshInstall();
        progress("package");
        CloudPackage.Check();
        if (action == "install" || action == "update" || action == "start" || action == "server") {
            progress("server");
            CloudPackage.CheckServer();
            if (action == "server") return "Máy chủ phản hồi bình thường. Chứng chỉ khớp bản cài.";
        }
        progress(action == "install" || action == "update" ? "files" : "check");
        string name = action == "update" ? Update() : action == "install" ? Prepare() : Name();
        if (action != "open" && action != "update") {
            progress("uac");
            CoreActions.Request(action, user, name, progress);
            if (action == "stop") return "Đã dừng dịch vụ. Chỉ khởi động lại khi được phép.";
        }
        progress("open");
        View("open", name, "Chưa mở được ứng dụng. Đóng cửa sổ cũ rồi chọn Mở ứng dụng.");
        if (action != "open") MenuLink.Create(root, name);
        return action == "update" ? "Đã cập nhật OpenGuard Kids." : "Đã mở OpenGuard Kids.";
    }
}
