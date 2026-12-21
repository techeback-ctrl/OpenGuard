using System;
using System.IO;
using System.Reflection;

class InstallerDetectionChecks {
    const BindingFlags Instance = BindingFlags.NonPublic | BindingFlags.Instance;

    static void CheckRepair(Assembly app, string folder, string marker) {
        string bridge = Path.Combine(folder, "ui.pyz");
        string binding = File.ReadAllText(marker);
        var replace = app.GetType("UpdateFiles").GetMethod("Replace", BindingFlags.NonPublic | BindingFlags.Static);
        Action write = () => File.WriteAllText(bridge, "new");
        Action cancel = () => { write(); throw new OperationCanceledException(); };
        Action noop = () => {};
        try {
            replace.Invoke(null, new object[]{folder, false, cancel, noop});
            throw new IOException();
        } catch (TargetInvocationException e) {
            if (!(e.InnerException is OperationCanceledException)) throw;
        }
        if (File.Exists(bridge) || File.ReadAllText(marker) != binding) throw new IOException();
        replace.Invoke(null, new object[]{folder, false, write, noop});
        if (File.ReadAllText(bridge) != "new" || File.ReadAllText(marker) != binding) throw new IOException();
        File.Delete(bridge);
    }

    static int Main(string[] args) {
        var app = Assembly.LoadFile(Path.GetFullPath(args[0]));
        var type = app.GetType("UserActions", true);
        string folder = Path.Combine(Path.GetTempPath(), "ogk-detect-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        string marker = Path.Combine(folder, "service.txt");
        string link = Path.Combine(folder, "OpenGuard Kids.lnk");
        try {
            var setup = Activator.CreateInstance(type, Instance, null, new object[]{null, null}, null);
            foreach (string field in new[]{"root","marker","view","runtime","bridge"}) {
                var info = type.GetField(field, Instance);
                string path = (string)info.GetValue(setup);
                info.SetValue(setup, field == "root" ? folder : Path.Combine(folder, Path.GetFileName(path)));
            }
            Func<bool> update = () => (bool)type.GetProperty("NeedsUpdate", Instance).GetValue(setup, null);
            if (update()) return 1;
            File.WriteAllText(marker, "OpenGuardKidsLab-" + Guid.NewGuid().ToString("N"));
            if (update()) return 2;
            File.WriteAllText(link, "fixture");
            if (!update()) { Console.WriteLine("Existing installation with missing UI routed to install"); return 3; }
            try {
                app.GetType("CoreActions").GetMethod("RequireSuccess", BindingFlags.NonPublic | BindingFlags.Static)
                    .Invoke(null, new object[]{183});
                return 4;
            } catch (TargetInvocationException e) {
                if (!e.InnerException.Message.Contains("Cập nhật")) return 5;
            }
            CheckRepair(app, folder, marker);
            Console.WriteLine("Fresh, interrupted, missing UI and existing Core error OK");
            return 0;
        } finally {
            File.Delete(link);
            File.Delete(marker);
            Directory.Delete(folder);
        }
    }
}
