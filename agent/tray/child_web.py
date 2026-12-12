"""Visible, explicitly requested one-time web ticket; never launch or log a secret."""
import time
from threading import Event

from agent.tray.lifecycle import dispose_polling, panel_executor
from shared.child_web import TICKET_SECONDS,valid_view


class WebSessionPanel:
    def __init__(self,parent,client,clock=time.monotonic,*,executor=None):
        from tkinter import ttk

        self.parent,self.client,self.clock=parent,client,clock
        self.executor=panel_executor(self,executor)
        self.closed,self.job,self.future=False,None,None
        self.generation,self.started,self.pending_generation=0,0.,None
        self.visible_request=Event()
        self.frame=ttk.Frame(parent,padding=12)
        ttk.Label(self.frame,text="Đăng nhập web · Góc của em",font=("Segoe UI",14,"bold")).pack(anchor="w")
        ttk.Label(self.frame,wraplength=530,text="Mã một lần, tối đa 2 phút. Dùng trình duyệt riêng với phụ huynh, chỉ trên máy chủ HTTPS được cấp quyền.").pack(anchor="w")
        self.generate=ttk.Button(self.frame,text="Em đồng ý · Tạo mã web",command=self.start)
        self.generate.pack(anchor="w",pady=8)
        self.url=ttk.Label(self.frame,wraplength=530)
        self.url.pack(anchor="w")
        self.code=ttk.Entry(self.frame,width=50,state="readonly")
        self.code.pack(fill="x")
        self.notice=ttk.Label(self.frame,wraplength=530)
        self.notice.pack(anchor="w",pady=8)
        self.frame.bind("<Unmap>",self.hidden,add="+")
        self.frame.bind("<Destroy>",self.destroyed,add="+")

    def clear(self):
        if self.code.winfo_exists():
            self.code.configure(state="normal")
            self.code.delete(0,"end")
            self.code.configure(state="readonly")
        if self.url.winfo_exists():
            self.url.configure(text="")

    def start(self):
        if self.closed or self.future is not None or not self.frame.winfo_viewable():
            return
        if self.job is not None:
            self.parent.after_cancel(self.job)
        self.clear()
        self.generate.configure(state="disabled")
        self.notice.configure(text="Đang tạo mã...")
        self.started=self.clock()
        self.pending_generation=self.generation
        self.visible_request.set()
        self.future=self.executor.submit(self.client.issue_web,True,self.visible_request.is_set)
        self.job=self.parent.after(50,self.poll)

    def poll(self):
        if self.closed or self.future is None:
            return
        if not self.future.done():
            self.job=self.parent.after(50,self.poll)
            return
        try:
            value=self.future.result()
        except Exception:
            value=None
        self.future,self.job=None,None
        self.visible_request.clear()
        self.generate.configure(state="normal")
        elapsed=self.clock()-self.started
        if (not valid_view(value) or value["status"]!="online" or not 0<=elapsed<TICKET_SECONDS
                or self.pending_generation!=self.generation or not self.frame.winfo_viewable()):
            self.clear()
            self.notice.configure(text="Không có mã hiện hành. Tạo mã mới khi cần.")
            return
        self.code.configure(state="normal")
        self.code.insert(0,value["ticket"])
        self.code.configure(state="readonly")
        self.url.configure(text=value["login_url"])
        self.notice.configure(text="Nhập mã tại trang trên. Không chia sẻ mã; dùng một lần.")
        self.job=self.parent.after(max(1,int((TICKET_SECONDS-elapsed)*1000)),self.expire)

    def expire(self):
        self.job=None
        if not self.closed:
            self.clear()
            self.notice.configure(text="Mã đã hết hạn.")

    def hidden(self,event):
        if event.widget is self.frame and not self.closed:
            self.generation+=1
            self.visible_request.clear()
            if self.future is not None:
                self.future.cancel()
            self.clear()

    def dispose(self):
        self.visible_request.clear()
        if dispose_polling(self,self.executor):
            self.clear()

    def destroyed(self,event):
        if event.widget is self.frame:
            self.dispose()
