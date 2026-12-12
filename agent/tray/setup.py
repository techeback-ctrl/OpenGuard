"""Visible pairing and fresh connection state; no token or hardware identity in UI."""
from concurrent.futures import ThreadPoolExecutor

from agent.service.setup_ipc import UNAVAILABLE,valid_status
from agent.tray.lifecycle import dispose_polling

LABELS={"unavailable":"Không kết nối được Service","unpaired":"Chưa ghép nối",
        "paired":"Đã ghép nối, chờ xác thực","connected":"Credential đã xác thực",
        "offline":"Chưa kết nối Server","untrusted":"Không xác minh được kết nối",
        "reauthorize":"Credential hết hạn hoặc bị thu hồi; cần quản trị viên"}
REASONS={"manual":"Phụ huynh đã đặt khóa thủ công (Lab).",
         "schedule":"Ngoài lịch sử dụng (Lab).","quota_exhausted":"Đã hết thời gian sử dụng (Lab).",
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
            " · DNS Lab: "+("listener sẵn sàng" if model["dns_ready"] else "chưa sẵn sàng"),
            REASONS.get(model["reason"],"Chưa có trạng thái hạn chế được xác minh."))


class SetupPanel:
    def __init__(self,parent,client,on_state=lambda _:None):
        import tkinter as tk
        from tkinter import ttk

        self.parent,self.client,self.on_state=parent,client,on_state
        self.frame=ttk.Frame(parent,padding=12)
        self.frame.bind("<Destroy>",self.close,add="+")
        self.heading=ttk.Label(self.frame,text="OpenGuard Kids · Windows Lab",font=("Segoe UI",14,"bold"))
        self.heading.pack(anchor="w")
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
                        variable=self.consent).pack(anchor="w")
        self.submit=ttk.Button(self.form,text="Ghép nối",command=self.pair,state="disabled")
        self.submit.pack(anchor="w")
        self.form.pack(fill="x",pady=8)
        self.worker=ThreadPoolExecutor(max_workers=1)
        self.future,self.job,self.closed=None,None,False
        self.model=UNAVAILABLE.copy()
        self.show(self.model)
        self.refresh()

    def show(self,model):
        self.model=model if valid_status(model) else UNAVAILABLE.copy()
        status,policy,reason=status_text(self.model)
        self.connection.configure(text=status)
        self.policy.configure(text=policy)
        self.reason.configure(text=reason)
        if self.model["paired"]:
            self.code.delete(0,"end")
            self.consent.set(False)
            self.form.pack_forget()
        elif not self.form.winfo_ismapped():
            self.form.pack(fill="x",pady=8)
        allowed=self.model["runtime"]=="waiting" and not self.model["paired"]
        self.submit.configure(state="normal" if allowed and self.future is None else "disabled")
        self.on_state(self.model)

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
        if self.closed or self.future is not None or not self.consent.get() or self.model["paired"]:
            return
        code=self.code.get().strip().upper()
        if len(code)!=8 or not code.isascii():
            self.reason.configure(text="Mã ghép nối cần đúng 8 ký tự.")
            return
        self.code.delete(0,"end")
        self.consent.set(False)
        self._start(self.client.pair,code,True)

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
