"""Monotonic 60-second scheduling and in-memory authenticated time anchor."""
import http.client
import re
import ssl
import time

from shared.pinned_https import InvalidResponse, RemoteRejected
from shared.commands import timestamp, valid_previews

INTERVAL_SECONDS = 60


def valid_reply(value):
    return (isinstance(value, dict)
            and set(value) == {"server_time_utc", "latest_policy_version", "pending_commands"}
            and timestamp(value["latest_policy_version"])
            and valid_previews(value["pending_commands"], value["server_time_utc"]))


class Heartbeat:
    def __init__(self, transport, clock=time.monotonic):
        self.transport, self.clock = transport, clock
        self.next_due = None
        self.last_tick = None
        self.anchor = None
        self.state = "offline"
        self.latest_policy_version = None

    def estimated_server_time(self):
        if self.anchor is None:
            return None
        server, received = self.anchor
        elapsed = self.clock() - received
        if elapsed < 0:
            return self._fail("untrusted")
        return server + int(elapsed * 1_000_000)

    def _fail(self, state):
        self.state = state
        self.anchor = None
        self.latest_policy_version = None
        return None

    def tick(self, token, payload, *, reconnect=False):
        now = self.clock()
        if self.last_tick is not None and now < self.last_tick:
            self.last_tick = now
            self.next_due = now + INTERVAL_SECONDS
            return self._fail("untrusted")
        self.last_tick = now
        if self.next_due is None or now >= self.next_due:
            self.next_due = now + INTERVAL_SECONDS
        elif not reconnect:
            return None
        return self._exchange(token, payload)

    def confirm_newer(self, token, payload):
        """Recheck a signed revision that overtook the scheduled heartbeat."""
        version = payload.get("policy_version")
        now = self.clock()
        if (self.anchor is None or self.last_tick is None or now < max(self.last_tick, self.anchor[1])
                or type(version) is not int or self.latest_policy_version is None
                or version <= self.latest_policy_version):
            return self._fail("untrusted")
        self.last_tick = now
        value = self._exchange(token, payload)
        if value is not None and value["latest_policy_version"] != version:
            return self._fail("untrusted")
        return value

    def _exchange(self, token, payload):
        if not isinstance(token, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", token):
            return self._fail("unauthorized")
        try:
            try:
                value = self.transport.request("/heartbeat", token, payload)
            except RemoteRejected as error:
                if error.status != 400 or "remaining_sec" not in payload:
                    raise
                legacy = {k: v for k, v in payload.items() if k != "remaining_sec"}
                value = self.transport.request("/heartbeat", token, legacy)
            if not valid_reply(value):
                raise InvalidResponse("invalid heartbeat response")
            if self.anchor and value["server_time_utc"] < self.anchor[0]:
                raise InvalidResponse("server clock regressed")
        except RemoteRejected as error:
            return self._fail("unauthorized" if error.status in (401, 403) else "offline")
        except (ssl.SSLError, InvalidResponse):
            return self._fail("untrusted")
        except (OSError, http.client.HTTPException):
            return self._fail("offline")
        received = self.clock()
        if received < self.last_tick:
            return self._fail("untrusted")
        self.anchor = value["server_time_utc"], received
        self.latest_policy_version = value["latest_policy_version"]
        self.state = "online"
        return value

    def run(self, stop, credentials, payload, on_reply):
        """Caller owns cancellation and payload generation; no background thread."""
        while not stop.is_set():
            result = self.tick(credentials(), payload())
            if result is not None:
                on_reply(result)
            stop.wait(max(0, self.next_due - self.clock()))
