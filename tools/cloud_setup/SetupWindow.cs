using System;
using System.ComponentModel;
using System.Drawing;
using System.IO;
using System.Net;
using System.Windows.Forms;

internal sealed class SetupWindow : Form {
    readonly CheckBox consent = new CheckBox();
    readonly Label status = new Label();
    readonly ProgressBar progress = new ProgressBar();
    readonly FlowLayoutPanel service = new FlowLayoutPanel();
    readonly FlowLayoutPanel actions = new FlowLayoutPanel();
    readonly BackgroundWorker worker = new BackgroundWorker();
    readonly Color ink = Color.FromArgb(24, 43, 68);
    readonly Color blue = Color.FromArgb(23, 89, 183);
    readonly UserActions setup;
    Button install, open, start, stop, remove;

    internal SetupWindow(WindowsUser user) {
        Text = "OpenGuard Kids";
        ShowIcon = false;
        Font = new Font("Segoe UI", 10);
        AutoScaleMode = AutoScaleMode.Font;
        StartPosition = FormStartPosition.CenterScreen;
        ClientSize = new Size(720, 565);
        MinimumSize = new Size(640, 500);
        BackColor = Color.FromArgb(244, 247, 250);
        ForeColor = ink;
        MaximizeBox = false;
        setup = new UserActions(user, text => worker.ReportProgress(0, text));
        var panel = new TableLayoutPanel {
            Dock = DockStyle.Fill, ColumnCount = 1, AutoScroll = true, Padding = new Padding(26, 18, 26, 16)
        };
        panel.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        Controls.Add(panel);
        Header(panel, user.Account);
        Actions();
        Intro(panel);

        panel.Controls.Add(actions);
        Feedback(panel);
        worker.WorkerReportsProgress = true;
        worker.DoWork += (s, e) => e.Result = setup.Run((string)e.Argument);
        worker.ProgressChanged += (s, e) => status.Text = (string)e.UserState;
        worker.RunWorkerCompleted += Finished;
        FormClosing += (s, e) => { if (worker.IsBusy) e.Cancel = true; };
        RefreshButtons();
    }

    Label Line(string text, float size, Color color, bool strong) {
        return new Label {
            Text = text, AutoSize = true, Dock = DockStyle.Top, ForeColor = color, UseMnemonic = false,
            Font = new Font("Segoe UI", size, strong ? FontStyle.Bold : FontStyle.Regular),
            Margin = new Padding(0, 0, 0, 9)
        };
    }

    readonly Label heading = new Label(), hint = new Label();
    readonly Color muted = Color.FromArgb(73, 94, 118);

    TableLayoutPanel Card(TableLayoutPanel parent) {
        var card = new TableLayoutPanel {
            AutoSize = true, Dock = DockStyle.Top, ColumnCount = 1, BackColor = Color.White,
            Margin = new Padding(0, 0, 0, 12), Padding = new Padding(18, 14, 18, 7)
        };
        card.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        parent.Controls.Add(card);
        return card;
    }

    void Header(TableLayoutPanel panel, string account) {
        var brand = Line("OpenGuard Kids", 12, blue, true);
        brand.Padding = new Padding(32, 0, 0, 0);
        brand.Paint += (s, e) => {
            var g = e.Graphics;
            g.SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.AntiAlias;
            float scale = brand.Height / 24f;
            g.ScaleTransform(scale, scale);
            using (var brush = new SolidBrush(blue))
                g.FillPolygon(brush, new [] {new Point(1,4), new Point(11,0), new Point(21,4),
                    new Point(20,15), new Point(16,20), new Point(11,23), new Point(6,20), new Point(2,15)});
            using (var pen = new Pen(Color.White, 2))
                g.DrawLines(pen, new [] {new Point(6,11), new Point(10,15), new Point(16,8)});
        };
        panel.Controls.Add(brand);
        heading.Font = new Font("Segoe UI", 19, FontStyle.Bold);
        heading.AutoSize = true;
        heading.Margin = new Padding(0, 0, 0, 14);
        panel.Controls.Add(heading);
        var info = Card(panel);
        info.ColumnCount = 2;
        info.ColumnStyles.Clear();
        info.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        info.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        info.Controls.Add(Line("Tài khoản Windows     ", 10, muted, false));
        info.Controls.Add(Line(account, 10, ink, true));
        info.Controls.Add(Line("Máy chủ", 10, muted, false));
        info.Controls.Add(Line(BuildInfo.Host, 10, ink, false));
    }

    void Intro(TableLayoutPanel panel) {
        var card = Card(panel);
        hint.AutoSize = true;
        hint.Dock = DockStyle.Top;
        hint.Margin = new Padding(0, 0, 0, 12);
        card.Controls.Add(hint);
        card.Controls.Add(Line("Bản thử nghiệm  •  Chỉ dành cho người lớn dùng dữ liệu mẫu", 10, blue, true));
        card.Controls.Add(Line("Sau khi ghép nối, OpenGuard Kids có thể ghi tên ứng dụng, thời lượng và tên miền " +
            "thử nghiệm. Phần mềm không tự thay đổi DNS hoặc tường lửa.", 10, muted, false));
        consent.AutoSize = true;
        consent.Dock = DockStyle.Top;
        consent.Margin = new Padding(0, 4, 0, 10);
        consent.CheckedChanged += (s, e) => RefreshButtons();
        card.Controls.Add(consent);
        card.Controls.Add(service);
    }
    Button Add(FlowLayoutPanel row, string label, string action, bool primary) {
        var button = new Button {
            Text = label, AutoSize = true, FlatStyle = FlatStyle.Flat, TabStop = true,
            ForeColor = primary ? Color.White : ink, BackColor = primary ? blue : Color.White,
            Margin = new Padding(0, 0, 7, 8), Padding = new Padding(7, 4, 7, 4), Cursor = Cursors.Hand
        };
        button.FlatAppearance.BorderColor = primary ? blue : Color.FromArgb(186, 206, 205);
        button.Click += (s, e) => Begin(action);
        row.Controls.Add(button);
        return button;
    }

    void Actions() {
        actions.AutoSize = true;
        actions.Dock = DockStyle.Top;
        actions.Margin = new Padding(0, 0, 0, 6);
        install = Add(actions, "Cài đặt", "install", true);
        open = Add(actions, "Mở lại Trạng thái", "open", false);
        Add(actions, "Kiểm tra máy chủ", "server", false);
        service.AutoSize = true;
        service.Dock = DockStyle.Top;
        service.Margin = new Padding(0, 6, 0, 0);
        start = Add(service, "Khởi động Core", "start", false);
        stop = Add(service, "Dừng Core", "stop", false);
        remove = Add(service, "Gỡ cài đặt", "remove", false);
        remove.ForeColor = Color.FromArgb(173, 46, 47);

    }

    void Feedback(TableLayoutPanel panel) {
        progress.Visible = false;
        progress.Height = 5;
        progress.Dock = DockStyle.Top;
        progress.Margin = new Padding(0, 3, 0, 9);
        panel.Controls.Add(progress);
        status.AutoSize = true;
        status.Dock = DockStyle.Top;
        status.UseMnemonic = false;
        status.ForeColor = muted;
        status.Text = setup.Installed ? "Nếu Core đang chạy, chọn Mở lại Trạng thái để kiểm tra kết nối." :
            "Chỉ nhập mật khẩu quản trị trong hộp thoại của Windows.";
        status.Margin = Padding.Empty;
        panel.Controls.Add(status);
    }

    void RefreshButtons() {
        bool exists = setup.Exists;
        service.Visible = exists;
        install.Enabled = consent.Checked;
        open.Visible = start.Visible = stop.Visible = remove.Visible = exists;
        open.Enabled = stop.Enabled = remove.Enabled = exists;
        install.Text = exists ? "Tiếp tục cài" : "Cài đặt";
        bool installed = setup.Installed;
        heading.Text = installed ? "Quản lý máy tính của trẻ" :
            exists ? "Tiếp tục thiết lập máy tính" : "Thiết lập máy tính của trẻ";
        hint.Text = installed ?
            "Để ghép nối, hãy mở Trạng thái và nhập mã 8 ký tự do phụ huynh tạo trên web." :
            "Cài ứng dụng cho tài khoản này. Quản trị viên xác nhận qua Windows để cài và khởi động Core. Sau đó, nhập mã 8 ký tự của phụ huynh trong cửa sổ Trạng thái.";
        consent.Text = "Tôi đã thông báo, được phép thử trên máy này và đồng ý " +
            (installed ? "khởi động Core." : "cài, khởi động Core.");
        install.Visible = !installed;
        install.BackColor = install.Enabled ? blue : Color.FromArgb(219, 227, 238);
        open.ForeColor = installed ? Color.White : ink;
        open.BackColor = installed ? blue : Color.White;
        open.FlatAppearance.BorderColor = installed ? blue : Color.FromArgb(186, 206, 205);
        start.Enabled = exists && consent.Checked;
    }

    void Begin(string action) {
        if (worker.IsBusy || ((action == "install" || action == "start") && !consent.Checked)) return;
        if (action == "remove" && MessageBox.Show(
            "Đóng Trạng thái và Góc của em trước khi gỡ. Gỡ giao diện và đăng ký dịch vụ? " +
            "Kho dữ liệu Core được giữ lại. Thao tác này không xóa lịch sử hoặc thu hồi thiết bị trên máy chủ.",
            Text, MessageBoxButtons.YesNo, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button2) != DialogResult.Yes)
            return;
        actions.Enabled = service.Enabled = consent.Enabled = false;
        status.ForeColor = ink;
        progress.Visible = true;
        progress.Style = ProgressBarStyle.Marquee;
        worker.RunWorkerAsync(action);
    }

    void Finished(object sender, RunWorkerCompletedEventArgs e) {
        progress.Visible = false;
        progress.Style = ProgressBarStyle.Blocks;
        progress.Value = e.Error == null ? 100 : 0;
        status.ForeColor = e.Error == null ? blue : Color.FromArgb(160, 53, 26);
        status.Text = e.Error == null ? (string)e.Result : Explain(e.Error);
        actions.Enabled = service.Enabled = consent.Enabled = true;
        consent.Checked = false;
        RefreshButtons();
    }

    static string Explain(Exception e) {
        if (e is SetupIssue) return e.Message;
        if (e is UnauthorizedAccessException) return "Không đủ quyền hoặc không xác minh được phiên Windows. Đã dừng.";
        if (e is InvalidDataException) return "Gói hoặc bản cài không khớp. Kiểm tra SHA-256 và dùng đúng phiên bản.";
        return "Thao tác chưa hoàn tất. Kiểm tra dung lượng, quyền và các tệp đã có. Không ghi đè dữ liệu.";
    }

    [STAThread]
    static int Main(string[] args) {
        try {
            ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12;
            if (args.Length == 1 && (args[0] == "--check" || args[0] == "--check-server")) {
                CloudPackage.Check();
                if (args[0] == "--check-server") CloudPackage.CheckServer();
                return 0;
            }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            if (args.Length > 0) return CoreActions.Run(args);
            WindowsUser.RequireClient();
            var user = new WindowsUser();
            user.RequireStandard();
            Application.Run(new SetupWindow(user));
            return 0;
        } catch (Exception e) {
            if (args.Length == 0 || (args[0] == "--core" && WindowsUser.Elevated()))
                MessageBox.Show(Explain(e), CloudPackage.Caption, MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return 2;
        }
    }
}
