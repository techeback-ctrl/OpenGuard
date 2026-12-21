using System;
using Microsoft.Win32;

internal static class EdgeTrialChecks {
    static void Main() {
        var name = @"Software\OGK-Edge-Trial-" + Guid.NewGuid().ToString("N");
        using (var root = Registry.CurrentUser.CreateSubKey(name)) {
            using (var lease = new TrialLease(root)) {
                lease.Apply();
                using (var edge = root.OpenSubKey("Edge")) {
                    if ((string)edge.GetValue("DnsOverHttpsMode") != "off") throw new Exception();
                    using (var list = edge.OpenSubKey("URLBlocklist"))
                        if ((string)list.GetValue("1") != "*") throw new Exception();
                }
            }
            if (root.OpenSubKey("Edge") != null) throw new Exception();
            using (var existing = root.CreateSubKey("Edge")) {
                existing.SetValue("Other", "keep");
                try {
                    using (var lease = new TrialLease(root)) lease.Apply();
                    throw new Exception("must refuse existing configuration");
                } catch (InvalidOperationException) {}
                if ((string)existing.GetValue("Other") != "keep") throw new Exception();
            }
            root.DeleteSubKey("Edge");
        }
        Registry.CurrentUser.DeleteSubKey(name);
        Console.WriteLine("Private registry apply, rollback and existing-policy guard passed.");
    }
}
