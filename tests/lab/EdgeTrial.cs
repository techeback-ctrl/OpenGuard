using System;
using System.Diagnostics;
using System.Linq;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.ServiceProcess;
using System.Windows.Forms;
using Microsoft.Win32;

internal class SetupIssue : Exception {
    public SetupIssue(string message) : base(message) {}
}

internal static class CloudPackage {
    internal static string Hash(Stream stream) {
        using (var hash = SHA256.Create()) return BitConverter.ToString(hash.ComputeHash(stream)).Replace("-","");
    }
}

internal static class EdgeTrial {
    static int stage = 10;
    static bool Restricted() {
        var services = ServiceController.GetServices().Where(s => s.ServiceName.StartsWith("OpenGuardKidsLab-")).ToArray();
        if (services.Length != 1 || services[0].Status != ServiceControllerStatus.Running) return false;
        using (var socket = new UdpClient()) {
            socket.Client.ReceiveTimeout = 1700;
            socket.Connect(IPAddress.Loopback, 53);
            var query = new byte[] {0,0,1,0,0,1,0,0,0,0,0,0,3,119,119,119,7,121,111,117,116,117,98,101,3,99,111,109,0,0,1,0,1};
            var id = Guid.NewGuid().ToByteArray();
            query[0] = id[0]; query[1] = id[1];
            socket.Send(query, query.Length);
            IPEndPoint peer = null;
            var reply = socket.Receive(ref peer);
            return reply.Length >= query.Length && reply[0] == id[0] && reply[1] == id[1]
                && (reply[2] & 128) != 0 && (reply[3] & 15) == 5
                && query.Skip(12).SequenceEqual(reply.Skip(12).Take(query.Length-12));
        }
    }

    static int Run(WindowsUser user) {
        stage = 20;
        const string path = @"Software\Policies\Microsoft";
        using (var machine = Registry.LocalMachine.OpenSubKey(path + @"\Edge"))
            if (machine != null) return 3;
        if (!Restricted()) return 4;
        stage = 21;
        using (var parent = Registry.Users.OpenSubKey(user.Sid + "\\" + path, true))
        using (var lease = new TrialLease(parent))
        using (var form = new Form())
        using (var timer = new Timer()) {
            form.Text = "OpenGuard Kids · Kiểm thử Edge";
            form.Width = 440; form.Height = 135;
            var stop = new Button { Text = "Dừng và khôi phục ngay", Dock = DockStyle.Bottom, Height = 35 };
            stop.Click += delegate { form.Close(); };
            var status = new Label { Text = "Kiểm thử Edge tối đa 100 giây. DNS Wi-Fi giữ nguyên.", Dock = DockStyle.Top };
            form.Controls.Add(stop); form.Controls.Add(status);
            var clock = Stopwatch.StartNew();
            stage = 22;
            lease.Apply();
            stage = 23;
            timer.Interval = 1000;
            timer.Tick += delegate {
                try {
                    if (clock.Elapsed.TotalSeconds >= 100 || !Restricted() || new WindowsUser().Sid != user.Sid)
                        form.Close();
                    else status.Text = "Tự khôi phục sau " + (100 - (int)clock.Elapsed.TotalSeconds) + " giây.";
                } catch { form.Close(); }
            };
            timer.Start();
            Application.Run(form);
        }
        return 0;
    }

    [STAThread]
    static int Main(string[] args) {
        try {
            WindowsUser.RequireClient();
            var user = new WindowsUser();
            if (args.Length == 1 && args[0] == "check") {
                user.RequireStandard();
                return Restricted() ? 0 : 4;
            }
            if (args.Length == 0) {
                user.RequireStandard();
                if (!Restricted()) return 4;
                var info = new ProcessStartInfo(Application.ExecutablePath, user.Binding());
                info.UseShellExecute = true; info.Verb = "runas";
                stage = 12;
                using (var child = Process.Start(info)) {
                    child.WaitForExit();
                    if (child.ExitCode != 0)
                        MessageBox.Show("Thử nghiệm đã dừng. Mã bước " + child.ExitCode, "OpenGuard Kids · Kiểm tra Edge");
                    return child.ExitCode;
                }
            }
            if (args.Length != 1) return 5;
            stage = 13;
            user.RequireAdmin(args[0]);
            return Run(user);
        } catch (UnauthorizedAccessException) { return 100 + stage; }
        catch (Exception) { return stage; }
    }
}
