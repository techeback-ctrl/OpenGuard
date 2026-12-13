"""Visible child request panel; explicit consent to send, no credentials or unlock."""
import uuid

from agent.tray.lifecycle import dispose_polling, panel_executor
from shared.requests import UNVERIFIED_GRANT

STATUS={"pending":"Đang chờ","granted":"Đã chấp thuận","denied":"Đã từ chối"}
EFFECT={"queued":"Chờ Agent xác nhận","applied":"Agent xác nhận (Lab)",
        "rejected":"Agent từ chối","expired":"Lệnh hết hạn","unavailable":UNVERIFIED_GRANT,
        "published":"Policy đã xuất bản; chưa xác nhận áp dụng","superseded":"Policy đã được thay thế"}
HINT = "Chỉ gửi thông tin có cấu trúc. Không nhập nội dung riêng tư."


def title(row):
    return "Xin thêm 15 phút" if row["kind"] == "extra_time" else "Báo chặn nhầm: " + row["subject"]


def request_text(view):
    if view.get("status")!="online":
        return "Chưa tải được phản hồi. Không hiển thị dữ liệu cũ."
    lines=[]
    if view.get("retry"):
        lines.append("Trên máy này · Chưa xác nhận · " + title(view["retry"]))
    for row in view["requests"]:
        detail=EFFECT.get((row["effect"] or {}).get("status"),"")
        lines.append(title(row)+" · "+STATUS[row["status"]]+(" · "+detail if detail else ""))
    return "\n".join(lines) if lines else "Chưa có yêu cầu."


class RequestPanel:
    def __init__(self,parent,client,*,executor=None):
        import tkinter as tk
        from tkinter import ttk

        self.parent,self.client=parent,client
        self.worker=panel_executor(self,executor)
        self.future,self.job,self.pending,self.closed=None,None,None,False
        self.saved = self.can_send = False
        self.frame=ttk.Frame(parent,padding=12)
        ttk.Label(self.frame,text="Yêu cầu và phản hồi",font=("Segoe UI",14,"bold")).pack(anchor="w")
        self.kind=tk.StringVar(master=parent,value="extra_time")
        self.choice = ttk.Combobox(self.frame,state="readonly",textvariable=self.kind,
                                   values=("extra_time","app","domain"))
        self.choice.pack(fill="x")
        ttk.Label(self.frame,text="extra_time = 15 phút · app = .exe · domain = miền Lab").pack(anchor="w")
        self.subject=ttk.Entry(self.frame)
        self.subject.pack(fill="x")
        self.notice=ttk.Label(self.frame,text=HINT,wraplength=380)
        self.notice.pack(anchor="w")
        toolbar=ttk.Frame(self.frame)
        toolbar.pack(fill="x",pady=8)
        self.send=ttk.Button(toolbar,text="Gửi yêu cầu",command=self.submit)
        self.send.pack(side="left")
        self.refresh_button=ttk.Button(toolbar,text="Cập nhật",command=self.refresh)
        self.refresh_button.pack(side="right")
        self.text=tk.Text(self.frame,height=8,wrap="word",state="disabled")
        self.text.pack(fill="both",expand=True)
        self.frame.bind("<Destroy>",self._destroy,add="+")
        self.refresh()

    def _show(self,text):
        self.text.configure(state="normal")
        self.text.delete("1.0","end")
        self.text.insert("1.0",text)
        self.text.configure(state="disabled")

    def _start(self,operation,*args):
        if self.closed or self.future is not None:
            return
        self.send.configure(state="disabled")
        self.refresh_button.configure(state="disabled")
        self.future=self.worker.submit(operation,*args)
        self.job=self.parent.after(50,lambda:self._poll(operation==self.client.submit))

    def refresh(self):
        if self.closed:
            return
        self._show("Đang cập nhật...")
        self._start(self.client.list)

    def submit(self):
        if self.future is not None or self.closed or not self.can_send:
            return
        if self.pending is None:
            kind=self.kind.get()
            self.pending={"request_id":str(uuid.uuid4()),
                          "kind":"extra_time" if kind=="extra_time" else "mistaken_block",
                          "subject_type":None if kind=="extra_time" else kind,
                          "subject":None if kind=="extra_time" else self.subject.get().strip().lower()}
        payload = {"request_id": self.pending["request_id"]} if self.saved else self.pending
        self._start(self.client.submit,payload)

    def _result(self, status):
        messages = {"accepted": "Đã ghi nhận yêu cầu.", "busy": "Đã có yêu cầu chưa xác nhận trên máy.",
                    "stale": "Yêu cầu cũ không còn chờ trên máy. Hãy kiểm tra danh sách.",
                    "invalid": "Kiểm tra loại yêu cầu, tên ứng dụng hoặc miền Lab.",
                    "rejected": "Máy chủ đã từ chối yêu cầu. Hãy kiểm tra danh sách."}
        if status in messages:
            self.pending, self.saved = None, False
        self.notice.configure(text=messages.get(status, "Chưa xác minh được. Hãy cập nhật trước khi thử lại."))

    def _view(self, view):
        online = view["status"] == "online"
        restoring = self.saved
        if not online:
            self.pending, self.saved = None, False
            self.notice.configure(text="Chưa thể đối chiếu yêu cầu. Bấm Cập nhật khi có kết nối.")
        elif "retry" in view:
            previous = self.pending
            self.pending = view["retry"]
            self.saved = self.pending is not None
            if self.saved:
                self.notice.configure(text="Xem yêu cầu chưa xác nhận bên dưới. Chỉ gửi lại nếu em muốn.")
            elif previous and any(all(row.get(k) == v for k, v in previous.items()) for row in view["requests"]):
                self.notice.configure(text="Máy chủ đã ghi nhận yêu cầu.")
            elif previous:
                self.notice.configure(text="Không còn bản chờ trên máy. Hãy kiểm tra danh sách.")
            elif not self.can_send:
                self.notice.configure(text=HINT)
        self.can_send = online
        if self.saved or restoring:
            self.subject.configure(state="normal")
            self.subject.delete(0, "end")
            original = self.pending or {}
            self.kind.set(original.get("subject_type") or "extra_time")
            if original.get("subject"):
                self.subject.insert(0, original["subject"])
        self.choice.configure(state="disabled" if self.pending else "readonly")
        self.subject.configure(state="disabled" if self.pending else "normal")
        self.send.configure(text="Thử lại cùng yêu cầu" if self.pending else "Gửi yêu cầu",
                            state="normal" if online else "disabled")
        self._show(request_text(view))

    def _poll(self,write):
        if self.closed or self.future is None:
            return
        if not self.future.done():
            self.job=self.parent.after(50,lambda:self._poll(write))
            return
        try:
            value=self.future.result()
        except Exception:
            value={"status":"uncertain"} if write else {"status":"unavailable"}
        self.future,self.job=None,None
        self.send.configure(state="normal")
        self.refresh_button.configure(state="normal")
        if write:
            self.subject.configure(state="normal")
            self.subject.delete(0, "end")
            self._result(value["status"])
            self.refresh()
        else:
            self._view(value)

    def dispose(self):
        if dispose_polling(self,self.worker):
            self.pending=None
            self.kind=None

    def _destroy(self,event):
        if event.widget is self.frame:
            self.dispose()
