"""Opt-in Windows smoke test on loopback only. No adapter or registry changes."""
import threading

from dnslib import QTYPE, RCODE

from agent.dns.windows import WindowsDns
from agent.dns.wire import exchange, clean_query
from agent.policy.domain_rules import DomainState


def run():
    policy = DomainState(4, "restricted", (("example.org", False, "allow"),), "quota_exhausted")
    service = WindowsDns(lambda: policy)
    stop, ready = threading.Event(), threading.Event()
    worker = threading.Thread(target=service.run, args=(stop, ready))
    worker.start()
    try:
        assert ready.wait(10) and service.healthy and service.endpoint == ("127.0.0.1", 53)
        for endpoint in service.endpoints:
            for tcp in (False, True):
                for name in ("www.youtube.com", "video.googlevideo.com", "mit.edu.evil.test"):
                    reply = exchange(clean_query(name, QTYPE.A), endpoint, tcp)
                    assert reply.header.rcode == RCODE.REFUSED and not reply.rr, name
                for name in ("mit.edu", "hcmus.edu.vn", "example.org"):
                    reply = exchange(clean_query(name, QTYPE.A), endpoint, tcp)
                    assert reply.header.rcode == RCODE.NOERROR and reply.rr, name
                print(endpoint, "TCP" if tcp else "UDP", "3 refused, 3 resolved")
    finally:
        stop.set()
        worker.join(10)
    assert not worker.is_alive() and not service.healthy and service.endpoint is None


if __name__ == "__main__" and __debug__:
    run()
