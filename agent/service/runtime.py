"""Compose a caller-owned Agent network/retention runtime and read-only local IPC."""
import threading

from agent.service.ipc import ReportPipe
from agent.sync.report_source import ChildReportSource
from agent.sync.runtime import AgentSyncRuntime


class ServiceRuntime:
    def __init__(self,sync,transport,credentials,pipe,user_sid,session,retention_interval=60):
        self.sync = AgentSyncRuntime(sync,retention_interval)
        self.credentials = credentials
        source = ChildReportSource(transport,credentials,sync.outbox)
        self.pipe = ReportPipe(pipe,user_sid,session,source.read)

    def run(self,stop,ready):
        errors = []

        def serve():
            try:
                self.pipe.serve(stop,ready)
            except Exception:
                errors.append("IPC startup/runtime failed")
                stop.set()
                ready.set()

        worker = threading.Thread(target=serve,name="ogk-readonly-ipc")
        worker.start()
        try:
            if not ready.wait(5) or errors:
                raise RuntimeError("read-only IPC unavailable")
            return self.sync.run(stop,self.credentials)
        finally:
            stop.set()
            worker.join(15)
            if worker.is_alive():
                raise RuntimeError("IPC shutdown incomplete")
