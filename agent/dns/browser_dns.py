"""Join a local DNS Client reply to an owned proxy response, in RAM only."""
import hashlib
import os
import struct
from threading import Lock
from time import monotonic

from agent.service.windows_owner import BROWSERS, scoped_process
from shared.domain_categories import normalize


DELIVERY_SECONDS = 10
RESPONSE_SECONDS = 1
CLOCK_SKEW = 0.02


def unpack(data):
    # Microsoft-Windows-DNS-Client 3011 v1/v2. Ignore trailing pointer metadata.
    if not 14 <= len(data) <= 768:
        raise ValueError
    def field(offset):
        end = next(i for i in range(offset, len(data)-1, 2) if data[i:i+2] == bytes(2))
        return data[offset:end].decode("utf-16-le"), end+2
    name, pos = field(0)
    kind, = struct.unpack_from("<I", data, pos)
    server, pos = field(pos+4)
    status, pid = struct.unpack_from("<II", data, pos)
    if server.strip(" ;") not in ("127.0.0.1", "::1") or kind not in (1, 28) or not pid:
        raise ValueError
    return normalize(name), kind, pid


class BrowserQueries:
    def __init__(self, clock=monotonic):
        self.clock, self.lock = clock, Lock()
        self.entries = {}
        self.salt = os.urandom(16)

    def _key(self, name, kind):
        return hashlib.blake2s(normalize(name).encode("ascii"), key=self.salt).digest(), kind

    def expire(self):
        now = self.clock()
        with self.lock:
            for key in list(self.entries):
                rows = [r for r in self.entries[key] if 0 <= now-r[0] < DELIVERY_SECONDS]
                if rows:
                    self.entries[key] = rows
                else:
                    del self.entries[key]

    def expect(self, name, kind, identity, publish, ready):
        key = self._key(name, kind)
        with self.lock:
            now = self.clock()
            if key not in self.entries and len(self.entries) >= 256:
                return
            rows = self.entries.setdefault(key, [])
            if len(rows) >= 8:
                # Keep a marker at the oldest retained boundary. An evicted
                # response may still overlap it, even if its event arrives late.
                rows.pop(0)
                rows[0] = (rows[0][0], None)
            rows.append((now, (identity, publish, ready)))

    def _take(self, key, when):
        with self.lock:
            rows = self.entries.get(key, ())
            matches = [i for i, (start, _) in enumerate(rows)
                       if start - CLOCK_SKEW <= when <= start + RESPONSE_SECONDS]
            if len(matches) != 1:
                return None
            index = matches[0]
            start, callback = rows[index]
            # Keep the window as a marker so duplicates cannot match another retry.
            rows[index] = (start, None)
            return (start, callback) if callback else None

    def event(self, data, when):
        try:
            with self.lock:
                if not self.entries:
                    return
            name, kind, pid = unpack(data)
            key = self._key(name, kind)
            row = self._take(key, when)
            if not row:
                return
            expected, publish, ready = row[1]
            if not 0 <= self.clock()-row[0] < DELIVERY_SECONDS or not ready():
                return
            if scoped_process(pid, expected, int(row[0]*1e9), name=True) in BROWSERS and ready():
                publish()
        except (ValueError, StopIteration, struct.error, OSError, OverflowError):
            return
