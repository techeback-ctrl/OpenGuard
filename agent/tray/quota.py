"""Visible, normally closable read-only quota panel. No keys or activity history."""
import time
from concurrent.futures import ThreadPoolExecutor

from agent.time.quota import safe_stop


def countdown(value):
    if type(value) is not int:
        return "--:--"
    hours,rest = divmod(value,3600)
    minutes,seconds = divmod(rest,60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}" if hours else f"{minutes:02d}:{seconds:02d}"


def quota_text(view):
    if view["mode"]=="safe_stop":
        return ("--:--","Đang tạm dừng đo thời gian","Không có dữ liệu quota đáng tin cậy.")
    status = {"allowed":"Được sử dụng","restricted":"Đã hết hạn / ngoài lịch (Lab)",
              "grace":"Hãy lưu bài","exempt":"Ngoại lệ an toàn"}[view["mode"]]
    if view["mode"]=="grace":
        status += " · "+str(view["grace_sec"])+" giây ân hạn"
    if view["reason"]=="manual":
        status = "Khóa thủ công (Lab)"
    elif view["reason"]=="schedule":
        status = "Ngoài lịch sử dụng (Lab)"
    warning = view["warning_sec"]
    note = "" if warning is None else f"Còn {warning//60} phút theo mốc cảnh báo."
    return countdown(view["remaining_sec"]),status,note


class QuotaPanel:
    def __init__(self,parent,observe,sampler):
        from tkinter import ttk

        self.parent,self.observe,self.sampler = parent,observe,sampler
        self.frame = ttk.Frame(parent,padding=(16,12))
        self.frame.bind("<Destroy>",self.close,add="+")
        ttk.Label(self.frame,text="OpenGuard Kids · Đo thời gian (Lab)").pack(anchor="w")
        self.timer = ttk.Label(self.frame,font=("Segoe UI",26,"bold"))
        self.timer.pack(anchor="w")
        self.status = ttk.Label(self.frame)
        self.status.pack(anchor="w")
        self.warning = ttk.Label(self.frame)
        self.warning.pack(anchor="w")
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.future,self.job,self.started = None,None,0
        self.closed = False
        self.show(safe_stop("startup"))
        self.job = parent.after(100,self.poll)

    def show(self,view):
        timer,status,note = quota_text(view)
        self.timer.configure(text=timer)
        self.status.configure(text=status)
        self.warning.configure(text=note)

    def poll(self):
        if self.closed:
            return
        now = time.monotonic()
        if self.future is not None and self.future.done():
            try:
                value = self.future.result()
                self.show(value if now-self.started<0.9 else safe_stop("stale"))
            except Exception:
                self.show(safe_stop("ipc_unavailable"))
            self.future = None
        if self.future is not None and now-self.started>=0.9:
            self.show(safe_stop("stale"))
        if self.future is None:
            try:
                value = self.sampler.read()
                self.started = now
                self.future = self.executor.submit(self.observe,value)
            except Exception:
                self.show(safe_stop("sensor_unavailable"))
        self.job = self.parent.after(200,self.poll)

    def close(self,event):
        if event.widget is not self.frame or self.closed:
            return
        self.closed = True
        if self.job is not None:
            self.parent.after_cancel(self.job)
        self.executor.shutdown(wait=False,cancel_futures=True)
