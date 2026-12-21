"""Read-only SCM identity discovery; never start, stop or configure a service."""
from threading import Lock

from agent.service.ipc import ReportPipeClient, UNAVAILABLE, service_pipe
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
    def __init__(self,name,pipe,*,lookup=running_pid,client=QuotaPipeClient,confirmed=None):
        super().__init__(name,pipe,lookup=lookup,client=client)
        self.confirmed = confirmed
        self.quota_lock = Lock()
        self.policy_lock = Lock()

    def _current(self, pid):
        return (self.confirmed is None or self.confirmed() == pid) and self.lookup(self.name) == pid

    def read_notice(self):
        try:
            pid=self.lookup(self.name)
            if type(pid) is not int or pid<=0 or not self._current(pid):
                return {"notice":None}
            channel=self.client(self.pipe,pid,before_send=lambda:self._current(pid))
            value=channel.read_notice()
            return value if self._current(pid) else {"notice":None}
        except (OSError,ValueError):
            return {"notice":None}

    def observe(self,sample):
        with self.quota_lock:
            return self._observe(sample)

    def app_status(self, app):
        with self.policy_lock:
            try:
                pid = self.lookup(self.name)
                if type(pid) is not int or pid <= 0 or not self._current(pid):
                    return "safe_stop"
                channel = self.client(self.pipe+"-app-policy", pid, before_send=lambda: self._current(pid))
                decision = channel.app_status(app)
                return decision if self._current(pid) else "safe_stop"
            except (OSError, ValueError):
                return "safe_stop"

    def read_schedule(self):
        with self.policy_lock:
            pid = self.lookup(self.name)
            if type(pid) is not int or pid <= 0 or not self._current(pid):
                return None
            channel = self.client(self.pipe+"-app-policy", pid, before_send=lambda: self._current(pid))
            bits = channel.read_schedule()
            return bits if self._current(pid) else None

    def _observe(self,sample):
        try:
            pid = self.lookup(self.name)
            if type(pid) is not int or pid<=0 or (self.confirmed is not None and self.confirmed() != pid):
                return safe_stop("ipc_unavailable")
            channel = self.client(self.pipe+"-quota", pid, before_send=lambda: self._current(pid))
            view = channel.observe(sample)
            return view if self._current(pid) else safe_stop("ipc_unavailable")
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

    def read_notice(self):
        return self._call("read_notice",{"notice":None})

    def list(self,page=1):
        from agent.sync.request_source import UNAVAILABLE

        return self._call("list",UNAVAILABLE,*(() if page==1 else (page,)))

    def submit(self,data):
        from agent.sync.request_source import SUBMIT_UNAVAILABLE

        return self._call("submit",SUBMIT_UNAVAILABLE,data)


class ScmSetupClient(ScmReportClient):
    def __init__(self,name,pipe,*,lookup=running_pid,client=None):
        from agent.service.setup_ipc import SetupClient

        super().__init__(name,pipe,lookup=lookup,client=client or SetupClient)
        self._verified = (None, None)
        self._channel_lock = Lock()

    @property
    def verified_pid(self):
        return self._verified[0]

    def quota_pid(self):
        pid, phase = self._verified
        return pid if phase == "running" else None

    def read_web_notice(self, *, wait=False):
        """Read only the two DNS flags without changing the verified pairing state."""
        # The existing setup pipe serves one connection. Skip background probes if busy.
        if not self._channel_lock.acquire(timeout=1 if wait else 0):
            return None
        try:
            return self._web_notice()
        finally:
            self._channel_lock.release()

    def _web_notice(self):
        pid = self.quota_pid()

        def current():
            return pid == self.quota_pid() and self.lookup(self.name) == pid

        try:
            if type(pid) is not int or pid <= 0 or not current():
                return None
            channel = self.client(self.pipe + "-setup", pid, before_send=current)
            value = channel.exchange({"operation": "web_notice"})
            if (current() and isinstance(value, dict) and set(value) == {"quota", "recent"}
                    and all(type(flag) is bool for flag in value.values())):
                return value
        except (OSError, ValueError):
            pass
        return None

    def _call(self,operation,*args):
        from agent.service.setup_ipc import UNAVAILABLE

        confirmed = (None, None)
        try:
            pid=self.lookup(self.name)
            if type(pid) is not int or pid<=0:
                return UNAVAILABLE.copy()
            if operation == "pair" and (self._verified != (pid, "waiting") or args[1] is not True):
                return UNAVAILABLE.copy()
            channel = self.client(self.pipe+"-setup", pid, before_send=lambda: self.lookup(self.name) == pid)
            value = getattr(channel, operation)(*args)
            if self.lookup(self.name)!=pid or value == UNAVAILABLE:
                return UNAVAILABLE.copy()
            phase = "running" if value["paired"] else "waiting"
            confirmed = (pid, phase if value.get("runtime") == phase else None)
            return value
        except (OSError,ValueError):
            return UNAVAILABLE.copy()
        finally:
            self._verified = confirmed

    def status(self):
        with self._channel_lock:
            return self._call("status")

    def pair(self,code,consent):
        with self._channel_lock:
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
