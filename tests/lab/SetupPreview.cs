using System;
using System.Drawing;
using System.Windows.Forms;
using System.Linq;
using System.Collections.Generic;

// Compile with SetupWindow.cs and SetupProgress.cs. No service, account lookup, network or disk installation.
class WindowsUser {
    public string Account = @"FAMILY-PC\Minh";
    public static void RequireClient() {}
    public static bool Elevated() { return false; }
    public void RequireStandard() {}
}
class BuildInfo { public const string Host = "openguard-server-openguard-lab.up.railway.app"; }
class CloudPackage {
    public const string Caption = "OpenGuard Kids";
    public static void Check() {}
    public static void CheckServer() {}
}
class CoreActions { public static int Run(string[] args) { throw new Exception(); } }
class SetupIssue : Exception {
    public SetupIssue() {}
    public SetupIssue(string message) : base(message) {}
}
class UserActions {
    internal static int state;
    readonly Action<string> report;
    public static bool fail, decline;
    public static readonly System.Threading.ManualResetEvent resume = new System.Threading.ManualResetEvent(false);
    public UserActions(WindowsUser user, Action<string> progress) { report = progress; }
    public bool Exists { get { return state > 0; } }
    public bool Installed { get { return state == 2; } }
    public bool NeedsUpdate { get { return state == 3; } }
    public string Run(string action) {
        foreach (string key in "package server files view uac".Split(' ')) report(key);
        if (decline) throw new SetupIssue();
        foreach (string key in "confirm verify extract environment".Split(' ')) report(key);
        if (!resume.WaitOne(10000) || fail) throw new SetupIssue();
        foreach (string key in "register start open".Split(' ')) report(key);
        return "Đã mở ứng dụng.";
    }
}
class SetupPreview {
    static IEnumerable<Control> Walk(Control c) {
        yield return c;
        foreach (Control child in c.Controls)
            foreach (var item in Walk(child)) yield return item;
    }
    static bool ValidCopy(List<Control> controls) {
        string copy = string.Join(" ", controls.Select(c => c.Text));
        return !copy.Contains("thử") && !copy.Contains("Railway Lab") &&
            !copy.Contains("người lớn") && !copy.Contains("giả lập") &&
            copy.Contains("Sau khi ghép nối") && copy.Contains("tên ứng dụng") &&
            copy.Contains("thời lượng sử dụng") && copy.Contains("tên miền") &&
            copy.Contains("đồng ý") && copy.Contains("DNS");
    }
    static Button Find(Form w, string label) {
        return Walk(w).OfType<Button>().SingleOrDefault(b => b.Visible && b.Text == label);
    }

    static void Capture(Form w, string file) {
        using (var bmp = new Bitmap(w.Width, w.Height)) {
            w.DrawToBitmap(bmp, new Rectangle(Point.Empty, w.Size));
            bmp.Save(file);
        }
    }

    static int Check(SetupWindow w, int i, string folder) {
        string primary = i == 3 ? "Cập nhật" : i == 2 ? "Mở ứng dụng" : i == 1 ? "Tiếp tục cài đặt" : "Cài đặt ngay";
        var next = Find(w, primary);
        var more = Find(w, "Cài đặt nâng cao");
        if (next == null || more == null || (Find(w, "Gỡ cài đặt") != null) != (i != 0)) return 1;
        var controls = Walk(w).Where(c => c.Visible).ToList();
        if (controls.OfType<ProgressBar>().Any() || Find(w, "Hủy") == null) return 2;
        if (i != 2) {
            if (!ValidCopy(controls) || next.Enabled) return 3;
            controls.OfType<CheckBox>().Single().Checked = true;
        }
        if (!next.Enabled) return 4;
        Capture(w, folder + "/setup" + i + ".png");
        more.PerformClick();
        if (Find(w, "Kiểm tra kết nối") == null || next.Visible) return 5;
        if (i != 0) {
            var start = Find(w, "Khởi động dịch vụ");
            if (start == null || start.Enabled || Find(w, "Dừng dịch vụ") == null ||
                Find(w, "Gỡ cài đặt") == null) return 6;
            Walk(w).OfType<CheckBox>().Single(c => c.Visible).Checked = true;
            if (!start.Enabled) return 7;
        }
        Capture(w, folder + "/advanced" + i + ".png");
        Find(w, "Quay lại").PerformClick();
        if (!next.Visible || next.Enabled != (i == 2)) return 8;
        w.Width = w.MinimumSize.Width;
        w.PerformLayout();
        return Walk(w).OfType<Button>().Any(b => b.Visible && b.Right > b.Parent.ClientSize.Width) ? 9 : 0;
    }

    static string Copy(Form f) {
        return string.Join(" ", Walk(f).OfType<Label>().Where(c => c.Visible).Select(c => c.Text));
    }

    static void Pump(int ms) {
        var clock = System.Diagnostics.Stopwatch.StartNew();
        do { Application.DoEvents(); System.Threading.Thread.Sleep(10); } while (clock.ElapsedMilliseconds < ms);
    }

    static int TestProgress(string folder, bool error) {
        UserActions.state = 0;
        UserActions.fail = error;
        UserActions.resume.Reset();
        using (var w = new SetupWindow(new WindowsUser())) {
            w.StartPosition = FormStartPosition.Manual;
            w.Location = new Point(-5000, -5000);
            w.Show();
            Walk(w).OfType<CheckBox>().Single().Checked = true;
            Find(w, "Cài đặt ngay").PerformClick();
            Pump(1500);
            var bar = Walk(w).OfType<ProgressBar>().Single();
            Capture(w, folder + "/progress.png");
            string copy = Copy(w);
            UserActions.resume.Set();
            if (!bar.Visible || bar.Style == ProgressBarStyle.Marquee || bar.Value != 63 ||
                !copy.Contains("63%") || !copy.Contains("00:01") || !copy.Contains("môi trường")) return 10;
            Pump(350);
            if (error) {
                if (Copy(w).Contains("100%") || !Copy(w).Contains("63%") || !w.Visible) return 11;
            } else if (!Copy(w).Contains("100%") || bar.Value != 100) return 12;
            Console.WriteLine("Progress OK, error = " + error);
            return 0;
        }
    }

    static int TestDecline() {
        UserActions.state = 0;
        UserActions.decline = true;
        using (var w = new SetupWindow(new WindowsUser())) {
            w.StartPosition = FormStartPosition.Manual;
            w.Location = new Point(-5000, -5000);
            w.Show();
            var consent = Walk(w).OfType<CheckBox>().Single();
            consent.Checked = true;
            Find(w, "Cài đặt ngay").PerformClick();
            Pump(400);
            UserActions.decline = false;
            return Copy(w).Contains("36%") && !consent.Checked && !Find(w,"Cài đặt ngay").Enabled ? 0 : 13;
        }
    }

    [STAThread]
    static int Main(string[] args) {
        Application.EnableVisualStyles();
        if (TestDecline() != 0) return 13;
        Console.WriteLine("Stopped at UAC, consent reset OK");
        foreach (bool error in new [] {true, false}) {
            int rc = TestProgress(args[0], error);
            if (rc != 0) { Console.WriteLine("FAIL " + rc); return rc; }
        }
        for (int i = 0; i <= 3; i++) {
            UserActions.state = i;
            using (var w = new SetupWindow(new WindowsUser())) {
                w.StartPosition = FormStartPosition.Manual;
                w.Location = new Point(-5000, -5000);
                w.Show();
                int result = Check(w, i, args[0]);
                Console.WriteLine("State {0}, result {1}", i, result);
                if (result != 0) return result;
            }
        }
        return 0;
    }
}
