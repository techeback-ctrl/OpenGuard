using System;
using System.IO;
using System.ServiceProcess;

internal static partial class CoreActions {
    static void VerifyUpdateTarget(WindowsUser user, string name) {
        PrivateDirectory(Root);
        PrivateDirectory(Path.Combine(Root, "Core"));
        string[] services = ServiceRemoval.Installed(Root);
        if (services.Length != 1 || services[0] != name || RemovalFiles.RegisteredName(Root, user.Sid) != name)
            throw new SetupIssue("Không tìm thấy đúng dịch vụ của tài khoản này. Chưa cập nhật.");
    }

    static void ApplyUpdate(WindowsUser user, string name, string id) {
        AdminProgress.Send(id, "extract");
        PreparePayload();
        // Installer is rolled back with the program. Leave the vault binding intact.
        string trust = Path.Combine(Stage, "public");
        NewPrivate(trust);
        WriteProtected(trust, "ca.pem", "ca.pem");
        WriteProtected(trust, "server.pem", "server.pem");
        AdminProgress.Send(id, "environment");
        Invoke("prepare", user, name, "Chưa tạo được môi trường cập nhật.");
        Invoke("refresh", user, name, "Không xác minh được bản cập nhật, tài khoản hoặc phiên Windows.");
        VerifyUpdateTarget(user, name);
        AdminProgress.Send(id, "start");
        Invoke("start", user, name, "Chưa khởi động được dịch vụ sau cập nhật.");
    }

    static int Update(WindowsUser user, string name, string id) {
        VerifyUpdateTarget(user, name);
        using (var service = new ServiceController(name)) {
            bool running = service.Status == ServiceControllerStatus.Running;
            if (!running && service.Status != ServiceControllerStatus.Stopped)
                throw new SetupIssue("Dịch vụ đang chuyển trạng thái. Hãy thử lại sau.");
            AdminProgress.Send(id, "stop");
            ServiceRemoval.StopForUpdate(name, Root);
            try {
                ServiceRemoval.RestoreDns(name);
                UpdateFiles.Replace(Root, true, () => ApplyUpdate(user, name, id),
                    () => ServiceRemoval.StopForUpdate(name, Root));
            } catch {
                if (running && !Directory.Exists(Path.Combine(Root, "Update.previous"))) {
                    VerifyUpdateTarget(user, name);
                    service.Refresh();
                    if (service.Status == ServiceControllerStatus.Stopped) service.Start();
                    service.WaitForStatus(ServiceControllerStatus.Running, TimeSpan.FromSeconds(45));
                }
                throw;
            }
        }
        return 0;
    }
}
