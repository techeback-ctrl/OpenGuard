"""Visible quota and foreground application notices for the current session."""
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress

from agent.time.quota import safe_stop
from agent.tray.lifecycle import dispose_polling
from agent.tray.trial_windows import REASONS

DISPLAY_SECONDS = 2
TRANSIENT = {"observation_unavailable", "time_or_visibility_unavailable", "stale", "ipc_unavailable"}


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
        note = "Hãy lưu bài trước khi hết thời gian ân hạn."
    return countdown(view["remaining_sec"]),status,note


class QuotaPanel:
    def __init__(self,parent,observe,sampler,*,read_notice=None,on_notice=None,guard=None,
                 appeal_client=None, popups=None):
        from tkinter import ttk

        self.parent,self.observe,self.sampler = parent,observe,sampler
        self.guard = guard
        self.popups = popups
        self.appeal_client, self.appeal = appeal_client, None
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
            self.guard_notice = ttk.Label(self.frame, wraplength=580, foreground="#893507")
            self.guard_notice.pack(anchor="w")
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

    def update_guard_notice(self):
        message = self.guard.update(self.view)
        handled = False
        if getattr(self, "popups", None) is not None:
            try:
                event = self.guard.popup_event(self.view) if message else None
                handled = self.popups.update(self.view, event)
            except Exception:
                # An optional presentation failure must not interrupt sampling or tray notices.
                pass
        if self.appeal is not None:
            self.appeal.tick(self.view["mode"] in ("allowed", "grace", "restricted"))
        if message:
            self.guard_notice_until = time.monotonic() + 3
            name = getattr(self.guard, "appeal_name", None)
            shown = name and (handled or self.offer_appeal(name))
            self._guard_text("" if shown else message)
            if self.on_notice and not handled:
                self.on_notice(message)
        elif self.view["mode"] in ("safe_stop", "exempt") or time.monotonic() >= getattr(self, "guard_notice_until", 0):
            self._guard_text("")

    def _guard_text(self, text):
        if text != getattr(self, "printed_guard", None):
            self.guard_notice.configure(text=text)
            self.printed_guard = text

    def offer_appeal(self, name):
        if self.appeal is None and self.appeal_client:
            from agent.tray.app_appeal import AppAppeal
            client = self.appeal_client()
            if client is not None:
                self.appeal = AppAppeal(self.frame, client)
        if self.appeal is not None and self.appeal.future is None:
            self.appeal.show(name)
            return True
        return False

    def _display(self, view):
        """Only keep printed digits. Never reuse a quota decision for the guard."""
        now = time.monotonic()
        last = getattr(self, "last_digits", None)
        if (view["mode"] == "safe_stop" and view["reason"] in TRANSIENT
                and not view.get("clock_anomaly") and last and 0 <= now-last[0] < DISPLAY_SECONDS):
            return last[1], "Đang xác minh thời gian…", "Đang hiển thị số đo gần nhất."
        self.last_digits = None
        result = quota_text(view)
        if view["mode"] in ("allowed", "restricted", "grace") and result[0] != "--:--":
            self.last_digits = now, result[0]
        if view["reason"] == "startup":
            return "--:--", "Đang xác minh thời gian…", ""
        return result

    def show(self,view):
        self.view = view.copy()
        enabled = getattr(self, "guard", None) is not None
        if enabled:
            self.update_guard_notice()
        timer,status,note = self._display(view)
        if enabled and view["mode"] == "grace":
            note = "Hãy lưu bài. Hết ân hạn, OpenGuard sẽ thu nhỏ các ứng dụng ngoài danh sách cho phép."
        if timer != getattr(self, "printed_timer", None):
            self.timer.configure(text=timer)
            self.printed_timer = timer
        color = {"restricted":"#a62417", "grace":"#8d4800"}.get(view["mode"], "#14334c")
        self.status.configure(text=status, foreground=color)
        self.warning.configure(text="" if view["mode"] == "restricted" else note)
        if view["mode"] == "safe_stop" and self.last_digits:
            return
        previous, last_warning = getattr(self, "notice_state", (None, None))
        warning = view.get("warning_sec")
        self.notice_state = view["mode"], warning
        new_warning = warning is not None and warning != last_warning
        transition = view["mode"] in ("grace", "restricted") and view["mode"] != previous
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
            if getattr(self, "appeal", None) is not None:
                self.appeal.close()
            if getattr(self, "popups", None) is not None:
                # Tk may already have destroyed the child window during shutdown.
                with suppress(Exception):
                    self.popups.close()
            self.generation+=1
            self.inactive=True
            if self.block_notice is not None:
                self.block_notice.dispose()

    def close(self,event):
        if event.widget is self.frame:
            self.dispose()
