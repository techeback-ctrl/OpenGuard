using System;
using System.IO;

// Names are fixed on both sides of UAC. Configuration, identity and the SYSTEM
// vault never enter the backup or the rollback deletion list.
internal static class UpdateFiles {
    static readonly string[] UserParts = { "ui.pyz", "View", "python" };
    static readonly string[] CoreParts = { "Installer", "Delivery", @"Core\python", @"Core\core-stage.json" };

    static void Move(string from, string to) {
        CloudPackage.LocalFolder(Path.GetDirectoryName(from));
        CloudPackage.LocalFolder(Path.GetDirectoryName(to));
        var attributes = File.GetAttributes(from);
        if ((attributes & FileAttributes.ReparsePoint) != 0) throw new IOException();
        if ((attributes & FileAttributes.Directory) != 0) Directory.Move(from, to);
        else File.Move(from, to);
    }

    static void Restore(string root, string backup, string[] parts) {
        CloudPackage.LocalFolder(backup);
        foreach (string part in parts) {
            string saved = Path.Combine(backup, Path.GetFileName(part));
            if (!File.Exists(saved) && !Directory.Exists(saved)) continue;
            string target = Path.Combine(root, part);
            CloudPackage.LocalFolder(Path.GetDirectoryName(target));
            if (Directory.Exists(target)) RemovalFiles.Folder(root, part);
            else File.Delete(target);
            Move(saved, target);
        }
        Directory.Delete(backup, false);
    }

    internal static void Replace(string root, bool core, Action apply, Action beforeRollback) {
        CloudPackage.LocalFolder(root);
        string[] parts = core ? CoreParts : UserParts;
        string backup = Path.Combine(root, "Update.previous");
        string done = Path.Combine(root, "Update.done");
        RemovalFiles.Folder(root, "Update.done");
        if (Directory.Exists(backup)) Restore(root, backup, parts);
        var missing = new System.Collections.Generic.List<string>();
        Directory.CreateDirectory(backup);
        try {
            foreach (string part in parts) {
                string source = Path.Combine(root, part);
                // A missing UI component can be rebuilt. Never skip a missing Core component.
                if (!core) {
                    try { File.GetAttributes(source); }
                    catch (FileNotFoundException) { missing.Add(part); continue; }
                }
                Move(source, Path.Combine(backup, Path.GetFileName(part)));
            }
            apply();
        } catch {
            beforeRollback();
            Restore(root, backup, parts);
            foreach (string part in missing) {
                if (part == "ui.pyz") File.Delete(Path.Combine(root, part));
                else RemovalFiles.Folder(root, part);
            }
            throw;
        }
        // The elevated child may already have committed. A locked obsolete file
        // must not roll the UI back to a build different from the running Core.
        try {
            Directory.Move(backup, done);
            RemovalFiles.Folder(root, "Update.done");
        } catch (IOException) { }
          catch (UnauthorizedAccessException) { }
    }
}
