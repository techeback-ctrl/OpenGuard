using System;
using System.IO;
using System.Reflection;

class SetupFolderChecks {
    static int Main(string[] args) {
        var assembly = Assembly.LoadFile(Path.GetFullPath(args[0]));
        var test = assembly.GetType("UserActions").GetMethod("CanInitialize",
            BindingFlags.Static | BindingFlags.NonPublic);
        if (test == null) return 1;
        var root = Path.Combine(Path.GetTempPath(), Guid.NewGuid().ToString("N"));
        var stage = Path.Combine(root, "OGK-runtime-stage-" + Guid.NewGuid().ToString("N"));
        var marker = Path.Combine(root, "service.txt");
        var unknown = Path.Combine(root, "other");
        Func<bool> allowed = () => (bool)test.Invoke(null, new object[] { root });
        Directory.CreateDirectory(root);
        try {
            if (!allowed()) return 2;
            Directory.CreateDirectory(stage);
            if (!allowed()) return 3;
            File.WriteAllText(marker, "fixture");
            if (allowed()) return 4;
            File.Delete(marker);
            Directory.CreateDirectory(unknown);
            if (allowed()) return 5;
            Console.WriteLine("Empty, staging-only, marker and unrelated folder OK");
            return 0;
        } finally {
            File.Delete(marker);
            if (Directory.Exists(unknown)) Directory.Delete(unknown);
            if (Directory.Exists(stage)) Directory.Delete(stage);
            Directory.Delete(root);
        }
    }
}
