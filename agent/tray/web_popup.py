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
                "Chưa xác định được tên miền. Em có thể xin thêm giờ.", "Xin thêm giờ")


def eligible(model, view):
    return (model.get("paired") is True and model.get("runtime") == "running"
            and model.get("state") in ("connected", "offline")
            and model.get("heartbeat") in ("online", "offline")
            and model.get("dns_ready") is True and model.get("dns_routed") is True
            and ((view.get("mode") in ("allowed", "grace") and view.get("restricted") is False)
                 or (view.get("mode") == "restricted" and view.get("restricted") is True
                     and view.get("reason") == "quota_exhausted" and view.get("grace_sec") == 0)))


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
        scope = (model.get("device_id"), model.get("policy_version"), view.get("mode") == "restricted")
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
            self.cancel = Event()
            self.started, self.next_check = now, now + 1
            self.probe = self.pool.submit(self._check, scope[-1])

    def _check(self, quota):
        from agent.service.setup_ipc import valid_web_reply
        window = self.foreground()
        reply = self.read() if window else None
        if quota and reply == {"quota": True, "recent": True}:
            # Give Windows DNS Client time to deliver the matching browser event.
            if self.cancel.wait(1.15):
                return None
            reply = self.read()
        if quota and valid_web_reply(reply) and reply.get("quota") and reply.get("recent"):
            return window, None, tuple(reply.get("domains", ()))
        if not quota and valid_web_reply(reply) and "notice" in reply:
            return window, reply["notice"], ()
        return None

    def _present(self, now):
        task, self.probe = self.probe, None
        if task.exception() or not 0 <= now - self.started < 3:
            return
        result = task.result()
        if not result or result[0] != self.current():
            return
        from agent.tray.popup_view import PopupView

        self.cancel, self.submitted = Event(), False
        self.expires = now + 30
        self.notice = result[1]
        card = WEB_CARD
        if self.notice:
            card = Card("shield", "Trang web này đã bị chặn",
                        "Nếu em nghĩ trang web này bị chặn nhầm,\n"
                        "hãy gửi yêu cầu để bố mẹ xem xét nhé.", "Báo chặn nhầm", self.notice["subject"])
        sites = result[2]
        study = None
        if sites:
            subject = sites[0] if len(sites) == 1 else "Chọn trong các trang vừa bị chặn"
            card = Card("clock", WEB_CARD.title, "Em có thể xin thêm giờ hoặc xin dùng để học.",
                        WEB_CARD.action, subject, sites)
            def study(domain=None):
                if domain is None and len(sites) == 1:
                    domain = sites[0]
                if domain in sites:
                    self.start(domain)
        self.dialog = PopupView(self.parent, card, self.start, self.dismiss, study=study)

    def start(self, domain=None):
        if not self.dialog or self.submitted or self.clock() >= self.expires:
            return
        cancel, expires, notice = self.cancel, self.expires, self.notice

        def current():
            return not cancel.is_set() and self.clock() < expires

        def send():
            client = self.client() if self.client and current() else None
            if client is None:
                return "offline"

            if notice:
                from agent.tray.app_appeal import submit_report
                return submit_report(client, "domain", notice["subject"], current)

            def authorized():
                return current() and (self.read(wait=True) or {}).get("quota") is True and current()

            if domain is not None:
                from agent.tray.app_appeal import submit_report
                return submit_report(client, "domain", domain, authorized)
            return request_time(client, authorized)

        self.submitted = True
        self.dialog.feedback("Đang gửi yêu cầu…")
        self.request = self.pool.submit(send)

    def dismiss(self):
        self.notice = None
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
