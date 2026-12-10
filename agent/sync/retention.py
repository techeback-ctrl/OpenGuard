"""Independent Agent cleanup worker; Windows service wiring is a separate gate."""
from shared.retention_scheduler import RetentionScheduler, DEFAULT_INTERVAL


def agent_retention(outbox, interval=DEFAULT_INTERVAL):
    """The caller owns this worker for the Agent lifetime, not a sync request."""
    return RetentionScheduler(outbox.retention_cleanup, interval)
