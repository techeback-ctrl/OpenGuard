"""Opt-in rotating transports; no credential persistence outside the core vault."""
import ssl

from agent.sync.commands import CommandClient
from agent.sync.event_sync import EventSync


class ManagedEventSync(EventSync):
    def run(self,stop,credentials):
        while not stop.is_set():
            token=credentials()
            if token is None:
                stop.wait(1)
                continue
            result=self.tick(token)
            if result=="unauthorized":
                credentials.reject(token)
            elif result in ("untrusted","rejected","storage_error"):
                stop.set()
                return result
            stop.wait(0.1 if result=="accepted" else 5)
        return "stopped"


class RotatingCommandClient(CommandClient):
    def __init__(self, *args, ready_for_offers=None, confirm_reconnect=None,
                 ready_for_recheck=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.ready_for_offers = ready_for_offers
        self.confirm_reconnect = confirm_reconnect
        self.ready_for_recheck = ready_for_recheck

    def _ready(self):
        return self.ready_for_offers is None or self.ready_for_offers() is True

    def _wait_for_delivery(self, stop, reconnect):
        def ready():
            return self._ready() or (reconnect and self.confirm_reconnect is not None
                                    and self.ready_for_recheck is not None and self.ready_for_recheck())

        # The Server offers the queue head immediately after resume. Avoid
        # opening that session early unless we have a durable ACK to reconcile.
        if ready() or self.journal.needs_resume():
            return
        while not stop.wait(0.1):
            if ready():
                return

    def _deliver(self, stop, credentials, token, eligible, reconnect):
        def current():
            return not stop.is_set() and credentials.current(token)

        recheck = reconnect and self.confirm_reconnect is not None
        resume_only = recheck and self.journal.needs_resume()
        if recheck and not resume_only:
            # Both resume and ACK have server deadlines. Complete policy I/O
            # before opening WSS, except for a dedicated receipt reconciliation.
            if not self.confirm_reconnect(token, current) or not self._ready():
                return
        if not current():
            return
        with self.session(token) as channel:
            if not resume_only and self._ready():
                self._consume(channel, stop, credentials, token, eligible)

    def run(self,stop,credentials,eligible):
        from websockets.exceptions import ConnectionClosed,InvalidStatus

        attempted = False
        while not stop.is_set():
            self._wait_for_delivery(stop, attempted)
            if stop.is_set():
                break
            token=credentials()
            if token is None:
                stop.wait(1)
                continue
            try:
                reconnect, attempted = attempted, True
                self._deliver(stop, credentials, token, eligible, reconnect)
            except InvalidStatus as error:
                if error.response.status_code!=403:
                    return "rejected"
                credentials.reject(token)
            except ConnectionClosed as error:
                if error.rcvd is not None and error.rcvd.code==1008:
                    # Refresh once on a rejected current token. A prior
                    # rotation must not invalidate the replacement token.
                    credentials.reject(token)
            except (ssl.SSLError,ValueError):
                return "rejected"
            except (OSError,TimeoutError):
                pass
            if not stop.is_set():
                stop.wait(1)
        return "stopped"

    def _consume(self,channel,stop,credentials,token,eligible):
        abandoned = False

        def current():
            nonlocal abandoned
            abandoned = stop.is_set() or not credentials.current(token)
            return not abandoned

        while not abandoned and not stop.is_set() and credentials()==token:
            receipt=channel.receive(eligible=eligible,timeout=0.5,current=current)
            if receipt is not None:
                channel.ack(receipt)
