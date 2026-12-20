using System;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.Principal;
using System.Text;

internal sealed class WindowsUser {
    internal readonly string Sid, Account;
    internal readonly int Session;

    [DllImport("wtsapi32.dll", EntryPoint="WTSQuerySessionInformationW", SetLastError=true)]
    static extern bool Query(IntPtr host, int session, int field, out IntPtr data, out int bytes);
    [DllImport("wtsapi32.dll", EntryPoint="WTSFreeMemory")]
    static extern void Free(IntPtr data);
    [DllImport("advapi32.dll", SetLastError=true)]
    static extern bool GetTokenInformation(IntPtr token, int type, out int value, int length, out int returned);
    [DllImport("ntdll.dll", CharSet=CharSet.Unicode, ExactSpelling=true)]
    static extern int RtlGetVersion(ref VersionInfo version);

    [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
    struct VersionInfo {
        public int Size, Major, Minor, Build, Platform;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst=128)] public string Info;
        public ushort ServiceMajor, ServiceMinor, Suite;
        public byte ProductType, Reserved;
    }

    internal static void RequireClient() {
        VersionInfo info = new VersionInfo();
        info.Size = Marshal.SizeOf(info);
        if (!Environment.Is64BitProcess || !Environment.UserInteractive || RtlGetVersion(ref info) != 0 ||
            info.Major != 10 || info.Build < 22000 || info.ProductType != 1 ||
            !String.Equals(Environment.GetEnvironmentVariable("PROCESSOR_ARCHITECTURE"),"AMD64",
                           StringComparison.OrdinalIgnoreCase))
            throw new SetupIssue("Chỉ cài trong phiên tương tác trên máy thử Windows 11 x64.");
    }

    static string SessionField(int session, int field) {
        IntPtr data;
        int bytes;
        if (!Query(IntPtr.Zero, session, field, out data, out bytes)) throw new UnauthorizedAccessException();
        try {
            if (data == IntPtr.Zero || bytes <= 2 || bytes > 1024) throw new UnauthorizedAccessException();
            return Marshal.PtrToStringUni(data);
        } finally { Free(data); }
    }

    // Resolve the signed-in session again after UAC. Never trust a supplied SID or username.
    internal WindowsUser() {
        Session = Process.GetCurrentProcess().SessionId;
        if (Session <= 0) throw new UnauthorizedAccessException();
        Account = SessionField(Session, 7) + "\\" + SessionField(Session, 5);
        var user = (SecurityIdentifier)new NTAccount(Account).Translate(typeof(SecurityIdentifier));
        if (!user.IsAccountSid()) throw new UnauthorizedAccessException();
        Sid = user.Value;
    }

    internal string Binding() {
        using (var bytes = new MemoryStream(Encoding.ASCII.GetBytes(Sid + "/" + Session)))
            return CloudPackage.Hash(bytes);
    }

    internal static bool Elevated() {
        using (WindowsIdentity me = WindowsIdentity.GetCurrent())
            return !me.IsSystem && new WindowsPrincipal(me).IsInRole(WindowsBuiltInRole.Administrator);
    }

    internal static bool StandardToken(int elevationType, bool admin, bool system, bool sameUser) {
        return elevationType == 1 && !admin && !system && sameUser;
    }

    internal void RequireStandard() {
        using (WindowsIdentity me = WindowsIdentity.GetCurrent()) {
            int kind, bytes;
            if (!GetTokenInformation(me.Token, 18, out kind, sizeof(int), out bytes) ||
                bytes != sizeof(int) || !StandardToken(kind, Elevated(), me.IsSystem, me.User.Value == Sid))
                throw new SetupIssue("Hãy đăng nhập tài khoản Windows Standard User của người thử rồi mở " +
                    "lại tệp này bằng nhấp đúp. Tài khoản thuộc nhóm Administrators không dùng được.");
        }
    }

    internal void RequireAdmin(string binding) {
        using (WindowsIdentity me = WindowsIdentity.GetCurrent()) {
            if (!Elevated() || me.User.Value == Sid || Binding() != binding)
                throw new SetupIssue("Sai phiên Windows hoặc tài khoản quản trị. Đã dừng thao tác.");
        }
    }
}
