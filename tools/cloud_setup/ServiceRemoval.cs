using System;
using System.ComponentModel;
using System.IO;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.ServiceProcess;
using System.Threading;
using Microsoft.Win32;

internal static class ServiceRemoval {
    [DllImport("advapi32.dll", CharSet=CharSet.Unicode, SetLastError=true)]
    static extern IntPtr OpenSCManager(string machine, string database, int access);
    [DllImport("advapi32.dll", CharSet=CharSet.Unicode, SetLastError=true)]
    static extern IntPtr OpenService(IntPtr manager, string name, int access);
    [DllImport("advapi32.dll", SetLastError=true)]
    static extern bool ControlService(IntPtr service, int control, [Out] int[] status);
    [DllImport("advapi32.dll", SetLastError=true)]
    static extern bool DeleteService(IntPtr service);
    [DllImport("advapi32.dll")]
    static extern bool CloseServiceHandle(IntPtr handle);

    internal static bool Owned(string name, string root) {
        if (!CloudPackage.ValidName(name)) return false;
        string core = Path.Combine(root, "Core");
        string expected = "\"" + Path.Combine(core, @"python\python.exe") +
            "\" -I -B -m agent.service.core_host --config \"" + Path.Combine(core, "core.json") + "\"";
        using (var key = Registry.LocalMachine.OpenSubKey(@"SYSTEM\CurrentControlSet\Services\" + name)) {
            return key != null && String.Equals(expected, key.GetValue("ImagePath") as string,
                StringComparison.OrdinalIgnoreCase) && (int)key.GetValue("Type", 0) == 16 &&
                String.Equals(key.GetValue("ObjectName") as string, "LocalSystem", StringComparison.OrdinalIgnoreCase);
        }
    }

    static IntPtr Open(IntPtr manager, string name, int rights) {
        var handle = OpenService(manager, name, rights);
        int error = Marshal.GetLastWin32Error();
        if (handle == IntPtr.Zero && error != 1060) throw new Win32Exception(error);
        return handle;
    }

    static void Stop(IntPtr manager, string name, string root, bool remove) {
        var handle = Open(manager, name, (remove ? 0x10000 : 0) | 0x20 | 4);
        if (handle == IntPtr.Zero && remove) return;
        if (handle == IntPtr.Zero) throw new IOException();
        try {
            if (!Owned(name, root)) throw new SetupIssue("Đường dẫn dịch vụ không thuộc bản cài OpenGuard Kids này.");
            using (var service = new ServiceController(name)) {
                if (service.Status != ServiceControllerStatus.Stopped &&
                    service.Status != ServiceControllerStatus.StopPending &&
                    !ControlService(handle, 1, new int[7])) {
                    int error = Marshal.GetLastWin32Error();
                    if (error != 1062) throw new Win32Exception(error);
                }
                service.WaitForStatus(ServiceControllerStatus.Stopped, TimeSpan.FromSeconds(45));
            }
            if (remove && !DeleteService(handle)) throw new Win32Exception(Marshal.GetLastWin32Error());
        } finally { CloseServiceHandle(handle); }
    }

    static void WaitAbsent(IntPtr manager, string name) {
        for (int attempt = 0; attempt < 50; attempt++) {
            try {
                var handle = Open(manager, name, 4);
                if (handle == IntPtr.Zero) return;
                CloseServiceHandle(handle);
            } catch (Win32Exception e) {
                if (e.NativeErrorCode != 1072) throw;
            }
            Thread.Sleep(100);
        }
        throw new SetupIssue("Windows đang chờ gỡ dịch vụ. Đóng cửa sổ Dịch vụ rồi thử lại.");
    }

    internal static string[] Installed(string root) {
        var found = new List<string>();
        using (var services = Registry.LocalMachine.OpenSubKey(@"SYSTEM\CurrentControlSet\Services")) {
            if (services == null) throw new IOException();
            foreach (string service in services.GetSubKeyNames()) {
                if (CloudPackage.ValidName(service) && Owned(service, root)) found.Add(service);
            }
        }
        return found.ToArray();
    }

    internal static string SelectTarget(string root, string marker, string sid, string[] installed) {
        if (installed.Length > 1)
            throw new SetupIssue("Có nhiều dịch vụ cùng trỏ tới thư mục Core. Chưa xóa tệp.");
        string configured = RemovalFiles.RegisteredName(root, sid);
        if (installed.Length == 1) {
            string live = installed[0];
            if (!CloudPackage.ValidName(live) || live != (configured ?? marker))
                throw new SetupIssue("Tên dịch vụ đang chạy khác cấu hình Core. Chưa gỡ dịch vụ.");
            return live;
        }
        if (configured != null) return configured;
        // An interrupted install may only have Installer/Delivery. Never infer
        // ownership of an unidentifiable credential vault from a UI marker.
        if (!Directory.Exists(Path.Combine(root, "Core")) && CloudPackage.ValidName(marker)) return marker;
        throw new SetupIssue("Thư mục Core không có cấu hình và Windows không còn đăng ký dịch vụ tương ứng.");
    }

    internal static void StopForUpdate(string name, string root) {
        IntPtr manager = OpenSCManager(null, null, 1);
        if (manager == IntPtr.Zero) throw new Win32Exception(Marshal.GetLastWin32Error());
        try { Stop(manager, name, root, false); }
        finally { CloseServiceHandle(manager); }
    }

    internal static void RestoreDns(string name) {
        var id = Guid.ParseExact(name.Substring(CloudPackage.ServicePrefix.Length), "N");
        using (var dns = new DnsCommands(id)) dns.Restore();
    }

    internal static void Remove(string name, string root, string sid) {
        if (!CloudPackage.ValidName(name) || root != Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles), CloudPackage.Product))
            throw new UnauthorizedAccessException();
        bool files = Directory.Exists(root);
        name = SelectTarget(root, name, sid, Installed(root));
        IntPtr manager = OpenSCManager(null, null, 1);
        if (manager == IntPtr.Zero) throw new Win32Exception(Marshal.GetLastWin32Error());
        try {
            Stop(manager, name, root, true);
            WaitAbsent(manager, name);
        } finally { CloseServiceHandle(manager); }
        if (Installed(root).Length != 0)
            throw new SetupIssue("Thư mục Core vẫn được một dịch vụ sử dụng. Chưa xóa tệp.");
        if (files) RestoreDns(name);
        if (files) RemovalFiles.Core(root);
    }
}
