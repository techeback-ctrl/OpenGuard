"""Caller-driven event synchronization; never acknowledge before durable Server reply."""
import http.client
import ssl
import sqlite3

from shared.pinned_https import InvalidResponse, RemoteRejected
from agent.sync.deletion import sync_deletion
from agent.sync.outbox import StaleBatch


class EventSync:
    def __init__(self, transport, outbox):
        self.transport, self.outbox = transport, outbox

    def tick(self, token):
        try:
            lower = self.outbox.estimated_now()
            state = self.transport.request("/events/state", token)
            self.outbox.reconcile(state, not_before=lower)
            sync_deletion(self.transport, self.outbox, token)
            batch = self.outbox.prepare()
            if batch is None:
                return "empty"
            receipt = self.transport.request("/events", token, batch)
            self.outbox.confirm(receipt, batch)
            return "accepted"
        except StaleBatch:
            return "reconcile_required"
        except RemoteRejected as error:
            if error.status in (401, 403):
                return "unauthorized"
            if error.status in (409, 422):
                return "reconcile_required"
            return "rejected"
        except sqlite3.Error:
            return "storage_error"
        except (ssl.SSLError, InvalidResponse, ValueError):
            return "untrusted"
        except (OSError, http.client.HTTPException):
            return "offline"

    def run(self, stop, credentials):
        """Caller-owned Lab loop; retry transport loss and drain batches on reconnect."""
        while not stop.is_set():
            result = self.tick(credentials())
            if result in ("unauthorized", "untrusted", "rejected", "storage_error"):
                return result
            stop.wait(0.1 if result == "accepted" else 5)
        return "stopped"
