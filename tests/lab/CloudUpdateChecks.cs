// Isolated Windows UI payload upgrade. No real profile, UAC, Start menu,
// service, policy, pairing, DNS or network operations.
using System;
using System.IO;
using System.Reflection;

class CloudUpdateChecks {
    static object Call(Assembly app, string type, string name, params object[] args) {
        return app.GetType(type, true).GetMethod(name, BindingFlags.NonPublic | BindingFlags.Static)
            .Invoke(null, args);
    }

    static void InstallView(Assembly app, string folder, string name) {
        string python = Path.Combine(folder, "python");
        Call(app, "CloudPackage", "Write", folder, "ui.pyz", "ui.pyz");
        Call(app, "RuntimePack", "Prepare", python);
        Call(app, "RuntimePack", "Check", python);
        Call(app, "CloudPackage", "Python", Path.Combine(python,"python.exe"), folder,
            Path.Combine(folder,"ui.pyz"), "install " + name, "View install failed");
    }

    static void Verify(Assembly app, string folder, string name) {
        string bridge = Path.Combine(folder, "ui.pyz");
        Call(app, "CloudPackage", "CheckFile", bridge, "ui.pyz");
        Call(app, "CloudPackage", "Python", Path.Combine(folder,"python","python.exe"),
            folder, bridge, "check " + name, "View verification failed");
        if (File.ReadAllText(Path.Combine(folder,"service.txt")) != name) throw new IOException();
    }

    static void Test(Assembly old, Assembly next, string folder) {
        string name = "OpenGuardKidsLab-" + Guid.NewGuid().ToString("N");
        File.WriteAllText(Path.Combine(folder, "service.txt"), name);
        InstallView(old, folder, name);
        if (!(bool)Call(next, "UserActions", "DifferentBuild", folder)) throw new IOException();
        Console.WriteLine("Prior UI detected without a shortcut");
        Action cancel = () => { InstallView(next, folder, name); throw new OperationCanceledException(); };
        try {
            Call(next, "UpdateFiles", "Replace", folder, false, cancel, (Action)(() => {}));
            throw new IOException();
        } catch (TargetInvocationException error) {
            if (!(error.InnerException is OperationCanceledException)) throw;
        }
        Verify(old, folder, name);
        Console.WriteLine("Simulated cancellation restored working prior UI");
        Action install = () => InstallView(next, folder, name);
        Call(next, "UpdateFiles", "Replace", folder, false, install, (Action)(() => {}));
        Verify(next, folder, name);
        if ((bool)Call(next, "UserActions", "DifferentBuild", folder)) throw new IOException();
        Console.WriteLine("Replacement UI verified, synthetic service binding preserved");
    }

    static int Main(string[] args) {
        string work = Path.Combine(Path.GetTempPath(), "ogk-" + Guid.NewGuid().ToString("N").Substring(0,10));
        var old = Assembly.LoadFile(Path.GetFullPath(args[0]));
        var next = Assembly.LoadFile(Path.GetFullPath(args[1]));
        string folder = Path.Combine(work, "OpenGuardKidsCloudLab");
        Directory.CreateDirectory(folder);
        Environment.SetEnvironmentVariable("LOCALAPPDATA", work);
        try {
            Test(old, next, folder);
            Call(next, "RemovalFiles", "User", folder);
            if (Directory.Exists(folder)) return 2;
            Directory.Delete(work, false);
            Console.WriteLine("Isolated UI removal left no program files or data");
            return 0;
        } catch (Exception error) {
            Console.Error.WriteLine(error.GetBaseException());
            return 2;
        }
    }
}
