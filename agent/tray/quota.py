"""Visible, normally closable read-only quota panel. No keys or activity history."""
import time
from concurrent.futures import ThreadPoolExecutor

from agent.time.quota import safe_stop
from agent.tray.lifecycle import dispose_polling


def countdown(value):
    if type(value) is not int:
        return "--:--"
    hours,rest = divmod(value,3600)
    minutes,seconds = divmod(rest,60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}" if hours else f"{minutes:02d}:{seconds:02d}"


def quota_text(view):
    if view["mode"]=="safe_stop":
        return ("--:--","Đang tạm dừng đo thời gian","Chưa xác minh được thời gian còn lại.")
    status = {"allowed":"Được sử dụng","restricted":"Đã hết hạn / ngoài lịch",
              "grace":"Hãy lưu bài","exempt":"Ngoại lệ an toàn"}[view["mode"]]
    if view["mode"]=="grace":
        status += " · "+str(view["grace_sec"])+" giây ân hạn"
    if view["reason"]=="manual":
        status = "Khóa thủ công"
    elif view["reason"]=="schedule":
        status = "Ngoài lịch sử dụng"
    warning = view["warning_sec"]
    note = "" if warning is None else f"Còn {warning//60} phút theo mốc cảnh báo."
    return countdown(view["remaining_sec"]),status,note


class QuotaPanel:
    def __init__(self,parent,observe,sampler,*,read_notice=None,on_notice=None):
        from tkinter import ttk

        self.parent,self.observe,self.sampler = parent,observe,sampler
        self.frame = ttk.Frame(parent,padding=(16,12))
        self.frame.bind("<Destroy>",self.close,add="+")
        ttk.Label(self.frame,text="OpenGuard Kids · Đo thời gian").pack(anchor="w")
        self.timer = ttk.Label(self.frame,font=("Segoe UI",26,"bold"))
        self.timer.pack(anchor="w")
        self.status = ttk.Label(self.frame)
        self.status.pack(anchor="w")
        self.warning = ttk.Label(self.frame)
        self.warning.pack(anchor="w")
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.future,self.job,self.started = None,None,0
        self.closed = False
        self.generation = 0
        self.inactive = True
        self.future_generation = -1
        self.on_notice = on_notice
        self.show(safe_stop("startup"))
        self.block_notice=None
        if read_notice is not None:
            from agent.tray.block_notice import BlockNoticePanel

            self.block_notice=BlockNoticePanel(self.frame,read_notice,on_notice=on_notice,
                                               enabled=lambda:not self.inactive)
            self.block_notice.frame.pack(fill="x")
        self.job = parent.after(100,self.poll)

    def show(self,view):
        previous = getattr(self, "view", {})
        self.view = view.copy()
        timer,status,note = quota_text(view)
        self.timer.configure(text=timer)
        self.status.configure(text=status)
        self.warning.configure(text=note)
        warning = view.get("warning_sec")
        new_warning = warning is not None and warning != previous.get("warning_sec")
        transition = view["mode"] in ("grace", "restricted") and view["mode"] != previous.get("mode")
        if (new_warning or transition) and self.on_notice:
            self.on_notice()

    def _sample(self):
        try:
            sample = self.sampler.read()
            inactive = not sample["visible"] or sample["locked"]
        except Exception:
            sample,inactive = None,True
        if inactive!=self.inactive:
            self.generation += 1
            self.inactive = inactive
        if inactive:
            self.show(safe_stop("session_inactive"))
        return sample

    def _complete(self,now):
        if self.future is None:
            return
        if not self.future.done():
            if now-self.started>=0.9:
                self.show(safe_stop("stale"))
            return
        try:
            value = self.future.result()
            current = (not self.inactive and self.future_generation==self.generation
                       and now-self.started<0.9)
            self.show(value if current else safe_stop("stale"))
        except Exception:
            self.show(safe_stop("ipc_unavailable"))
        self.future = None

    def poll(self):
        if self.closed:
            return
        now = time.monotonic()
        sample = self._sample()
        self._complete(now)
        if self.future is None and sample is not None:
            self.started = now
            self.future_generation = self.generation
            self.future = self.executor.submit(self.observe,sample)
        self.job = self.parent.after(200,self.poll)

    def dispose(self):
        if dispose_polling(self,self.executor):
            self.generation+=1
            self.inactive=True
            if self.block_notice is not None:
                self.block_notice.dispose()

    def close(self,event):
        if event.widget is self.frame:
            self.dispose()
