"""Visible pairing and fresh connection state; no token or hardware identity in UI."""
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from time import monotonic

from agent.service.setup_ipc import UNAVAILABLE,valid_status
from agent.sync.credentials import RETRY_SECONDS
from agent.tray.lifecycle import dispose_polling
from shared.pairing import valid_pairing_code

LABELS={"unavailable":"Không kết nối được Service","unpaired":"Chưa ghép nối",
        "paired":"Đã ghép nối, chờ xác thực","connected":"Credential đã xác thực",
        "offline":"Chưa kết nối Server","untrusted":"Không xác minh được kết nối",
        "reauthorize":"Credential hết hạn hoặc bị thu hồi; cần quản trị viên"}
REASONS={"manual":"Phụ huynh đã đặt khóa thủ công.",
         "schedule":"Ngoài lịch sử dụng.","quota_exhausted":"Đã hết thời gian sử dụng.",
         "quota_available":"Còn thời gian sử dụng.","reserved_second":"Đang sử dụng thời gian.",
         "scope_or_nt6":"Ngoại lệ an toàn / ngoài phạm vi.",
         "waiting_for_pairing":"Cần mã ghép nối và sự đồng ý.",
         "policy_confirmation_failed":"Chưa xác minh policy.",
         "credential_unavailable":"Không xác minh được credential; tạm dừng hạn chế.",
         "observation_unavailable":"Chưa có quan sát phiên đáng tin cậy."}


def status_text(model):
    heartbeat={"online":"Heartbeat trực tuyến","offline":"Heartbeat chưa xác nhận",
               "untrusted":"Heartbeat không tin cậy","unauthorized":"Heartbeat bị từ chối"}
    version=model["policy_version"]
    return (LABELS[model["state"]]+" · "+heartbeat[model["heartbeat"]],
            "Policy xác nhận: "+("--" if version is None else str(version))+
            " · DNS thử nghiệm: "+("listener sẵn sàng" if model["dns_ready"] else "chưa sẵn sàng"),
            REASONS.get(model["reason"],"Chưa có trạng thái hạn chế được xác minh."))


class StartupNotice:
    OPEN = "Trạng thái OpenGuard Kids đã mở · Chế độ thử nghiệm"
    STARTED = "Dịch vụ OpenGuard Kids đã khởi động · Chế độ thử nghiệm"
    DETAILS = ("Sau khi ghép nối và được phép quản lý, OpenGuard Kids có thể ghi tên ứng dụng, "
               "thời gian sử dụng và tên miền thử nghiệm để phụ huynh xem báo cáo. "
               "Em có thể mở Góc của em để xem báo cáo, xin thêm giờ hoặc báo chặn nhầm.")

    def __init__(self, window):
        from tkinter import ttk

        self.title = ttk.Label(window, text=self.OPEN, font=("Segoe UI", 14, "bold"), wraplength=600)
        self.body = ttk.Label(window, text=self.DETAILS, wraplength=600)
        self.running = False
        for label in (self.title, self.body):
            label.bind("<Configure>", self.wrap, add="+")
            label.pack(fill="x", padx=12, pady=(10 if label is self.title else 4, 0))

    @staticmethod
    def wrap(event):
        if event.width > 12:
            event.widget.configure(wraplength=event.width - 12)

    def show(self, running):
        if self.running != running:
            self.title.configure(text=self.STARTED if running else self.OPEN)
            self.running = running

    def visible(self):
        try:
            return all(label.winfo_viewable() and label.winfo_height() >= label.winfo_reqheight()
                       and label.winfo_width() >= label.winfo_reqwidth()
                       for label in (self.title, self.body))
        except Exception:
            return False

    def destroy(self):
        self.title.destroy()
        self.body.destroy()


class SetupPanel:
    def __init__(self,parent,client,on_state=lambda _:None):
        import tkinter as tk
        from tkinter import ttk

        self.parent,self.client,self.on_state=parent,client,on_state
        self.frame=ttk.Frame(parent,padding=12)
        self.frame.bind("<Destroy>",self.close,add="+")
        self.connection=ttk.Label(self.frame,wraplength=540)
        self.connection.pack(anchor="w")
        self.policy=ttk.Label(self.frame,wraplength=540)
        self.policy.pack(anchor="w")
        self.reason=ttk.Label(self.frame,wraplength=540)
        self.reason.pack(anchor="w")
        self.form=ttk.Frame(self.frame)
        ttk.Label(self.form,text="Nhập mã do phụ huynh tạo trên Dashboard (8 ký tự).").pack(anchor="w")
        self.code=ttk.Entry(self.form,show="*")
        self.code.pack(fill="x")
        self.consent=tk.BooleanVar(master=parent,value=False)
        ttk.Checkbutton(self.form,text="Tôi đã được thông báo và đồng ý ghép nối.",
                        variable=self.consent,command=self._update_submit).pack(anchor="w")
        self.submit=ttk.Button(self.form,text="Ghép nối",command=self.pair,state="disabled")
        self.submit.pack(anchor="w")
        self.feedback=ttk.Label(self.form,wraplength=380)
        self.feedback.pack(anchor="w")
        self.form.pack(fill="x",pady=8)
        self.worker=ThreadPoolExecutor(max_workers=1)
        self.future,self.job,self.closed=None,None,False
        self.pairing,self.retry_at=False,0
        self.model=UNAVAILABLE.copy()
        self.show(self.model)
        self.refresh()

    def show(self,model):
        self.model=model if valid_status(model) else UNAVAILABLE.copy()
        pid = getattr(self.client, "verified_pid", None)
        if getattr(self, "form_pid", pid) != pid and not self.model["paired"]:
            self.code.delete(0, "end")
            self.consent.set(False)
        self.form_pid = pid
        status,policy,reason=status_text(self.model)
        self.connection.configure(text=status)
        self.policy.configure(text=policy)
        self.reason.configure(text=reason)
        if self.model["paired"]:
            self.feedback.configure(text="")
            self.retry_at=0
            self.code.delete(0,"end")
            self.consent.set(False)
            self.form.pack_forget()
        elif not self.form.winfo_ismapped():
            self.form.pack(fill="x",pady=8)
        self._update_submit()
        self.on_state(self.model)

    def _can_pair(self):
        return (not self.closed and self.future is None and not self.model["paired"]
                and self.model["runtime"]=="waiting" and self.consent.get()
                and monotonic()>=self.retry_at)

    def _update_submit(self):
        if self.retry_at:
            remaining=ceil(self.retry_at-monotonic())
            reminder=f" Thử lại sau {remaining} giây." if remaining>0 else ""
            self.feedback.configure(text=self.retry_message+reminder)
            if remaining<=0:
                self.retry_at=0
        self.submit.configure(state="normal" if self._can_pair() else "disabled")

    def _start(self,fn,*args):
        if self.closed or self.future is not None:
            return
        if self.job is not None:
            self.parent.after_cancel(self.job)
        self.submit.configure(state="disabled")
        self.future=self.worker.submit(fn,*args)
        self.job=self.parent.after(50,self.poll)

    def refresh(self):
        self._start(self.client.status)

    def pair(self):
        if not self._can_pair():
            return
        raw=self.code.get()
        code=raw.strip().upper() if raw.isascii() else ""
        if not valid_pairing_code(code):
            self.feedback.configure(text="Nhập 8 ký tự A–Z hoặc 2–9, không dùng I, O hay dấu cách ở giữa.")
            return
        self.feedback.configure(text="Đang ghép nối…")
        self.pairing=True
        self.code.delete(0,"end")
        self.consent.set(False)
        self._start(self.client.pair,code,True)

    def _pair_result(self,model):
        self.pairing=False
        if model["paired"]:
            return
        messages={
            "unpaired":"Chưa ghép được. Kiểm tra mã còn hạn, chưa dùng hoặc xin mã mới.",
            "offline":"Mất kết nối. Kiểm tra mạng.",
            "untrusted":"Chưa xác minh được kết quả. Báo quản trị viên.",
        }
        message=messages.get(model["state"],"Chưa xác nhận kết quả. Kiểm tra trạng thái dịch vụ.")
        if model["state"] in ("offline", "untrusted"):
            message += " Nhờ phụ huynh kiểm tra danh sách thiết bị trước khi xin mã mới."
        if model["runtime"]=="waiting":
            self.retry_message=message
            self.retry_at=monotonic()+RETRY_SECONDS
        else:
            self.feedback.configure(text=message)

    def poll(self):
        if self.closed or self.future is None:
            return
        if not self.future.done():
            self.job=self.parent.after(50,self.poll)
            return
        try:
            value=self.future.result()
        except Exception:
            value=UNAVAILABLE.copy()
        self.future,self.job=None,None
        try:
            if self.pairing:
                self._pair_result(value if valid_status(value) else UNAVAILABLE)
            self.show(value)
        finally:
            if not self.closed:
                self.job=self.parent.after(1000,self.refresh)

    def dispose(self):
        if dispose_polling(self,self.worker):
            self.on_state=lambda _:None
            # Drop the Tcl Variable on the owning GUI thread.
            self.consent=None

    def close(self,event):
        if event.widget is self.frame:
            self.dispose()
