"""Caller-owned Agent network lifecycle and independent retention worker."""
from agent.sync.retention import agent_retention
from shared.retention_scheduler import DEFAULT_INTERVAL


class AgentSyncRuntime:
    """Keep retention running even if the network loop stops for authorization."""

    def __init__(self, sync, retention_interval=DEFAULT_INTERVAL, *, journal=None):
        self.sync = sync
        self.retention = agent_retention(sync.outbox, retention_interval, journal=journal)

    def run(self, stop, credentials):
        """The owner supplies a threading.Event and controls start/stop."""
        with self.retention:
            result = self.sync.run(stop, credentials)
            if not stop.is_set():
                stop.wait()
            return result
