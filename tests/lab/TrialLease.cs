using System;
using Microsoft.Win32;
using System.Security.AccessControl;
using System.Linq;

internal sealed class TrialLease : IDisposable {
    readonly RegistryKey parent;
    RegistryKey edge;
    const string Doh = "DnsOverHttpsMode";
    static readonly string[] Allow = {
        "edu", "edu.vn", ".portal.hcmus.edu.vn", ".student.hcmus.edu.vn",
        ".tongdai111.vn", ".bvhttdl.gov.vn",
        ".openguard-server-openguard-lab.up.railway.app",
        "school.test", "emergency.test", "ogk-server.test", "ogk-status.test"
    };
    static readonly string[] Block = { "*" };

    internal TrialLease(RegistryKey root) { parent = root; }

    static RegistryKey Make(RegistryKey root, string key) {
        using (var existing = root.OpenSubKey(key))
            if (existing != null) throw new InvalidOperationException("Existing policy");
        return root.CreateSubKey(key, RegistryKeyPermissionCheck.ReadWriteSubTree, RegistryOptions.Volatile);
    }

    internal void Apply() {
        edge = Make(parent, "Edge");
        Write("URLAllowlist", Allow);
        edge.SetValue(Doh, "off", RegistryValueKind.String);
        Write("URLBlocklist", Block);
    }

    void Write(string name, string[] values) {
        using (var key = Make(edge, name))
            for (int i = 0; i < values.Length; i++) {
                var number = (i+1).ToString();
                key.SetValue(number, values[i], RegistryValueKind.String);
                if (!values[i].Equals(key.GetValue(number))) throw new InvalidOperationException();
            }
    }

    void Remove(string name, string[] values) {
        using (var key = edge.OpenSubKey(name, true)) {
            if (key == null) return;
            for (int i = 0; i < values.Length; i++) {
                var number = (i+1).ToString();
                if (values[i].Equals(key.GetValue(number))) key.DeleteValue(number, false);
            }
            if (key.ValueCount != 0 || key.SubKeyCount != 0) return;
        }
        edge.DeleteSubKey(name, false);
    }

    public void Dispose() {
        if (edge == null) return;
        using (edge) {
            Remove("URLBlocklist", Block);
            if ("off".Equals(edge.GetValue(Doh))) edge.DeleteValue(Doh, false);
            Remove("URLAllowlist", Allow);
            if (edge.ValueCount != 0 || edge.SubKeyCount != 0) return;
        }
        parent.DeleteSubKey("Edge", false);
        edge = null;
    }
}
