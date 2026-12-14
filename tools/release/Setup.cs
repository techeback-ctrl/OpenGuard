// OpenGuard Kids UI installer bootstrap. No service registration or elevation.
using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Windows.Forms;

internal static class Setup {
    private const string Resource = "OGK.UI.pyz";
    private const long Maximum = 128L * 1024 * 1024;
    private static string Hex(byte[] bytes) {
        return BitConverter.ToString(bytes).Replace("-", "").ToLowerInvariant();
    }

    private static byte[] Payload() {
        using (Stream stream = Assembly.GetExecutingAssembly().GetManifestResourceStream(Resource)) {
            if (stream == null || stream.Length <= 0 || stream.Length > Maximum)
                throw new InvalidDataException("Invalid setup payload.");
            using (var buffer = new MemoryStream()) {
                stream.CopyTo(buffer);
                byte[] data = buffer.ToArray();
                using (var sha = SHA256.Create()) {
                    if (Hex(sha.ComputeHash(data)) != BuildInfo.UiSha256)
                        throw new InvalidDataException("Setup payload digest mismatch.");
                }
                return data;
            }
        }
    }

    private static void WriteNew(string path, byte[] data) {
        if (!Path.IsPathRooted(path) || path.StartsWith(@"\\") ||
            !String.Equals(Path.GetExtension(path), ".pyz", StringComparison.OrdinalIgnoreCase))
            throw new ArgumentException("Choose a new local .pyz path.");
        using (var file = new FileStream(path, FileMode.CreateNew, FileAccess.Write, FileShare.None))
            file.Write(data, 0, data.Length);
    }

    private static bool StandardUser() {
        using (WindowsIdentity user = WindowsIdentity.GetCurrent()) {
            return !user.IsSystem && !new WindowsPrincipal(user).IsInRole(WindowsBuiltInRole.Administrator)
                && Process.GetCurrentProcess().SessionId > 0;
        }
    }

    private static int OpenUi(byte[] data) {
        if (!StandardUser()) {
            MessageBox.Show("Open this installer as the authorized Standard User, not as Administrator.",
                            "OpenGuard Kids", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return 2;
        }
        if (BuildInfo.RuntimeSha256.Length == 64) {
            MessageBox.Show("OpenGuard Kids Lab - source " + BuildInfo.Revision.Substring(0, 12) +
                "\n\nThe supplied offline Python runtime will be verified and prepared for your user." +
                "\nCore must have been prepared by the Lab administrator. No elevation or automatic management.",
                "OpenGuard Kids Setup", MessageBoxButtons.OK, MessageBoxIcon.Information);
            return Launch(RuntimePack.UserPython(), data);
        }
        MessageBox.Show("OpenGuard Kids Lab - source " + BuildInfo.Revision.Substring(0, 12) +
            "\n\nSelect an existing local CPython 3.13 x64 python.exe with Tcl/Tk, venv and pip." +
            "\nThis installer installs or removes only the current user's UI. " +
            "Core Service must be installed separately by the Lab administrator.",
            "OpenGuard Kids Setup", MessageBoxButtons.OK, MessageBoxIcon.Information);
        using (var picker = new OpenFileDialog()) {
            picker.Title = "Choose Python 3.13 x64";
            picker.Filter = "Python interpreter (python.exe)|python.exe";
            picker.CheckFileExists = true;
            picker.Multiselect = false;
            if (picker.ShowDialog() != DialogResult.OK) return 0;
            string python = picker.FileName;
            if (Path.GetFileName(python).ToLowerInvariant() != "python.exe" ||
                !Path.IsPathRooted(python) || python.StartsWith(@"\\"))
                throw new ArgumentException("A local python.exe is required.");
            return Launch(python, data);
        }
    }

    private static int Launch(string python, byte[] data) {
        string directory = Path.Combine(Path.GetTempPath(), "OGK-Setup-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(directory);
        string path = Path.Combine(directory, "OpenGuard-Kids-Lab-UI-Setup.pyz");
        try {
            WriteNew(path, data);
            var start = new ProcessStartInfo(python, "-I -B \"" + path + "\"");
            start.UseShellExecute = false;
            start.WorkingDirectory = directory;
            start.EnvironmentVariables["PYTHONDONTWRITEBYTECODE"] = "1";
            using (Process process = Process.Start(start)) {
                if (process == null) throw new IOException("UI did not start.");
                process.WaitForExit();
                return process.ExitCode;
            }
        } finally {
            if (File.Exists(path)) File.Delete(path);
            Directory.Delete(directory, false);
        }
    }

    [STAThread]
    private static int Main(string[] args) {
        try {
            byte[] data = Payload();
            if (args.Length == 1 && args[0] == "--check") {
                if (BuildInfo.RuntimeSha256.Length == 64) RuntimePack.CheckArchive();
                return 0;
            }
            if (args.Length == 2 && args[0] == "--prepare-runtime") {
                RuntimePack.Prepare(args[1]);
                return 0;
            }
            if (args.Length == 2 && args[0] == "--check-runtime") {
                RuntimePack.Check(args[1]);
                return 0;
            }
            if (args.Length == 1 && args[0] == "--remove-user-runtime") {
                if (!StandardUser()) return 2;
                RuntimePack.RemoveUser();
                return 0;
            }
            if (args.Length == 2 && args[0] == "--extract-ui") {
                WriteNew(args[1], data);
                return 0;
            }
            if (args.Length != 0) return 2;
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            return OpenUi(data);
        } catch (Exception) {
            if (args.Length == 0)
                MessageBox.Show("Setup could not be verified or started. Check the supplied package and Python.",
                                "OpenGuard Kids", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 2;
        }
    }
}
