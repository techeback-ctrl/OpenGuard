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
    Button install, open, start, stop, remove, more, back, uninstall;
    TableLayoutPanel intro, details;
    Label advancedInfo;
    TableLayoutPanel steps;
    bool advanced;
    string currentAction;
    readonly System.Diagnostics.Stopwatch elapsed = new System.Diagnostics.Stopwatch();
    readonly Timer clock = new Timer { Interval = 250 };
    TableLayoutPanel activity, footer;
    Label stage, counter, duration, advice, history;
    SetupProgress plan;
    bool finishing;

    internal SetupWindow(WindowsUser user) {
        Text = "OpenGuard Kids";
        ShowIcon = false;
        Font = new Font("Segoe UI", 10);
        AutoScaleMode = AutoScaleMode.Font;
        StartPosition = FormStartPosition.CenterScreen;
        ClientSize = new Size(710, 558);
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
        Intro(panel);
        Options(panel);
        Feedback(panel);
        Footer(panel);
        worker.WorkerReportsProgress = true;
        worker.DoWork += (s, e) => e.Result = setup.Run((string)e.Argument);
        worker.ProgressChanged += (s, e) => Advance((string)e.UserState);
        clock.Tick += Tick;
        Disposed += (s, e) => clock.Dispose();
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

    void BuildSteps(TableLayoutPanel panel) {
        steps = new TableLayoutPanel {
            Dock = DockStyle.Top, AutoSize = true, ColumnCount = 3, RowCount = 1,
            Margin = new Padding(0, 5, 0, 12)
        };
        string[] names = { "1   Cài đặt", "2   Ghép nối", "3   Hoàn tất" };
        for (int i = 0; i < names.Length; i++) {
            steps.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100f / names.Length));
            var item = Line(names[i], 10, i == 0 ? Color.White : muted, true);
            item.TextAlign = ContentAlignment.MiddleCenter;
            item.BackColor = i == 0 ? blue : Color.FromArgb(229, 236, 245);
            item.Padding = new Padding(6, 9, 6, 9);
            item.Margin = new Padding(i == 0 ? 0 : 3, 0, 0, 0);
            steps.Controls.Add(item);
        }
        panel.Controls.Add(steps);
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
        BuildSteps(panel);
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
        intro = Card(panel);
        hint.AutoSize = true;
        hint.Dock = DockStyle.Top;
        hint.Margin = new Padding(0, 0, 0, 12);
        intro.Controls.Add(hint);
        intro.Controls.Add(Line("Quyền riêng tư", 10, blue, true));
        intro.Controls.Add(Line("Sau khi ghép nối, OpenGuard Kids có thể ghi nhận " +
            "tên ứng dụng, thời lượng sử dụng và tên miền. DNS toàn máy qua OpenGuard khi quản lý, tự khôi phục khi dừng.", 10, muted, false));
        consent.AutoSize = true;
        consent.Dock = DockStyle.Top;
        consent.Margin = new Padding(0, 1, 0, 12);
        consent.CheckedChanged += (s, e) => RefreshButtons();
        panel.Controls.Add(consent);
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

    void Options(TableLayoutPanel panel) {
        details = Card(panel);
        advancedInfo = Line("", 10, muted, false);
        details.Controls.Add(advancedInfo);
        service.AutoSize = true;
        service.Dock = DockStyle.Top;
        service.Margin = Padding.Empty;
        Add(service, "Kiểm tra kết nối", "server", false);
        open = Add(service, "Mở ứng dụng", "open", false);
        start = Add(service, "Khởi động dịch vụ", "start", false);
        stop = Add(service, "Dừng dịch vụ", "stop", false);
        remove = Add(service, "Gỡ cài đặt", "remove", false);
        remove.ForeColor = Color.FromArgb(173, 46, 47);
        details.Controls.Add(service);
    }

    void Footer(TableLayoutPanel panel) {
        footer = new TableLayoutPanel {
            ColumnCount = 2, AutoSize = true, Dock = DockStyle.Top, Margin = Padding.Empty
        };
        footer.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        footer.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        var links = new FlowLayoutPanel { AutoSize = true, Margin = Padding.Empty };
        more = Add(links, "Cài đặt nâng cao", "more", false);
        more.FlatAppearance.BorderSize = 0;
        more.ForeColor = blue;
        more.BackColor = BackColor;
        uninstall = Add(links, "Gỡ cài đặt", "remove", false);
        uninstall.FlatAppearance.BorderSize = 0;
        uninstall.ForeColor = remove.ForeColor;
        uninstall.BackColor = BackColor;
        back = Add(links, "Quay lại", "back", false);
        actions.AutoSize = true;
        actions.WrapContents = false;
        actions.Margin = Padding.Empty;
        CancelButton = Add(actions, "Hủy", "cancel", false);
        install = Add(actions, "Cài đặt ngay", "primary", true);
        install.Font = new Font("Segoe UI", 10, FontStyle.Bold);
        install.Margin = new Padding(3, 0, 0, 8);
        footer.Controls.Add(links);
        footer.Controls.Add(actions);
        panel.Controls.Add(footer);
    }

    void Feedback(TableLayoutPanel panel) {
        activity = Card(panel);
        activity.Visible = false;
        stage = Line("", 14, ink, true);
        counter = Line("", 11, blue, true);
        duration = Line("", 10, muted, false);
        advice = Line("", 10, muted, false);
        history = Line("", 10, muted, false);
        activity.Controls.Add(stage);
        activity.Controls.Add(counter);
        progress.Style = ProgressBarStyle.Continuous;
        progress.Height = 12;
        progress.Dock = DockStyle.Top;
        progress.Margin = new Padding(0, 3, 0, 9);
        activity.Controls.Add(progress);
        activity.Controls.Add(duration);
        activity.Controls.Add(advice);
        activity.Controls.Add(history);
        status.AutoSize = true;
        status.Dock = DockStyle.Top;
        status.UseMnemonic = false;
        status.ForeColor = muted;
        status.Margin = new Padding(0, 0, 0, 9);
        panel.Controls.Add(status);
    }

    void RefreshButtons() {
        bool exists = setup.Exists, update = exists && setup.NeedsUpdate;
        bool installed = exists && !update && setup.Installed;
        steps.Visible = !advanced && !installed && !update;
        heading.Text = advanced ? (exists ? "Quản lý dịch vụ" : "Kiểm tra kết nối") :
            update ? "Cập nhật OpenGuard Kids" : installed ? "OpenGuard Kids trên máy này" :
            exists ? "Tiếp tục thiết lập máy tính" : "Thiết lập máy tính của trẻ";
        intro.Visible = !advanced;
        details.Visible = back.Visible = advanced;
        more.Visible = install.Visible = !advanced;
        uninstall.Visible = exists && !advanced;
        consent.Visible = advanced ? exists : !installed;
        consent.Text = "Tôi đã thông báo cho người dùng, có quyền và đồng ý " +
            (advanced ? "khởi động dịch vụ." : update ? "cập nhật và khởi động dịch vụ." : "cài đặt và khởi động dịch vụ.");
        hint.Text = update ?
            "Chọn Thoát ứng dụng trong Trạng thái và đóng Góc của em. Bản cập nhật giữ nguyên ghép nối, chính sách và dữ liệu trên máy." : installed ?
            "Mở ứng dụng để xem trạng thái kết nối hoặc nhập mã ghép nối nếu thiết bị chưa được liên kết." :
            "Windows sẽ yêu cầu quản trị viên xác nhận. Sau khi cài đặt, ứng dụng sẽ mở để bạn nhập mã ghép nối do phụ huynh tạo.";
        advancedInfo.Text = exists ?
            "Dừng dịch vụ sẽ tạm ngừng quản lý. Windows yêu cầu quyền quản trị khi khởi động, dừng hoặc gỡ dịch vụ." :
            "Kiểm tra kết nối với máy chủ trước khi cài đặt. Các tùy chọn quản lý dịch vụ sẽ xuất hiện sau khi cài.";
        open.Visible = start.Visible = stop.Visible = remove.Visible = exists;
        start.Enabled = exists && consent.Checked;
        install.Text = update ? "Cập nhật" : installed ? "Mở ứng dụng" : exists ? "Tiếp tục cài đặt" : "Cài đặt ngay";
        install.Enabled = installed || consent.Checked;
        install.BackColor = install.Enabled ? blue : Color.FromArgb(219, 227, 238);
        install.FlatAppearance.BorderColor = install.BackColor;
    }

    void Navigate(bool showOptions) {
        advanced = showOptions;
        consent.Checked = false;
        status.Text = "";
        RefreshButtons();
        (advanced ? back : more).Focus();
    }

    void StartProgress() {
        plan = new SetupProgress(currentAction);
        finishing = false;
        elapsed.Restart();
        intro.Visible = details.Visible = consent.Visible = footer.Visible = false;
        status.Text = "";
        status.Visible = false;
        activity.Visible = true;
        heading.Text = currentAction == "update" ? "Đang cập nhật OpenGuard Kids" :
            currentAction == "install" ? "Đang cài đặt OpenGuard Kids" : "Tiến độ thực hiện";
        Advance(plan.Key);
        clock.Start();
    }

    void Advance(string key) {
        plan.Enter(key);
        stage.Text = plan.Current;
        progress.Value = plan.Percent;
        counter.Text = plan.Percent + "%    ·    Đã hoàn thành " + plan.Completed + " / " + plan.Count + " bước";
        duration.Text = "Thời gian đã chờ     " + SetupProgress.Duration(elapsed.Elapsed);
        if (plan.Key == "uac")
            advice.Text = "Chỉ nhập mật khẩu quản trị trong hộp thoại bảo mật của Windows.";
        else if (plan.Key == "confirm")
            advice.Text = "Kiểm tra tài khoản và máy chủ trong cửa sổ xác nhận của OpenGuard Kids.";
        else if (plan.Key == "environment" || plan.Key == "extract" || plan.Key == "view" || plan.Key == "files")
            advice.Text = "Bước này có thể mất vài phút. Phần trăm sẽ tăng khi hoàn thành bước này.";
        else
            advice.Text = plan.Percent == 100 ? "Đã mở ứng dụng." : "Vui lòng giữ cửa sổ này mở.";
        history.Text = plan.Recent();
    }

    void Tick(object sender, EventArgs args) {
        if (finishing) {
            clock.Stop();
            Close();
            return;
        }
        duration.Text = "Thời gian đã chờ     " + SetupProgress.Duration(elapsed.Elapsed);
    }

    void Begin(string action) {
        if (worker.IsBusy || finishing) return;
        if (action == "cancel") { Close(); return; }
        if (action == "more" || action == "back") { Navigate(action == "more"); return; }
        if (action == "primary") action = setup.NeedsUpdate ? "update" : setup.Exists && setup.Installed ? "open" : "install";
        if ((action == "install" || action == "update" || action == "start") && !consent.Checked) return;
        if (action == "remove" && MessageBox.Show(
            "Đóng Trạng thái và Góc của em trước khi gỡ. Gỡ dịch vụ, giao diện và xóa vĩnh viễn dữ liệu cục bộ của bản cài này, kể cả dữ liệu chưa đồng bộ? " +
            "Cài lại cần ghép nối mới. Lịch sử và thiết bị trên máy chủ vẫn được giữ.",
            Text, MessageBoxButtons.YesNo, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button2) != DialogResult.Yes)
            return;
        currentAction = action;
        StartProgress();
        worker.RunWorkerAsync(action);
    }

    void Finished(object sender, RunWorkerCompletedEventArgs e) {
        clock.Stop();
        elapsed.Stop();
        if (e.Error == null) plan.Succeeded();
        if (e.Error == null && (currentAction == "install" || currentAction == "update" || currentAction == "open" || currentAction == "start")) {
            finishing = true;
            Advance("");
            heading.Text = currentAction == "update" ? "Đã cập nhật OpenGuard Kids" :
                currentAction == "install" ? "Đã cài đặt OpenGuard Kids" : "Đã mở OpenGuard Kids";
            clock.Interval = 1500;
            clock.Start();
            return;
        }
        activity.Visible = false;
        footer.Visible = status.Visible = true;
        consent.Checked = false;
        if (e.Error == null && currentAction == "remove") advanced = false;
        RefreshButtons();
        status.ForeColor = e.Error == null ? blue : Color.FromArgb(160, 53, 26);
        string result = e.Error == null ? (string)e.Result : "Dừng ở bước “" + plan.Current + "”. " + Explain(e.Error);
        status.Text = plan.Percent + "%   ·   " + SetupProgress.Duration(elapsed.Elapsed) + "   ·   " + result;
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
            bool created;
            using (var guard = new System.Threading.Mutex(false, @"Local\OpenGuardKids.CloudSetup", out created)) {
                if (!created) throw new SetupIssue("Bộ cài đang mở trong phiên Windows này.");
                Application.Run(new SetupWindow(user));
            }
            return 0;
        } catch (Exception e) {
            if (args.Length == 0 || (args[0] == "--core" && WindowsUser.Elevated()))
                MessageBox.Show(Explain(e), CloudPackage.Caption, MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return 2;
        }
    }
}
