"""Local rendering of a validated report, with independent duration and count scales."""
from agent.tray.child_cards import BLUE, INK, MUTED, begin, duration, end, line, local_time


def ranking(data, web, mode):
    suffix = "domains" if web else "apps"
    field = "query_count" if web else "duration_sec"
    used = {r["subject"]: r[field] for r in data["top_" + suffix]} if mode != "blocked" else {}
    denied = {r["subject"]: r["blocked_count"] for r in data["blocked_" + suffix]} if mode != "allowed" else {}
    return [(name, used.get(name), denied.get(name)) for name in dict.fromkeys([*used, *denied])]


def chart(text, height, draw):
    import tkinter as tk
    canvas = tk.Canvas(text, height=height, width=max(10, text.winfo_width()-36), bg="white",
                       highlightthickness=0, borderwidth=0)
    def paint(event):
        canvas.delete("all")
        draw(canvas, event.width)
    canvas.bind("<Configure>", paint)
    canvas.bind("<MouseWheel>", lambda e: text.yview_scroll(-1 if e.delta > 0 else 1, "units"))
    text.window_create("end", window=canvas, pady=3)
    text.insert("end", "\n", "gap")


def resize(text, width):
    for canvas in text.winfo_children():
        if canvas.winfo_class() == "Canvas":
            canvas.configure(width=max(10, width-36))


def tiles(c, width, report):
    blocked = report["blocked_app_count"] + report["blocked_domain_count"]
    values = (("Dùng ứng dụng", duration(report["app_duration_sec"])),
              ("Truy vấn DNS", str(report["domain_query_count"])), ("Lần bị chặn", str(blocked)))
    for n, (title, value) in enumerate(values):
        x, right = n*width/3+2, (n+1)*width/3-4
        color = "white" if not n else INK
        fill = ("#193f79", "#eaf2ff", "#fff0ec")[n]
        c.create_polygon(x+12, 0, right-12, 0, right, 0, right, 12, right, 76, right, 88,
                         right-12, 88, x+12, 88, x, 88, x, 76, x, 12, x, 0, smooth=True, fill=fill)
        c.create_text(x+11, 19, text=title, anchor="w", fill=color, font=("Segoe UI", 10))
        size = 16 if len(value) < 8 else 11
        c.create_text(x+11, 55, text=value, anchor="w", width=max(20, right-x-18),
                      fill=color, font=("Segoe UI", size, "bold"))


def week(c, width, days):
    maximum = max(1, *(d["app_duration_sec"] for d in days))
    step = width / len(days)
    for i, day in enumerate(days):
        seconds = day["app_duration_sec"]
        x, y = (i+.5)*step, 90-64*seconds/maximum
        if seconds:
            c.create_rectangle(x-step*.3, y, x+step*.3, 90, fill="#477dea", outline="")
        label = str(seconds//60) if seconds >= 60 else "<1" if seconds else "0"
        c.create_text(x, y-12, text=label, fill=INK, font=("Segoe UI", 9, "bold"))
        c.create_text(x, 104, text=day["date"][8:10]+"/"+day["date"][5:7], fill=MUTED)


def filters(panel):
    from tkinter import ttk
    text = panel.text
    for key, group in (("web", (("Ứng dụng", False), ("Trang web", True))),
                       ("filter", (("Tất cả", "all"), ("Được phép", "allowed"), ("Bị chặn", "blocked")))):
        for label, value in group:
            item = ttk.Button(text, text=label, style="Pill.TButton", width=len(label)+3,
                              command=lambda k=key, v=value: panel.select(k, v))
            if getattr(panel, key) == value:
                item.state(["selected"])
            text.window_create("end", window=item, padx=2, pady=4)
        text.insert("end", "   " if key == "web" else "\n")


def draw_rows(panel, data):
    text = panel.text
    rows = ranking(data, panel.web, panel.filter)
    if not rows:
        line(text, "Chưa có dữ liệu cho lựa chọn này.", "title")
    peak = max([n or 0 for _, n, _ in rows] + [1])
    for subject, amount, blocked in rows:
        text.insert("end", subject + "     ", "title")
        if amount is not None:
            text.insert("end", f"{amount} truy vấn" if panel.web else duration(amount), "accent")
        if blocked:
            text.insert("end", f"   Chặn {blocked} lần   ", "red")
        text.insert("end", "\n")
        if amount:
            chart(text, 7, lambda c, w, r=amount/peak: meter(c, w, r))
    if panel.web:
        line(text, "Một trang có thể tạo nhiều truy vấn DNS, kể cả khi chạy nền.")
    else:
        line(text, "Thời gian dùng ứng dụng có thể khác thời gian tính vào hạn mức.")


def meter(canvas, width, ratio):
    canvas.create_line(4, 3, width-4, 3, width=6, fill="#edf1f7", capstyle="round")
    canvas.create_line(4, 3, max(5, (width-4)*ratio), 3, width=6, fill=BLUE, capstyle="round")


def render(panel):
    view, text = panel.snapshot, panel.text
    data = view["report"]
    begin(text)
    pending = view.get("local_pending")
    note = "Không rõ số sự kiện chờ" if pending is None else f"{pending} sự kiện chờ đồng bộ"
    line(text, local_time(view.get("last_success")) + "   ·   " + note)
    chart(text, 90, lambda c, w: tiles(c, w, data))
    if panel.period.get() == "week" and data["days"]:
        line(text, "Thời gian dùng ứng dụng theo ngày  ·  phút", "heading")
        chart(text, 119, lambda c, w: week(c, w, data["days"]))
    filters(panel)
    draw_rows(panel, data)
    line(text, "", "gap")
    line(text, "Chi tiết hoạt động", "heading")
    line(text, "Thời gian dùng ứng dụng · " + duration(data["app_duration_sec"])
         + f"     Truy vấn DNS: {data['domain_query_count']}")
    line(text, f"Chặn ứng dụng {data['blocked_app_count']} lần    ·    Chặn tên miền {data['blocked_domain_count']} lần")
    for day in data["days"]:
        line(text, f"{day['date']}   ·   {duration(day['app_duration_sec'])}   ·   "
             f"{day['domain_query_count']} truy vấn   ·   {day['blocked_count']} lần chặn")
    line(text, "Quyền riêng tư", "heading")
    line(text, "Dữ liệu được lưu tối đa 90 ngày.")
    if data["next_expiry_utc"] is not None and data["remaining_seconds"] is not None:
        line(text, "Hết hạn tiếp theo · " + local_time(data["next_expiry_utc"]))
        days, seconds = divmod(data["remaining_seconds"], 86400)
        line(text, f"Còn lại {days} ngày " + duration(seconds))
    end(text, panel.offset)
