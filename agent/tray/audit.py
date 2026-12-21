"""Fresh read-only audit tab, async IPC and deterministic UI disposal."""
import json
from agent.tray import child_cards
from datetime import timezone

from agent.tray.lifecycle import dispose_polling, panel_executor
from shared.audit import MAX_PAGE, valid_page, valid_window
from shared.events import RETENTION_US
from shared.reporting import from_us

LABELS={"policy":"Thay đổi chính sách","command":"Lệnh từ xa đã tạo",
        "profile":"Tạo hồ sơ trẻ",
        "request":"Phản hồi yêu cầu","deletion":"Yêu cầu xóa dữ liệu",
        "revocation":"Thu hồi thiết bị"}


LARGE_ENTRY = {"status": "large_entry", "audit": None}
UNVERIFIED = "Chưa xác minh được lịch sử. Không hiển thị bản sao cũ."


def audit_text(view, page=1):
    if view == LARGE_ENTRY and valid_page(page):
        hint = ("Chọn “Cũ hơn” để bỏ qua riêng mục này và kiểm tra phần tiếp theo."
                if page < MAX_PAGE else "Đã đến giới hạn tra cứu trên thiết bị.")
        return ("Mục này quá lớn để hiển thị trong Góc của em. " + hint
                + "\nCó thể xem đầy đủ trên trang lịch sử web nếu được cấp quyền.")
    if view.get("status")!="online" or view.get("audit") is None:
        return UNVERIFIED
    model=view["audit"]
    lines=["Lịch sử thiết bị này và thay đổi cấp hồ sơ · tối đa 90 ngày.",
           "Lệnh đã tạo hoặc chính sách đã xuất bản có thể chưa được áp dụng.",
           "Máy chủ: "+from_us(model["server_time_utc"],timezone.utc).isoformat()]
    for row in model["entries"]:
        lines.extend(("", LABELS[row["kind"]], detail_text(row)))
    if not model["entries"]:
        lines.append("Chưa có thay đổi trong thời hạn lưu." if page == 1
                     else "Không tìm thấy thay đổi cũ hơn trong thời hạn lưu.")
    return "\n".join(lines)


def detail_text(row):
    scope = row["target_scope"]
    return "\n".join(("Người thay đổi: " + row["actor"] + " · " + from_us(row["timestamp"], timezone.utc).isoformat(),
                      "Hồ sơ: " + scope["child_id"] + " · Thiết bị: " + (scope["device_id"] or "Tất cả"),
                      "IP nguồn: " + row["source_ip"],
                      "Trước: " + json.dumps(row["old_values"], ensure_ascii=False, indent=2),
                      "Sau: " + json.dumps(row["new_values"], ensure_ascii=False, indent=2)))


def navigation(view, page):
    if not valid_page(page):
        raise ValueError("invalid history position")
    if view == LARGE_ENTRY:
        return page + 1 if page < MAX_PAGE else None
    if view["status"] != "online":
        return None
    model = view["audit"]
    if not valid_window(model, page):
        raise ValueError("invalid history page")
    return model["next_page"]


class AuditPanel:
    def __init__(self,parent,read,*,executor=None):
        import tkinter as tk
        from tkinter import ttk

        self.parent,self.read=parent,read
        self.executor=panel_executor(self,executor)
        self.closed,self.job,self.future=False,None,None
        self.page,self.next_page=1,None
        self.expanded, self.model, self.offset = set(), None, 0
        self.frame=ttk.Frame(parent,padding=12)
        ttk.Label(self.frame,text="Lịch sử thay đổi",font=("Segoe UI",14,"bold")).pack(anchor="w")
        bar=ttk.Frame(self.frame)
        bar.pack(fill="x")
        self.first=ttk.Button(bar,text="Mới nhất",command=lambda:self.refresh(1))
        self.first.pack(side="left")
        self.next=ttk.Button(bar,text="Cũ hơn",command=self.older,state="disabled")
        self.next.pack(side="right")
        body=ttk.Frame(self.frame)
        body.pack(fill="both",expand=True)
        self.text=tk.Text(body,wrap="word",height=18,state="disabled")
        scroll=ttk.Scrollbar(body,command=self.text.yview)
        scroll.pack(side="right",fill="y")
        self.text.configure(yscrollcommand=scroll.set)
        self.text.pack(fill="both",expand=True)
        child_cards.decorate(self.text)
        self.frame.bind("<Destroy>",self.destroyed,add="+")
        self.refresh(1)

    def toggle(self, key):
        if self.closed or self.model is None:
            return
        self.offset = self.text.yview()[0]
        self.expanded.symmetric_difference_update({key})
        child_cards.timeline(self, self.model, LABELS, detail_text)

    def show(self,text):
        self.model = None
        self.text.configure(state="normal")
        self.text.delete("1.0","end")
        self.text.insert("1.0",text)
        self.text.configure(state="disabled")

    def older(self):
        if self.next_page is not None:
            self.refresh(self.next_page)

    def refresh(self,page=None):
        if self.closed or self.future is not None:
            return
        if page is not None:
            self.expanded.clear()
            self.offset = 0
        elif self.model:
            self.offset = self.text.yview()[0]
        self.page=self.page if page is None else page
        self.next_page=None
        if self.job is not None:
            self.parent.after_cancel(self.job)
        self.next.configure(state="disabled")
        self.show("Đang xác minh lịch sử...")
        self.future=self.executor.submit(self.read,self.page)
        self.job=self.parent.after(50,self.poll)

    def poll(self):
        if self.closed or self.future is None:
            return
        if not self.future.done():
            self.job=self.parent.after(50,self.poll)
            return
        delay=15000
        self.next_page=None
        try:
            view=self.future.result()
            self.next_page=navigation(view,self.page)
            text = audit_text(view, self.page) if view["status"] != "online" else None
            if view["status"]=="online":
                model=view["audit"]
                if model["entries"]:
                    remaining=min(row["timestamp"] for row in model["entries"])+RETENTION_US-model["server_time_utc"]
                    delay=max(50,min(delay,remaining//1000-1000))
        except Exception:
            self.next_page=None
            text=UNVERIFIED
        self.future,self.job=None,None
        if text is None:
            self.model = model
            try:
                child_cards.timeline(self, model, LABELS, detail_text)
            except Exception:
                self.show(UNVERIFIED)
        else:
            self.expanded.clear()
            self.show(text)
        self.next.configure(state="normal" if self.next_page else "disabled")
        self.job=self.parent.after(delay,self.refresh)

    def dispose(self):
        self.model = None
        self.expanded.clear()
        dispose_polling(self,self.executor)

    def destroyed(self,event):
        if event.widget is self.frame:
            self.dispose()
