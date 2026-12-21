using System;
using System.Windows.Forms;

// Standalone visible role-play window. No input hooks, activation loop or network.
class ReportWindow {
    [STAThread]
    public static void Main() {
        using (var form = new Form())
        using (var timer = new Timer()) {
            form.Text = "OpenGuard Kids - report test";
            form.Width = 360;
            form.Height = 120;
            form.Controls.Add(new Label { Text = "OpenGuard Kids - synthetic activity test",
                                          AutoSize = true, Left = 20, Top = 20 });
            timer.Interval = 30000;
            timer.Tick += (s, e) => form.Close();
            timer.Start();
            Application.Run(form);
        }
    }
}
