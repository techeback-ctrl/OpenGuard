using System;
using System.IO;
using System.Diagnostics;
using System.Security.Principal;
using System.Threading;
using System.Threading.Tasks;

// The only control channel is the anonymous pipe inherited from the verified Core.
// No arbitrary shell commands, domain names, network packets or account data cross it.
internal static class RouteHost {
    static readonly object state = new object();
    static bool wanted, flush, done;
    static long seen;
    static readonly Stopwatch clock = Stopwatch.StartNew();
    static readonly AutoResetEvent changed = new AutoResetEvent(false);

    static void Read() {
        try {
            using (var input = new StreamReader(Console.OpenStandardInput())) {
                for (;;) {
                    string line = input.ReadLine();
                    lock (state) {
                        if (line == "release") wanted = false;
                        else if (line == "apply" || line == "flush") wanted = flush = true;
                        else if (line != "hold") return;
                        seen = clock.ElapsedMilliseconds;
                    }
                    changed.Set();
                }
            }
        } finally {
            lock (state) done = true;
            changed.Set();
        }
    }

    static void Serve(DnsCommands dns) {
        bool installed = false;
        long verify = 0;
        for (;;) {
            changed.WaitOne(500);
            bool enable, refresh;
            lock (state) {
                if (done) return;
                enable = wanted && clock.ElapsedMilliseconds - seen < 4500;
                refresh = flush;
                flush = false;
            }
            if (!enable) {
                if (installed) {
                    Console.WriteLine("off");
                    dns.Restore();
                }
                installed = false;
                continue;
            }
            if (!installed) {
                dns.Apply();
                installed = true;
                verify = 0;
            } else if (refresh) dns.Flush();
            if (clock.ElapsedMilliseconds >= verify) {
                if (!dns.Active()) throw new InvalidOperationException();
                Console.WriteLine("active");
                verify = clock.ElapsedMilliseconds + 5000;
            }
        }
    }

    static bool Restore(DnsCommands dns) {
        for (int i=0; i<3; i++) {
            try { dns.Restore(); return true; }
            catch { Thread.Sleep(400); }
        }
        return false;
    }

    static int Main(string[] args) {
        try {
            if (args.Length == 1 && args[0] == "--probe") {
                using (var check = new DnsCommands(Guid.NewGuid())) return check.Empty() ? 0 : 1;
            }
            Guid id;
            if (args.Length != 1 || !Guid.TryParseExact(args[0], "N", out id)) return 2;
            using (var token = WindowsIdentity.GetCurrent())
                if (!token.IsSystem || Process.GetCurrentProcess().SessionId != 0) return 3;
            var reader = new Thread(Read) { IsBackground = true };
            reader.Start();
            using (var dns = new DnsCommands(id)) {
                dns.Restore();
                try { Serve(dns); }
                finally { if (!Restore(dns)) throw new InvalidOperationException(); }
            }
            return 0;
        } catch { return 4; }
    }
}
