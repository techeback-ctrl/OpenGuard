"""Read-only notice view; existing NT3 request panel owns all submissions."""
from time import monotonic

from agent.service.block_notices import valid_notice
from agent.tray.lifecycle import panel_executor, dispose_polling
from shared.requests import DOMAIN_CTA, EXTRA_CTA

REASONS = {
    "app_rule": ("Ứng dụng thuộc luật chặn.", "Luật do phụ huynh đặt."),
    "block_parent": ("Tên miền thuộc luật chặn.", "Luật do phụ huynh đặt."),
    "block_category": ("Tên miền thuộc nhóm mặc định bị hạn chế.", "Nguồn: chính sách mặc định OGK."),
    "block_lock": ("Giới hạn sử dụng đang có hiệu lực.", "Nguồn: chính sách quản lý OGK."),
    "manual": ("Khóa thủ công đang có hiệu lực.", "Luật do phụ huynh đặt."),
    "schedule": ("Ngoài lịch sử dụng.", "Lịch do phụ huynh đặt."),
    "quota_exhausted": ("Đã hết thời gian sử dụng.", "Giới hạn do phụ huynh đặt."),
}


def notice_text(value):
    if not valid_notice(value):
        return "", "", ""
    reason, source = REASONS[value["reason"]]
    title = "Đã chặn " + ("ứng dụng: " if value["kind"] == "app" else "tên miền: ")
    return title + value["subject"], reason, source


def contextual_actions(value):
    if not valid_notice(value):
        return ()
    return (EXTRA_CTA, DOMAIN_CTA) if value["kind"] == "domain" else (EXTRA_CTA,)


class BlockNoticePanel:
    def __init__(self, parent, read, *, on_notice=None, on_domain=None, executor=None, enabled=lambda:True):
        from tkinter import ttk
        self.parent, self.read = parent, read
        self.on_notice, self.on_domain = on_notice, on_domain
        self.enabled, self.started = enabled, 0
        self.worker = panel_executor(self, executor)
        self.closed, self.job, self.future, self.value = False, None, None, None
        self.frame = ttk.Frame(parent, padding=(12, 4))
        self.label = ttk.Label(self.frame, wraplength=500)
        self.label.pack(anchor="w")
        self.domain = None
        if on_domain is not None:
            self.domain = ttk.Button(self.frame, text="Dùng tên miền này", command=self.select_domain)
        self.frame.bind("<Destroy>", self._destroy, add="+")
        self.poll()

    def select_domain(self):
        if DOMAIN_CTA in contextual_actions(self.value):
            self.on_domain(self.value["subject"])

    def show(self, value):
        if not valid_notice(value):
            value = None
        changed = value != self.value
        self.value = value
        if not changed:
            return
        self.label.configure(text="\n".join(notice_text(value)).strip())
        if self.domain is not None:
            if DOMAIN_CTA in contextual_actions(value):
                self.domain.pack(anchor="w")
            else:
                self.domain.pack_forget()
        if value is not None and self.on_notice is not None:
            self.on_notice()

    def poll(self):
        if self.closed:
            return
        if not self.enabled():
            self.show(None)
        if self.future is None and self.enabled():
            self.started = monotonic()
            self.future = self.worker.submit(self.read)
        elif self.future is not None and self.future.done():
            try:
                value = self.future.result().get("notice")
                self.show(value if self.enabled() and monotonic()-self.started<2 else None)
            except Exception:
                self.show(None)
            self.future = None
        elif self.future is not None and monotonic()-self.started>=2:
            self.show(None)
        self.job = self.parent.after(500, self.poll)

    def dispose(self):
        if dispose_polling(self, self.worker):
            self.value = None

    def _destroy(self, event):
        if event.widget is self.frame:
            self.dispose()
