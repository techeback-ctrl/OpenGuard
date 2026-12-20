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
    readonly FlowLayoutPanel actions = new FlowLayoutPanel();
    readonly BackgroundWorker worker = new BackgroundWorker();
    readonly Color ink = Color.FromArgb(22, 51, 59);
    readonly Color teal = Color.FromArgb(0, 103, 89);
    readonly UserActions setup;
    Button install, open, start, stop, remove;

    internal SetupWindow(WindowsUser user) {
        Text = CloudPackage.Caption;
        Font = new Font("Segoe UI", 10);
        AutoScaleMode = AutoScaleMode.Font;
        StartPosition = FormStartPosition.CenterScreen;
        ClientSize = new Size(650, 485);
        MinimumSize = new Size(600, 504);
        BackColor = Color.White;
        ForeColor = ink;
        MaximizeBox = false;
        setup = new UserActions(user, text => worker.ReportProgress(0, text));
        var panel = new TableLayoutPanel {
            Dock = DockStyle.Fill, ColumnCount = 1, AutoScroll = true, Padding = new Padding(26, 18, 26, 16)
        };
        panel.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        Controls.Add(panel);
        Intro(panel, user.Account);
        Actions(panel);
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

    void Intro(TableLayoutPanel panel, string account) {
        panel.Controls.Add(Line("OPENGUARD KIDS     /     WINDOWS 11    •    LAB", 9, teal, true));
        panel.Controls.Add(Line("Thiết lập máy tính của trẻ", 19, ink, true));
        panel.Controls.Add(Line("Tài khoản Windows    " + account + "\nMáy chủ    " + BuildInfo.Host, 10, ink, true));
        panel.Controls.Add(Line("1.  Cài giao diện cho tài khoản này. Quản trị viên xác nhận qua UAC để cài " +
            "và khởi động Core.\n2.  Phụ huynh tạo mã trên website. Nhập mã tại cửa sổ Trạng thái để ghép nối.", 10, ink, false));
        panel.Controls.Add(Line("Chỉ thử với người lớn và dữ liệu mẫu. Sau khi ghép, hệ thống có thể ghi tên ứng dụng, " +
            "thời lượng và tên miền thử nghiệm. Không tự thay đổi DNS hoặc tường lửa.", 9, ink, false));
        consent.Text = "Tôi đã thông báo, được phép thử trên máy này và đồng ý cài, khởi động Core.";
        consent.AutoSize = true;
        consent.Dock = DockStyle.Top;
        consent.Margin = new Padding(0, 6, 0, 12);
        consent.CheckedChanged += (s, e) => RefreshButtons();
        panel.Controls.Add(consent);
    }

    Button Add(string label, string action, bool primary) {
        var button = new Button {
            Text = label, AutoSize = true, FlatStyle = FlatStyle.Flat, TabStop = true,
            ForeColor = primary ? Color.White : ink, BackColor = primary ? teal : Color.White,
            Margin = new Padding(0, 0, 7, 8), Padding = new Padding(7, 4, 7, 4), Cursor = Cursors.Hand
        };
        button.FlatAppearance.BorderColor = primary ? teal : Color.FromArgb(186, 206, 205);
        button.Click += (s, e) => Begin(action);
        actions.Controls.Add(button);
        return button;
    }

    void Actions(TableLayoutPanel panel) {
        actions.AutoSize = true;
        actions.Dock = DockStyle.Top;
        actions.Margin = Padding.Empty;
        install = Add("Cài đặt", "install", true);
        open = Add("Mở lại", "open", false);
        Add("Kiểm tra máy chủ", "server", false);
        actions.SetFlowBreak(actions.Controls[actions.Controls.Count - 1], true);
        start = Add("Khởi động Core", "start", false);
        stop = Add("Dừng Core", "stop", false);
        remove = Add("Gỡ cài đặt", "remove", false);
        panel.Controls.Add(actions);
    }

    void Feedback(TableLayoutPanel panel) {
        progress.Height = 5;
        progress.Dock = DockStyle.Top;
        progress.Margin = new Padding(0, 3, 0, 9);
        panel.Controls.Add(progress);
        status.AutoSize = true;
        status.Dock = DockStyle.Top;
        status.UseMnemonic = false;
        status.Text = setup.Exists ? "Đã có thư mục cài đặt. Chọn Mở lại nếu Core đang chạy." :
            "Hãy xác nhận sự đồng ý trước khi cài. Chỉ nhập mật khẩu quản trị trong hộp thoại Windows.";
        status.Margin = Padding.Empty;
        panel.Controls.Add(status);
    }

    void RefreshButtons() {
        bool exists = setup.Exists;
        install.Enabled = consent.Checked;
        open.Visible = start.Visible = stop.Visible = remove.Visible = exists;
        open.Enabled = stop.Enabled = remove.Enabled = exists;
        install.Text = exists ? "Tiếp tục cài" : "Cài đặt";
        install.Visible = !setup.Installed;
        install.BackColor = install.Enabled ? teal : Color.FromArgb(221, 232, 231);
        start.Enabled = exists && consent.Checked;
    }

    void Begin(string action) {
        if (worker.IsBusy || ((action == "install" || action == "start") && !consent.Checked)) return;
        if (action == "remove" && MessageBox.Show(
            "Đóng Trạng thái và Góc của em trước khi gỡ. Gỡ giao diện và đăng ký dịch vụ? " +
            "Kho dữ liệu Core được giữ lại. Thao tác này không xóa lịch sử hoặc thu hồi thiết bị trên máy chủ.",
            Text, MessageBoxButtons.YesNo, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button2) != DialogResult.Yes)
            return;
        actions.Enabled = consent.Enabled = false;
        status.ForeColor = ink;
        progress.Style = ProgressBarStyle.Marquee;
        worker.RunWorkerAsync(action);
    }

    void Finished(object sender, RunWorkerCompletedEventArgs e) {
        progress.Style = ProgressBarStyle.Blocks;
        progress.Value = e.Error == null ? 100 : 0;
        status.ForeColor = e.Error == null ? teal : Color.FromArgb(160, 53, 26);
        status.Text = e.Error == null ? (string)e.Result : Explain(e.Error);
        actions.Enabled = consent.Enabled = true;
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
