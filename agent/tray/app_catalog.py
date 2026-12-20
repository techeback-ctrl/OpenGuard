"""One short-lived mapping from picker options to local shortcuts."""
import time
from uuid import uuid4

from shared.app_picker import CHOICE_LIFETIME, valid_identity


class AppCatalog:
    def __init__(self, scan, identify, *, clock=time.monotonic):
        self.scan, self.identify, self.clock = scan, identify, clock
        self.clear()

    def clear(self):
        self.entries = {}
        self.scope = None
        self.deadline = 0

    def expire(self):
        if self.clock() >= self.deadline:
            self.clear()

    def answer(self, choice, generation, current):
        self.expire()
        if not current():
            return {"unavailable": True}
        if choice is None:
            self.clear()
            entries = self.scan(current)
            if not current():
                return {"unavailable": True}
            self.entries = {str(uuid4()): entry for entry in entries}
            self.scope = generation
            self.deadline = self.clock() + CHOICE_LIFETIME
            return {"apps": [{"id": token, "label": entry.label} for token, entry in self.entries.items()]}
        entry = self.entries.get(choice) if generation == self.scope else None
        app = self.identify(entry, current) if entry is not None else None
        if valid_identity(app) and current() and self.clock() < self.deadline:
            return {"app": app}
        return {"unavailable": True}
