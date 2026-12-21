"""Visible pairing and fresh connection state; no token or hardware identity in UI."""
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from time import monotonic

from agent.service.setup_ipc import UNAVAILABLE,valid_status
from agent.sync.credentials import RETRY_SECONDS
from agent.tray.lifecycle import dispose_polling
from agent.tray.quota import DISPLAY_SECONDS, TRANSIENT
from shared.pairing import valid_pairing_code

LABELS={"unavailable":"Không kết nối được dịch vụ","unpaired":"Chưa ghép nối",
        "paired":"Đã ghép nối, chờ xác thực","connected":"Đã xác thực thiết bị",
        "offline":"Chưa kết nối máy chủ","untrusted":"Không xác minh được kết nối",
        "reauthorize":"Quyền truy cập đã hết hạn hoặc bị thu hồi. Hãy liên hệ quản trị viên."}
REASONS={"manual":"Phụ huynh đã đặt khóa thủ công.",
         "schedule":"Ngoài lịch sử dụng.",
         "quota_exhausted":"Đã hết hạn mức. Core chưa xác nhận chặn ứng dụng và web trên Windows.",
         "quota_available":"Còn thời gian sử dụng.","reserved_second":"Đang sử dụng thời gian.",
         "scope_or_nt6":"Ngoại lệ an toàn / ngoài phạm vi.",
         "waiting_for_pairing":"Cần mã ghép nối và sự đồng ý.",
         "policy_confirmation_failed":"Chưa xác minh được chính sách.",
         "credential_unavailable":"Tạm dừng hạn chế vì chưa xác thực được thiết bị.",
         "time_or_visibility_unavailable":"Chưa xác minh được thời gian máy chủ hoặc hiển thị của ứng dụng.",
         "policy_unconfirmed":"Chưa xác nhận được phiên bản chính sách lưu trên máy.",
         "trusted_time_not_caught_up":"Thời gian đã xác minh chưa tới mốc đã lưu của bộ đếm.",
         "untrusted_state":"Chưa xác minh được trạng thái bộ đếm và chính sách.",
         "session_inactive":"Kiểm tra phiên Windows đã mở khóa và biểu tượng OpenGuard đang hiển thị.",
         "invalid_observation":"Dịch vụ chưa nhận được mẫu đo mới hợp lệ.",
         "observation_unavailable":"Chưa xác minh được phiên sử dụng."}


def status_text(model):
    if model.get("reason") == "waiting_for_repair" and model["state"] == "unpaired":
        return ("Kết nối cũ không còn hiệu lực.", "Hãy tạo mã mới trên trang Phụ huynh.",
                "Dữ liệu của lần ghép trước sẽ không chuyển sang thiết bị mới.")
    if model["runtime"] == "waiting" and model["state"] == "unpaired":
        status = "Dịch vụ đang chờ ghép nối."
        if model.get("dns_routed"):
            status += " DNS Windows qua OpenGuard, chưa áp dụng bộ lọc."
        return (status, "Trên trang Phụ huynh, chọn hồ sơ của trẻ rồi chọn Tạo mã ghép nối.",
                "Kiểm tra đúng hồ sơ trước khi kết nối.")
    heartbeat={"online":"Đã xác nhận kết nối","offline":"Chưa xác nhận kết nối",
               "untrusted":"Không xác minh được tín hiệu kết nối","unauthorized":"Máy chủ từ chối tín hiệu kết nối"}
    version=model["policy_version"]
    reason = REASONS.get(model["reason"],"Chưa có trạng thái hạn chế được xác minh.")
    if model["reason"] == "quota_exhausted" and model.get("dns_routed"):
        reason = "Đã dùng hết hạn mức hôm nay. Xem thời gian ân hạn và lý do chặn bên dưới."
    return (LABELS[model["state"]]+" · "+heartbeat[model["heartbeat"]],
            "Phiên bản chính sách đã xác nhận: "+("--" if version is None else str(version))+
            (" · DNS Windows qua OpenGuard" if model.get("dns_routed") else
             " · DNS: "+("đang nghe, chưa xác minh DNS Windows" if model["dns_ready"] else "chưa sẵn sàng")),
            reason)


class StartupNotice:
    OPEN = "Trạng thái OpenGuard Kids đã mở"
    STARTED = "Dịch vụ OpenGuard Kids đã khởi động"
    DETAILS = ("Sau khi ghép nối và được phép quản lý, OpenGuard Kids có thể ghi tên ứng dụng, "
               "thời gian sử dụng và tên miền để phụ huynh xem báo cáo. "
               "Phụ huynh có thể yêu cầu danh sách ứng dụng trong menu Start để chọn quy tắc. "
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


def wizard_title(model):
    if not valid_status(model) or model["runtime"] == "unavailable":
        return "Chưa nhận được trạng thái dịch vụ"
    if model["runtime"] == "waiting" and model["reason"] == "waiting_for_repair":
        return "Ghép nối lại thiết bị"
    if model["state"] == "reauthorize":
        return "Cần xác thực lại thiết bị"
    if model["paired"] and model["runtime"] == "running" and model["state"] in ("connected", "offline"):
        if model["heartbeat"] not in ("untrusted", "unauthorized"):
            return "3 / 3    ·    Hoàn tất ghép nối thiết bị"
    if not model["paired"] and model["runtime"] == "waiting":
        return "2 / 3    ·    Kết nối với tài khoản phụ huynh"
    return "Kiểm tra trạng thái thiết bị"


class SetupPanel:
    def __init__(self,parent,client,on_state=lambda _:None):
        import tkinter as tk
        from tkinter import ttk

        self.parent,self.client,self.on_state=parent,client,on_state
        self.frame=ttk.Frame(parent,padding=12)
        self.frame.bind("<Destroy>",self.close,add="+")
        self.stage = ttk.Label(self.frame, font=("Segoe UI", 12, "bold"), foreground="#1759b7",
                               background="#e2edfc", padding=(12, 9), wraplength=355)
        self.stage.pack(fill="x", pady=(0, 10))
        self.stage.bind("<Configure>", lambda e: e.widget.configure(wraplength=max(180, e.width-32)))
        self.connection=ttk.Label(self.frame,wraplength=540)
        self.connection.pack(anchor="w")
        self.policy=ttk.Label(self.frame,wraplength=540)
        self.policy.pack(anchor="w")
        self.reason=ttk.Label(self.frame,wraplength=540)
        self.reason.pack(anchor="w")
        for label in (self.connection, self.policy, self.reason):
            label.pack_configure(fill="x")
            label.bind("<Configure>", StartupNotice.wrap)
        self.build_pairing_form(tk, ttk)
        self.worker=ThreadPoolExecutor(max_workers=1)
        self.future,self.job,self.closed=None,None,False
        self.pairing,self.retry_at=False,0
        self.model=UNAVAILABLE.copy()
        self.show(self.model)
        self.refresh()

    def build_pairing_form(self, tk, ttk):
        self.form=ttk.Frame(self.frame)
        ttk.Label(self.form, text="Mã ghép nối", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Label(self.form, text="Nhập mã 8 ký tự do phụ huynh tạo trên web. Mã có hiệu lực trong 10 phút.",
                  wraplength=350).pack(anchor="w", pady=(2, 6))
        self.code=ttk.Entry(self.form, show="•", width=14, font=("Consolas", 20), justify="center")
        self.code.pack(anchor="w")
        self.consent=tk.BooleanVar(master=self.parent,value=False)
        ttk.Checkbutton(self.form,text="Tôi đã được thông báo và đồng ý ghép nối.",
                        variable=self.consent,command=self._update_submit).pack(anchor="w", pady=8)
        row = ttk.Frame(self.form)
        row.pack(fill="x")
        self.back = ttk.Button(row, text="Quay lại", command=self.defer)
        self.back.pack(side="left")
        self.submit=tk.Button(row, text="Kết nối", command=self.pair, state="disabled",
                              font=("Segoe UI", 10, "bold"), padx=18, pady=6, relief="flat",
                              foreground="white", background="#1759b7", activebackground="#124a98",
                              activeforeground="white", disabledforeground="#dae2ec")
        self.submit.pack(side="right")
        self.feedback=ttk.Label(self.form,wraplength=360, foreground="#983512")
        self.feedback.pack(anchor="w", pady=(5, 0))
        self.resume = ttk.Button(self.frame, text="Nhập mã ghép nối", command=self.resume_pairing)
        self.deferred = False

    def defer(self):
        if self.pairing:
            return
        self.code.delete(0, "end")
        self.consent.set(False)
        self.feedback.configure(text="")
        self.deferred = True
        self.form.pack_forget()
        self.resume.pack(anchor="w", pady=8)
        self._update_submit()

    def resume_pairing(self):
        self.deferred = False
        self.resume.pack_forget()
        self.show(self.model)
        self.code.focus_set()

    def display_status(self, model, pid, now):
        """Smooth a missing version at a second boundary, never the model used by clients."""
        last = getattr(self, "last_version", None)
        scope = pid, model["device_id"]
        active = (type(pid) is int and pid > 0 and model["paired"] and model["runtime"] == "running"
                  and model["state"] == "connected" and model["heartbeat"] == "online")
        transient = model["reason"] in TRANSIENT
        if not active or not (transient or model["reason"] in (
                "quota_available", "reserved_second", "quota_exhausted", "schedule", "manual")):
            self.last_version = None
        elif model["policy_version"] is not None:
            self.last_version = scope, now, model["policy_version"]
        elif last and scope == last[0] and 0 <= now-last[1] < DISPLAY_SECONDS:
            status, policy, reason = status_text(dict(model, policy_version=last[2]))
            return status, policy, "Đang xác minh thời gian…" if transient else reason
        else:
            self.last_version = None
        return status_text(model)

    def show(self,model):
        self.model=model if valid_status(model) else UNAVAILABLE.copy()
        pid = getattr(self.client, "verified_pid", None)
        waiting = not self.model["paired"] and self.model["runtime"] == "waiting"
        if not waiting or getattr(self, "form_pid", pid) != pid:
            self.code.delete(0, "end")
            self.consent.set(False)
        self.form_pid = pid
        self.stage.configure(text=wizard_title(self.model))
        status,policy,reason=self.display_status(self.model, pid, monotonic())
        self.connection.configure(text=status)
        self.policy.configure(text=policy)
        self.reason.configure(text=reason)
        if self.model["paired"]:
            self.feedback.configure(text="")
            self.retry_at=0
            self.form.pack_forget()
            self.resume.pack_forget()
            self.deferred = False
        elif not waiting:
            self.form.pack_forget()
            self.resume.pack_forget()
        elif self.deferred:
            self.resume.pack(anchor="w", pady=8)
        elif not self.form.winfo_ismapped():
            self.form.pack(fill="x",pady=8)
        self._update_submit()
        self.on_state(self.model)

    def _can_pair(self):
        return (not self.closed and not self.deferred and self.future is None and not self.model["paired"]
                and self.model["runtime"]=="waiting" and self.consent.get()
                and monotonic()>=self.retry_at)

    def _update_submit(self):
        if self.retry_at:
            remaining=ceil(self.retry_at-monotonic())
            reminder=f" Thử lại sau {remaining} giây." if remaining>0 else ""
            self.feedback.configure(text=self.retry_message+reminder)
            if remaining<=0:
                self.retry_at=0
        self.back.configure(state="disabled" if self.pairing else "normal")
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
        self.back.configure(state="disabled")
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
