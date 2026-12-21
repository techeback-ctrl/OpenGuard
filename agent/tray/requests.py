"""Visible child request panel; only explicit structured submissions."""
import uuid
from agent.tray import child_cards
from datetime import timezone

from agent.tray.lifecycle import dispose_polling, panel_executor
from shared.reporting import from_us
from shared.request_domains import normalize_input
from shared.requests import MAX_PAGE, UNVERIFIED_GRANT, valid_subject

STATUS={"pending":"Đang chờ phụ huynh","granted":"Đã chấp thuận","denied":"Đã từ chối"}
EFFECT={"queued":"Chờ thiết bị xác nhận","applied":"Ứng dụng đã xác nhận",
        "rejected":"Ứng dụng đã từ chối","expired":"Lệnh hết hạn","unavailable":UNVERIFIED_GRANT,
        "published":"Đã xuất bản chính sách. Chưa xác nhận áp dụng","superseded":"Chính sách đã được thay thế"}
HINT = "Chỉ nhập tên miền đăng ký (vd. example.com.vn), không nhập URL hoặc nội dung riêng tư."
REFRESH_MS=15000

RESULTS = {
    "accepted": "Đã gửi cho bố mẹ. Em có thể xem phản hồi trong Góc của em.",
    "pending": "Bố mẹ đã nhận được yêu cầu này.",
    "busy": "Có yêu cầu chưa xác nhận. Em hãy kiểm tra trong Góc của em.",
    "offline": "Chưa kết nối được. Em có thể gửi lại trong Góc của em.",
    "uncertain": "Chưa xác nhận được. Em hãy kiểm tra trong Góc của em.",
    "rejected": "Chưa gửi được yêu cầu. Em hãy kiểm tra trong Góc của em.",
}


def title(row):
    return "Xin thêm giờ" if row["kind"] == "extra_time" else "Báo chặn nhầm: " + row["subject"]


def request_text(view):
    if view.get("status")!="online":
        return "Chưa tải được phản hồi. Không hiển thị dữ liệu cũ."
    lines=[]
    if view.get("last_success") is not None:
        lines.append("Dữ liệu máy chủ: "+from_us(view["last_success"],timezone.utc).isoformat())
    if view.get("retry"):
        lines.append("Trên máy này · Chưa xác nhận · " + title(view["retry"]))
    for row in view["requests"]:
        detail=EFFECT.get((row["effect"] or {}).get("status"),"")
        if row["kind"] == "extra_time" and row["effect"]:
            detail = f'Đã duyệt {row["effect"].get("minutes", 15)} phút · ' + detail
        lines.append(title(row)+" · "+STATUS[row["status"]]+(" · "+detail if detail else ""))
        lines.append("Gửi: "+from_us(row["requested_at"],timezone.utc).isoformat())
        if row["decided_at"] is not None:
            lines.append("Phản hồi: "+from_us(row["decided_at"],timezone.utc).isoformat())
    if not view["requests"]:
        lines.append("Chưa có yêu cầu trên trang này.")
    return "\n".join(lines)


def new_request(kind, raw=""):
    typ=None if kind=="extra_time" else kind
    subject=None if typ is None else normalize_input(raw)
    # Core and Server independently verify actual fixture membership and registered domains.
    if not valid_subject("extra_time" if typ is None else "mistaken_block",typ,subject,(subject,)):
        return None
    return {"request_id":str(uuid.uuid4()),"kind":"extra_time" if typ is None else "mistaken_block",
            "subject_type":typ,"subject":subject}


class RequestPanel:
    def __init__(self,parent,client,*,executor=None):
        from tkinter import ttk

        self.parent,self.client=parent,client
        self.worker=panel_executor(self,executor)
        self.future,self.job,self.pending,self.closed=None,None,None,False
        self.saved = self.can_send = self.reconnecting = False
        self.page,self.next_page=1,None
        self.seen, self.offset, self.choice = {}, 0, None
        self.frame=ttk.Frame(parent,padding=12)
        ttk.Label(self.frame,text="Em muốn xin gì?",font=("Segoe UI",14,"bold")).pack(anchor="w")
        self._actions()
        self.block_notice=None
        if callable(getattr(client,"read_notice",None)):
            from agent.tray.block_notice import BlockNoticePanel

            self.block_notice=BlockNoticePanel(self.frame,client.read_notice,on_domain=self.use_block_domain,
                                               executor=self.worker,enabled=lambda:self.can_send)
            self.block_notice.frame.pack(fill="x")
        self._history()
        self.frame.bind("<Destroy>",self._destroy,add="+")
        self.refresh()

    def _actions(self):
        import tkinter as tk
        from tkinter import ttk

        self.kind=tk.StringVar(master=self.parent,value="domain")
        bar = ttk.Frame(self.frame)
        bar.pack(fill="x", pady=(8, 4))
        self.extra = ttk.Button(bar, text="Xin thêm giờ", style="Main.TButton", command=lambda: self.choose("extra_time"))
        self.app = ttk.Button(bar, text="Xin mở ứng dụng", command=lambda: self.choose("app"))
        self.domain = ttk.Button(bar, text="Xin mở trang web", command=lambda: self.choose("domain"))
        for item in (self.extra, self.app, self.domain):
            item.pack(side="left", fill="x", expand=True, padx=2)
        self.form = ttk.Frame(self.frame)
        self.subject = ttk.Entry(self.form)
        self.send = ttk.Button(self.form, text="Gửi yêu cầu", command=lambda: self.submit(self.choice))
        self.send.pack(side="right")
        ttk.Button(self.form, text="Hủy", command=self.cancel_form).pack(side="right", padx=4)
        self.retry = ttk.Button(self.frame, text="Thử lại cùng yêu cầu", command=self.submit, state="disabled")
        self.notice = ttk.Label(self.frame, text="", wraplength=530)
        self.notice.pack(fill="x", pady=4)

    def cancel_form(self):
        self.form.pack_forget()
        self.choice = None
        self.subject.delete(0, "end")
        self.notice.configure(text="")

    def choose(self, kind):
        if self.closed or not self.can_send or self.pending or self.future is not None:
            return
        if self.choice != kind:
            self.subject.delete(0, "end")
        self.choice = kind
        self.form.pack(before=self.notice, fill="x", pady=4)
        if kind == "extra_time":
            self.subject.pack_forget()
            hint = "Bố mẹ có thể chọn cộng 15, 30 hoặc 60 phút."
        else:
            self.subject.pack(side="left", fill="x", expand=True)
            self.subject.focus_set()
            hint = HINT if kind == "domain" else "Nhập tên ứng dụng bị chặn, ví dụ paint.exe."
        self.notice.configure(text=hint)

    def use_block_domain(self,subject):
        if self.closed or not self.can_send or self.pending or self.future is not None:
            return
        self.choose("domain")
        self.subject.delete(0,"end")
        self.subject.insert(0,subject)
        self.notice.configure(text="Kiểm tra tên miền rồi bấm Gửi yêu cầu.")

    def _history(self):
        import tkinter as tk
        from tkinter import ttk

        bar=ttk.Frame(self.frame)
        bar.pack(fill="x",pady=8)
        self.refresh_button=ttk.Button(bar,text="Cập nhật phản hồi",command=lambda:self.refresh(1))
        self.refresh_button.pack(side="left")
        self.older=ttk.Button(bar,text="Trang sau",command=self._older,state="disabled")
        self.older.pack(side="right")
        self.previous=ttk.Button(bar,text="Trang trước",command=lambda:self.refresh(self.page-1),state="disabled")
        self.previous.pack(side="right",padx=3)
        self.position=ttk.Label(bar,text="Trang 1")
        self.position.pack(side="right",padx=8)
        body=ttk.Frame(self.frame)
        body.pack(fill="both",expand=True)
        self.text=tk.Text(body,height=8,wrap="word",state="disabled")
        scroll=ttk.Scrollbar(body,command=self.text.yview)
        scroll.pack(side="right",fill="y")
        self.text.configure(yscrollcommand=scroll.set)
        self.text.pack(fill="both",expand=True)
        child_cards.decorate(self.text)

    def _show(self,text):
        self.text.configure(state="normal")
        self.text.delete("1.0","end")
        self.text.insert("1.0",text)
        self.text.configure(state="disabled")

    def _controls(self,busy=False):
        enabled=self.can_send and not busy and not self.pending
        if self.pending:
            self.retry.pack(before=self.notice, anchor="w")
        else:
            self.retry.pack_forget()
        for button in (self.extra,self.domain,self.app,self.send):
            button.configure(state="normal" if enabled else "disabled")
        self.subject.configure(state="normal" if enabled else "disabled")
        self.retry.configure(state="normal" if self.can_send and self.pending and not busy else "disabled")
        self.refresh_button.configure(state="disabled" if busy else "normal")
        self.older.configure(state="normal" if self.next_page and not busy else "disabled")
        self.previous.configure(state="normal" if self.can_send and self.page>1 and not busy else "disabled")

    def _start(self,operation,*args):
        if self.closed or self.future is not None:
            return
        if self.job is not None:
            self.parent.after_cancel(self.job)
        self._controls(True)
        self.future=self.worker.submit(operation,*args)
        write=operation==getattr(self.client,"submit",None)
        self.job=self.parent.after(50,lambda:self._poll(write))

    def _older(self):
        if self.next_page:
            self.refresh(self.next_page)

    def refresh(self,page=None):
        if self.closed or self.future is not None:
            return
        if page is not None:
            self.offset = 0
        elif self.can_send:
            position = self.text.yview()
            if isinstance(position, tuple):
                self.offset = position[0]
        self.page=self.page if page is None else page
        if self.page<1:
            self.page=1
        self.next_page=None
        self._show("Đang cập nhật...")
        self._start(self.client.list,*(() if self.page==1 else (self.page,)))

    def submit(self,kind=None):
        if self.future is not None or self.closed or not self.can_send:
            return
        if self.pending:
            if kind is not None:
                return
            payload={"request_id":self.pending["request_id"]} if self.saved else self.pending
        else:
            if kind is None or self.pending:
                return
            self.pending=new_request(kind,self.subject.get())
            if self.pending is None:
                self.notice.configure(text=HINT if kind=="domain" else "Kiểm tra tên ứng dụng có đuôi .exe.")
                return
            payload=self.pending
        self._start(self.client.submit,payload)

    def _result(self,status):
        messages={"accepted":"Đã ghi nhận yêu cầu.","busy":"Đã có yêu cầu chưa xác nhận trên máy.",
                  "stale":"Yêu cầu cũ không còn chờ trên máy. Hãy kiểm tra danh sách.",
                  "invalid":"Kiểm tra tên miền đăng ký hoặc tên ứng dụng.",
                  "rejected":"Máy chủ đã từ chối yêu cầu. Hãy kiểm tra danh sách."}
        if status in messages:
            self.pending,self.saved=None,False
        self.notice.configure(text=messages.get(status,"Chưa xác minh được. Hãy cập nhật trước khi thử lại."))

    def _view(self,view):
        online=view["status"]=="online"
        if not online:
            self.pending,self.saved=None,False
            self.reconnecting = True
            self.notice.configure(text="Chưa thể đối chiếu yêu cầu. Bấm Cập nhật khi có kết nối.")
        else:
            previous=self.pending
            if "retry" in view:
                self.pending=view["retry"]
                self.saved=self.pending is not None
            if self.saved:
                self.notice.configure(text="Có yêu cầu chưa xác nhận. Chỉ thử lại cùng yêu cầu nếu em muốn.")
            elif previous and any(row.get("request_id")==previous["request_id"] for row in view["requests"]):
                self.notice.configure(text="Máy chủ đã ghi nhận yêu cầu.")
            elif previous and "retry" in view:
                self.notice.configure(text="Không còn bản chờ trên máy. Hãy kiểm tra danh sách.")
            elif not self.can_send:
                self.notice.configure(text=HINT if self.reconnecting else "Chọn một mục rồi kiểm tra trước khi gửi cho bố mẹ.")
                self.reconnecting = False
        if self.saved or not online:
            self.form.pack_forget()
            self.choice = None
            self.subject.configure(state="normal")
            self.subject.delete(0,"end")
            original=self.pending or {}
            self.kind.set(original.get("subject_type") or "domain")
            if original.get("subject"):
                self.subject.insert(0,original["subject"])
        self.can_send=online
        self.next_page=self.page+1 if online and view.get("truncated") and self.page<MAX_PAGE else None
        self.position.configure(text=f"Trang {self.page}")
        self._controls()
        if online:
            child_cards.responses(self, view, EFFECT, title)
        else:
            self.seen.clear()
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
        if write:
            self.subject.configure(state="normal")
            self.subject.delete(0,"end")
            self.form.pack_forget()
            self.choice = None
            self._result(value["status"])
            self.refresh(1)
        else:
            self._view(value)
            self.job=self.parent.after(REFRESH_MS,self.refresh)

    def dispose(self):
        if dispose_polling(self,self.worker):
            self.pending=None
            self.kind=None
            if self.block_notice is not None:
                self.block_notice.dispose()

    def _destroy(self,event):
        if event.widget is self.frame:
            self.dispose()
