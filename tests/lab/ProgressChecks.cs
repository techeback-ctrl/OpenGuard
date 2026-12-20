// Compile with SetupProgress.cs. Local child only, no elevation or service.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Reflection;

class ProgressChecks {
    static void Require(bool condition) {
        if (!condition) throw new Exception("Progress check failed");
    }

    static void CheckPlan(string action, string keys) {
        var plan = new SetupProgress(action);
        string[] stages = keys.Split(' ');
        Require(plan.Percent == 0 && plan.Count == stages.Length);
        for (int i = 0; i < stages.Length; i++) {
            plan.Enter(stages[i]);
            plan.Enter(stages[0]);
            plan.Enter("invalid");
            Require(plan.Key == stages[i] && plan.Current.Length > 0);
            Require(plan.Percent == 100 * i / stages.Length && plan.Percent < 100);
        }
        plan.Succeeded();
        Require(plan.Percent == 100);
    }

    static void VerifySignals() {
        using (var channel = new AdminProgress())
        using (var second = new AdminProgress()) {
            var changes = new List<string>();
            var start = new ProcessStartInfo(Assembly.GetExecutingAssembly().Location, channel.Id) {
                UseShellExecute = false, CreateNoWindow = true
            };
            using (var child = Process.Start(start)) {
                channel.Observe(child, changes.Add);
                Require(child.ExitCode == 0);
            }
            Require(string.Join(" ", changes) == "confirm verify extract environment register start");
            channel.Drain(key => Require(false));
            second.Drain(key => Require(false));
            Require(!AdminProgress.Valid("bad") && !AdminProgress.Valid(channel.Id + "x"));
        }
    }

    static int Main(string[] args) {
        if (args.Length == 1) {
            foreach (var key in "confirm verify verify extract environment register start unknown".Split(' '))
                AdminProgress.Send(args[0], key);
            return 0;
        }
        CheckPlan("install","package server files view uac confirm verify extract environment register start open");
        CheckPlan("server","package server");
        CheckPlan("open","package check open");
        CheckPlan("start","package server check uac confirm verify start open");
        CheckPlan("stop","package check uac confirm verify stop");
        CheckPlan("remove","package check uac confirm verify remove cleanup");
        Require(SetupProgress.Duration(TimeSpan.FromSeconds(3665)) == "61:05");
        VerifySignals();
        Console.WriteLine("Six plans, elapsed clock, cross-process events and isolation OK");
        return 0;
    }
}
