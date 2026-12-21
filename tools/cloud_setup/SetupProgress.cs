using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Security.AccessControl;
using System.Security.Principal;
using System.Threading;

internal sealed class SetupProgress {
    static readonly Dictionary<string,string> Labels = new Dictionary<string,string> {
        {"package", "Kiểm tra bộ cài"},
        {"target", "Xác định dịch vụ OpenGuard Kids"},
        {"server", "Kiểm tra kết nối và chứng chỉ máy chủ"},
        {"files", "Chuẩn bị tệp cho tài khoản Windows"},
        {"view", "Cài đặt và kiểm tra giao diện"},
        {"check", "Kiểm tra bản cài hiện tại"},
        {"uac", "Chờ Windows cấp quyền quản trị"},
        {"confirm", "Chờ quản trị viên xác nhận trong OpenGuard Kids"},
        {"verify", "Xác minh gói dịch vụ"},
        {"extract", "Giải nén thành phần dịch vụ"},
        {"environment", "Cài đặt môi trường hoạt động"},
        {"register", "Đăng ký dịch vụ Windows"},
        {"start", "Khởi động dịch vụ"},
        {"open", "Hoàn tất và mở ứng dụng"},
        {"stop", "Dừng dịch vụ"},
        {"remove", "Gỡ đăng ký dịch vụ"},
        {"cleanup", "Gỡ các tệp giao diện"}
    };

    readonly string[] plan;
    int completed;
    internal int Count { get { return plan.Length; } }
    internal int Completed { get { return completed; } }
    internal int Percent { get { return completed * 100 / Count; } }
    internal string Current { get { return completed == Count ? "Hoàn tất" : Labels[plan[completed]]; } }
    internal string Key { get { return completed == Count ? "" : plan[completed]; } }

    internal SetupProgress(string action) {
        string sequence;
        switch (action) {
            case "install": sequence = "package server files view uac verify extract environment register start open"; break;
            case "update": sequence = "package server files view uac verify stop extract environment start open"; break;
            case "start": sequence = "package server check uac confirm verify start open"; break;
            case "stop": sequence = "package check uac confirm verify stop"; break;
            case "remove": sequence = "target uac remove cleanup"; break;
            case "open": sequence = "package check open"; break;
            case "server": sequence = "package server"; break;
            default: throw new ArgumentException("Unknown operation");
        }
        plan = sequence.Split(' ');
    }

    internal void Enter(string key) {
        // A later stage starts only after the preceding work has returned.
        int next = Array.IndexOf(plan, key);
        if (next > completed) completed = next;
    }

    internal string Recent() {
        var lines = new List<string>();
        for (int i = Math.Max(0, completed - 3); i < completed; i++)
            lines.Add("✓   " + CompletedLabel(plan[i]));
        return string.Join(Environment.NewLine, lines);
    }

    static string CompletedLabel(string key) {
        if (key == "uac") return "Windows đã cấp quyền quản trị";
        if (key == "confirm") return "Quản trị viên đã xác nhận";
        return Labels[key];
    }

    internal void Succeeded() { completed = Count; }

    internal static string Duration(TimeSpan value) {
        return ((int)value.TotalMinutes).ToString("00") + ":" + value.Seconds.ToString("00");
    }
}

// One-way, fixed stage notifications only. No paths, commands or success result
// are exchanged. The elevated child's exit code remains authoritative.
internal sealed class AdminProgress : IDisposable {
    static readonly string[] Keys = { "confirm", "verify", "stop", "extract", "environment", "register", "start", "remove" };
    readonly EventWaitHandle[] signals = new EventWaitHandle[Keys.Length];
    internal readonly string Id = Guid.NewGuid().ToString("N");

    static string Name(string id, int index) { return @"Local\OGK.Setup." + id + "." + index; }

    internal AdminProgress() {
        var acl = new EventWaitHandleSecurity();
        using (var me = WindowsIdentity.GetCurrent()) {
            acl.AddAccessRule(new EventWaitHandleAccessRule(me.User, EventWaitHandleRights.FullControl, AccessControlType.Allow));
        }
        var admins = new SecurityIdentifier(WellKnownSidType.BuiltinAdministratorsSid, null);
        acl.AddAccessRule(new EventWaitHandleAccessRule(admins, EventWaitHandleRights.Modify, AccessControlType.Allow));
        try {
            for (int i = 0; i < Keys.Length; i++) {
                bool created;
                signals[i] = new EventWaitHandle(false, EventResetMode.ManualReset, Name(Id, i), out created, acl);
                if (!created) throw new InvalidOperationException();
            }
        } catch { Dispose(); throw; }
    }

    internal static bool Valid(string id) {
        Guid parsed;
        return id != null && id.Length == 32 && Guid.TryParseExact(id, "N", out parsed);
    }

    internal static void Send(string id, string key) {
        int i = Array.IndexOf(Keys, key);
        if (!Valid(id) || i < 0) return;
        try {
            using (var signal = EventWaitHandle.OpenExisting(Name(id, i), EventWaitHandleRights.Modify))
                signal.Set();
        } catch (WaitHandleCannotBeOpenedException) { }
          catch (UnauthorizedAccessException) { }
    }

    internal void Drain(Action<string> report) {
        for (int i = 0; i < signals.Length; i++) {
            if (signals[i] == null || !signals[i].WaitOne(0)) continue;
            signals[i].Dispose();
            signals[i] = null;
            report(Keys[i]);
        }
    }

    internal void Observe(Process process, Action<string> report) {
        while (!process.WaitForExit(150)) Drain(report);
        Drain(report);
    }

    public void Dispose() {
        foreach (var signal in signals) if (signal != null) signal.Dispose();
    }
}
