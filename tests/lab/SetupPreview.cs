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
    [STAThread]
    static int Main(string[] args) {
        Application.EnableVisualStyles();
        for (int i = 2; i >= 0; i--) {
            UserActions.state = i;
            using (var w = new SetupWindow(new WindowsUser())) {
                w.StartPosition = FormStartPosition.Manual;
                w.Location = new Point(-5000, -5000);
                w.Show();
                var controls = Walk(w).Where(c => c.Visible).ToList();
                if (!ValidCopy(controls)) return 4;
                var buttons = controls.OfType<Button>().ToList();
                var gated = buttons.Where(b => !b.Enabled).ToList();
                using (var bmp = new Bitmap(w.Width,w.Height)) {
                    w.DrawToBitmap(bmp, new Rectangle(Point.Empty,w.Size));
                    bmp.Save(System.IO.Path.Combine(args[0], "setup"+i+".png"));
                }
                if (buttons.Count(b => b.ForeColor == Color.White) != 1 ||
                    controls.OfType<ProgressBar>().Any() || gated.Count != (i == 1 ? 2 : 1) ||
                    buttons.Count != (i == 0 ? 2 : i == 1 ? 6 : 5)) {
                    Console.WriteLine("FAIL state " + i);
                    return 1;
                }
                controls.OfType<CheckBox>().Single().Checked = true;
                if (gated.Any(b => !b.Enabled)) return 2;
                w.Width = w.MinimumSize.Width;
                w.PerformLayout();
                if (buttons.Any(b => b.Right > b.Parent.ClientSize.Width)) return 3;
                Console.WriteLine("PASS state " + i);
            }
        }
        return 0;
    }
}
