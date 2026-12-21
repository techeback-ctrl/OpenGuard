"""Fetch only an authenticated, advertised policy revision; never activate it."""
import http.client
import sqlite3

from shared.pinned_https import InvalidResponse, RemoteRejected


class PolicySync:
    def __init__(self, transport, cache):
        self.transport, self.cache = transport, cache

    def sync(self, token, latest):
        if type(latest) is not int or not 0 <= latest < 2**63:
            raise ValueError("invalid advertised revision")
        current = self.cache.current()
        cached = current["version"] if current is not None else 0
        if latest < cached:
            raise ValueError("server revision regressed")
        if latest == cached:
            return False
        envelope = self.transport.request("/policy", token)
        if type(envelope.get("version")) is not int or envelope["version"] < latest:
            raise ValueError("policy older than authenticated advertisement")
        return self.cache.accept(envelope)

class SyncCycle:
    """A caller-driven heartbeat cycle; verified policy remains inactive."""
    def __init__(self, heartbeat, policy):
        self.heartbeat, self.policy = heartbeat, policy
        self.policy_state = "not_synced"

    def _confirm_download(self, token, request, reply, on_receipt):
        cached = self.policy.cache.current()
        if cached is None or cached["version"] < reply["latest_policy_version"]:
            raise ValueError("verified policy unavailable")
        if cached["version"] == reply["latest_policy_version"]:
            return reply
        check = {**request, "policy_version": cached["version"]}
        check.pop("remaining_sec", None)
        confirmed = self.heartbeat.confirm_newer(token, check)
        if confirmed is not None and on_receipt is not None:
            on_receipt()
        return confirmed

    def tick(self, token, payload, *, on_receipt=None, reconnect=False):
        try:
            current = self.policy.cache.current()
        except (ValueError, sqlite3.Error, OSError):
            self.policy_state = "rejected"
            return None
        request = {**payload, "device_id": self.policy.cache.device,
                   "policy_version": current["version"] if current else 0}
        if request.pop("balance_version", None) != request["policy_version"]:
            request.pop("remaining_sec", None)
        reply = self.heartbeat.tick(token, request, reconnect=reconnect)
        if reply is None:
            if self.heartbeat.state != "online":
                self.policy_state = "unavailable"
            return None
        if on_receipt is not None:
            on_receipt()
        try:
            changed = self.policy.sync(token, reply["latest_policy_version"])
            if changed:
                reply = self._confirm_download(token, request, reply, on_receipt)
                if reply is None:
                    raise ValueError("revision not confirmed")
        except (ValueError, OSError, sqlite3.Error, http.client.HTTPException,
                InvalidResponse, RemoteRejected):
            self.policy_state = "rejected"
            return reply
        self.policy_state = "updated" if changed else "current"
        return reply

