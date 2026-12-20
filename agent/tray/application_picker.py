"""Read application shortcuts on a worker owned by the visible Status UI."""
import threading
import time

from agent.service.app_picker_ipc import ApplicationPickerPipeClient
from agent.time.windows_session import default_input_desktop
from agent.tray.app_catalog import AppCatalog
from agent.tray.scm_client import running_pid
from agent.tray.start_menu_apps import WindowsStartMenu
from shared.app_picker import valid_job

UI_LEASE_SECONDS = 0.9
LOCAL_JOB_SECONDS = 8


class TrayApplicationPicker:
    def __init__(self, service, pipe, confirmed):
        self.service, self.pipe, self.confirmed = service, pipe + "-apps", confirmed
        self.stop = threading.Event()
        self.visibility = (False, 0, 0)
        self.worker = threading.Thread(target=self._run, name="ogk-start-menu", daemon=True)

    def start(self):
        self.worker.start()

    def set_visible(self, visible):
        previous, epoch, expires = self.visibility
        now = time.monotonic()
        changed = visible != previous or (visible and now >= expires)
        self.visibility = (visible, epoch + int(changed), now + UI_LEASE_SECONDS if visible else 0)

    def _visible(self, epoch):
        visible, latest, expires = self.visibility
        return (visible and epoch == latest and time.monotonic() < expires and not self.stop.is_set())

    def _current_pid(self, pid):
        return pid is not None and self.confirmed() == pid and running_pid(self.service) == pid

    def _answer(self, channel, catalog, epoch, pid):
        data = channel.pull()
        job = data.get("job")
        generation = data.get("generation")
        if (set(data) != {"job", "generation"} or not valid_job(job)
                or type(generation) is not int or generation < 0):
            return
        deadline = time.monotonic() + LOCAL_JOB_SECONDS

        def current():
            return self._visible(epoch) and time.monotonic() < deadline

        if not current() or not self._current_pid(pid) or not default_input_desktop():
            catalog.clear()
            return
        try:
            result = catalog.answer(job["choice_id"], generation, current)
        except (OSError, ValueError):
            result = {"unavailable": True}
        if current() and default_input_desktop():
            channel.finish(job, result, current)

    def _run(self):
        source = WindowsStartMenu()
        catalog = AppCatalog(source.scan, source.identify)
        previous = None
        try:
            while not self.stop.is_set():
                catalog.expire()
                pid, epoch = self.confirmed(), self.visibility[1]
                visible = self._visible(epoch) and default_input_desktop()
                if previous != (pid, epoch) or not visible:
                    catalog.clear()
                if visible and self._current_pid(pid):
                    channel = ApplicationPickerPipeClient(self.pipe, pid, before_send=lambda: self._current_pid(pid))
                    self._answer(channel, catalog, epoch, pid)
                previous = (pid, epoch)
                self.stop.wait(0.75)
        finally:
            catalog.clear()
