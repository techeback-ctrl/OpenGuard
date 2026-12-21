"""Visible quota panel with optional local window handling for the current session."""
import time
from concurrent.futures import ThreadPoolExecutor

from agent.time.quota import safe_stop
from agent.tray.lifecycle import dispose_polling
from agent.tray.trial_windows import TrialWindows, REASONS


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
    if view["mode"] == "restricted":
        status = REASONS.get(view["reason"], "Đang giới hạn sử dụng.")
        note = "Ứng dụng và web ngoài danh sách cho phép bị giới hạn. Vào Góc của em để xin thêm giờ."
    elif view["mode"] == "grace":
        note = "Hết ân hạn, ứng dụng mẫu và video thử sẽ đóng. Hãy lưu bài ngay."
    return countdown(view["remaining_sec"]),status,note


class QuotaPanel:
    def __init__(self,parent,observe,sampler,*,read_notice=None,on_notice=None,guard=None):
        from tkinter import ttk

        self.parent,self.observe,self.sampler = parent,observe,sampler
        self.guard = guard
        self.frame = ttk.Frame(parent,padding=(16,12))
        self.frame.bind("<Destroy>",self.close,add="+")
        ttk.Label(self.frame,text="OpenGuard Kids · Đo thời gian").pack(anchor="w")
        self.timer = ttk.Label(self.frame,font=("Segoe UI",26,"bold"))
        self.timer.pack(anchor="w")
        self.status = ttk.Label(self.frame, font=("Segoe UI", 12, "bold"))
        self.status.pack(anchor="w")
        self.warning = ttk.Label(self.frame, wraplength=580)
        self.warning.pack(anchor="w")
        if guard is not None:
            self.add_controls(ttk)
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

    def add_controls(self, ttk):
        from tkinter import BooleanVar
        self.trials = TrialWindows()
        row = ttk.Frame(self.frame)
        row.pack(anchor="w", pady=4)
        for key, caption in (("app", "Mở ứng dụng thử"), ("video", "Mở YouTube thử")):
            ttk.Button(row, text=caption, command=lambda k=key: self.launch(k)).pack(side="left", padx=3)
        self.result = ttk.Label(self.frame, wraplength=580, foreground="#893507")
        self.result.pack(anchor="w")
        self.enabled = BooleanVar(self.frame, value=False)
        ttk.Checkbutton(self.frame, variable=self.enabled, command=self.reset_guard,
                        text="Mở rộng sang ứng dụng được hỗ trợ và trình duyệt cá nhân trong phiên này").pack(anchor="w")
        ttk.Label(self.frame, text="Tất cả các tab có thể đóng, kể cả trang học tập. Hãy lưu bài trước.").pack(anchor="w")

    def launch(self, kind):
        self.result.configure(text=self.trials.launch(kind, self.view))

    def reset_guard(self):
        self.guard.update({})

    def show(self,view):
        previous = getattr(self, "view", {})
        self.view = view.copy()
        enabled = getattr(self, "guard", None) is not None and self.enabled.get()
        if enabled:
            message = self.guard.update(self.view)
            if message:
                self.result.configure(text=message)
                if self.on_notice:
                    self.on_notice()
        if hasattr(self, "trials"):
            change = self.trials.update(self.view)
            if change:
                self.result.configure(text=change)
            elif previous.get("mode") == "restricted" and view["mode"] != "restricted":
                self.result.configure(text="")
        timer,status,note = quota_text(view)
        if enabled and view["mode"] == "grace":
            note = "Hết ân hạn, OpenGuard sẽ yêu cầu đóng tất cả cửa sổ trình duyệt được hỗ trợ."
        self.timer.configure(text=timer)
        color = {"restricted":"#a62417", "grace":"#8d4800"}.get(view["mode"], "#14334c")
        self.status.configure(text=status, foreground=color)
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
            if getattr(self, "guard", None) is not None:
                self.guard.close()
            self.generation+=1
            self.inactive=True
            if self.block_notice is not None:
                self.block_notice.dispose()

    def close(self,event):
        if event.widget is self.frame:
            self.dispose()
