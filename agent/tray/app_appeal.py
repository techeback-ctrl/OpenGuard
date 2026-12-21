"""One visible, short-lived appeal action. Only a child's click starts the request."""
from concurrent.futures import ThreadPoolExecutor
from time import monotonic

from agent.policy.desktop_apps import selectable
from agent.tray.requests import new_request
from shared.requests import APP_CTA

RESULTS = {
    "accepted": "Đã gửi cho bố mẹ. Em có thể xem phản hồi trong Góc của em.",
    "pending": "Bố mẹ đã nhận được yêu cầu này.",
    "busy": "Có yêu cầu chưa xác nhận. Em hãy kiểm tra trong Góc của em.",
    "offline": "Chưa kết nối được. Em có thể gửi lại trong Góc của em.",
    "uncertain": "Chưa xác nhận được. Em hãy kiểm tra trong Góc của em.",
    "rejected": "Chưa gửi được yêu cầu. Em hãy kiểm tra trong Góc của em.",
}


def submit_appeal(client, name, current=lambda: True):
    if not selectable(name) or not current():
        return "rejected"
    data = new_request("app", name)
    view = client.list()
    if view.get("status") != "online":
        return "offline"
    if view.get("retry"):
        return "busy"
    for row in view["requests"]:
        if (row.get("status") == "pending" and row.get("subject_type") == "app"
                and row.get("subject") == data["subject"]):
            return "pending"
    if not current():
        return "rejected"
    reply = client.submit(data)
    if reply.get("status") != "accepted":
        return reply.get("status", "uncertain")
    receipt = reply.get("request")
    if isinstance(receipt, dict) and all(receipt.get(key) == value for key, value in data.items()):
        return "accepted"
    return "uncertain"


class AppAppeal:
    def __init__(self, parent, client):
        from tkinter import ttk

        self.client = client
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.frame = ttk.Frame(parent)
        self.label = ttk.Label(self.frame, wraplength=480)
        self.label.pack(anchor="w")
        self.button = ttk.Button(self.frame, text=APP_CTA, command=self.send)
        self.button.pack(anchor="w", pady=4)
        self.name = self.future = None
        self.expires = 0

    def show(self, name):
        if not selectable(name) or self.future is not None:
            return
        self.name, self.expires = name, monotonic() + 30
        self.label.configure(text=f"{name} đã bị bố mẹ chặn.")
        self.button.configure(state="normal")
        self.frame.pack(fill="x")

    def send(self):
        if not self.name or self.future is not None or monotonic() >= self.expires:
            return
        self.button.configure(state="disabled")
        self.label.configure(text=f"Đang gửi yêu cầu cho {self.name}…")
        expires = self.expires
        self.future = self.pool.submit(submit_appeal, self.client, self.name,
                                       lambda: self.expires == expires and monotonic() < expires)

    def tick(self, active):
        if self.expires and (not active or monotonic() >= self.expires):
            self.clear()
        if self.future is not None and self.future.done():
            result = "uncertain" if self.future.exception() else self.future.result()
            self.future = None
            if self.name:
                self.label.configure(text=RESULTS.get(result, RESULTS["uncertain"]))
                self.name = None

    def clear(self):
        self.name, self.expires = None, 0
        self.label.configure(text="")
        self.frame.pack_forget()

    def close(self):
        self.expires = 0
        self.pool.shutdown(wait=False, cancel_futures=True)
