"""Non-blocking Windows web notices, independent of desktop application decisions."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import monotonic

from agent.tray.popup_model import Card
from agent.tray.requests import RESULTS
from agent.tray.time_request import request_time
from agent.tray.web_foreground import current_window, foreground_browser

WEB_CARD = Card("clock", "Đã hết giờ sử dụng hôm nay",
                "Trang web này tạm thời bị giới hạn.\n"
                "Em vẫn có thể vào các trang học tập được phép.", "Xin thêm 15 phút")


def eligible(model, view):
    return (model.get("paired") is True and model.get("runtime") == "running"
            and model.get("state") in ("connected", "offline")
            and model.get("heartbeat") in ("online", "offline")
            and model.get("dns_ready") is True and model.get("dns_routed") is True
            and view.get("mode") == "restricted" and view.get("restricted") is True
            and view.get("reason") == "quota_exhausted" and view.get("grace_sec") == 0)


class WebPopups:
    def __init__(self, parent, read, client, *, foreground=None, clock=monotonic):
        self.parent, self.read, self.client = parent, read, client
        self.foreground = foreground or foreground_browser
        self.current = foreground or current_window
        self.clock = clock
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.dialog = self.probe = self.request = self.scope = None
        self.next_check = 0
        self.closed = False
        self.cancel = Event()

    def update(self, model, view, *, app_open=False):
        if self.closed:
            return
        scope = (model.get("device_id"), model.get("policy_version"))
        if app_open or not eligible(model, view) or (self.scope and self.scope != scope):
            self.scope = None
            if self.dialog or self.probe:
                self.dismiss()
            return
        self.scope = scope
        now = self.clock()
        if self.dialog:
            if now >= self.expires:
                self.dismiss()
            elif self.request and self.request.done():
                task, self.request = self.request, None
                result = None if task.exception() else task.result()
                self.dialog.feedback(RESULTS.get(result, RESULTS["uncertain"]))
        elif self.probe:
            if self.probe.done():
                self._present(now)
        elif now >= self.next_check:
            self.started, self.next_check = now, now + 1
            self.probe = self.pool.submit(self._check)

    def _check(self):
        window = self.foreground()
        if window and self.read() == {"quota": True, "recent": True}:
            return window
        return None

    def _present(self, now):
        task, self.probe = self.probe, None
        if task.exception() or not 0 <= now - self.started < 2:
            return
        window = task.result()
        if not window or window != self.current():
            return
        from agent.tray.popup_view import PopupView

        self.cancel, self.submitted = Event(), False
        self.expires = now + 30
        self.dialog = PopupView(self.parent, WEB_CARD, self.start, self.dismiss)

    def start(self):
        if not self.dialog or self.submitted or self.clock() >= self.expires:
            return
        cancel, expires = self.cancel, self.expires

        def current():
            return not cancel.is_set() and self.clock() < expires

        def send():
            client = self.client() if self.client and current() else None
            if client is None:
                return "offline"

            def authorized():
                return current() and (self.read(wait=True) or {}).get("quota") is True and current()

            return request_time(client, authorized)

        self.submitted = True
        self.dialog.feedback("Đang gửi yêu cầu…")
        self.request = self.pool.submit(send)

    def dismiss(self):
        self.cancel.set()
        for task in (self.probe, self.request):
            if task:
                task.cancel()
        dialog, self.dialog = self.dialog, None
        self.probe = self.request = None
        if dialog:
            # Browser retries and subresources can produce many refusals for one page.
            self.next_check = self.clock() + 15
            dialog.close()

    def close(self):
        self.closed = True
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.dismiss()
