"""Non-blocking Windows web notices, independent of desktop application decisions."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import monotonic

from agent.tray.popup_model import Card
from agent.tray.requests import RESULTS
from agent.tray.quota import TRANSIENT
from agent.tray.time_request import request_time
from agent.tray.web_foreground import current_window, foreground_browser

WEB_CARD = Card("clock", "Đã hết giờ sử dụng hôm nay",
                "Trang web này tạm thời bị giới hạn.\n"
                "Chưa xác định được tên miền. Bấm Thử lại rồi tải lại trang em muốn mở.", "Xin thêm giờ")


LOADING_CARD = Card("clock", WEB_CARD.title,
                    "Đang lấy tên miền…\nKhi tên trang web hiện ra, em có thể xin bố mẹ cho phép.",
                    WEB_CARD.action)


WAITING_CARD = Card("clock", WEB_CARD.title,
                    "Đang xác định trang web, em chờ một chút nhé…", WEB_CARD.action)


def ready(model):
    return (model.get("paired") is True and model.get("runtime") == "running"
            and model.get("state") in ("connected", "offline")
            and model.get("heartbeat") in ("online", "offline")
            and model.get("dns_ready") is True and model.get("dns_routed") is True)


def eligible(model, view):
    normal = view.get("mode") in ("allowed", "grace") and view.get("restricted") is False
    exhausted = (view.get("mode") == "restricted" and view.get("restricted") is True
                 and view.get("reason") == "quota_exhausted" and view.get("grace_sec") == 0)
    return ready(model) and (normal or exhausted)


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
        missing = scope[1] is None and model.get("heartbeat") == "online"
        if (self.dialog and not app_open and ready(model) and self.scope[2]
                and self.scope[0] == scope[0] and not view.get("clock_anomaly")
                and (missing or self.scope[1] == scope[1])):
            transient = view.get("mode") == "safe_stop" and view.get("reason") in TRANSIENT
            if transient or (missing and scope[2] and eligible(model, view)):
                self._pause()
                return
        if app_open or missing or not eligible(model, view) or (self.scope and self.scope != scope):
            self.scope = None
            if self.dialog or self.probe:
                self.dismiss()
            return
        self.scope = scope
        now = self.clock()
        if self.dialog:
            self._refresh(now)
        elif self.probe:
            if self.probe.done():
                self._present(now)
        elif now >= self.next_check:
            self.cancel = Event()
            self.started, self.next_check = now, now + 1
            self.probe = self.pool.submit(self._check, scope[-1])

    def _pause(self):
        if self.paused:
            return
        self.resume_named = self.named
        self.paused, self.named = True, False
        self.probe = None
        self.cancel.set()
        self.dialog.replace(WEB_CARD, self.start, self.dismiss)
        self.dialog.feedback("Đang kiểm tra lại thời gian sử dụng…")

    def _refresh(self, now):
        if self.paused:
            self.paused = self.named = False
            if self.submitted:
                self.dialog.feedback(self.message)
            else:
                self.cancel = Event()
                if self.resume_named:
                    self.retry()
                elif now >= self.late_until:
                    self.late_until = 0
                    self.dialog.replace(WEB_CARD, self.start, self.dismiss, retry=self.retry)
                else:
                    self.waiting = now >= self.late_until - 7
                    card = WAITING_CARD if self.waiting else LOADING_CARD
                    self.dialog.replace(card, self.start, self.dismiss)
        if self.late_until and not self.submitted:
            self._lookup(now)
        elif self.probe:
            self.probe.cancel()
            self.probe = None
        if self.request and self.request.done():
            task, self.request = self.request, None
            result = None if task.exception() else task.result()
            self.message = RESULTS.get(result, RESULTS["uncertain"])
            self.dialog.feedback(self.message)

    def retry(self):
        if not self.dialog or self.submitted or self.named or self.paused or self.notice or self.late_until:
            return
        self.late_until = self.clock() + 10
        self.waiting = False
        self.dialog.replace(LOADING_CARD, self.start, self.dismiss)

    def _lookup(self, now):
        if self.probe and self.probe.done():
            self._late_domain()
            if self.named:
                return
        if now >= self.late_until:
            self.late_until = 0
            if self.probe:
                self.probe.cancel()
                self.probe = None
            self.dialog.replace(WEB_CARD, self.start, self.dismiss, retry=self.retry)
            return
        if not self.waiting and now >= self.late_until - 7:
            self.waiting = True
            self.dialog.replace(WAITING_CARD, self.start, self.dismiss)
        if self.probe is None:
            self.probe = self.pool.submit(self.read)

    def _late_domain(self):
        from agent.service.setup_ipc import valid_web_reply
        task, self.probe = self.probe, None
        reply = None if task.exception() else task.result()
        if valid_web_reply(reply) and reply.get("domains"):
            self.late_until = 0
            self.named = True
            card, study = self._study_card(tuple(reply["domains"]))
            self.dialog.replace(card, self.start, self.dismiss, study=study)

    def _check(self, quota):
        from agent.service.setup_ipc import valid_web_reply
        window = self.foreground()
        reply = self.read() if window else None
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
        self.waiting = False
        self.notice = result[1]
        card = LOADING_CARD
        if self.notice:
            card = Card("shield", "Trang web này đã bị chặn",
                        "Nếu em nghĩ trang web này bị chặn nhầm,\n"
                        "hãy gửi yêu cầu để bố mẹ xem xét nhé.", "Báo chặn nhầm", self.notice["subject"])
        sites = result[2]
        self.named, self.paused = bool(sites), False
        self.late_until = now + 10 if not sites and not self.notice else 0
        card, study = self._study_card(sites) if sites else (card, None)
        self.dialog = PopupView(self.parent, card, self.start, self.dismiss, study=study)

    def _study_card(self, sites):
        subject = sites[0] if len(sites) == 1 else "Chọn trong các trang vừa bị chặn"
        card = Card("clock", WEB_CARD.title, "Em có thể xin thêm giờ hoặc xin dùng để học.",
                    WEB_CARD.action, subject, sites)
        def study(domain=None):
            if domain is None and len(sites) == 1:
                domain = sites[0]
            if domain in sites:
                self.start(domain)
        return card, study

    def start(self, domain=None):
        if not self.dialog or self.submitted or self.paused:
            return
        if domain is not None and not self.named:
            return
        cancel, notice = self.cancel, self.notice
        # Bound the IPC operation from the click, independent of how long the card was open.
        expires = self.clock() + 30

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
        self.message = "Đang gửi yêu cầu…"
        self.dialog.feedback(self.message)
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
