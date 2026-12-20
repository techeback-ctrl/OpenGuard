"""Read-only tray details. Use the status already obtained through the setup client."""
from hashlib import sha256
from pathlib import Path

from agent.service.setup_ipc import UNAVAILABLE, valid_status
from agent.tray.setup import status_text

VERSION = "0.0.0"  # Matches the package version in pyproject.toml.
TITLES = {"connection": "Trạng thái kết nối", "version": "Thông tin phiên bản"}


def version_lines():
    # The project version alone does not distinguish consecutive installer builds.
    digest = sha256()
    try:
        for name in ("brand.py", "notification.py", "product.py", "tray_info.py"):
            digest.update(Path(__file__).with_name(name).read_bytes())
        fingerprint = digest.hexdigest()[:12]
    except OSError:
        fingerprint = "Không đọc được"
    return ("OpenGuard Kids cho Windows", "Phiên bản " + VERSION,
            "Mã nhận diện giao diện  ·  " + fingerprint)


def connection_lines(model):
    current = model if valid_status(model) else UNAVAILABLE
    runtime = {"waiting": "Đang chờ ghép nối", "starting": "Đang khởi động",
               "running": "Đang chạy", "stopped": "Đã dừng", "failed": "Gặp lỗi",
               "unavailable": "Chưa xác minh được"}
    return ("Dịch vụ  ·  " + runtime[current["runtime"]],) + status_text(current)[:2]


class TrayInfo:
    def __init__(self, parent, kind, model):
        import tkinter as tk
        from tkinter import ttk

        self.kind = kind
        self.window = tk.Toplevel(parent)
        self.window.title(TITLES[kind] + " · OpenGuard Kids")
        self.window.resizable(False, False)
        body = ttk.Frame(self.window, padding=20)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text=TITLES[kind], font=("Segoe UI", 15, "bold"),
                  foreground="#1759b7").pack(anchor="w", pady=(0, 10))
        self.lines = []
        for text in connection_lines(model) if kind == "connection" else version_lines():
            line = ttk.Label(body, text=text, wraplength=400, font=("Segoe UI", 10))
            line.pack(anchor="w", pady=4)
            self.lines.append(line)
        ttk.Button(body, text="Đóng", command=self.window.destroy).pack(anchor="e", pady=(14, 0))
        self.window.bind("<Escape>", lambda _: self.window.destroy())
        self.window.lift()

    def refresh(self, model):
        if self.kind == "connection" and self.window.winfo_exists():
            for line, text in zip(self.lines, connection_lines(model)):
                line.configure(text=text)
