using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.ServiceProcess;
using System.Security.AccessControl;
using System.Security.Principal;
using System.Windows.Forms;

internal static class CoreActions {
    const string PrivateAcl = "O:BAD:P(A;OICI;FA;;;BA)(A;OICI;FA;;;SY)";
    static string Root { get { return Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles), CloudPackage.Product); } }
    static string Stage { get { return Path.Combine(Root, "Installer"); } }
    static string Runner { get { return Path.Combine(Stage, "core.pyz"); } }

    internal static bool Allowed(string action) {
        return action == "install" || action == "start" || action == "stop" || action == "remove";
    }

    internal static void Request(string action, WindowsUser user, string name, Action<string> report) {
        user.RequireStandard();
        if (!Allowed(action) || !CloudPackage.ValidName(name)) throw new InvalidDataException();
        using (var updates = new AdminProgress()) Launch(action, user, name, updates, report);
    }

    static void Launch(string action, WindowsUser user, string name, AdminProgress updates, Action<string> report) {
        var start = new ProcessStartInfo(Application.ExecutablePath,
                "--core " + action + " " + user.Binding() + " " + name + " " + updates.Id) {
            UseShellExecute = true, Verb = "runas", WorkingDirectory = Environment.SystemDirectory
        };
        CloudPackage.LocalFolder(Path.GetDirectoryName(Application.ExecutablePath));
        if (File.Exists(Application.ExecutablePath + ".config") ||
            (File.GetAttributes(Application.ExecutablePath) & FileAttributes.ReparsePoint) != 0)
            throw new SetupIssue("Hãy sử dụng tệp EXE gốc trong thư mục riêng trên ổ đĩa cục bộ.");
        try {
            using (var held = File.Open(Application.ExecutablePath, FileMode.Open, FileAccess.Read, FileShare.Read))
            using (var process = Process.Start(start)) {
                if (process == null) throw new IOException();
                updates.Observe(process, report);
                RequireSuccess(process.ExitCode);
            }
        } catch (System.ComponentModel.Win32Exception e) {
            if (e.NativeErrorCode != 1223) throw;
            RequireSuccess(1223);
        }
    }

    internal static void RequireSuccess(int code) {
        if (code == 1223) throw new SetupIssue("Đã hủy bước quản trị. Chưa thay đổi dịch vụ. Có thể thử lại.");
        if (code != 0) throw new SetupIssue("Bước quản trị chưa hoàn tất. " +
            "Giữ nguyên tệp đã tạo và xem thông báo trong cửa sổ quản trị.");
    }

    static void ArchiveRemovedCore(string name) {
        PrivateDirectory(Root);
        string parent = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
        string source = Path.GetFullPath(Root);
        string destination = Path.GetFullPath(Path.Combine(parent,
            CloudPackage.Product + "-Removed-" + name.Substring(CloudPackage.ServicePrefix.Length)));
        if (source != Path.Combine(parent, CloudPackage.Product) || Path.GetDirectoryName(destination) != parent ||
            Directory.Exists(destination) || File.Exists(destination)) throw new IOException();
        // Keep the protected vault intact. Never reuse an old identity on reinstall.
        Directory.Move(source, destination);
    }

    static void PrivateDirectory(string path) {
        CloudPackage.LocalFolder(path);
        var acl = Directory.GetAccessControl(path);
        string owner = acl.GetOwner(typeof(SecurityIdentifier)).Value;
        if (!acl.AreAccessRulesProtected || (owner != "S-1-5-32-544" && owner != "S-1-5-18"))
            throw new UnauthorizedAccessException();
        bool system = false, admins = false;
        foreach (FileSystemAccessRule rule in acl.GetAccessRules(true, true, typeof(SecurityIdentifier))) {
            if (rule.AccessControlType != AccessControlType.Allow ||
                (rule.FileSystemRights & FileSystemRights.FullControl) != FileSystemRights.FullControl ||
                rule.InheritanceFlags != (InheritanceFlags.ContainerInherit | InheritanceFlags.ObjectInherit) ||
                rule.PropagationFlags != PropagationFlags.None) throw new UnauthorizedAccessException();
            if (rule.IdentityReference.Value == "S-1-5-18") system = true;
            else if (rule.IdentityReference.Value == "S-1-5-32-544") admins = true;
            else throw new UnauthorizedAccessException();
        }
        if (!system || !admins) throw new UnauthorizedAccessException();
    }

    static void NewPrivate(string path) {
        CloudPackage.LocalFolder(Path.GetDirectoryName(path));
        if (Directory.Exists(path) || File.Exists(path)) throw new IOException();
        var acl = new DirectorySecurity();
        acl.SetSecurityDescriptorSddlForm(PrivateAcl);
        Directory.CreateDirectory(path, acl);
        PrivateDirectory(path);
    }

    static void WriteProtected(string folder, string name, string file) {
        PrivateDirectory(folder);
        CloudPackage.Write(folder, name, file);
        string path = Path.Combine(folder, file);
        var security = File.GetAccessControl(path);
        security.SetOwner(new SecurityIdentifier(WellKnownSidType.BuiltinAdministratorsSid, null));
        File.SetAccessControl(path, security);
    }

    static void Prepare() {
        string delivery = Path.Combine(Root, "Delivery");
        string config = Path.Combine(Root, "Config");
        string certs = Path.Combine(config, "public");
        foreach (var folder in new [] {Root, Stage, delivery, config, certs}) NewPrivate(folder);
        WriteProtected(delivery, "runtime.zip", RuntimePack.Name);
        WriteProtected(delivery, "pair.zip", "OpenGuard-Kids-Core-UI-Lab.zip");
        WriteProtected(delivery, "SHA256SUMS", "SHA256SUMS");
        WriteProtected(certs, "ca.pem", "ca.pem");
        WriteProtected(certs, "server.pem", "server.pem");
        WriteProtected(Stage, "core.pyz", "core.pyz");
        RuntimePack.Prepare(Path.Combine(Stage, "python"));
    }

    internal static string RemovalName(string marker, string[] services) {
        var names = services.Where(CloudPackage.ValidName).ToArray();
        if (!CloudPackage.ValidName(marker) || names.Length > 1)
            throw new SetupIssue("Không xác định được duy nhất một dịch vụ OpenGuard Kids. Đã dừng gỡ.");
        return names.Length == 0 ? marker : names[0];
    }

    static void RemoveService(WindowsUser user, string marker) {
        var services = ServiceController.GetServices();
        string name;
        try { name = RemovalName(marker, services.Select(s => s.ServiceName).ToArray()); }
        finally { foreach (var service in services) service.Dispose(); }
        if (MissingCore(name)) return;
        PrivateDirectory(Root);
        PrivateDirectory(Stage);
        // Run the verified remover from this EXE. The protected configuration and
        // SCM command must still identify the installed service and signed-in user.
        string file = "remove-" + Guid.NewGuid().ToString("N") + ".pyz";
        WriteProtected(Stage, "core.pyz", file);
        string path = Path.Combine(Stage, file);
        try {
            Invoke("remove", user, name, "Chưa xác nhận gỡ dịch vụ. Giữ nguyên dữ liệu và kiểm tra tài khoản.", path);
        } finally { File.Delete(path); }
        ArchiveRemovedCore(name);
    }

    static void Invoke(string action, WindowsUser user, string name, string message, string remover = null) {
        PrivateDirectory(Root);
        PrivateDirectory(Stage);
        string script = remover ?? Runner;
        CloudPackage.CheckFile(script, "core.pyz");
        var current = new WindowsUser();
        current.RequireAdmin(user.Binding());
        string python = action == "prepare" ? Path.Combine(Stage, "python", "python.exe") :
            Path.Combine(Stage, "venv", "Scripts", "python.exe");
        CloudPackage.Python(python, Root, script,
            action + " " + current.Sid + " " + current.Session + " " + name, message);
    }

    static string Prompt(string action, WindowsUser user) {
        // SetupWindow requires installation consent or removal confirmation before UAC.
        if (action == "install" || action == "remove") return null;
        string verb = action == "start" ? "Khởi động dịch vụ OpenGuard Kids" :
                      "Dừng dịch vụ OpenGuard Kids";
        return verb + " cho phiên Windows của " + user.Account + "?\n\n" +
            "Máy chủ: " + BuildInfo.Host + "\n" +
            "Chỉ xác nhận nếu bạn có quyền quản lý máy tính này.\n\n" +
            "Dịch vụ chạy với quyền LocalSystem. Không thay DNS hoặc tường lửa. " +
            "Ghép nối cần mã một lần và xác nhận riêng. Gỡ dịch vụ vẫn giữ kho dữ liệu được bảo vệ.";
    }

    static bool MissingCore(string name) {
        if (Directory.Exists(Root) || File.Exists(Root)) return false;
        using (var service = new System.ServiceProcess.ServiceController(name)) {
            try { service.Refresh(); if ((int)service.Status <= 0) throw new IOException(); }
            catch (InvalidOperationException e) {
                var error = e.InnerException as System.ComponentModel.Win32Exception;
                if (error != null && error.NativeErrorCode == 1060) return true;
                throw;
            }
        }
        throw new SetupIssue("Dịch vụ vẫn tồn tại nhưng thiếu thư mục Core. Cần kiểm tra thủ công.");
    }

    static void Install(WindowsUser user, string name, string channel) {
        if (Directory.Exists(Root) || File.Exists(Root))
            throw new SetupIssue("Đã có thư mục dịch vụ. Nếu đã cài, mở Cài đặt nâng cao và chọn Khởi động dịch vụ. " +
                "Nếu lần cài trước bị gián đoạn, cần kiểm tra thư mục được bảo vệ.");
        AdminProgress.Send(channel, "extract");
        Prepare();
        AdminProgress.Send(channel, "environment");
        Invoke("prepare", user, name, "Chưa tạo được môi trường Core ngoại tuyến. Chưa đăng ký dịch vụ.");
        AdminProgress.Send(channel, "register");
        Invoke("register", user, name, "Chưa xác nhận đăng ký Core. Giữ nguyên thư mục để kiểm tra.");
    }

    internal static int Run(string[] args) {
        if (args.Length != 5 || !AdminProgress.Valid(args[4]) || args[0] != "--core" || !Allowed(args[1]) ||
            !CloudPackage.ValidName(args[3]) || !WindowsUser.Elevated()) return 2;
        WindowsUser.RequireClient();
        string action = args[1], name = args[3];
        var user = new WindowsUser();
        user.RequireAdmin(args[2]);
        string prompt = Prompt(action, user);
        if (prompt != null) {
            AdminProgress.Send(args[4], "confirm");
            if (MessageBox.Show(prompt, CloudPackage.Caption, MessageBoxButtons.YesNo,
                MessageBoxIcon.Question, MessageBoxDefaultButton.Button2) != DialogResult.Yes) return 1223;
        }
        AdminProgress.Send(args[4], "verify");
        CloudPackage.Check();
        if (action == "remove") {
            AdminProgress.Send(args[4], action);
            RemoveService(user, name);
            return 0;
        }
        if (action == "install" || action == "start") CloudPackage.CheckServer();
        if (action == "install") {
            Install(user, name, args[4]);
            action = "start";
        }
        AdminProgress.Send(args[4], action);
        Invoke(action, user, name, action == "start" ?
            "Chưa xác nhận Core đang chạy. Kiểm tra đúng phiên và bản cài trước khi chọn Khởi động dịch vụ." :
            "Chưa xác nhận dừng hoặc gỡ dịch vụ. Giữ nguyên dữ liệu và kiểm tra bản cài.");
        return 0;
    }
}
