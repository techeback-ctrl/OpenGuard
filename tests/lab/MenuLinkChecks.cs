// Compile with MenuLink.cs only. Never access the real Start menu.
using System;
using System.IO;


class CloudPackage {
    public static void LocalFolder(string folder) { throw new InvalidOperationException(); }
    public static string Hash(Stream stream) { throw new InvalidOperationException(); }
}

class MenuLinkChecks {
    static int Main() {
        string folder = Path.Combine(Path.GetTempPath(), Guid.NewGuid().ToString("N"));
        string current = Path.Combine(folder, "OpenGuard Kids.lnk");
        string old = Path.Combine(folder, "OpenGuard Kids (Railway Lab).lnk");
        Directory.CreateDirectory(folder);
        try {
            if (MenuLink.Saved(folder)) return 1;
            File.WriteAllText(current, "");
            if (!MenuLink.Saved(folder)) return 2;
            File.Delete(current);
            File.WriteAllText(old, "");
            if (!MenuLink.Saved(folder)) return 3;
            Console.WriteLine("Fresh, current and legacy shortcut detection OK");
            return 0;
        } finally {
            File.Delete(current);
            File.Delete(old);
            Directory.Delete(folder);
        }
    }
}
