"""Visible, normally closable read-only Windows report window via authenticated IPC."""
from agent.service.ipc import ReportPipeClient
from agent.tray.reports import ReportPanel
from agent.tray.scm_client import ScmReportClient,ScmQuotaClient
from agent.service.quota_ipc import QuotaPipeClient
from agent.tray.quota import QuotaPanel
from agent.time.windows_session import WindowsSampler


def show_reports(pipe,service_pid=None,*,service_name=None,quota_lab=False,requests_lab=False):
    from agent.tray.brand import application_window

    if (service_name is None)==(service_pid is None):
        raise ValueError("one trusted Service identity required")
    client = ScmReportClient(service_name,pipe) if service_name is not None else ReportPipeClient(pipe,service_pid)
    window = application_window()
    window.title("OpenGuard Kids - Báo cáo của em")
    window.geometry("660x660" if quota_lab else "660x560")
    window.minsize(420,320)
    if quota_lab is True:
        window.update_idletasks()
        quota = (ScmQuotaClient(service_name,pipe) if service_name is not None
                 else QuotaPipeClient(pipe+"-quota",service_pid))
        status = QuotaPanel(window,quota.observe,WindowsSampler(window.winfo_id()))
        status.frame.pack(fill="x")
    if requests_lab is True:
        from tkinter import ttk
        from agent.tray.requests import RequestPanel
        from agent.tray.scm_client import ScmRequestClient
        from agent.service.request_ipc import RequestPipeClient

        tabs=ttk.Notebook(window)
        request_client=ScmRequestClient(service_name,pipe) if service_name else RequestPipeClient(pipe,service_pid)
        panel=ReportPanel(tabs,client.read)
        requests=RequestPanel(tabs,request_client)
        tabs.add(panel.frame,text="Báo cáo")
        tabs.add(requests.frame,text="Yêu cầu")
        tabs.pack(fill="both",expand=True)
    else:
        panel=ReportPanel(window,client.read)
        panel.frame.pack(fill="both",expand=True)
    window.mainloop()
