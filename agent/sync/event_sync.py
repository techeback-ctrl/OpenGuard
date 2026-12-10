"""Caller-driven event synchronization; never acknowledge before durable Server reply."""
import http.client
import ssl

from shared.pinned_https import InvalidResponse, RemoteRejected


class EventSync:
    def __init__(self, transport, outbox):
        self.transport, self.outbox = transport, outbox

    def tick(self, token):
        try:
            state = self.transport.request("/events/state", token)
            self.outbox.reconcile(state)
            batch = self.outbox.prepare()
            if batch is None:
                return "empty"
            receipt = self.transport.request("/events", token, batch)
            self.outbox.confirm(receipt, batch)
            return "accepted"
        except RemoteRejected as error:
            if error.status in (401, 403):
                return "unauthorized"
            if error.status in (409, 422):
                return "reconcile_required"
            return "rejected"
        except (ssl.SSLError, InvalidResponse, ValueError):
            return "untrusted"
        except (OSError, http.client.HTTPException):
            return "offline"
