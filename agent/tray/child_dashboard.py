"""Child-only Windows UI. No pairing, quota sampling or service control."""
import multiprocessing
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from types import SimpleNamespace

from agent.tray.scm_client import (
    ScmAuditClient, ScmChildWebClient, ScmReportClient, ScmRequestClient, running_pid, service_pipe,
)


def require_standard_user():
    import win32api
    import win32con
    import win32security as security

    token = security.OpenProcessToken(win32api.GetCurrentProcess(), win32con.TOKEN_QUERY)
    try:
        session = security.GetTokenInformation(token, security.TokenSessionId)
        groups = security.GetTokenInformation(token, security.TokenGroups)
        # Include deny-only Administrators membership on filtered UAC tokens.
        if session <= 0 or any(security.ConvertSidToStringSid(sid) == "S-1-5-32-544"
                               for sid, _ in groups):
            raise PermissionError("An interactive standard account is required")
    finally:
        token.Close()


def dashboard_clients(name, pid, *, lookup=running_pid):
    from agent.service.audit_ipc import AuditPipeClient
    from agent.service.child_web_ipc import ChildWebPipeClient
    from agent.service.ipc import ReportPipeClient
    from agent.service.request_ipc import RequestPipeClient

    pipe = service_pipe(name)
    if type(pid) is not int or pid <= 0:
        raise ValueError("verified service required")

    def same_service(service):
        return pid if service == name and lookup(service) == pid else None

    def bound(provider, client):
        guarded = partial(client, before_send=lambda: same_service(name) == pid)
        return provider(name, pipe, lookup=same_service, client=guarded)

    return SimpleNamespace(report=bound(ScmReportClient, ReportPipeClient),
                           requests=bound(ScmRequestClient, RequestPipeClient),
                           audit=bound(ScmAuditClient, AuditPipeClient),
                           web=bound(ScmChildWebClient, ChildWebPipeClient))


def active(parent, stop):
    try:
        return parent is not None and parent.is_alive() and not stop.is_set()
    except (OSError, ValueError):
        return False


class DashboardWindow:
    def __init__(self, window, clients, *, on_close=None):
        from tkinter import ttk
        from agent.tray.audit import AuditPanel
        from agent.tray.child_web import WebSessionPanel
        from agent.tray.reports import ReportPanel
        from agent.tray.requests import RequestPanel

        self.window, self.closed, self.job = window, False, None
        self.panels = []
        window.title("OpenGuard Kids - Góc của em")
        window.geometry("660x620")
        window.protocol("WM_DELETE_WINDOW", self.close)
        window.bind("<Destroy>", self.destroyed, add="+")
        tabs = ttk.Notebook(window)
        self.on_close = on_close
        self.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="ogk-dashboard-ipc")
        try:
            for name, panel, source in (
                ("Báo cáo", ReportPanel, clients.report.read),
                ("Yêu cầu", RequestPanel, clients.requests),
                ("Lịch sử", AuditPanel, clients.audit.read_audit),
                ("Phiên web", WebSessionPanel, clients.web),
            ):
                view = panel(tabs, source, executor=self.worker)
                self.panels.append(view)
                tabs.add(view.frame, text=name)
            tabs.pack(fill="both", expand=True)
        except Exception:
            self.close()
            raise

    def tick(self, parent, stop, focus):
        self.job = None
        if self.closed:
            return
        if not active(parent, stop):
            self.close()
            return
        if focus.is_set():
            focus.clear()
            self.window.deiconify()
            self.window.lift()
        self.job = self.window.after(150, self.tick, parent, stop, focus)

    def close(self, *, destroy=True):
        if self.closed:
            return
        self.closed = True
        if self.on_close is not None:
            self.on_close()
        self.worker.shutdown(wait=False, cancel_futures=True)
        if self.job is not None:
            self.window.after_cancel(self.job)
            self.job = None
        for panel in self.panels:
            panel.dispose()
        if destroy:
            self.window.destroy()

    def destroyed(self, event):
        if event.widget is self.window:
            self.close(destroy=False)


def run_dashboard(name, pid, stop, focus):
    parent = multiprocessing.parent_process()
    if not active(parent, stop):
        return
    try:
        require_standard_user()

        def live_pid(service):
            return running_pid(service) if active(parent, stop) else None

        clients = dashboard_clients(name, pid, lookup=live_pid)
        if clients.report.lookup(name) is None:
            raise PermissionError("service changed")
        from agent.tray.brand import application_window

        root = application_window()
        root.withdraw()
        if not active(parent, stop):
            root.destroy()
            return
        board = DashboardWindow(root, clients, on_close=stop.set)
        try:
            board.tick(parent, stop, focus)
            if not board.closed:
                root.deiconify()
                root.mainloop()
        finally:
            board.close()
    except Exception:
        # The status window reports a generic failure. No raw IPC or Tk errors.
        raise SystemExit(1) from None
