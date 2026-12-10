"""Fetch only an authenticated, advertised policy revision; never activate it."""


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
