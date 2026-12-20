using System;
using System.Drawing;
using System.Windows.Forms;
using System.Linq;
using System.Collections.Generic;

// Compile with SetupWindow.cs alone. No service, account lookup, network or disk installation.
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
class SetupIssue : Exception {}
class UserActions {
    internal static int state;
    public UserActions(WindowsUser user, Action<string> progress) {}
    public bool Exists { get { return state > 0; } }
    public bool Installed { get { return state == 2; } }
    public string Run(string action) { throw new Exception(); }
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
            copy.Contains("đồng ý") && copy.Contains("tường lửa");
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
        string primary = i == 2 ? "Mở ứng dụng" : i == 1 ? "Tiếp tục cài đặt" : "Cài đặt ngay";
        var next = Find(w, primary);
        var more = Find(w, "Cài đặt nâng cao");
        if (next == null || more == null || Find(w, "Gỡ cài đặt") != null) return 1;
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

    [STAThread]
    static int Main(string[] args) {
        Application.EnableVisualStyles();
        for (int i = 0; i <= 2; i++) {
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
