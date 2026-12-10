"""Visible, normally closable read-only Windows report window via authenticated IPC."""
from agent.service.ipc import ReportPipeClient
from agent.tray.reports import ReportPanel


def show_reports(pipe,service_pid):
    import tkinter as tk

    client = ReportPipeClient(pipe,service_pid)
    window = tk.Tk()
    window.title("OpenGuard Kids - Báo cáo của em")
    window.geometry("660x560")
    window.minsize(420,320)
    panel = ReportPanel(window,client.read)
    panel.frame.pack(fill="both",expand=True)
    window.mainloop()
