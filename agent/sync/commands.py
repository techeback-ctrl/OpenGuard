"""Caller-driven pinned WSS command client for a synthetic-only journal."""
import json
import ssl
import time
from contextlib import contextmanager

from agent.sync.command_journal import CommandJournal
from shared.commands import decode_message, timestamp, valid_command
from shared.pinned_wss import open_pinned_wss


class CommandConnection:
    def __init__(self, ws, journal, clock, started, hello_time, received):
        self.ws, self.journal, self.clock = ws, journal, clock
        self.started, self.hello_time, self.received = started, hello_time, received
        self.last_server = hello_time

    def resume(self):
        receipts = self.journal.pending(now=self.hello_time)
        self.ws.send(json.dumps({"type": "resume", "receipts": receipts}))
        response = decode_message(self.ws.recv(timeout=5))
        expected = [item["command_id"] for item in receipts]
        if response != {"type": "resumed", "confirmed": expected}:
            raise ValueError("invalid resume confirmation")
        self.journal.confirm(expected)

    def receive(self, *, eligible, timeout=1, current=None):
        try:
            message = decode_message(self.ws.recv(timeout=timeout))
        except TimeoutError:
            return None
        received = self.clock()
        if set(message) != {"type", "command", "server_time_utc"} or message["type"] != "command":
            raise ValueError("invalid command offer")
        command, server = message["command"], message["server_time_utc"]
        if not valid_command(command) or command["device_id"] != self.journal.device:
            raise ValueError("command scope mismatch")
        if not timestamp(server) or server < self.last_server or received < self.received:
            raise ValueError("command clock regressed")
        if not command["issued_at"] <= server < command["expires_at"]:
            raise ValueError("expired command offer")
        if current is not None and current() is not True:
            return None
        # Evaluate eligibility only after the authenticated offer is received.
        allowed = eligible() if callable(eligible) else eligible
        observed = self._offer_time(received, server, command, current)
        if observed is None:
            return None
        return self.journal.apply(command, observed, eligible=allowed,
            before_effect=lambda: self._offer_time(received, server, command, current))

    def _offer_time(self, received, server, command, current):
        if current is not None and current() is not True:
            return None
        now = self.clock()
        if now < max(received, self.received):
            raise ValueError("monotonic clock regressed")
        # Conservative expiry bound includes time spent on the initial handshake.
        observed = server + int((now-received)*1_000_000)
        upper = max(observed, self.hello_time + int((now-self.started)*1_000_000))
        if upper >= command["expires_at"]:
            raise ValueError("command validity cannot be established")
        self.last_server, self.received = server, now
        return observed

    def ack(self, receipt):
        self.ws.send(json.dumps({"type": "ack", "receipt": receipt}))
        result = decode_message(self.ws.recv(timeout=5))
        if result != {"type": "confirmed", "command_id": receipt["command_id"]}:
            raise ValueError("invalid ACK confirmation")
        self.journal.confirm([receipt["command_id"]])


class CommandClient:
    def __init__(self, uri, cafile, pin, journal, clock=time.monotonic):
        if not isinstance(journal, CommandJournal):
            raise ValueError("synthetic journal required")
        self.uri, self.cafile, self.pin = uri, cafile, pin
        self.journal, self.clock = journal, clock

    @contextmanager
    def session(self, token):
        started = self.clock()
        with open_pinned_wss(self.uri, self.cafile, self.pin, token) as ws:
            hello = decode_message(ws.recv(timeout=5))
            received = self.clock()
            expected = {"type", "device_id", "child_id", "server_time_utc"}
            if (set(hello) != expected or hello["type"] != "command_session"
                    or hello["device_id"] != self.journal.device
                    or hello["child_id"] != self.journal.child
                    or not timestamp(hello["server_time_utc"]) or received < started):
                raise ValueError("invalid command session")
            channel = CommandConnection(ws, self.journal, self.clock, started,
                                        hello["server_time_utc"], received)
            channel.resume()
            yield channel

    def run(self, stop, credentials, eligible):
        """Explicit caller lifecycle; reconnect only on transport loss."""
        from websockets.exceptions import ConnectionClosed, InvalidStatus

        while not stop.is_set():
            try:
                with self.session(credentials()) as channel:
                    while not stop.is_set():
                        receipt = channel.receive(eligible=eligible, timeout=0.5,
                                                  current=lambda: not stop.is_set())
                        if receipt is not None:
                            channel.ack(receipt)
            except (ssl.SSLError, InvalidStatus, ValueError):
                return "rejected"
            except (OSError, ConnectionClosed, TimeoutError):
                stop.wait(1)
        return "stopped"
