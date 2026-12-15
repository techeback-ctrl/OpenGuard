"""Transient type/count/status-only diagnostics of synthetic activity delivery."""
from collections import deque
from threading import Lock


def trace_activity_pipeline(monkeypatch):
    from agent.sync.activity import ActivityProducer
    from agent.sync.event_sync import EventSync
    from agent.sync.report_source import ChildReportSource
    from agent.time.managed_quota import ManagedQuota
    from server.events import Events

    history = deque(maxlen=96)
    lock = Lock()

    def record(stage, values):
        with lock:
            history.append((stage, *values))

    def wrap(owner, name, stage, summarize):
        original = getattr(owner, name)

        def traced(self, *args, **kwargs):
            try:
                result = original(self, *args, **kwargs)
            except Exception as error:
                record(stage, (type(error).__name__,))
                raise
            record(stage, summarize(args, kwargs, result))
            return result

        monkeypatch.setattr(owner, name, traced)

    def emission(args, kwargs, result):
        return (args[1], result is True)

    def ingestion(args, kwargs, result):
        code, reply = result
        return (code, reply.get("accepted_count") if isinstance(reply, dict) else None)

    def report(args, kwargs, result):
        view = result.get("report") or {}
        return (result["status"], result.get("local_pending"),
                *(view.get(k) for k in ("domain_query_count", "blocked_domain_count", "blocked_app_count")))

    wrap(ManagedQuota, "dns_activity_context", "dns-scope", lambda args, kwargs, result: (result is not None,))
    wrap(ManagedQuota, "collect_dns_activity", "dns-attribution", lambda args, kwargs, result: (result is True,))
    wrap(ActivityProducer, "_emit", "producer", emission)
    wrap(EventSync, "tick", "outbox-sync", lambda args, kwargs, result: (result,))
    wrap(Events, "ingest", "server-ingest", ingestion)
    wrap(ChildReportSource, "read", "report", report)

    def dump():
        with lock:
            # No identifiers, subjects, timestamps, token, input or payload.
            print("Synthetic activity pipeline (type/status/count only): " + str(list(history)), flush=True)

    return dump
