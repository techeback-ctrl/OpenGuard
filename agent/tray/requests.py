"""Visible child request panel; explicit consent to send, no credentials or unlock."""
import uuid
from concurrent.futures import ThreadPoolExecutor

from agent.tray.lifecycle import dispose_polling
from shared.requests import UNVERIFIED_GRANT

STATUS={"pending":"Đang chờ","granted":"Đã chấp thuận","denied":"Đã từ chối"}
EFFECT={"queued":"Chờ Agent xác nhận","applied":"Agent xác nhận (Lab)",
        "rejected":"Agent từ chối","expired":"Lệnh hết hạn","unavailable":UNVERIFIED_GRANT,
        "published":"Policy đã xuất bản; chưa xác nhận áp dụng","superseded":"Policy đã được thay thế"}


def request_text(view):
    if view.get("status")!="online":
        return "Chưa tải được phản hồi. Không hiển thị dữ liệu cũ."
    lines=[]
    for row in view["requests"]:
        title="Xin thêm 15 phút" if row["kind"]=="extra_time" else "Báo chặn nhầm: "+row["subject"]
        detail=EFFECT.get((row["effect"] or {}).get("status"),"")
        lines.append(title+" · "+STATUS[row["status"]]+(" · "+detail if detail else ""))
    return "\n".join(lines) if lines else "Chưa có yêu cầu."


class RequestPanel:
    def __init__(self,parent,client):
        import tkinter as tk
        from tkinter import ttk

        self.parent,self.client=parent,client
        self.worker=ThreadPoolExecutor(max_workers=1)
        self.future,self.job,self.pending,self.closed=None,None,None,False
        self.frame=ttk.Frame(parent,padding=12)
        ttk.Label(self.frame,text="Yêu cầu và phản hồi",font=("Segoe UI",14,"bold")).pack(anchor="w")
        self.kind=tk.StringVar(master=parent,value="extra_time")
        ttk.Combobox(self.frame,state="readonly",textvariable=self.kind,
                     values=("extra_time","app","domain")).pack(fill="x")
        ttk.Label(self.frame,text="extra_time = 15 phút · app = .exe · domain = miền Lab").pack(anchor="w")
        self.subject=ttk.Entry(self.frame)
        self.subject.pack(fill="x")
        self.notice=ttk.Label(self.frame,text="Chỉ gửi thông tin cấu trúc; không nhập nội dung riêng tư.")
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
        if self.future is not None or self.closed:
            return
        if self.pending is None:
            kind=self.kind.get()
            self.pending={"request_id":str(uuid.uuid4()),
                          "kind":"extra_time" if kind=="extra_time" else "mistaken_block",
                          "subject_type":None if kind=="extra_time" else kind,
                          "subject":None if kind=="extra_time" else self.subject.get().strip().lower()}
        self._start(self.client.submit,self.pending)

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
            if value["status"] in ("accepted","invalid","rejected"):
                self.pending=None
            self.notice.configure(text="Đã ghi nhận yêu cầu." if value["status"]=="accepted" else
                                  "Chưa xác minh; thử lại cùng mã." if self.pending else "Yêu cầu bị từ chối hoặc không hợp lệ.")
            self.send.configure(text="Thử lại cùng yêu cầu" if self.pending else "Gửi yêu cầu")
            self.refresh()
        else:
            self._show(request_text(value))

    def dispose(self):
        if dispose_polling(self,self.worker):
            self.pending=None
            self.kind=None

    def _destroy(self,event):
        if event.widget is self.frame:
            self.dispose()
