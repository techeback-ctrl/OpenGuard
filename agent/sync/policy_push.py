"""Pinned wakeups only. The signed HTTPS cycle remains the source of authority."""
import json
import sqlite3
import time

from shared.commands import decode_message
from shared.pinned_wss import open_policy_wss


class PolicyPush:
    def __init__(self, transport, quota):
        self.transport, self.quota = transport, quota
        self.uri = f"wss://{transport.host}:{transport.port}/policy-updates"

    def connect(self, token):
        return open_policy_wss(self.uri, self.transport.cafile, self.transport.pin, token)

    def _version(self, message):
        cache = self.quota.runtime.engine.cache
        if (set(message) != {"type", "device_id", "child_id", "version"}
                or message["type"] != "policy_version"
                or (message["device_id"], message["child_id"]) != (cache.device, cache.child)
                or type(message["version"]) is not int or not 0 < message["version"] < 2**63):
            raise ValueError("invalid policy notification")
        return message["version"]

    def apply(self, version, token, current, stop):
        if not current() or not self.quota.ready_for_recheck():
            return "pending"
        if self.quota.applied_version() == version:
            return "applied"
        generation = self.quota.generation
        if not self.quota.confirm_reconnect(token, current):
            rejected = self.quota.runtime.cycle.policy_state == "rejected"
            if current() and (rejected or (generation == self.quota.generation and self.quota.ready_for_recheck())):
                return "failed"
            return "pending"
        # Wait for the sampler to publish the new revision, never debit on a WSS receipt.
        deadline = time.monotonic() + 2
        while current() and generation == self.quota.generation and time.monotonic() < deadline:
            applied = self.quota.applied_version()
            if applied == version:
                return "applied"
            if (applied is not None and applied > version) or stop.wait(.05):
                break
        return "pending"

    def receive(self, ws, token, current, stop, *, raw=None):
        version = self._version(decode_message(ws.recv(timeout=3) if raw is None else raw))
        result = self.apply(version, token, current, stop)
        if result == "applied" and self.quota.applied_version() != version:
            result = "pending"
        if not current():
            raise OSError("policy session changed")
        ws.send(json.dumps({"type": "policy_ack", "version": version, "result": result}))
        receipt = decode_message(ws.recv(timeout=5))
        if (set(receipt) != {"type", "version", "outcome"} or receipt["type"] != "policy_receipt"
                or type(receipt["version"]) is not int or receipt["version"] != version
                or receipt["outcome"] not in ("confirmed", "superseded")):
            raise ValueError("invalid policy confirmation")
        return receipt["outcome"]

    def run(self, stop, credentials):
        from websockets.exceptions import WebSocketException

        delay = 1
        while not stop.is_set():
            token = credentials()
            if token is None:
                stop.wait(1)
                continue
            try:
                with self.connect(token) as ws:
                    delay = 1
                    self._listen(ws, token, stop, credentials)
            except (OSError, ValueError, sqlite3.Error, WebSocketException):
                # Reconnect requests the latest version even if an ACK was lost.
                # The independent heartbeat remains scheduled on transport failure.
                stop.wait(delay)
                delay = min(15, delay*2)

    def _listen(self, ws, token, stop, credentials):
        def current():
            return not stop.is_set() and credentials.current(token)

        while current():
            try:
                raw = ws.recv(timeout=.5)
            except TimeoutError:
                continue
            self.receive(ws, token, current, stop, raw=raw)
