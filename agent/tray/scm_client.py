"""Read-only SCM identity discovery; never start, stop or configure a service."""
import re

from agent.service.ipc import ReportPipeClient, UNAVAILABLE
from agent.service.quota_ipc import QuotaPipeClient
from agent.time.quota import safe_stop


def running_pid(name):
    import pywintypes
    import win32service as svc

    try:
        manager = svc.OpenSCManager(None,None,svc.SC_MANAGER_CONNECT)
    except pywintypes.error:
        return None
    try:
        try:
            handle = svc.OpenService(manager,name,svc.SERVICE_QUERY_STATUS|svc.SERVICE_QUERY_CONFIG)
        except pywintypes.error:
            return None
        try:
            config = svc.QueryServiceConfig(handle)
            state = svc.QueryServiceStatusEx(handle)
            if (config[0]!=svc.SERVICE_WIN32_OWN_PROCESS
                    or config[7].lower() not in ("localsystem","nt authority\\system")
                    or state["CurrentState"]!=svc.SERVICE_RUNNING):
                return None
            return state["ProcessId"] or None
        except pywintypes.error:
            return None
        finally:
            svc.CloseServiceHandle(handle)
    finally:
        svc.CloseServiceHandle(manager)


def service_pipe(name):
    if not isinstance(name,str) or not re.fullmatch(r"OpenGuardKidsLab(?:-[a-f0-9]{32})?",name):
        raise ValueError("explicit OGK Lab service name required")
    return "ogk-report-"+(name.split("-")[-1] if "-" in name else "lab")


class ScmReportClient:
    """Resolve PID on each read and reject a reply if SCM identity changed."""
    def __init__(self,name,pipe,*,lookup=running_pid,client=ReportPipeClient):
        expected = service_pipe(name)
        if pipe!=expected:
            raise ValueError("pipe does not match configured service")
        self.name,self.pipe,self.lookup,self.client = name,pipe,lookup,client

    def read(self,period):
        try:
            pid = self.lookup(self.name)
            if type(pid) is not int or pid<=0:
                return UNAVAILABLE.copy()
            value = self.client(self.pipe,pid).read(period)
            return value if self.lookup(self.name)==pid else UNAVAILABLE.copy()
        except (OSError,ValueError):
            return UNAVAILABLE.copy()

class ScmQuotaClient(ScmReportClient):
    def __init__(self,name,pipe,*,lookup=running_pid,client=QuotaPipeClient):
        super().__init__(name,pipe,lookup=lookup,client=client)

    def observe(self,sample):
        try:
            pid = self.lookup(self.name)
            if type(pid) is not int or pid<=0:
                return safe_stop("ipc_unavailable")
            view = self.client(self.pipe+"-quota",pid).observe(sample)
            return view if self.lookup(self.name)==pid else safe_stop("ipc_unavailable")
        except (OSError,ValueError):
            return safe_stop("ipc_unavailable")


class ScmRequestClient(ScmReportClient):
    def __init__(self,name,pipe,*,lookup=running_pid,client=None):
        from agent.service.request_ipc import RequestPipeClient

        super().__init__(name,pipe,lookup=lookup,client=client or RequestPipeClient)

    def _call(self,operation,fallback,*args):
        try:
            pid=self.lookup(self.name)
            if type(pid) is not int or pid<=0:
                return fallback.copy()
            value=getattr(self.client(self.pipe,pid),operation)(*args)
            return value if self.lookup(self.name)==pid else fallback.copy()
        except (OSError,ValueError):
            return fallback.copy()

    def list(self):
        from agent.sync.request_source import UNAVAILABLE

        return self._call("list",UNAVAILABLE)

    def submit(self,data):
        from agent.sync.request_source import SUBMIT_UNAVAILABLE

        return self._call("submit",SUBMIT_UNAVAILABLE,data)


class ScmSetupClient(ScmReportClient):
    def __init__(self,name,pipe,*,lookup=running_pid,client=None):
        from agent.service.setup_ipc import SetupClient

        super().__init__(name,pipe,lookup=lookup,client=client or SetupClient)
        self.verified_pid = None

    def _call(self,operation,*args):
        from agent.service.setup_ipc import UNAVAILABLE

        self.verified_pid = None
        try:
            pid=self.lookup(self.name)
            if type(pid) is not int or pid<=0:
                return UNAVAILABLE.copy()
            value=getattr(self.client(self.pipe+"-setup",pid),operation)(*args)
            if self.lookup(self.name)!=pid:
                return UNAVAILABLE.copy()
            self.verified_pid = pid
            return value
        except (OSError,ValueError):
            return UNAVAILABLE.copy()

    def status(self):
        return self._call("status")

    def pair(self,code,consent):
        return self._call("pair",code,consent)


class ScmAuditClient(ScmRequestClient):
    def __init__(self,name,pipe,*,lookup=running_pid,client=None):
        from agent.service.audit_ipc import AuditPipeClient
        super().__init__(name,pipe,lookup=lookup,client=client or AuditPipeClient)

    def read_audit(self,page):
        from agent.sync.audit_source import UNAVAILABLE
        return self._call("read_audit",UNAVAILABLE,page)


class ScmChildWebClient(ScmAuditClient):
    def __init__(self,name,pipe,*,lookup=running_pid,client=None):
        from agent.service.child_web_ipc import ChildWebPipeClient

        super().__init__(name,pipe,lookup=lookup,client=client or ChildWebPipeClient)

    def issue_web(self,consent,current=None):
        from shared.child_web import UNAVAILABLE
        return self._call("issue_web",UNAVAILABLE,consent,current)
