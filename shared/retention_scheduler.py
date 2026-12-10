"""Lifecycle-owned periodic cleanup, independent of network traffic."""
import math
import threading

DEFAULT_INTERVAL = 60


class RetentionScheduler:
    def __init__(self, cleanup, interval=DEFAULT_INTERVAL):
        if (not callable(cleanup) or type(interval) not in (int, float)
                or not math.isfinite(interval) or not 0 < interval <= 3600):
            raise ValueError("invalid retention scheduler configuration")
        self.cleanup, self.interval = cleanup, interval
        self._stop = threading.Event()
        self._lifecycle = threading.Lock()
        self._tick = threading.Lock()
        self._worker = None
        self.status = "not_started"

    def run_once(self):
        with self._tick:
            try:
                result = self.cleanup()
                self.status = "deferred" if result == "deferred" else "ok"
            except Exception:
                # Never emit payloads, exception text, paths or identifiers.
                self.status = "error"
            return self.status

    def _run(self):
        while not self._stop.wait(self.interval):
            self.run_once()

    def start(self):
        with self._lifecycle:
            if self._worker is not None:
                raise RuntimeError("retention scheduler already started")
            self._stop.clear()
            self.run_once()  # startup sweep before the periodic worker starts
            self._worker = threading.Thread(target=self._run, name="ogk-retention")
            self._worker.start()
        return self

    def stop(self):
        with self._lifecycle:
            if self._worker is None:
                return
            self._stop.set()
            self._worker.join(timeout=15)
            if self._worker.is_alive():
                raise RuntimeError("retention worker did not stop")
            self._worker = None

    def __enter__(self):
        return self.start()

    def __exit__(self, exc_type, exc, trace):
        self.stop()
