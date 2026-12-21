"""Ignore shared resolvers and ambiguous sockets. Never retain endpoint information."""
import time

from dnslib import DNSRecord, RCODE

from agent.service.windows_owner import scoped_process


def owner_pid(peer, local, tcp):
    import psutil

    host, port = peer
    if host != local[0] or host not in ("127.0.0.1", "::1"):
        return None
    kind = ("tcp" if tcp else "udp") + ("6" if host == "::1" else "4")
    wildcard = "::" if host == "::1" else "0.0.0.0"
    owners = []
    for row in psutil.net_connections(kind=kind):
        if not row.laddr or row.laddr.port != port or row.laddr.ip not in (host, wildcard):
            continue
        if tcp and (row.raddr != local or row.status != psutil.CONN_ESTABLISHED):
            continue
        owners.append(row.pid)
    return owners[0] if len(owners) == 1 and owners[0] else None


class ScopedResolver:
    def __init__(self, dns, stop):
        self.dns, self.stop = dns, stop

    def __call__(self, wire, tcp):
        return self.dns._resolve(wire, tcp, self.stop)

    def _ready(self):
        return (not self.stop.is_set() and self.dns.healthy and self.dns.route is not None
                and self.dns.route.ready and self.dns.observer is not None)

    def _bind(self, peer, local, tcp):
        if not self._ready():
            return None
        observation = self.dns.observer()
        if observation is None:
            return None
        expected, publish = observation
        start = time.monotonic_ns()
        pid = owner_pid(peer, local, tcp)
        if not pid or not scoped_process(pid, expected, start):
            return None

        def commit(subject, denied, snapshot):
            if (self._ready() and owner_pid(peer, local, tcp) == pid
                    and scoped_process(pid, expected, start)):
                publish(subject, denied, snapshot)

        return commit

    def from_peer(self, wire, tcp, peer, local):
        try:
            commit = self._bind(peer, local, tcp)
        except Exception:
            commit = None
        if commit is None:
            return self(wire, tcp)
        # No process lookup or database write while the proxy cache is locked.
        pending = []
        reply = self.dns.proxy.handle(wire, tcp, activity=lambda *row: pending.append(row))
        if pending:
            try:
                code = DNSRecord.parse(reply).header.rcode
                subject, denied, snapshot = pending[0]
                if code == RCODE.REFUSED or (not denied and code in (RCODE.NOERROR, RCODE.NXDOMAIN)):
                    commit(subject, code == RCODE.REFUSED, snapshot)
            except Exception:
                # Collection failure must never alter a DNS answer or log names.
                pass
        return reply
