using System;
using System.Collections.Generic;
using System.Linq;
using System.Diagnostics;
using System.IO;
using System.Management.Automation;
using System.Management.Automation.Runspaces;
using System.Net;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.ServiceProcess;
using System.Threading;
using System.Windows.Forms;

internal class SetupIssue : Exception { public SetupIssue(string message) : base(message) {} }
internal static class CloudPackage {
    internal static string Hash(Stream stream) {
        using (var hash = SHA256.Create()) return BitConverter.ToString(hash.ComputeHash(stream)).Replace("-","");
    }
}

internal static class DnsTrial {
    static int stage = 10;
    static bool Current() {
        for (int i = 0; i < 2; ++i) {
            try { return Bound(); }
            catch (SocketException) { if (i > 0) return false; }
        }
        return false;
    }

    static bool Bound() {
        var rows = ServiceController.GetServices().Where(s=>s.ServiceName.StartsWith("OpenGuardKidsLab-")).ToArray();
        if (rows.Length!=1 || rows[0].Status!=ServiceControllerStatus.Running) return false;
        using (var socket = new UdpClient()) {
            socket.Client.ReceiveTimeout = 3000;
            socket.Connect(IPAddress.Loopback, 53);
            var q = new byte[] {0,0,1,0,0,1,0,0,0,0,0,0,3,119,119,119,7,121,111,117,116,117,98,101,3,99,111,109,0,0,1,0,1};
            var id = Guid.NewGuid().ToByteArray();
            q[0]=id[0]; q[1]=id[1];
            socket.Send(q,q.Length);
            IPEndPoint peer = null;
            var r=socket.Receive(ref peer);
            return r.Length>=q.Length && r[0]==q[0] && r[1]==q[1] && (r[2]&128)!=0
                && (r[3]&15)==5 && q.Skip(12).SequenceEqual(r.Skip(12).Take(q.Length-12));
        }
    }

    static int Watch(Guid id, int parent) {
        if (!WindowsUser.Elevated()) return 9;
        var clock = Stopwatch.StartNew();
        using (var commands = new DnsCommands(id))
        using (var owner = Process.GetProcessById(parent)) {
            if (owner.MainModule.FileName != Application.ExecutablePath) return 8;
            while (!owner.WaitForExit(500) && clock.Elapsed.TotalSeconds < 65) {}
            for (int i=0; i<3; i++) {
                try { commands.Restore(); return 0; }
                catch { Thread.Sleep(900); }
            }
            return 7;
        }
    }

    static int Trial(WindowsUser user) {
        Guid id = Guid.NewGuid();
        using (var commands = new DnsCommands(id)) {
            if (!commands.Empty() || !Bound()) return 4;
            var start = new ProcessStartInfo(Application.ExecutablePath,
                "watch " + id.ToString("N") + " " + Process.GetCurrentProcess().Id);
            start.UseShellExecute = false;
            start.CreateNoWindow = true;
            start.WindowStyle = ProcessWindowStyle.Hidden;
            var clock = Stopwatch.StartNew();
            using (var watch = Process.Start(start)) {
                if (watch.WaitForExit(4000) || !Bound()) return 5;
                try {
                    stage = 20;
                    commands.Apply();
                    stage = 21;
                    while (clock.Elapsed.TotalSeconds < 48 && !watch.HasExited && Current()
                           && new WindowsUser().Sid == user.Sid) Thread.Sleep(800);
                } finally { commands.Restore(); }
            }
        }
        return 0;
    }

    [STAThread]
    static int Main(string[] args) {
        try {
            WindowsUser.RequireClient();
            var user = new WindowsUser();
            if (args.Length == 3 && args[0]=="watch") return Watch(Guid.ParseExact(args[1],"N"), int.Parse(args[2]));
            if (args.Length == 1 && args[0]=="check") {
                user.RequireStandard();
                using (var cmd = new DnsCommands(Guid.NewGuid())) return cmd.Empty() && Bound() ? 0 : 4;
            }
            if (args.Length == 0) {
                user.RequireStandard();
                if (!Bound()) return 4;
                var info = new ProcessStartInfo(Application.ExecutablePath, user.Binding());
                info.UseShellExecute = true; info.Verb = "runas";
                using (var child = Process.Start(info)) {
                    child.WaitForExit();
                    return child.ExitCode;
                }
            }
            if (args.Length != 1) return 5;
            user.RequireAdmin(args[0]);
            return Trial(user);
        } catch (Exception e) {
            Console.Error.WriteLine(e.GetType().Name);
            return stage;
        }
    }
}
