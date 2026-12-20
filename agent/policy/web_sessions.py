"""Recheck only dedicated sockets explicitly owned by the managed client."""
from contextlib import contextmanager
import socket
from threading import Lock

from agent.policy.domain_rules import blocked, lock_exception
from shared.domain_categories import normalize


class OwnedWebSessions:
    def __init__(self, state):
        self._state = state
        self._lock = Lock()
        self._entries = {}

    @contextmanager
    def watch(self, host, stream):
        """One destination per socket. No global socket enumeration or URL logging."""
        name = normalize(host)
        if not isinstance(stream, socket.socket) or stream.fileno() < 0:
            raise ValueError("open owned socket required")
        token = object()
        with self._lock:
            if stream in self._entries or len(self._entries) >= 128:
                raise ValueError("web registration unavailable")
            self._entries[stream] = (name, token)
        try:
            yield
        finally:
            with self._lock:
                if self._entries.get(stream) == (name, token):
                    del self._entries[stream]

    def poll(self, live):
        with self._lock:
            entries = tuple(self._entries.items())
        if not entries or not live():
            return
        state = self._state()
        if state.mode != "restricted":
            return
        for stream, (name, token) in entries:
            if not blocked(lock_exception(name, state) or "block_lock"):
                continue
            if not live() or self._state() != state:
                return
            with self._lock:
                if not live() or self._entries.get(stream) != (name, token):
                    continue
                try:
                    stream.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass  # Peer may already be gone. Release our local handle.
                stream.close()
                del self._entries[stream]

    def run(self, stop):
        try:
            while not stop.is_set():
                self.poll(lambda: not stop.is_set())
                stop.wait(0.2)
        finally:
            with self._lock:
                self._entries.clear()
