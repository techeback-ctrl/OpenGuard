"""Monotonic 60-second scheduling and in-memory authenticated time anchor."""
import http.client
import ssl
import time

from shared.pinned_https import InvalidResponse, RemoteRejected

INTERVAL_SECONDS = 60


def valid_reply(value):
    return (isinstance(value, dict)
            and set(value) == {"server_time_utc", "latest_policy_version"}
            and type(value["server_time_utc"]) is int and 0 <= value["server_time_utc"] < 2**63
            and type(value["latest_policy_version"]) is int
            and 0 <= value["latest_policy_version"] < 2**63)


class Heartbeat:
    def __init__(self, transport, clock=time.monotonic):
        self.transport, self.clock = transport, clock
        self.next_due = None
        self.anchor = None
        self.state = "offline"
        self.latest_policy_version = None

    def estimated_server_time(self):
        if self.anchor is None:
            return None
        server, received = self.anchor
        elapsed = self.clock() - received
        if elapsed < 0:
            self.anchor = None
            self.state = "offline"
            return None
        return server + int(elapsed * 1_000_000)

    def tick(self, token, payload):
        now = self.clock()
        if self.next_due is not None and now < self.next_due:
            return None
        self.next_due = now + INTERVAL_SECONDS
        try:
            value = self.transport.request("/heartbeat", token, payload)
            if not valid_reply(value):
                raise InvalidResponse("invalid heartbeat response")
            if self.anchor and value["server_time_utc"] < self.anchor[0]:
                raise InvalidResponse("server clock regressed")
        except RemoteRejected as error:
            self.state = "unauthorized" if error.status in (401, 403) else "offline"
            self.anchor = None
            return None
        except (ssl.SSLError, InvalidResponse):
            self.state = "untrusted"
            self.anchor = None
            return None
        except (OSError, http.client.HTTPException):
            self.state = "offline"
            self.anchor = None
            return None
        self.anchor = value["server_time_utc"], self.clock()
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
