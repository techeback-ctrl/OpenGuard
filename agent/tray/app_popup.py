"""Optional UI consumer of foreground notices. No process, DNS or policy changes."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import monotonic

from agent.tray.app_appeal import RESULTS, submit_appeal
from agent.tray.popup_model import app_card, format_schedule
from agent.tray.time_request import request_time


class ApplicationPopups:
    def __init__(self, parent, client, schedule):
        self.parent, self.client, self.schedule = parent, client, schedule
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.dialog = self.event = self.future = None
        self.cancel = Event()

    def update(self, view, event):
        if view.get("mode") not in ("allowed", "grace", "restricted"):
            return self.dismiss()
        if self.dialog:
            reason = self.event[0]
            expired = monotonic() >= self.expires
            if expired or (reason != "app_rule" and (
                    view.get("mode") != "restricted" or view.get("reason") != reason)):
                self.dismiss()
        if event and event != self.event:
            self.show(event)
        elif event and self.dialog:
            self.expires = monotonic() + 30
            self.dialog.window.lift()
        if self.future and self.future.done():
            task, self.future = self.future, None
            result = None if task.exception() else task.result()
            if self.event[0] == "schedule":
                self.dialog.feedback(result or "Chưa tải được lịch sử dụng.", bool(result))
            else:
                self.dialog.feedback(RESULTS.get(result, RESULTS["uncertain"]))

    def show(self, event):
        from agent.tray.popup_view import PopupView
        card = app_card(*event)
        if not card:
            return
        self.dismiss()
        study = (lambda: self.start(study=True)) if event[0] == "quota_exhausted" else None
        self.dialog = PopupView(self.parent, card, self.start, self.dismiss, study=study)
        self.event, self.cancel = event, Event()
        self.submitted = False
        self.expires = monotonic() + 30

    def start(self, *, study=False):
        if not self.event or self.submitted or self.cancel.is_set() or monotonic() >= self.expires:
            return
        reason, name = self.event
        cancel, expires = self.cancel, self.expires

        def current():
            return not cancel.is_set() and monotonic() < expires

        def run():
            if reason == "schedule":
                return format_schedule(self.schedule())
            client = self.client() if self.client and current() else None
            if client is None:
                return "offline"
            if reason == "app_rule" or study:
                return submit_appeal(client, name, current)
            return request_time(client, current)

        self.dialog.feedback("Đang tải lịch…" if reason == "schedule" else "Đang gửi yêu cầu…")
        self.submitted = True
        self.future = self.pool.submit(run)

    def dismiss(self):
        self.cancel.set()
        if self.future:
            self.future.cancel()
        dialog, self.dialog = self.dialog, None
        self.event = self.future = None
        if dialog:
            dialog.close()

    def close(self):
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.dismiss()
