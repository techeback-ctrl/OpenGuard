"""Fresh read-only audit tab, async IPC and deterministic UI disposal."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import timezone

from agent.tray.lifecycle import dispose_polling
from shared.events import RETENTION_US
from shared.reporting import from_us

LABELS={"policy":"Thay đổi chính sách","command":"Lệnh từ xa đã tạo",
        "profile":"Tạo hồ sơ trẻ",
        "request":"Phản hồi yêu cầu","deletion":"Yêu cầu xóa dữ liệu",
        "revocation":"Thu hồi thiết bị"}


def audit_text(view):
    if view.get("status")=="large_entry":
        return "Mục lịch sử vượt giới hạn IPC; xem bản đầy đủ trên Child Web Dashboard được cấp quyền."
    if view.get("status")!="online" or view.get("audit") is None:
        return "Chưa xác minh được lịch sử. Không hiển thị bản sao cũ."
    model=view["audit"]
    lines=["Lịch sử thiết bị này và thay đổi cấp hồ sơ · tối đa 90 ngày.",
           "Lệnh đã tạo / policy đã xuất bản chưa phải xác nhận áp dụng.",
           "Máy chủ: "+from_us(model["server_time_utc"],timezone.utc).isoformat()]
    for row in model["entries"]:
        scope=row["target_scope"]
        lines.extend(("",LABELS[row["kind"]],
                      "Người thay đổi: "+row["actor"]+" · "+from_us(row["timestamp"],timezone.utc).isoformat(),
                      "Hồ sơ: "+scope["child_id"]+" · Thiết bị: "+(scope["device_id"] or "Tất cả"),
                      "IP nguồn: "+row["source_ip"],"Trước: "+json.dumps(row["old_values"],ensure_ascii=False,indent=2),
                      "Sau: "+json.dumps(row["new_values"],ensure_ascii=False,indent=2)))
    if not model["entries"]:
        lines.append("Chưa có thay đổi trong thời hạn lưu.")
    return "\n".join(lines)


class AuditPanel:
    def __init__(self,parent,read):
        import tkinter as tk
        from tkinter import ttk

        self.parent,self.read=parent,read
        self.executor=ThreadPoolExecutor(max_workers=1)
        self.closed,self.job,self.future=False,None,None
        self.page,self.next_page=1,None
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
        self.frame.bind("<Destroy>",self.destroyed,add="+")
        self.refresh(1)

    def show(self,text):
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
        self.page=self.page if page is None else page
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
            text=audit_text(view)
            if view["status"]=="online":
                model=view["audit"]
                self.next_page=model["next_page"]
                if model["entries"]:
                    remaining=min(row["timestamp"] for row in model["entries"])+RETENTION_US-model["server_time_utc"]
                    delay=max(50,min(delay,remaining//1000-1000))
        except Exception:
            text="Chưa xác minh được lịch sử. Không hiển thị bản sao cũ."
        self.future,self.job=None,None
        self.show(text)
        self.next.configure(state="normal" if self.next_page else "disabled")
        self.job=self.parent.after(delay,self.refresh)

    def dispose(self):
        dispose_polling(self,self.executor)

    def destroyed(self,event):
        if event.widget is self.frame:
            self.dispose()
