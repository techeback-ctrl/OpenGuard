// Application-local runtime; fixed companion archive is bound to the EXE at build.
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Security.Cryptography;
using System.Text.RegularExpressions;

internal static class RuntimePack {
    internal const string Name = "OpenGuard-Python-Runtime.zip";
    private const long Limit = 256L * 1024 * 1024;
    private static readonly Regex Part = new Regex(@"^[A-Za-z0-9_.+ -]+$");
    private static readonly Regex Reserved = new Regex(@"^(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?$", RegexOptions.IgnoreCase);
    private static readonly HashSet<string> Roots = new HashSet<string> {
        "python.exe","pythonw.exe","python313.dll","python3.dll","LICENSE.txt",
        "NEWS.txt","README.txt","vcruntime140.dll","vcruntime140_1.dll","OGK-RUNTIME.json","OGK-UPSTREAM-ATTESTATION.json"
    };
    private static readonly HashSet<string> Folders = new HashSet<string> {"Lib","DLLs","tcl","include","libs"};

    internal static string UserRoot {
        get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                                  "OpenGuardKidsLabPython"); }
    }

    private static string Hash(Stream stream) {
        using (var sha = SHA256.Create())
            return BitConverter.ToString(sha.ComputeHash(stream)).Replace("-", "").ToLowerInvariant();
    }

    private static string HashFile(string path) {
        using (var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read))
            return Hash(stream);
    }

    private static string Local(string path) {
        if (!Path.IsPathRooted(path) || path.StartsWith(@"\\") || path != Path.GetFullPath(path) ||
            new DriveInfo(Path.GetPathRoot(path)).DriveType != DriveType.Fixed)
            throw new IOException("Local fixed drive required.");
        return path;
    }

    private static void Ordinary(string path, bool directory) {
        FileAttributes value = File.GetAttributes(path);
        if ((value & FileAttributes.ReparsePoint) != 0 || ((value & FileAttributes.Directory) != 0) != directory)
            throw new IOException("Unexpected runtime path.");
    }

    private static void Parents(string path) {
        for (DirectoryInfo parent = Directory.GetParent(path); parent != null; parent = parent.Parent)
            Ordinary(parent.FullName, true);
    }

    private static bool SafeName(string name) {
        string[] parts = name.Split('/');
        if (parts.Any(p => !Part.IsMatch(p) || p == "." || p == ".." || (p.EndsWith(".") || p.EndsWith(" ")) || Reserved.IsMatch(p)))
            return false;
        if (parts.Length == 1) return Roots.Contains(name);
        if (parts[0] == "licenses") return parts.Length == 2 &&
            Regex.IsMatch(parts[1], @"^(LICENSE(\.[A-Za-z0-9_-]+\.txt)?|python-licenses\.rst)$");
        return Folders.Contains(parts[0]) &&
            !parts.Any(p => p.Equals("site-packages", StringComparison.OrdinalIgnoreCase) ||
                            p.Equals("__pycache__", StringComparison.OrdinalIgnoreCase)) &&
            !new [] {".pyc",".pyo",".pth"}.Any(s => name.EndsWith(s, StringComparison.OrdinalIgnoreCase));
    }

    private static Dictionary<string, string> Entries(ZipArchive zip) {
        var result = new Dictionary<string,string>(StringComparer.OrdinalIgnoreCase);
        long size = 0;
        if (zip.Entries.Count == 0 || zip.Entries.Count > 20000) throw new IOException("Invalid runtime count.");
        foreach (var entry in zip.Entries) {
            if (!SafeName(entry.FullName) || result.ContainsKey(entry.FullName) ||
                entry.Length < 0 || entry.Length > Limit-size) throw new IOException("Invalid runtime member.");
            size += entry.Length;
            using (var stream = entry.Open()) result.Add(entry.FullName, Hash(stream));
        }
        foreach (string required in new [] {"python.exe","pythonw.exe","python313.dll","python3.dll","LICENSE.txt",
                    "Lib/os.py","Lib/venv/__init__.py","Lib/ensurepip/__init__.py","Lib/tkinter/__init__.py",
                    "DLLs/_tkinter.pyd","DLLs/_ssl.pyd","OGK-RUNTIME.json","OGK-UPSTREAM-ATTESTATION.json",
                    "licenses/LICENSE.cpython.txt"})
            if (!result.ContainsKey(required)) throw new IOException("Incomplete runtime.");
        return result;
    }

    private static string Companion() {
        string path = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, Name);
        Local(path); Parents(path); Ordinary(path, false);
        return path;
    }

    private static Stream ArchiveSource() {
#if CLOUD_SETUP
        return CloudPackage.Open("runtime.zip");
#else
        return new FileStream(Companion(), FileMode.Open, FileAccess.Read, FileShare.Read);
#endif
    }

    private static void WithArchive(Action<ZipArchive,Dictionary<string,string>> action) {
        if (BuildInfo.RuntimeSha256.Length != 64) throw new IOException("Runtime was not bound to setup.");
        using (var stream = ArchiveSource()) {
            if (stream.Length <= 0 || stream.Length > Limit || Hash(stream) != BuildInfo.RuntimeSha256)
                throw new IOException("Runtime digest mismatch.");
            stream.Position = 0;
            using (var zip = new ZipArchive(stream, ZipArchiveMode.Read, true)) action(zip, Entries(zip));
        }
    }

    internal static void CheckArchive() {
        WithArchive((zip, files) => {});
    }

    private static HashSet<string> Directories(IEnumerable<string> names) {
        var result = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (string name in names) {
            int index = name.LastIndexOf('/');
            while (index >= 0) {
                result.Add(name.Substring(0,index));
                index = name.LastIndexOf('/',index-1);
            }
        }
        return result;
    }

    private static string Relative(string root, string path) {
        return path.Substring(root.Length + 1).Replace('\\','/');
    }

    private static void VerifyTree(string root, Dictionary<string,string> files) {
        Local(root); Parents(root); Ordinary(root,true);
        var dirs = Directories(files.Keys);
        var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        var pending = new Stack<string>(); pending.Push(root);
        while (pending.Count != 0) {
            foreach (string path in Directory.GetFileSystemEntries(pending.Pop())) {
                string name = Relative(root,path);
                if (dirs.Contains(name)) { Ordinary(path,true); pending.Push(path); continue; }
                Ordinary(path,false);
                string expected;
                if (!files.TryGetValue(name,out expected) || HashFile(path) != expected || !seen.Add(name))
                    throw new IOException("Runtime tree changed.");
            }
        }
        if (seen.Count != files.Count) throw new IOException("Incomplete runtime tree.");
    }

    private static void DeleteVerified(string root, Dictionary<string,string> files) {
        VerifyTree(root,files);
        foreach (string name in files.Keys) {
            string path = Path.Combine(root,name.Replace('/','\\'));
            Parents(path); Ordinary(path,false);
            if (HashFile(path) != files[name]) throw new IOException("Runtime changed before removal.");
            File.Delete(path);
        }
        foreach (string name in Directories(files.Keys).OrderByDescending(p => p.Length)) {
            string path = Path.Combine(root,name.Replace('/','\\'));
            Ordinary(path,true); Directory.Delete(path,false);
        }
        Directory.Delete(root,false);
    }

    private static void ExtractNew(ZipArchive zip, Dictionary<string,string> files, string root) {
        Local(root); Parents(root);
        if (Directory.Exists(root) || File.Exists(root)) throw new IOException("Destination already exists.");
        string temporary = Path.Combine(Path.GetDirectoryName(root), "OGK-runtime-stage-"+Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(temporary);
        // Failure leaves only a distinctly named partial tree, never an active
        // runtime. Do not delete unknown or changed files after an error.
        foreach (ZipArchiveEntry entry in zip.Entries) {
            string path = Path.Combine(temporary,entry.FullName.Replace('/','\\'));
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            Parents(path);
            using (var target = new FileStream(path,FileMode.CreateNew,FileAccess.Write,FileShare.None))
            using (var source = entry.Open()) source.CopyTo(target);
        }
        VerifyTree(temporary,files);
        Directory.Move(temporary,root);
        VerifyTree(root,files);
    }

    internal static void Prepare(string root) {
        WithArchive((zip,files) => ExtractNew(zip,files,root));
    }

    internal static void Check(string root) {
        WithArchive((zip,files) => VerifyTree(root,files));
    }

#if CLOUD_SETUP
    internal static void RemoveCloudUser(string root) {
        string scoped = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                                     "OpenGuardKidsCloudLab", "python");
        if (root != scoped || Directory.Exists(Path.Combine(Path.GetDirectoryName(root), "View")))
            throw new IOException("Remove the verified Cloud UI first.");
        WithArchive((zip,files) => DeleteVerified(root,files));
    }
#endif

    internal static string UserPython() {
        if (Directory.Exists(UserRoot)) Check(UserRoot);
        else Prepare(UserRoot);
        return Path.Combine(UserRoot,"python.exe");
    }

    internal static void RemoveUser() {
        string ui = Path.Combine(Path.GetDirectoryName(UserRoot),"OpenGuardKidsLabUI");
        if (Directory.Exists(ui) || File.Exists(ui)) throw new IOException("Remove UI before its runtime.");
        WithArchive((zip,files) => DeleteVerified(UserRoot,files));
    }
}
