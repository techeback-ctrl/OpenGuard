"""Relay bounded application requests over the paired device connection."""
import http.client
import threading
import time
from dataclasses import dataclass, field

from shared.app_picker import DEVICE_APP_PICKER, valid_job, valid_result
from shared.pinned_https import InvalidResponse, RemoteRejected

POLL_SECONDS = 4
JOB_SECONDS = 11


@dataclass
class PendingApplicationJob:
    job: dict
    generation: int
    done: threading.Event = field(default_factory=threading.Event)
    result: dict | None = None


class AgentApplicationPicker:
    def __init__(self, transport, credentials, scope):
        self.transport, self.credentials, self.scope = transport, credentials, scope
        self.lock = threading.Lock()
        self.pending = None

    def local_job(self):
        with self.lock:
            pending = self.pending
            if pending is None or pending.done.is_set() or self.scope() != pending.generation:
                return {"job": None}
            return {"job": pending.job.copy(), "generation": pending.generation}

    def local_result(self, request_id, result):
        with self.lock:
            pending = self.pending
            if (pending is None or pending.done.is_set() or self.scope() != pending.generation
                    or pending.job["request_id"] != request_id or not valid_result(result, pending.job["choice_id"])):
                return False
            pending.result = result.copy()
            pending.done.set()
            return True

    def _wait_for_user(self, job, generation, current):
        deadline = time.monotonic() + JOB_SECONDS
        pending = PendingApplicationJob(job, generation)
        with self.lock:
            self.pending = pending
        try:
            while current() and time.monotonic() < deadline:
                if pending.done.wait(0.15):
                    return pending.result
            return {"unavailable": True}
        finally:
            with self.lock:
                self.pending = None

    def poll_once(self, stop):
        generation = self.scope()
        if generation is None or stop.is_set():
            return POLL_SECONDS
        token = self.credentials()

        def current():
            return (not stop.is_set() and self.scope() == generation and self.credentials.current(token))

        if token is None or not current():
            return POLL_SECONDS
        try:
            value = self.transport.request(DEVICE_APP_PICKER, token)
            job = value.get("job")
            if set(value) == {"job"} and valid_job(job) and current():
                result = self._wait_for_user(job, generation, current)
                if current():
                    self.transport.request(DEVICE_APP_PICKER, token, {"request_id": job["request_id"], **result})
        except RemoteRejected as error:
            if error.status in (401, 403):
                self.credentials.reject(token)
            if error.status == 404:
                return 30
        except (OSError, InvalidResponse, http.client.HTTPException):
            pass
        return POLL_SECONDS

    def run(self, stop):
        while not stop.is_set():
            stop.wait(self.poll_once(stop))
