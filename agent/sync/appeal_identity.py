"""Transient identities for the 30-second application appeal popup."""
from threading import Lock
from time import monotonic


class RecentBlocks:
    def __init__(self, clock=monotonic):
        self.clock = clock
        self.lock = Lock()
        self.entries = {}

    def _prune(self, scope, now):
        self.entries = {key: value for key, value in self.entries.items()
                        if scope is not None and key[0] == scope and 0 <= now - value[0] < 30}

    def remember(self, app, scope):
        with self.lock:
            now = self.clock()
            self._prune(scope, now)
            if scope is None or app.role != "ordinary":
                return
            key = scope, app.name.casefold()
            if key not in self.entries and len(self.entries) >= 16:
                return
            previous = self.entries.get(key)
            digest = app.sha256 if not previous or previous[1] == app.sha256 else None
            self.entries[key] = now, digest

    def expire(self, stop):
        while not stop.wait(1):
            with self.lock:
                now = self.clock()
                self.entries = {k: v for k, v in self.entries.items() if 0 <= now - v[0] < 30}

    def clear(self):
        with self.lock:
            self.entries.clear()

    def lookup(self, name, scope):
        with self.lock:
            self._prune(scope, self.clock())
            return self.entries.get((scope, name.casefold()), (None, None))[1]
