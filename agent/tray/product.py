"""Windows Lab Status UI, separate child dashboard and normal close semantics."""
import argparse
from types import SimpleNamespace

from agent.tray.notification import NotificationIcon,VisibleSampler
from agent.tray.quota import QuotaPanel
from agent.tray.reports import ReportPanel
from agent.tray.requests import RequestPanel
from agent.tray.scm_client import ScmSetupClient,ScmReportClient,ScmQuotaClient,ScmRequestClient,ScmAuditClient,ScmChildWebClient
from agent.tray.setup import SetupPanel
from agent.time.windows_session import WindowsSampler


def child_enabled(button):
    return bool(button.instate(("!disabled",)))


class ProductWindow:
    def __init__(self,window,clients):
        from tkinter import ttk

        self.window,self.clients=window,clients
        window.title("OpenGuard Kids - Trạng thái")
        window.geometry("660x420")
        window.minsize(420,320)
        self.icon=NotificationIcon()
        self.quota,self.child,self.job=None,None,None
        self.child_panels=()
        self.closed=False
        self.setup=SetupPanel(window,clients.setup,self.on_state)
        self.setup.frame.pack(fill="x")
        self.icon_notice=ttk.Label(window,wraplength=560)
        self.icon_notice.pack(fill="x",padx=12)
        self.child_button=ttk.Button(window,text="Mở Góc của em",command=self.open_child,state="disabled")
        self.child_button.pack(pady=8)
        window.protocol("WM_DELETE_WINDOW",self.close)
        window.bind("<Destroy>",self.destroyed,add="+")
        self.tick()

    def on_state(self,model):
        if not hasattr(self,"child_button") or self.closed:
            return
        running=model["runtime"]=="running" and model["paired"]
        self.child_button.state(("!disabled",) if running else ("disabled",))
        if running and self.quota is None:
            sampler=VisibleSampler(WindowsSampler(self.window.winfo_id()),self.icon)
            self.quota=QuotaPanel(self.window,self.clients.quota.observe,sampler)
            self.quota.frame.pack(fill="x")
        if not running:
            if self.quota is not None:
                self.quota.dispose()
                self.quota.frame.destroy()
                self.quota=None
            self.close_child()

    def open_child(self):
        import tkinter as tk
        from tkinter import ttk

        if self.closed or not child_enabled(self.child_button):
            return
        if self.child is not None:
            self.child.lift()
            return
        child=tk.Toplevel(self.window)
        self.child=child
        child.title("OpenGuard Kids - Góc của em")
        child.geometry("660x620")
        child.protocol("WM_DELETE_WINDOW",self.close_child)
        child.bind("<Destroy>",self.child_destroyed,add="+")
        tabs=ttk.Notebook(child)
        reports=ReportPanel(tabs,self.clients.report.read)
        requests=RequestPanel(tabs,self.clients.requests)
        self.child_panels=(reports,requests)
        tabs.add(reports.frame,text="Báo cáo")
        tabs.add(requests.frame,text="Yêu cầu")
        if getattr(self.clients,"audit",None) is not None:
            from agent.tray.audit import AuditPanel
            audit=AuditPanel(tabs,self.clients.audit.read_audit)
            self.child_panels=(*self.child_panels,audit)
            tabs.add(audit.frame,text="Lịch sử")
        if getattr(self.clients,"web",None) is not None:
            from agent.tray.child_web import WebSessionPanel
            web=WebSessionPanel(tabs,self.clients.web)
            self.child_panels=(*self.child_panels,web)
            tabs.add(web.frame,text="Phiên web")
        tabs.pack(fill="both",expand=True)

    def child_destroyed(self,event):
        if event.widget is self.child:
            self.child=None
            for panel in self.child_panels:
                panel.dispose()
            self.child_panels=()

    def close_child(self):
        child,self.child=self.child,None
        panels,self.child_panels=self.child_panels,()
        for panel in panels:
            panel.dispose()
        if child is not None:
            child.destroy()

    def tick(self):
        if self.closed:
            return
        if self.icon.poll():
            self.window.deiconify()
            self.window.lift()
        message=("Biểu tượng Notification Area đang hoạt động."
                 if self.icon.ready else "Không xác nhận được biểu tượng. OGK tạm dừng quan sát và hạn chế.")
        self.icon_notice.configure(text=message)
        self.job=self.window.after(200,self.tick)

    def dispose(self,*,destroy_widgets=True):
        if self.closed:
            return
        self.closed=True
        job,self.job=self.job,None
        if job is not None:
            self.window.after_cancel(job)
        self.close_child()
        self.setup.dispose()
        quota,self.quota=self.quota,None
        if quota is not None:
            quota.dispose()
        self.icon.close()
        if destroy_widgets:
            for widget in (self.setup.frame,self.icon_notice,self.child_button):
                widget.destroy()
            if quota is not None:
                quota.frame.destroy()

    def close(self):
        self.dispose()
        self.window.destroy()

    def destroyed(self,event):
        if event.widget is self.window:
            self.dispose(destroy_widgets=False)


def clients_for(service_name):
    pipe="ogk-report-"+(service_name.split("-")[-1] if "-" in service_name else "lab")
    return SimpleNamespace(setup=ScmSetupClient(service_name,pipe),
                           report=ScmReportClient(service_name,pipe),
                           quota=ScmQuotaClient(service_name,pipe),
                           requests=ScmRequestClient(service_name,pipe),
                           audit=ScmAuditClient(service_name,pipe),
                           web=ScmChildWebClient(service_name,pipe))


def main():
    import tkinter as tk

    parser=argparse.ArgumentParser(description="Visible authorized OpenGuard Windows Lab UI")
    parser.add_argument("--service",required=True)
    args=parser.parse_args()
    clients=clients_for(args.service)
    root=tk.Tk()
    ProductWindow(root,clients)
    root.mainloop()


if __name__=="__main__":
    main()
