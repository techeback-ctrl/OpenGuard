"""One modeless, informational notice for each newly observed applied revision."""


class PolicyNotice:
    def __init__(self, parent):
        self.parent = parent
        self.window = None
        self.device = None
        self.version = 0

    def update(self, model, allowed):
        if not allowed:
            self.dismiss()
            return
        if self.device != model["device_id"]:
            self.dismiss()
            self.device = model["device_id"]
            self.version = 0
        version = model.get("policy_version")
        if (model["heartbeat"] != "online" or type(version) is not int
                or version <= self.version):
            return
        self._show(version)
        self.version = version

    def _show(self, version):
        from tkinter import Toplevel, ttk

        self.dismiss()
        window = self.window = Toplevel(self.parent)
        window.title("OpenGuard Kids")
        window.resizable(False, False)
        panel = ttk.Frame(window, padding=20)
        panel.pack(fill="both")
        ttk.Label(panel, text="Chính sách đã được cập nhật",
                  font=("Segoe UI", 14, "bold")).pack(anchor="w")
        ttk.Label(panel, text=f"Máy của em đang áp dụng chính sách phiên bản {version}.",
                  wraplength=380).pack(anchor="w", pady=(10, 4))
        ttk.Label(panel, text="Để xem thay đổi, mở Góc của em → Lịch sử.",
                  wraplength=380).pack(anchor="w")
        ttk.Button(panel, text="Đã biết", command=self.dismiss).pack(anchor="e", pady=(16, 0))
        window.protocol("WM_DELETE_WINDOW", self.dismiss)
        window.lift()
        window.attributes("-topmost", True)
        window.after(1500, lambda: window.attributes("-topmost", False))

    def dismiss(self):
        if self.window is not None:
            self.window.destroy()
            self.window = None
