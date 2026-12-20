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

    internal bool Exists { get { return Directory.Exists(root); } }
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
            CloudPackage.LocalFolder(root);
            using (var stream = new FileStream(marker, FileMode.CreateNew, FileAccess.Write, FileShare.None))
            using (var writer = new StreamWriter(stream, Encoding.ASCII))
                writer.Write(CloudPackage.ServicePrefix + Guid.NewGuid().ToString("N"));
        }
        string name = Name();
        if (!File.Exists(bridge)) CloudPackage.Write(root, "ui.pyz", "ui.pyz");
        if (!Directory.Exists(runtime)) RuntimePack.Prepare(runtime);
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

    void Remove(string name) {
        if (Directory.Exists(view)) View("check", name, "Đóng Trạng thái và Góc của em trước khi gỡ.");
        progress("Đang chờ quản trị viên xác nhận gỡ Core…");
        CoreActions.Request("remove", user, name);
        progress("Đang gỡ các tệp giao diện đã xác minh…");
        MenuLink.Remove(root);
        if (Directory.Exists(view)) View("remove", name, "Gỡ giao diện chưa hoàn tất. Giữ nguyên tệp còn lại.");
        if (Directory.Exists(runtime)) RuntimePack.RemoveCloudUser(runtime);
        if (File.Exists(bridge)) {
            CloudPackage.CheckFile(bridge, "ui.pyz");
            File.Delete(bridge);
        }
        if (Name() != name) throw new IOException();
        File.Delete(marker);
        Directory.Delete(root, false);
    }

    internal string Run(string action) {
        user.RequireStandard();
        progress("Đang kiểm tra tính toàn vẹn của bộ cài…");
        CloudPackage.Check();
        if (action == "install" || action == "start" || action == "server") {
            progress("Đang kiểm tra kết nối HTTPS và chứng chỉ Railway…");
            CloudPackage.CheckServer();
            if (action == "server") return "Máy chủ phản hồi bình thường. Chứng chỉ khớp bản cài.";
        }
        progress("Đang chuẩn bị giao diện cho tài khoản hiện tại…");
        string name = action == "install" ? Prepare() : Name();
        if (action == "remove") {
            Remove(name);
            return "Đã gỡ giao diện và xác nhận dịch vụ không còn đăng ký. Dữ liệu Core vẫn được giữ.";
        }
        if (action != "open") {
            progress("Đang chờ UAC hoặc xử lý dịch vụ Core. Quá trình này có thể mất vài phút…");
            CoreActions.Request(action, user, name);
            if (action == "stop") return "Đã dừng Core. Chỉ khởi động lại khi được phép.";
        }
        progress("Đang mở Trạng thái bằng tài khoản Standard User…");
        View("open", name, "Chưa mở được Trạng thái. Đóng giao diện cũ rồi bấm Mở lại.");
        if (action == "open") return "Đã mở Trạng thái. Kiểm tra kết nối với Core trong cửa sổ này.";
        return (MenuLink.Create(root, name) ? "Mở lại từ Start → OpenGuard Kids (Railway Lab). " :
            "Mở lại bằng tệp cài đặt này. ") + "Nếu chưa ghép, tạo mã trên trang Phụ huynh rồi nhập mã 8 ký tự " +
            "và xác nhận đồng ý tại cửa sổ Trạng thái.";
    }
}
