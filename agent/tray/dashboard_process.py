"""Own a single child process without passing Tk objects, credentials or reports."""
import multiprocessing

from agent.tray.child_dashboard import run_dashboard
from agent.tray.scm_client import service_pipe


class DashboardProcess:
    def __init__(self, service, setup, *, context=None, target=run_dashboard):
        service_pipe(service)
        self.service, self.setup = service, setup
        self.pid = None
        self.context = context or multiprocessing.get_context("spawn")
        self.target = target
        self.device = self.process = self.stop = self.focus = None

    def bind_device(self, device):
        pid = self.setup.verified_pid if device else None
        if (device, pid) != (self.device, self.pid):
            self.close()
            self.device, self.pid = device, pid

    def open(self):
        if not self.device or type(self.pid) is not int or self.pid <= 0:
            return False
        self.reap()
        if self.process is not None:
            if self.stop.is_set():
                return False
            self.focus.set()
            return True
        try:
            stop, focus = self.context.Event(), self.context.Event()
            process = self.context.Process(name="OGKChildDashboard", target=self.target,
                                           args=(self.service, self.pid, stop, focus), daemon=False)
            process.start()
        except (OSError, ValueError, RuntimeError):
            return False
        self.process, self.stop, self.focus = process, stop, focus
        return True

    def close(self):
        if self.process is not None:
            self.stop.set()

    def reap(self):
        process = self.process
        if process is None or process.is_alive():
            return None
        process.join(0)
        code = process.exitcode
        process.close()
        self.process = self.stop = self.focus = None
        return code
