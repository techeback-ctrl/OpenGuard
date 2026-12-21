"""Read-only comparison window for administrator-provided public Lab inputs."""
import sys

FIELDS = (("host", "Địa chỉ IPv4 riêng của máy chủ"), ("port", "Cổng HTTPS từ 1024 đến 65535"),
          ("folder", "Thư mục cục bộ chứa ca.pem và server.pem"),
          ("pin", "SHA-256 của chứng chỉ máy chủ · 64 ký tự 0–9 và a–f"))
WAITING = "Chưa đối chiếu. Hãy nhập thông tin quản trị viên đã cung cấp."
FAILURE = ("Không thể xác nhận. Kiểm tra địa chỉ, cổng, hai tệp công khai, hạn chứng chỉ và SHA-256 "
           "với quản trị viên. Không đổi mã theo kết quả kết nối lỗi.")
MATCH = ("Chứng chỉ, địa chỉ IP và SHA-256 khớp. Cổng đúng định dạng. "
         "Chưa kết nối máy chủ và chưa lưu cấu hình.")


def verify_fields(fields):
    from agent.sync.lab_config import local_path
    from agent.sync.server_bundle import check_server_bundle, parse_port

    directory = local_path(fields["folder"])
    check_server_bundle(fields["host"], parse_port(fields["port"]), directory/"ca.pem",
                        directory/"server.pem", fields["pin"])


class ServerCheck:
    def __init__(self, window):
        import tkinter as tk
        from tkinter import ttk

        window.title("OpenGuard Kids · Đối chiếu máy chủ")
        window.minsize(420, 480)
        frame = ttk.Frame(window, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Đối chiếu máy chủ ngoại tuyến", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        intro = ("Chỉ dùng thông tin công khai do quản trị viên cấp. "
                 "Không nhập khóa riêng, mật khẩu hoặc mã ghép. Bước này không thay đổi Core.")
        self.guide = ttk.Label(frame, text=intro, wraplength=490)
        self.guide.pack(anchor="w", fill="x", pady=(5, 3))
        self.fields = {}
        for name, label in FIELDS:
            ttk.Label(frame, text=label).pack(anchor="w", pady=(7, 2))
            value = tk.StringVar(master=window)
            value.trace_add("write", self.changed)
            entry = ttk.Entry(frame, textvariable=value, width=58)
            entry.pack(fill="x")
            self.fields[name] = value
            if name == "host":
                entry.focus_set()
        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=12)
        ttk.Button(actions, text="Đối chiếu", command=self.compare).pack(side="left")
        ttk.Button(actions, text="Đóng", command=window.destroy).pack(side="right")
        self.notice = ttk.Label(frame, text=WAITING, wraplength=490)
        self.notice.pack(anchor="w", fill="x")
        frame.bind("<Configure>", self.resize)
        window.bind("<Return>", lambda _: self.compare())

    def resize(self, event):
        for widget in (self.guide, self.notice):
            widget.configure(wraplength=max(200, event.width - 40))

    def compare(self):
        try:
            verify_fields({name: value.get() for name, value in self.fields.items()})
        except (OSError, ValueError):
            self.notice.configure(text=FAILURE)
        else:
            self.notice.configure(text=MATCH)

    def changed(self, *_):
        self.notice.configure(text=WAITING)


def main():
    if len(sys.argv) != 1:
        return 2
    try:
        from agent.tray.child_dashboard import require_standard_user

        require_standard_user()
        from agent.tray.brand import application_window

        window = application_window()
        ServerCheck(window)
        window.mainloop()
    except Exception:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
