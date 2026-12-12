"""Independent Agent cleanup worker; Windows service wiring is a separate gate."""
from shared.retention_scheduler import RetentionScheduler, DEFAULT_INTERVAL


def agent_retention(outbox, interval=DEFAULT_INTERVAL, *, journal=None):
    """The caller owns this worker for the Agent lifetime, not a sync request."""
    if journal is not None and (journal.device, journal.child) != (outbox.device, outbox.child):
        raise ValueError("command retention scope mismatch")

    def cleanup():
        result = outbox.retention_cleanup()
        if journal is not None and result == "ok":
            now = outbox.estimated_now()
            if now is None:
                return "deferred"
            journal.pending(now=now)
        return result

    return RetentionScheduler(cleanup, interval)
