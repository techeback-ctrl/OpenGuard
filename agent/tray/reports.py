"""Read-only child report panel. The UI receives a scoped provider, never credentials.

A production authenticated IPC adapter and Windows Service binding are separate gates.
"""
from datetime import timezone

from shared.reporting import from_us
from agent.tray import child_cards, child_charts
from agent.tray.lifecycle import dispose_polling, panel_executor


def elapsed(seconds):
    return f"{seconds//3600} giờ {(seconds%3600)//60} phút {seconds%60} giây"


def ranked(rows, field, formatter=str):
    return [f"  • {row['subject']}: {formatter(row[field])}" for row in rows] or ["  Chưa có dữ liệu"]


def privacy_lines(data):
    expiry = data["next_expiry_utc"]
    remain = data["remaining_seconds"]
    if expiry is None or remain is None:
        return ["Dữ liệu lưu tối đa 90 ngày. Chưa có dữ liệu lưu trữ."]
    return ["Dữ liệu lưu tối đa 90 ngày.",
            "Dữ liệu tiếp theo hết hạn: "+from_us(expiry,timezone.utc).strftime("%d/%m/%Y %H:%M:%S UTC"),
            f"Còn lại: {remain//86400} ngày "+elapsed(remain%86400)]


def report_text(view):
    last = view.get("last_success")
    timestamp = "Chưa có" if last is None else from_us(last).strftime("%d/%m/%Y %H:%M:%S UTC")
    pending = view.get("local_pending")
    lines = ["Lần cập nhật báo cáo thành công: "+timestamp,
             "Chưa đồng bộ (sự kiện cục bộ): "+("Không xác định" if pending is None else str(pending))]
    if view.get("status")!="online" or view.get("report") is None:
        return "\n".join(["Báo cáo chưa khả dụng. Không hiển thị dữ liệu cũ.",*lines])
    d = view["report"]
    lines += ["", "Thời gian dùng ứng dụng: "+elapsed(d["app_duration_sec"]),
              f"Truy vấn DNS: {d['domain_query_count']} (không phải lượt truy cập website)",
              f"Chặn ứng dụng: {d['blocked_app_count']} · Chặn tên miền: {d['blocked_domain_count']}",
              "", "Hoạt động theo ngày"]
    for day in d["days"]:
        lines.append(f"  {day['date']}: {elapsed(day['app_duration_sec'])} · DNS {day['domain_query_count']} · Chặn {day['blocked_count']}")
    lines += ["", "Top 10 ứng dụng",*ranked(d["top_apps"],"duration_sec",elapsed),
              "", "Top 10 tên miền",*ranked(d["top_domains"],"query_count"),
              "", "Ứng dụng bị chặn",*ranked(d["blocked_apps"],"blocked_count"),
              "", "Tên miền bị chặn",*ranked(d["blocked_domains"],"blocked_count"),"",*privacy_lines(d)]
    return "\n".join(lines)


class ReportPanel:
    """Embed in the Standard User Tray window; no delete or policy controls."""
    def __init__(self, parent, read_report, *, executor=None):
        import tkinter as tk
        from tkinter import ttk

        self.parent, self.read_report = parent, read_report
        self.executor = panel_executor(self, executor)
        self.future, self.job, self.closed = None, None, False
        self.web, self.filter, self.snapshot, self.offset = False, "all", None, 0
        self.period = tk.StringVar(master=parent,value="day")
        self.frame = ttk.Frame(parent,padding=16)
        ttk.Label(self.frame,text="Hoạt động của em",font=("Segoe UI",16,"bold")).pack(anchor="w")
        toolbar = ttk.Frame(self.frame)
        toolbar.pack(fill="x",pady=8)
        for title, value in (("Hôm nay", "day"), ("Tuần này", "week")):
            ttk.Radiobutton(toolbar, text=title, variable=self.period, value=value,
                            command=self.change_period).pack(side="left", padx=(0, 10))
        ttk.Button(toolbar,text="Làm mới",command=self.refresh).pack(side="right")
        body = ttk.Frame(self.frame)
        body.pack(fill="both",expand=True)
        self.text = tk.Text(body,wrap="word",height=20,state="disabled",font=("Segoe UI",11))
        scroll = ttk.Scrollbar(body,orient="vertical",command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right",fill="y")
        self.text.pack(side="left",fill="both",expand=True)
        child_cards.decorate(self.text)
        self.text.bind("<Configure>", lambda e: child_charts.resize(self.text, e.width))
        self.frame.bind("<Destroy>",self._destroy,add="+")
        self.refresh()

    def change_period(self):
        self.snapshot, self.offset = None, 0
        self.refresh()

    def select(self, key, value):
        if self.closed or self.snapshot is None:
            return
        if key == "web":
            self.web = value
        elif key == "filter":
            self.filter = value
        self.offset = 0
        child_charts.render(self)

    def _show(self, text):
        self.snapshot = None
        self.text.configure(state="normal")
        self.text.delete("1.0","end")
        self.text.insert("1.0",text)
        self.text.configure(state="disabled")

    def refresh(self):
        if self.closed:
            return
        if self.snapshot:
            self.offset = self.text.yview()[0]
        self._show("Đang cập nhật báo cáo...")
        if self.future is not None:
            return
        if self.job is not None:
            self.parent.after_cancel(self.job)
        period = self.period.get()
        self.future = self.executor.submit(self.read_report,period)
        self.job = self.parent.after(50,lambda:self._poll(period))

    def _poll(self, period):
        if self.closed or self.future is None:
            return
        if not self.future.done():
            self.job = self.parent.after(50,lambda:self._poll(period))
            return
        value = None
        try:
            value = self.future.result()
            text = report_text(value) if value.get("status") != "online" or not value.get("report") else None
        except Exception:
            text = "Báo cáo chưa khả dụng. Không hiển thị dữ liệu cũ."
        self.future, self.job = None, None
        if self.period.get() != period:
            self.refresh()
            return
        if text is None:
            self.snapshot = value
            try:
                child_charts.render(self)
            except Exception:
                self._show("Chưa hiển thị được báo cáo. Em hãy thử làm mới.")
        else:
            self._show(text)
        delay = 15000
        if isinstance(value, dict) and value.get("report") is not None:
            remaining = value["report"].get("remaining_seconds")
            if type(remaining) is int:
                delay = max(50,min(delay,remaining*1000-1000))
        self.job = self.parent.after(delay,self.refresh)

    def dispose(self):
        if dispose_polling(self,self.executor):
            self.period = self.snapshot = None

    def _destroy(self,event):
        if event.widget is self.frame:
            self.dispose()
