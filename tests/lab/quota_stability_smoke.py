"""Local Windows pipes and hidden Tk, synthetic data only. No SCM or desktop actions."""
import os
import time
import tkinter as tk
import uuid
from concurrent.futures import ThreadPoolExecutor
from threading import Event

from agent.policy.app_rules import AppDecision
from agent.service.ipc import caller, service_pipe
from agent.service.quota_ipc import QuotaPipe, QuotaPipeClient
from agent.time.quota import safe_stop
from agent.tray.quota import QuotaPanel
from agent.tray.scm_client import ScmQuotaClient


def observe(sample):
    if sample == 3:
        return safe_stop("time_or_visibility_unavailable")
    return dict(safe_stop("quota_available"), mode="allowed", remaining_sec=60-sample//5)


def check_timer(client, pending):
    root = tk.Tk()
    root.withdraw()
    ui = QuotaPanel(root, client.observe, None)
    readings = []
    try:
        for index in range(10):
            start = time.monotonic()
            ui.show(client.observe(index))
            root.update_idletasks()
            readings.append(ui.timer.cget("text"))
            if index == 3:
                assert ui.view["mode"] == "safe_stop" and "xác minh" in ui.status.cget("text")
            assert not pending.done()
            time.sleep(max(0, 0.2-(time.monotonic()-start)))
        assert readings == ["01:00"]*5 + ["00:59"]*5, readings
        ui.show(safe_stop("session_inactive"))
        assert ui.timer.cget("text") == "--:--"
    finally:
        ui.dispose()
        root.destroy()
    print("Windows named pipes and Tk: 10/10 samples, bounded hold, immediate session stop")


def main():
    name = "OpenGuardKidsLab-" + uuid.uuid4().hex
    base, who = service_pipe(name), caller()
    client = ScmQuotaClient(name, base, lookup=lambda _: os.getpid())
    stop, entered, release, sampling, reading = (Event() for _ in range(5))

    def slow(_):
        entered.set()
        assert release.wait(7)
        return AppDecision("allow", "ordinary_allowed")

    timer = QuotaPipe(base+"-quota", *who, observe)
    policy = QuotaPipe(base+"-app-policy", *who, None, slow)
    with ThreadPoolExecutor(3) as pool:
        workers = [pool.submit(pipe.serve, stop, ready) for pipe, ready in ((timer, sampling), (policy, reading))]
        try:
            assert sampling.wait(3) and reading.wait(3)
            assert QuotaPipeClient(timer.name, os.getpid()).app_status("fixture.exe") == "safe_stop"
            assert QuotaPipeClient(policy.name, os.getpid()).observe(0) == safe_stop("ipc_unavailable")
            pending = pool.submit(client.app_status, "fixture.exe")
            assert entered.wait(2)
            check_timer(client, pending)
            release.set()
            assert pending.result(2) == "allow"
        finally:
            release.set()
            stop.set()
        for job in workers:
            job.result(3)


if __name__ == "__main__":
    main()
