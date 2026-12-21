"""Non-modal application card. All Tk operations stay on the Status UI thread."""
from pathlib import Path
from math import ceil
import tkinter as tk
from tkinter import ttk

BG, INK, TEAL = "#fffbf5", "#061e44", "#00958f"


def rounded(canvas, w, h, r, fill, outline):
    points = (r, 1, w-r, 1, w-1, 1, w-1, r, w-1, h-r, w-1, h-1,
              w-r, h-1, r, h-1, 1, h-1, 1, h-r, 1, r, 1, 1)
    return canvas.create_polygon(points, smooth=True, splinesteps=16, fill=fill, outline=outline)


def button(parent, label, command, px, primary=False, width=None):
    w, h = px(width or (213 if primary else 153)), px(46)
    canvas = tk.Canvas(parent, width=w, height=h, bg=BG, bd=0, takefocus=True, cursor="hand2",
                       highlightthickness=2, highlightbackground=BG, highlightcolor=INK)
    color = TEAL if primary else "white"
    shape = rounded(canvas, w, h, px(11), color, TEAL if primary else "#939ead")
    canvas.create_text(w/2, h/2, text=label, font=("Segoe UI", -px(18), "bold"),
                       fill="white" if primary else INK)
    hover = "#007d79" if primary else "#edf5f5"
    canvas.bind("<Enter>", lambda _: canvas.itemconfigure(shape, fill=hover))
    canvas.bind("<Leave>", lambda _: canvas.itemconfigure(shape, fill=color))
    for event in ("<Button-1>", "<Return>", "<space>"):
        canvas.bind(event, lambda _: command())
    canvas.pack(side="left", padx=px(4))
    return canvas


class PopupView:
    def __init__(self, parent, card, action, dismiss, *, study=None):
        self.window = win = tk.Toplevel(parent, bg=BG)
        win.withdraw()
        try:
            win.title("OpenGuard Kids")
            win.overrideredirect(True)
            win.attributes("-topmost", True)
            win.bind("<Escape>", lambda _: dismiss())
            win.protocol("WM_DELETE_WINDOW", dismiss)
            scale = min(win.winfo_fpixels("1i")/96, win.winfo_screenheight()/555,
                        win.winfo_screenwidth()/505)
            self.px = lambda n: max(1, round(n * scale))
            self.study = study
            self.layout(card, action, dismiss)
            self.center()
            win.deiconify()
            win.lift()
            self.done.focus_set()
        except Exception:
            win.destroy()
            raise

    def layout(self, card, action, dismiss):
        px, win = self.px, self.window
        shell = tk.Canvas(win, bg="#ff00fc", bd=0, highlightthickness=0)
        shell.pack()
        if win.tk.call("tk", "windowingsystem") == "win32":
            win.attributes("-transparentcolor", "#ff00fc")
        else:
            shell.configure(bg=BG)
        self.shell = shell
        self.frame = frame = tk.Frame(shell, bg=BG)
        shell.create_window(px(14), px(5), anchor="nw", window=frame, width=px(456))
        self.header(frame, dismiss)
        self.content = content = tk.Frame(frame, bg=BG)
        content.pack(fill="both")
        raw = tk.PhotoImage(master=win, file=str(Path(__file__).with_name("art") / (card.art + ".png")))
        self.image = raw.subsample(max(1, ceil(raw.width()/px(228))))
        tk.Label(content, image=self.image, bg=BG, bd=0).pack()
        self.text(content, card.title, 25, "bold")
        if card.subtitle:
            self.text(content, card.subtitle, 29, "bold")
        self.body = self.text(content, card.body, 17, pady=9)
        footer = tk.Frame(frame, bg=BG)
        footer.pack(pady=(px(13), px(20)))
        self.actions(footer, card, action, dismiss)

    def actions(self, footer, card, action, dismiss):
        px = self.px
        self.footer = footer
        self.primary = button(footer, card.action, action, px, True, 142 if self.study else None)
        if self.study:
            button(footer, "Xin dùng để học", lambda: self.confirm(card, action, dismiss), px, width=172)
        self.done = button(footer, "Đã hiểu", dismiss, px, width=94 if self.study else None)

    def confirm(self, card, action, dismiss):
        from shared.request_domains import normalize_input, registrable_domain
        for widget in self.footer.winfo_children():
            widget.destroy()
        subject = card.subtitle or "trang web này"
        self.body.configure(text=f"Nếu bố mẹ đồng ý, em được dùng {subject} kể cả khi hết giờ, "
                                 "cho đến khi bố mẹ đổi quy tắc.")
        if not card.subtitle:
            self.text(self.content, "Nhập tên miền, ví dụ chatgpt.com", 16)
            entry = ttk.Entry(self.content, width=35)
            entry.pack()
            entry.focus_set()

        def send():
            if card.subtitle:
                return self.study()
            name = normalize_input(entry.get())
            if not name or registrable_domain(name) != name:
                self.body.configure(text="Chỉ nhập tên miền chính, không nhập đường dẫn hoặc tên miền phụ.")
                return
            entry.configure(state="disabled")
            self.study(name)

        self.primary = button(self.footer, "Gửi yêu cầu", send, self.px, True)
        self.done = button(self.footer, "Đóng", dismiss, self.px)
        self.center()

    def text(self, parent, text, size, weight="normal", pady=0):
        label = tk.Label(parent, bg=BG, fg=INK, text=text, wraplength=self.px(444),
                         font=("Segoe UI", -self.px(size), weight), pady=self.px(pady))
        label.pack()
        return label

    def header(self, frame, dismiss):
        px = self.px
        bar = tk.Frame(frame, bg=BG)
        bar.pack(fill="x")
        mark = tk.Canvas(bar, width=px(31), height=px(29), bg=BG, highlightthickness=0)
        mark.pack(side="left", padx=px(4))
        mark.create_polygon(*map(px, (2, 5, 14, 1, 26, 5, 25, 17, 20, 24, 14, 28, 8, 24, 3, 17)),
                            fill=TEAL)
        mark.create_line(*map(px, (8, 14, 13, 19, 21, 10)), fill="white", width=px(3))
        tk.Label(bar, text="OpenGuard Kids", font=("Segoe UI", -px(17), "bold"),
                 fg=INK, bg=BG).pack(side="left")
        tk.Button(bar, text="×", command=dismiss, bd=0, bg=BG, fg="#444444", cursor="hand2",
                  font=("Segoe UI", -px(23))).pack(side="right")
        tk.Frame(frame, height=1, bg="#e2e1df").pack(fill="x")

    def center(self):
        win, px = self.window, self.px
        win.update_idletasks()
        w, h = px(484), self.frame.winfo_reqheight() + px(10)
        self.shell.configure(width=w, height=h)
        self.shell.delete("background")
        item = rounded(self.shell, w, h, px(19), BG, "#b7c4cf")
        self.shell.addtag_withtag("background", item)
        self.shell.tag_lower(item)
        win.geometry(f"{w}x{h}+{(win.winfo_screenwidth()-w)//2}+{max(0,(win.winfo_screenheight()-h)//2)}")

    def feedback(self, message, schedule=False):
        for widget in self.footer.winfo_children():
            if widget is not self.done:
                widget.pack_forget()
        if schedule:
            for widget in self.content.winfo_children():
                widget.destroy()
            self.text(self.content, "Lịch sử dụng · Giờ Việt Nam", 22, "bold", 12)
            box = tk.Text(self.content, height=12, wrap="word", bg=BG, fg=INK, bd=0,
                          font=("Segoe UI", -self.px(16)), spacing3=self.px(6))
            scroll = ttk.Scrollbar(self.content, command=box.yview)
            scroll.pack(side="right", fill="y")
            box.configure(yscrollcommand=scroll.set)
            box.insert("end", message)
            box.configure(state="disabled")
            box.pack(fill="x")
        else:
            self.body.configure(text=message)
        self.center()
        self.done.focus_set()

    def close(self):
        if self.window.winfo_exists():
            self.window.destroy()
