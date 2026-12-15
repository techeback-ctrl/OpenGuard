"""Local protected recovery record for one isolated Client Lab network lease.

Only configuration identity and attempted operation keys are recorded. Never
store queries, browsing history, process histories, credentials or output.
"""
import json
import os
from pathlib import Path

from agent.storage.acl import current_sid, own_created_objects, private_directory, verify_private

ROOT = Path(r"C:\OGK-Lab\Recovery")


class RecoveryReceipt:
    def __init__(self, scope, keys, *, root=ROOT):
        self.scope = dict(scope)
        self.keys = tuple(keys)
        self.root = Path(root)
        self.owner = current_sid()
        self.raw = json.dumps(self.scope, sort_keys=True, separators=(",", ":")).encode("ascii")
        self.plan_path = self.root / "lease.json"

    def _read(self, path):
        verify_private(path, self.owner)
        if not path.is_file() or path.stat().st_nlink != 1 or path.stat().st_size > 4096:
            raise ValueError("unexpected recovery record")
        return path.read_bytes()

    def _write(self, path, value):
        with own_created_objects():
            with path.open("xb") as stream:
                stream.write(value)
                stream.flush()
                os.fsync(stream.fileno())
        if self._read(path) != value:
            raise ValueError("recovery record not verified")

    def _marker(self, key):
        if key not in self.keys:
            raise ValueError("unknown recovery operation")
        return self.root / ("attempt-" + key)

    def begin(self):
        private_directory(self.root)
        if any(self.root.iterdir()):
            raise ValueError("existing recovery record; do not adopt")
        self._write(self.plan_path, self.raw)

    def check(self):
        private_directory(self.root, create=False)
        if self._read(self.plan_path) != self.raw:
            raise ValueError("recovery identity mismatch")
        allowed = {self.plan_path.name} | {self._marker(key).name for key in self.keys}
        if any(path.name not in allowed for path in self.root.iterdir()):
            raise ValueError("unexpected recovery entry")

    def attempted(self):
        self.check()
        keys = []
        for key in self.keys:
            path = self._marker(key)
            if path.exists():
                if self._read(path) != self.raw:
                    raise ValueError("recovery operation mismatch")
                keys.append(key)
        return keys

    def mark(self, key):
        self.check()
        path = self._marker(key)
        if path.exists():
            if self._read(path) != self.raw:
                raise ValueError("recovery operation mismatch")
        else:
            self._write(path, self.raw)

    def clear(self, key):
        self.check()
        path = self._marker(key)
        if path.exists():
            if self._read(path) != self.raw:
                raise ValueError("recovery operation mismatch")
            path.unlink()

    def finish(self):
        if self.attempted():
            raise ValueError("unrestored recovery operations")
        self.plan_path.unlink()
