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
    def __init__(self, *args, ready_for_offers=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.ready_for_offers = ready_for_offers

    def _ready(self):
        return self.ready_for_offers is None or self.ready_for_offers() is True

    def _wait_for_delivery(self, stop):
        # The Server offers the queue head immediately after resume. Avoid
        # opening that session early unless we have a durable ACK to reconcile.
        if self._ready() or self.journal.needs_resume():
            return
        while not stop.wait(0.1):
            if self._ready():
                return

    def run(self,stop,credentials,eligible):
        from websockets.exceptions import ConnectionClosed,InvalidStatus

        while not stop.is_set():
            self._wait_for_delivery(stop)
            if stop.is_set():
                break
            token=credentials()
            if token is None:
                stop.wait(1)
                continue
            try:
                with self.session(token) as channel:
                    if self._ready():
                        self._consume(channel,stop,credentials,token,eligible)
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
