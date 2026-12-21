"""Presentation only. Dates follow the same UTC+7 calendar as reports."""
from datetime import timedelta, timezone

from shared.reporting import from_us

BLUE = "#215bd0"
INK = "#192d49"
BG = "#f3f7fc"
MUTED = "#526682"
COLORS = {"blue": (BLUE, "#eaf1ff"), "green": ("#086349", "#dcf7ed"),
          "red": ("#9b3142", "#ffebef"), "amber": ("#854600", "#fff1d4")}


def local_time(stamp):
    if stamp is None:
        return "Chưa đồng bộ"
    return from_us(stamp, timezone(timedelta(hours=7))).strftime("%d/%m/%Y · %H:%M")


def duration(sec):
    parts = ((sec // 3600, "giờ"), (sec // 60 % 60, "phút"), (sec % 60, "giây"))
    return " ".join(f"{v} {unit}" for v, unit in parts if v) or "0 phút"


def theme(window):
    from tkinter import ttk
    style = ttk.Style(window)
    style.theme_use("clam")
    style.configure(".", background=BG, foreground=INK, font=("Segoe UI", 10))
    style.configure("TNotebook", borderwidth=0, tabmargins=0)
    style.configure("TNotebook.Tab", width=10, anchor="center", padding=(10, 10), font=("Segoe UI", 11, "bold"))
    style.map("TNotebook.Tab", padding=[], background=[("selected", BLUE), ("!selected", "white")],
              foreground=[("selected", "white"), ("!selected", MUTED)])
    style.configure("TButton", padding=(10, 6), background="white", bordercolor="#d6e0ea")
    style.map("TButton", background=[("active", "#e8f0ff")])
    style.configure("Main.TButton", font=("Segoe UI", 10, "bold"))
    style.map("Main.TButton", background=[("disabled", "#dae2f1"), ("active", "#174994"), ("!disabled", BLUE)],
              foreground=[("disabled", MUTED), ("!disabled", "white")])
    style.configure("Pill.TButton", padding=(7, 5), font=("Segoe UI", 9, "bold"))
    style.map("Pill.TButton", background=[("pressed", BLUE), ("selected", BLUE), ("active", "#d9e7ff")],
              foreground=[("selected", "white")])


def decorate(text):
    text.configure(bg="white", fg=INK, relief="flat", borderwidth=0, highlightthickness=1,
                   highlightbackground="#dce5f2", padx=14, pady=10, font=("Segoe UI", 10), width=1)
    for name, size, color in (("heading", 12, INK), ("title", 11, INK), ("accent", 10, BLUE)):
        text.tag_configure(name, font=("Segoe UI", size, "bold"), foreground=color, spacing1=7, spacing3=4)
    text.tag_configure("small", foreground=MUTED, font=("Segoe UI", 9), spacing3=4)
    text.tag_configure("old", foreground=MUTED, overstrike=True)
    text.tag_configure("gap", background=BG, font=("Segoe UI", 4), spacing1=6, spacing3=4)
    for name, (fg, bg) in COLORS.items():
        text.tag_configure(name, foreground=fg, background=bg, font=("Segoe UI", 10, "bold"),
                           spacing1=4, spacing3=5)


def begin(text):
    text.configure(state="normal")
    text.delete("1.0", "end")


def end(text, offset=0):
    text.configure(state="disabled")
    text.yview_moveto(offset)


def line(text, value, tag="small"):
    text.insert("end", value + "\n", tag)


def button(text, title, action):
    from tkinter import ttk
    btn = ttk.Button(text, text=title, command=action, style="Pill.TButton")
    text.window_create("end", window=btn, pady=4)
    text.insert("end", "\n")


def decision(row):
    if row["status"] == "pending":
        return "Chờ bố mẹ", "amber"
    if row["status"] == "denied":
        return "Chưa đồng ý", "red"
    effect = row.get("effect") or {}
    suffix = f" +{effect.get('minutes', 15)} phút" if row["kind"] == "extra_time" and effect else ""
    if effect.get("status") == "applied":
        return "Đã áp dụng" + suffix, "green"
    failed = effect.get("status") in ("expired", "rejected", "superseded")
    return "Đã duyệt" + suffix, "red" if failed else "blue"


def responses(panel, view, effects, title):
    text = panel.text
    begin(text)
    line(text, "Phản hồi của bố mẹ", "heading")
    line(text, "Cập nhật · " + local_time(view.get("last_success")))
    seen = {}
    for row in view["requests"]:
        effect = (row.get("effect") or {}).get("status")
        status, color = decision(row)
        key = row.get("request_id")
        seen[key] = (status, effect)
        changed = key in panel.seen and panel.seen[key] != seen[key]
        line(text, title(row), "title")
        text.insert("end", ("  Mới  ·  " if changed else "  ") + status + "  ", color)
        line(text, "   " + effects.get(effect, ""))
        when = "Gửi " + local_time(row["requested_at"])
        if row.get("decided_at") is not None:
            when += "     Phản hồi " + local_time(row["decided_at"])
        line(text, when)
        line(text, "", "gap")
    panel.seen = seen
    if not view["requests"]:
        line(text, "Chưa có yêu cầu trên trang này.", "title")
    if view.get("retry"):
        line(text, "Chưa xác nhận · " + title(view["retry"]), "amber")
    end(text, panel.offset)


def rules(policy, key):
    items = {}
    for rule in policy[key]:
        name = rule.get("name") or rule.get("domain")
        identity = (name, rule.get("sha256"), rule.get("include_subdomains"))
        items[identity] = "Cho phép" if rule["action"] == "allow" else "Chặn"
    return items


def policy_changes(old, new):
    if not old:
        return [("Quy tắc sử dụng", "Chưa có", "Đã tạo")]
    rows = []
    for field, title in (("weekday_sec", "Ngày thường"), ("weekend_sec", "Cuối tuần")):
        a, b = old["quota"][field], new["quota"][field]
        if a != b:
            rows.append((title, duration(a), duration(b)))
    if old["schedule"] != new["schedule"]:
        rows.append(("Lịch sử dụng", "Lịch cũ", "Đã cập nhật"))
    for key in ("domain_rules", "app_rules"):
        before, after = rules(old, key), rules(new, key)
        for identity in dict.fromkeys([*before, *after]):
            a, b = before.get(identity, "Không đặt"), after.get(identity, "Không đặt")
            if a != b:
                name = identity[0] + (" và miền con" if identity[2] else "")
                rows.append((name, a, b))
    return rows or [("Quy tắc", "Bản trước", "Đã cập nhật")]


def changes(row):
    kind, new = row["kind"], row["new_values"]
    if kind == "policy":
        return policy_changes(row["old_values"], new)
    if kind == "request":
        extra = new["kind"] == "extra_time"
        effect = new["response"].get("effect") or {}
        status = "Đã duyệt" if new["status"] == "granted" else "Chưa đồng ý"
        if extra and effect:
            status += f" +{effect.get('minutes', 15)} phút"
        return [("Xin thêm giờ" if extra else "Báo chặn nhầm", "Chờ bố mẹ", status)]
    if kind == "command":
        label = {"lock": "Giới hạn sử dụng", "unlock": "Gỡ khóa thủ công", "add15": "Cộng 15 phút"}
        return [(label[new["kind"]], "Chưa gửi", "Đã tạo lệnh")]
    return {"profile": [("Hồ sơ", "Chưa có", "Đã tạo")],
            "deletion": [("Xóa dữ liệu", "Chưa yêu cầu", "Đã yêu cầu")],
            "revocation": [("Thiết bị", "Đã liên kết", "Đã thu hồi")]}[kind]


def timeline(panel, model, labels, detail_text):
    text = panel.text
    begin(text)
    line(text, "Máy này và hồ sơ của em   ·   " + local_time(model["server_time_utc"]) + "   ·   Tối đa 90 ngày")
    line(text, "Lệnh mới và quy tắc đã lưu có thể chưa có hiệu lực trên máy.")
    ids = {r["audit_id"] for r in model["entries"]}
    panel.expanded.intersection_update(ids)
    for row in model["entries"]:
        key = row["audit_id"]
        line(text, "●  " + local_time(row["timestamp"]) + "    " + labels[row["kind"]], "accent")
        items = changes(row)
        for label, old, new in items if key in panel.expanded else items[:3]:
            line(text, label, "title")
            text.insert("end", old, "old")
            text.insert("end", "    →    ")
            line(text, new, "blue")
        if len(items) > 3 and key not in panel.expanded:
            line(text, f"Còn {len(items)-3} thay đổi")
        button(text, "Thu gọn  −" if key in panel.expanded else "Chi tiết  +", lambda k=key: panel.toggle(k))
        if key in panel.expanded:
            line(text, detail_text(row))
        line(text, "", "gap")
    if not ids:
        line(text, "Chưa có thay đổi trong thời hạn lưu." if panel.page == 1 else "Không có thay đổi cũ hơn.")
    end(text, panel.offset)
