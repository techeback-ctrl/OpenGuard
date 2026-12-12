"""Windows Lab Status UI, separate child dashboard and normal close semantics."""
import argparse
from types import SimpleNamespace

from agent.tray.notification import NotificationIcon,VisibleSampler
from agent.tray.quota import QuotaPanel
from agent.tray.reports import ReportPanel
from agent.tray.requests import RequestPanel
from agent.tray.scm_client import ScmSetupClient,ScmReportClient,ScmQuotaClient,ScmRequestClient
from agent.tray.setup import SetupPanel
from agent.time.windows_session import WindowsSampler


class ProductWindow:
    def __init__(self,window,clients):
        from tkinter import ttk

        self.window,self.clients=window,clients
        window.title("OpenGuard Kids - Trạng thái")
        window.geometry("660x420")
        window.minsize(420,320)
        self.icon=NotificationIcon()
        self.quota,self.child,self.job=None,None,None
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
        self.child_button.configure(state="normal" if running else "disabled")
        if running and self.quota is None:
            self.window.update_idletasks()
            sampler=VisibleSampler(WindowsSampler(self.window.winfo_id()),self.icon)
            self.quota=QuotaPanel(self.window,self.clients.quota.observe,sampler)
            self.quota.frame.pack(fill="x")
        if not running:
            if self.quota is not None:
                self.quota.frame.destroy()
                self.quota=None
            self.close_child()

    def open_child(self):
        import tkinter as tk
        from tkinter import ttk

        if self.closed or self.child_button.cget("state")=="disabled":
            return
        if self.child is not None:
            self.child.lift()
            return
        child=tk.Toplevel(self.window)
        self.child=child
        child.title("OpenGuard Kids - Góc của em")
        child.geometry("660x620")
        child.protocol("WM_DELETE_WINDOW",self.close_child)
        tabs=ttk.Notebook(child)
        reports=ReportPanel(tabs,self.clients.report.read)
        requests=RequestPanel(tabs,self.clients.requests)
        tabs.add(reports.frame,text="Báo cáo")
        tabs.add(requests.frame,text="Yêu cầu")
        tabs.pack(fill="both",expand=True)

    def close_child(self):
        if self.child is not None:
            child,self.child=self.child,None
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

    def close(self):
        if self.closed:
            return
        self.closed=True
        self.close_child()
        if self.job is not None:
            self.window.after_cancel(self.job)
        self.icon.close()
        self.window.destroy()

    def destroyed(self,event):
        if event.widget is self.window and not self.closed:
            self.closed=True
            self.icon.close()


def clients_for(service_name):
    pipe="ogk-report-"+(service_name.split("-")[-1] if "-" in service_name else "lab")
    return SimpleNamespace(setup=ScmSetupClient(service_name,pipe),
                           report=ScmReportClient(service_name,pipe),
                           quota=ScmQuotaClient(service_name,pipe),
                           requests=ScmRequestClient(service_name,pipe))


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
