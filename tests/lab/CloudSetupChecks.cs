// Read-only tests of the actual managed EXE. No service, activation, pairing or UAC.
using System;
using System.Drawing;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Windows.Forms;

internal static class CloudSetupChecks {
    static Assembly package;
    const BindingFlags Static = BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public;
    const BindingFlags Instance = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;

    static object Call(string type, string name, params object[] args) {
        return package.GetType(type, true).GetMethod(name, Static).Invoke(null, args);
    }

    static void Require(bool value) {
        if (!value) throw new InvalidOperationException("Unexpected installer behavior");
    }

    static void GuardChecks() {
        Require((bool)Call("WindowsUser", "StandardToken", 1, false, false, true));
        Require(!(bool)Call("WindowsUser", "StandardToken", 2, true, false, true));
        Require(!(bool)Call("WindowsUser", "StandardToken", 3, false, false, true));
        Require(!(bool)Call("WindowsUser", "StandardToken", 1, true, false, true));
        Require(!(bool)Call("WindowsUser", "StandardToken", 1, false, true, true));
        Require(!(bool)Call("WindowsUser", "StandardToken", 1, false, false, false));
        foreach (string name in new[]{"install","update","start","stop","remove"})
            Require((bool)Call("CoreActions", "Allowed", name));
        foreach (string name in new[]{"register","cmd","--start","delete","stop /f",""})
            Require(!(bool)Call("CoreActions", "Allowed", name));
        string service = "OpenGuardKidsLab-" + new string('f',32);
        Require((bool)Call("CloudPackage", "ValidName", service));
        foreach (string bad in new[]{"Spooler",service + "\n",service + " --install",service.Substring(1)})
            Require(!(bool)Call("CloudPackage", "ValidName", bad));
        Call("CoreActions", "RequireSuccess", 0);
        foreach (int code in new[]{1223, 2, -1}) {
            bool rejected = false;
            try { Call("CoreActions", "RequireSuccess", code); }
            catch (TargetInvocationException e) { rejected = e.InnerException.GetType().Name == "SetupIssue"; }
            Require(rejected);
        }
        Console.WriteLine("Token, service and operation guards OK");
    }

    static void ConfirmationChecks() {
        object user = Activator.CreateInstance(package.GetType("WindowsUser"), Instance, null, new object[0], null);
        Require(Call("CoreActions", "Prompt", "remove", user) == null);
        Require(Call("CoreActions", "Prompt", "install", user) == null);
        Require(Call("CoreActions", "Prompt", "update", user) == null);
        foreach (string action in new[]{"start","stop"})
            Require(!String.IsNullOrEmpty((string)Call("CoreActions", "Prompt", action, user)));
        var type = package.GetType("SetupProgress");
        object progress = Activator.CreateInstance(type, Instance, null, new object[]{"remove"}, null);
        var steps = (string[])type.GetField("plan", Instance).GetValue(progress);
        Require(String.Join(" ", steps) == "target uac remove cleanup");
        progress = Activator.CreateInstance(type, Instance, null, new object[]{"install"}, null);
        steps = (string[])type.GetField("plan", Instance).GetValue(progress);
        Require(String.Join(" ", steps) == "package server files view uac verify extract environment register start open");
        Console.WriteLine("Removal uses identity and UAC without version checks.");
    }

    static void UpdateChecks(bool core) {
        string folder = Path.Combine(Path.GetTempPath(), "OGK-update-" + Guid.NewGuid().ToString("N"));
        string target = core ? Path.Combine(folder, "Core") : folder;
        string state = core ? Path.Combine(target, "state", "paired") : Path.Combine(target, "service.txt");
        string file = Path.Combine(target, core ? "core-stage.json" : "ui.pyz");
        string[] dirs = core ? new[]{"Installer","Delivery",@"Core\python"} : new[]{"View","python"};
        Directory.CreateDirectory(Path.GetDirectoryName(state));
        File.WriteAllText(state, "keep");
        Action<string> write = version => {
            foreach (string path in dirs) Directory.CreateDirectory(Path.Combine(folder, path));
            File.WriteAllText(file, version);
        };
        write("old");
        if (!core) Require((bool)Call("UserActions","DifferentBuild",folder));
        Action failed = () => { write("bad"); throw new IOException(); };
        bool rolledBack = false;
        try { Call("UpdateFiles", "Replace", folder, core, failed, (Action)(() => {})); }
        catch (TargetInvocationException ex) { rolledBack = ex.InnerException is IOException; }
        Require(rolledBack && File.ReadAllText(file) == "old" && File.ReadAllText(state) == "keep");
        Call("UpdateFiles", "Replace", folder, core, (Action)(() => write("new")), (Action)(() => {}));
        Require(File.ReadAllText(file) == "new" && File.ReadAllText(state) == "keep");
        Require(!Directory.Exists(Path.Combine(folder,"Update.previous")));
        Directory.CreateDirectory(Path.Combine(folder,"Update.done"));
        Directory.CreateDirectory(Path.Combine(folder,"Update.previous"));
        Call("RemovalFiles", core ? "Core" : "User", folder);
        Require(!Directory.Exists(folder));
        Console.WriteLine("Upgrade, rollback and cleanup OK, Core = " + core);
    }

    static void ShortcutChecks() {
        string folder = Path.Combine(Path.GetTempPath(), "OGK-link-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        string link = Path.Combine(folder, "OpenGuard Kids.lnk");
        string service = "OpenGuardKidsLab-" + new string('a', 32);
        string other = Path.Combine(folder, "other.lnk");
        Call("MenuLink", "Write", folder, service, link);
        Call("MenuLink", "Write", Path.Combine(folder,"other"), service, other);
        Call("MenuLink", "CleanLink", folder, link);
        Call("MenuLink", "CleanLink", folder, other);
        Require(!File.Exists(link) && File.Exists(other));
        File.Delete(other);
        Directory.Delete(folder, false);
        Console.WriteLine("Start menu cleanup without a saved shortcut OK");
    }

    static void RemovalChecks() {
        string root = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles),
            "OpenGuardKidsCloudLab", "Core", "state");
        Require((bool)Call("RemovalFiles", "StateDirectory", root));
        Require((bool)Call("RemovalFiles", "StateDirectory", Path.Combine(root, "runtime")));
        foreach (string bad in new[]{root + "-other", Path.Combine(root, "..", "python"),
                Path.Combine(root, "runtime", "..", ".."), Path.GetTempPath()})
            Require(!(bool)Call("RemovalFiles", "StateDirectory", bad));
        string temp = Path.Combine(Path.GetTempPath(), "OGK-remove-" + Guid.NewGuid().ToString("N"));
        string name = "OpenGuardKidsLab-" + new string('a', 32);
        Directory.CreateDirectory(Path.Combine(temp, "View"));
        Directory.CreateDirectory(Path.Combine(temp, "OGK-runtime-stage-" + Guid.NewGuid().ToString("N")));
        Directory.CreateDirectory(Path.Combine(temp, ".ogk-wheels-abc1234_"));
        Directory.CreateDirectory(Path.Combine(temp, "python"));
        File.WriteAllText(Path.Combine(temp, "View", "old.exe"), "legacy");
        File.WriteAllText(Path.Combine(temp, "ui.pyz"), "broken");
        File.WriteAllText(Path.Combine(temp, "service.txt"), name);
        string other = Path.Combine(temp, "unrelated.txt");
        File.WriteAllText(other, "keep");
        Call("RemovalFiles", "User", temp);
        Require(Directory.GetFileSystemEntries(temp).Single() == other);
        File.Delete(other);
        CoreRemovalChecks(temp, name);
    }

    static void CoreRemovalChecks(string temp, string name) {
        Require((string)Call("ServiceRemoval", "SelectTarget", temp, name, "sid", new string[0]) == name);
        foreach (string dir in new[]{"Core", "Installer", "Delivery", "Config", "wheels-abc1234_"})
            Directory.CreateDirectory(Path.Combine(temp, dir));
        string sid = "S-1-5-21-1-2-3-1001";
        string stale = "OpenGuardKidsLab-" + new string('b', 32);
        File.WriteAllText(Path.Combine(temp, "Core", "core.json"),
            "{\"service_name\":\"" + name + "\",\"sid\":\"" + sid + "\"}");
        File.WriteAllText(Path.Combine(temp, "Installer", "core.pyz"), "old version");
        Require((string)Call("RemovalFiles", "RegisteredName", temp, sid) == name);
        Require((string)Call("ServiceRemoval", "SelectTarget", temp, stale, sid, new[]{name}) == name);
        Require((string)Call("ServiceRemoval", "SelectTarget", temp, stale, sid, new string[0]) == name);
        foreach (var bad in new[]{new[]{name, stale}, new[]{stale}, new[]{"Spooler"}}) {
            bool denied = false;
            try { Call("ServiceRemoval", "SelectTarget", temp, stale, sid, bad); }
            catch (TargetInvocationException e) { denied = e.InnerException.GetType().Name == "SetupIssue"; }
            Require(denied);
        }
        bool foreign = false;
        try { Call("ServiceRemoval", "SelectTarget", temp, stale, sid + "0", new[]{name}); }
        catch (TargetInvocationException e) { foreign = e.InnerException.GetType().Name == "SetupIssue"; }
        Require(foreign);
        Require(!(bool)Call("ServiceRemoval", "Owned", "Spooler", temp));
        Call("RemovalFiles", "Core", temp);
        Require(!Directory.Exists(temp));
        Console.WriteLine("Stale UI, Core and runtime cleanup in temporary folders OK");
    }

    static void PythonGuard() {
        string file = package.Location;
        Environment.SetEnvironmentVariable("PYTHONPATH", "fixture");
        var start = (ProcessStartInfo)Call("CloudPackage", "PythonStart",
            file, Path.GetDirectoryName(file), "fixture.pyz", "check");
        Require(!start.UseShellExecute && start.CreateNoWindow);
        Require(start.EnvironmentVariables["PYTHONPATH"] == null);
        Require(start.EnvironmentVariables["PYTHONDONTWRITEBYTECODE"] == "1");
        Require(start.EnvironmentVariables["PIP_CONFIG_FILE"] == "NUL");
        Require(start.Arguments.StartsWith("-I -B "));
        Console.WriteLine("Isolated Python startup and immutable runtime guards OK");
    }

    static void Snapshot(string path) {
        var type = package.GetType("WindowsUser", true);
        object user = Activator.CreateInstance(type, Instance, null, new object[0], null);
        type.GetField("Account", Instance).SetValue(user, @"DEMO\May");
        using (var form = (Form)Activator.CreateInstance(package.GetType("SetupWindow", true),
                Instance, null, new object[]{user}, null)) {
            var box = (CheckBox)form.GetType().GetField("consent", Instance).GetValue(form);
            var button = (Button)form.GetType().GetField("install", Instance).GetValue(form);
            form.ShowInTaskbar = false;
            form.Opacity = 0;
            form.Show();
            form.PerformLayout();
            Application.DoEvents();
            bool installed = button.Text == "Mở ứng dụng";
            Require(!box.Checked && button.Visible && button.Enabled == installed);
            if (installed) {
                Require(!box.Visible);
                ((Button)form.GetType().GetField("more", Instance).GetValue(form)).PerformClick();
                button = (Button)form.GetType().GetField("start", Instance).GetValue(form);
            }
            Require(box.Visible && button.Visible && !box.Checked && !button.Enabled);
            box.Checked = true;
            Require(button.Enabled);
            box.Checked = false;
            Require(!button.Enabled);
            if (installed) ((Button)form.GetType().GetField("back", Instance).GetValue(form)).PerformClick();
            form.PerformLayout();
            using (var bitmap = new Bitmap(form.Width, form.Height)) {
                form.DrawToBitmap(bitmap, new Rectangle(0,0,form.Width,form.Height));
                bitmap.Save(path, System.Drawing.Imaging.ImageFormat.Png);
            }
        }
        Console.WriteLine("Consent defaults to off and gates install or service start. Synthetic preview written.");
    }

    static void Extract(string folder) {
        string[] names = {"ca.pem","server.pem","core.pyz","ui.pyz","pair.zip","runtime.zip","SHA256SUMS","DnsRoute.exe"};
        var resources = package.GetManifestResourceNames();
        Require(resources.Length == names.Length && names.All(name => resources.Contains("OGK." + name)));
        if (Directory.Exists(folder)) throw new IOException("Use a new extraction directory.");
        Directory.CreateDirectory(folder);
        foreach (string name in names)
            using (var input = package.GetManifestResourceStream("OGK." + name))
            using (var output = new FileStream(Path.Combine(folder,name),FileMode.CreateNew))
                input.CopyTo(output);
        Console.WriteLine("Eight allowlisted resources extracted.");
    }

    [STAThread]
    static int Main(string[] args) {
        if (args.Length != 2 && args.Length != 3) return 2;
        try {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            package = Assembly.LoadFile(Path.GetFullPath(args[0]));
            Call("CloudPackage", "Check");
            GuardChecks();
            ConfirmationChecks();
            UpdateChecks(true);
            UpdateChecks(false);
            ShortcutChecks();
            RemovalChecks();
            PythonGuard();
            if (args.Length == 3) Extract(args[2]);
            Snapshot(args[1]);
            return 0;
        } catch (Exception error) {
            Console.Error.WriteLine(error.GetBaseException().GetType().Name);
            Console.Error.WriteLine(error.GetBaseException().StackTrace);
            return 2;
        }
    }
}
