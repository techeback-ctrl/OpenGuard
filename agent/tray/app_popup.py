"""Optional UI consumer of foreground notices. No process, DNS or policy changes."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import monotonic

from agent.tray.app_appeal import RESULTS, submit_appeal
from agent.tray.popup_model import app_card, format_schedule
from agent.tray.time_request import request_time

POPUP_SECONDS = 30


class ApplicationPopups:
    def __init__(self, parent, client, schedule):
        self.parent, self.client, self.schedule = parent, client, schedule
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.dialog = self.event = self.future = None
        self.cancel = Event()
        self.scope = None
        self.quiet_until = {}

    def update(self, view, event):
        """Return True when the popup handles this notice, including repeat detections."""
        now = monotonic()
        scope = view.get("mode"), view.get("reason")
        if scope != self.scope:
            self.quiet_until.clear()
            self.scope = scope
        if scope[0] not in ("allowed", "grace", "restricted"):
            self.dismiss(remember=False)
            return False
        self.quiet_until = {k: end for k, end in self.quiet_until.items() if now < end}
        if self.dialog:
            reason = self.event[0]
            if reason != "app_rule" and scope != ("restricted", reason):
                self.dismiss(remember=False)
            elif now >= self.expires:
                self.dismiss()
            elif self.future and self.future.done():
                self._feedback()
        if not event:
            return False
        if event in self.quiet_until:
            # Only silence the repeated presentation. Never extend the action deadline.
            self.quiet_until[event] = now + POPUP_SECONDS
            return True
        if event != self.event:
            return self.show(event)
        self.last_seen = now
        return True

    def _result(self):
        task, self.future = self.future, None
        result = None if task.cancelled() or task.exception() else task.result()
        if self.event[0] != "schedule" and result in ("accepted", "pending"):
            self.quiet_until[self.event] = monotonic() + POPUP_SECONDS
        return result

    def _feedback(self):
        result = self._result()
        if self.event[0] == "schedule":
            self.dialog.feedback(result or "Chưa tải được lịch sử dụng.", bool(result))
        else:
            self.dialog.feedback(RESULTS.get(result, RESULTS["uncertain"]))

    def show(self, event):
        from agent.tray.popup_view import PopupView
        card = app_card(*event)
        if not card:
            return False
        self.dismiss()
        study = (lambda: self.start(study=True)) if event[0] == "quota_exhausted" else None
        self.dialog = PopupView(self.parent, card, self.start, self.dismiss, study=study)
        self.event, self.cancel = event, Event()
        self.submitted = False
        self.last_seen = monotonic()
        self.expires = self.last_seen + POPUP_SECONDS
        return True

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

    def dismiss(self, *, remember=True):
        self.cancel.set()
        if remember and self.dialog and not self.submitted:
            self.quiet_until[self.event] = self.last_seen + POPUP_SECONDS
        if remember and self.future and self.future.done():
            # A receipt may arrive between the last UI tick and the close click.
            self._result()
        if self.future:
            self.future.cancel()
        dialog, self.dialog = self.dialog, None
        self.event = self.future = None
        if dialog:
            dialog.close()

    def close(self):
        self.scope = None
        self.quiet_until.clear()
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.dismiss(remember=False)
