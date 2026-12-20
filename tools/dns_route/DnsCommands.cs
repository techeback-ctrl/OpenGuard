using System;
using System.Collections.Generic;
using System.Linq;
using System.Diagnostics;
using System.IO;
using System.Management.Automation;
using System.Management.Automation.Runspaces;
using System.Net;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.ServiceProcess;
using System.Threading;
using System.Windows.Forms;

internal sealed class DnsCommands : IDisposable {
    readonly Runspace space;
    readonly string label;
    internal DnsCommands(Guid id) {
        label = "OpenGuard DNS " + id.ToString("N");
        var modules = Path.Combine(Environment.SystemDirectory, @"WindowsPowerShell\v1.0\Modules");
        Environment.SetEnvironmentVariable("PSModulePath", modules);
        space = RunspaceFactory.CreateRunspace();
        space.Open();
        Call("Import-Module", "Name", Path.Combine(modules, @"DnsClient\DnsClient.psd1"));
    }

    PSObject[] Call(string command, params object[] args) {
        using (var ps = PowerShell.Create()) {
            ps.Runspace = space;
            ps.AddCommand(command);
            for (int i=0; i<args.Length; i+=2) ps.AddParameter((string)args[i], args[i+1]);
            ps.AddParameter("ErrorAction", "Stop");
            var result = ps.Invoke().ToArray();
            if (ps.HadErrors) throw new InvalidOperationException(command);
            return result;
        }
    }

    internal bool Empty() {
        return Call("Get-DnsClientNrptRule").Length == 0 &&
               Call("Get-DnsClientNrptPolicy", "Effective", true).Length == 0;
    }

    internal void Apply() {
        if (!Empty()) throw new InvalidOperationException();
        Call("Add-DnsClientNrptRule", "Namespace", new string[]{"."}, "NameServers",
             new string[]{"127.0.0.1","::1"}, "DisplayName", label, "Comment", label, "Confirm", false);
        Call("Clear-DnsClientCache");
    }

    internal void Flush() { Call("Clear-DnsClientCache"); }

    internal bool Active() {
        var rules = Call("Get-DnsClientNrptRule");
        return rules.Length == 1 && Owned(rules[0]) && Call("Get-DnsClientNrptPolicy", "Effective", true).Length == 1;
    }

    static string Value(PSObject rule, string key) {
        return Convert.ToString(rule.Properties[key].Value);
    }

    internal bool Owned(PSObject rule) {
        return Value(rule,"DisplayName")==label && Value(rule,"Comment")==label
            && ((string[])LanguagePrimitives.ConvertTo(rule.Properties["Namespace"].Value,typeof(string[])))
                .SequenceEqual(new string[]{"."})
            && ((string[])LanguagePrimitives.ConvertTo(rule.Properties["NameServers"].Value,typeof(string[])))
                .SelectMany(v => v.Split(new char[]{',',';', ' '}, StringSplitOptions.RemoveEmptyEntries))
                .Select(v => IPAddress.Parse(v).ToString()).OrderBy(v=>v)
                .SequenceEqual(new string[]{"127.0.0.1","::1"}.OrderBy(v=>v));
    }

    internal void Restore() {
        foreach (var rule in Call("Get-DnsClientNrptRule")) {
            if (!Owned(rule)) continue;
            Call("Remove-DnsClientNrptRule","Name",Value(rule,"Name"),"Force",true,"Confirm",false);
            Call("Clear-DnsClientCache");
        }
        if (Call("Get-DnsClientNrptRule").Any(Owned)) throw new InvalidOperationException();
    }

    public void Dispose() { space.Dispose(); }
}
