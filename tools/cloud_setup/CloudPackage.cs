using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Security;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

internal sealed class SetupIssue : Exception {
    internal SetupIssue(string message) : base(message) {}
}

internal static class CloudPackage {
    internal const string Product = "OpenGuardKidsCloudLab";
    internal const string Caption = "OpenGuard Kids";
    internal const string ServicePrefix = "OpenGuardKidsLab-";

    internal static Stream Open(string name) {
        Stream input = Assembly.GetExecutingAssembly().GetManifestResourceStream("OGK." + name);
        if (input == null || !BuildInfo.Digests.ContainsKey(name)) throw new InvalidDataException();
        return input;
    }

    internal static string Hash(Stream input) {
        using (var sha = SHA256.Create())
            return BitConverter.ToString(sha.ComputeHash(input)).Replace("-", "").ToLowerInvariant();
    }

    internal static void Check() {
        foreach (var pair in BuildInfo.Digests) {
            using (var input = Open(pair.Key))
                if (Hash(input) != pair.Value) throw new InvalidDataException("Package changed.");
        }
        RuntimePack.CheckArchive();
    }

    internal static void CheckServer() {
        try {
            var request = (HttpWebRequest)WebRequest.Create("https://" + ServerAddress.Resolve(BuildInfo.Host) + "/health");
            request.Host = BuildInfo.Host;
            request.AllowAutoRedirect = false;
            request.Proxy = null;
            request.Timeout = request.ReadWriteTimeout = 15000;
            request.KeepAlive = false;
            request.ServerCertificateValidationCallback = (sender, cert, chain, errors) => {
                if (cert == null || errors != SslPolicyErrors.None) return false;
                using (var der = new MemoryStream(cert.GetRawCertData()))
                    return Hash(der) == BuildInfo.Pin;
            };
            using (var response = (HttpWebResponse)request.GetResponse())
            using (var reader = new StreamReader(response.GetResponseStream(), Encoding.UTF8)) {
                var chars = new char[128];
                int n = reader.ReadBlock(chars, 0, chars.Length);
                if (response.StatusCode != HttpStatusCode.OK || n >= chars.Length ||
                    new string(chars, 0, n).Trim() != "{\"status\":\"ok\"}") throw new InvalidDataException();
            }
        } catch (Exception) {
            throw new SetupIssue("Chưa xác minh được máy chủ OpenGuard Kids. Kiểm tra mạng và đồng hồ. " +
                "Nếu chứng chỉ đã đổi, cần bản cài được xác minh lại. Không bỏ qua cảnh báo chứng chỉ.");
        }
    }

    internal static void LocalFolder(string folder) {
        if (Path.GetFullPath(folder) != folder || folder.StartsWith(@"\\") ||
            new DriveInfo(Path.GetPathRoot(folder)).DriveType != DriveType.Fixed) throw new IOException();
        for (var d = new DirectoryInfo(folder); d != null; d = d.Parent) {
            if (!d.Exists || (d.Attributes & FileAttributes.ReparsePoint) != 0) throw new IOException();
        }
    }

    internal static void CheckFile(string path, string name) {
        LocalFolder(Path.GetDirectoryName(path));
        if ((File.GetAttributes(path) & (FileAttributes.ReparsePoint | FileAttributes.Directory)) != 0)
            throw new IOException();
        using (var input = File.OpenRead(path))
            if (Hash(input) != BuildInfo.Digests[name]) throw new InvalidDataException();
    }

    internal static void Write(string folder, string name, string file) {
        LocalFolder(folder);
        string path = Path.Combine(folder, file);
        using (var stream = Open(name))
        using (var output = new FileStream(path, FileMode.CreateNew, FileAccess.Write, FileShare.None))
            stream.CopyTo(output);
        CheckFile(path, name);
    }

    internal static bool ValidName(string service) {
        return service != null && Regex.IsMatch(service, @"\AOpenGuardKidsLab-[a-f0-9]{32}\z");
    }

    internal static ProcessStartInfo PythonStart(string python, string folder, string script, string args) {
        LocalFolder(folder);
        LocalFolder(Path.GetDirectoryName(python));
        if ((File.GetAttributes(python) & FileAttributes.ReparsePoint) != 0) throw new IOException();
        var start = new ProcessStartInfo(python, "-I -B \"" + script + "\" " + args) {
            UseShellExecute = false, CreateNoWindow = true, WorkingDirectory = folder
        };
        var env = start.EnvironmentVariables;
        foreach (var key in env.Keys.Cast<string>().ToArray()) {
            string name = key.ToUpperInvariant();
            if (name.StartsWith("PYTHON") || name.StartsWith("PIP_") || name.StartsWith("TCL_") ||
                name == "TK_LIBRARY" || name == "VIRTUAL_ENV" || name == "OPENSSL_CONF" ||
                name == "OPENSSL_MODULES") env.Remove(key);
        }
        env["PIP_CONFIG_FILE"] = "NUL";
        // venv spawns ensurepip without -B. Keep the immutable base interpreter byte-for-byte intact.
        env["PYTHONDONTWRITEBYTECODE"] = "1";
        env["PATH"] = Environment.SystemDirectory + ";" + Path.GetDirectoryName(Environment.SystemDirectory);
        if (WindowsUser.Elevated()) env["TEMP"] = env["TMP"] = Path.Combine(folder, "Installer");
        return start;
    }

    internal static void Python(string python, string folder, string script, string args, string message) {
        var start = PythonStart(python, folder, script, args);
        using (var child = Process.Start(start)) {
            if (child == null) throw new SetupIssue(message);
            child.WaitForExit();
            if (child.ExitCode != 0) throw new SetupIssue(message);
        }
    }
}
