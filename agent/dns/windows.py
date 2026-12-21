"""Cloud Core listener. Routing requires a separately authorized local adapter."""
import ctypes
import ipaddress
import sys
import threading
import time
from contextlib import ExitStack

from dnslib import DNSRecord, QTYPE, RCODE

from agent.dns.listener import _listeners
from agent.dns.proxy import DnsProxy
from agent.dns.service import DnsService
from agent.dns.web_signal import WebSignal
from agent.dns.wire import _exchange, clean_query, exchange
from agent.policy.domain_rules import lock_exception
from shared.domain_categories import classify, DEFAULT_BLOCK, matches
from shared.lab_address import cloud_host

# Owner-approved Cloud exception. Keep third-party authentication hosts exact.
CHAT_DOMAINS = ("chatgpt.com", "openai.com", "oaistatic.com", "oaiusercontent.com", "oaistatsig.com")
CHAT_HOSTS = {"challenges.cloudflare.com", "cdn.openaimerge.com", "cdn.workos.com",
              "forwarder.workos.com", "frontend-apps-multi-region.workos.com", "images.workoscdn.com",
              "setup.workos.com", "workos.imgix.net"}


def chat_host(name):
    return name in CHAT_HOSTS or any(matches(name, base) for base in CHAT_DOMAINS)


class _FirstServer(ctypes.Structure):
    # FIXED_INFO prefix through DnsServerList.IpAddress (Windows IP Helper).
    _fields_ = [("host", ctypes.c_char * 132), ("domain", ctypes.c_char * 132),
                ("current", ctypes.c_void_p), ("next", ctypes.c_void_p),
                ("address", ctypes.c_char * 16)]


def resolver_address(raw):
    ip = ipaddress.IPv4Address(raw)
    if ip.is_loopback or ip.is_unspecified or ip.is_multicast or ip.is_reserved:
        raise ValueError("non-recursive unicast resolver required")
    return str(ip), 53


def windows_resolver():
    if sys.platform != "win32":
        raise OSError("Windows required")
    api = ctypes.WinDLL("iphlpapi.dll", use_last_error=True).GetNetworkParams
    size = ctypes.c_ulong(0)
    if api(None, ctypes.byref(size)) != 111 or not ctypes.sizeof(_FirstServer) <= size.value <= 65536:
        raise OSError("DNS configuration unavailable")
    buf = ctypes.create_string_buffer(size.value)
    if api(buf, ctypes.byref(size)):
        raise OSError("DNS configuration changed")
    return resolver_address(_FirstServer.from_buffer(buf).address.decode("ascii"))


def resolve_windows(name, qtype, endpoint=None):
    endpoint = endpoint or windows_resolver()
    query = clean_query(name, qtype)
    try:
        reply = _exchange(query, endpoint, False)
    except TimeoutError:
        reply = _exchange(clean_query(name, qtype), endpoint, False)
    if reply.header.tc:
        reply = _exchange(query, endpoint, True)
    if reply.header.tc:
        raise ValueError("truncated upstream DNS")
    return reply


class WindowsProxy(DnsProxy):
    def __init__(self, state, *, control_host=None):
        self.state = state
        self.control_host = cloud_host(control_host) if control_host else None
        self._saved = None
        self.web_signal = WebSignal()
        self._initialize(None)

    def activity_subject(self, name):
        from shared.request_domains import registrable_domain

        return None if name == self.control_host else registrable_domain(name)

    def _web_notice(self, state=None):
        try:
            if state is None:
                self.web_signal.clear()
            else:
                self.web_signal.record(state)
        except Exception:
            # Notification is optional and cannot change the DNS reply.
            pass

    def _refused(self, query, reason, state):
        reply = super()._refused(query, reason, state)
        if reason in ("block_parent", "block_category") and query.q.qtype in (QTYPE.A, QTYPE.AAAA):
            try:
                self.web_signal.refused(state, str(query.q.qname).lower().rstrip("."), reason)
            except Exception:
                self._web_notice()
        elif reason != "block_lock" or state.lock_reason != "quota_exhausted":
            self._web_notice()
        elif query.q.qtype in (QTYPE.A, QTYPE.AAAA):
            self._web_notice(state)
        return reply

    def _answer(self, query, name, state):
        reply = super()._answer(query, name, state)
        if reply.header.rcode != RCODE.NOERROR:
            self._web_notice()
        return reply

    def pin_resolver(self):
        with self.lock:
            if self._saved is None:
                self._saved = windows_resolver()
                self.cache.clear()

    def release_resolver(self):
        with self.lock:
            if self._saved is not None:
                self._saved = None
                self.cache.clear()

    def active_resolver(self):
        return self._saved or windows_resolver()

    def decision(self, name, state):
        if name == self.control_host:
            return "safety"
        if state.mode == "safe_stop":
            return "safe_stop"
        decision = lock_exception(name, state)
        if not decision and chat_host(name):
            return "allow_chat"
        if not decision and matches(name, "github.com"):
            return "allow_github"
        if state.mode == "restricted":
            return decision or "block_lock"
        if decision:
            return decision
        return "block_category" if classify(name, self.catalog) in DEFAULT_BLOCK else "allow_default"

    def resolve(self, name, qtype):
        return resolve_windows(name, qtype, self._saved)

    def permits_alias(self, origin, alias, state):
        allowed = {"allow_chat", "allow_github", "allow_education", "allow_parent", "safety"}
        if self.decision(origin, state) in allowed and self.decision(alias, state) == "block_lock":
            # Only a validated CNAME chain in this response. No standalone CDN exemption.
            return True
        return super().permits_alias(origin, alias, state)

    def _forward(self, query, name, state):
        # DnsProxy.handle owns one cache lock. Do not serialize unrelated lookups
        # behind an upstream timeout. _answer rechecks policy before publication.
        endpoint = self._saved
        self.lock.release()
        try:
            response = super()._forward(query, name, state)
        finally:
            self.lock.acquire()
        if self._saved != endpoint:
            raise ValueError("resolver changed")
        self.cache.scope(state)
        return response


class WindowsDns(DnsService):
    """A port collision must not take down policy sync, tray IPC or the quota worker."""
    def __init__(self, state, *, control_host=None):
        self.proxy = WindowsProxy(state, control_host=control_host)
        self.endpoint, self.endpoints = None, ()
        self.healthy = False
        self.lock = threading.Lock()
        self.route = None
        self.observer = None
        self.browser_only = False

    def probe(self):
        try:
            self.proxy.active_resolver()
            for endpoint in self.endpoints:
                for tcp in (False, True):
                    query = DNSRecord.question("1.0.0.127.in-addr.arpa", "PTR")
                    answer = exchange(query, endpoint, tcp)
                    if answer.header.rcode != RCODE.NOERROR or not answer.rr or answer.rr[0].rtype != QTYPE.PTR:
                        return False
            return len(self.endpoints) == 2
        except (OSError, ValueError, EOFError):
            return False

    def watch_policy_changes(self, stop):
        """Refresh cached answers independently of the route watchdog."""
        previous = None
        while not stop.is_set():
            current = self.proxy.state()
            with self.proxy.lock:
                signal = self.proxy.web_signal
                if signal.sites and not signal.choices(current):
                    signal.sites = ()
                if signal.block and not signal.appeal(current):
                    signal.block = None
            if current != previous:
                with self.proxy.lock:
                    self.proxy.cache.scope(current)
                if self.route is not None:
                    self.route.signal.request_cache_flush()
                previous = current
            stop.wait(0.25)

    def serve(self, stop, ready):
        from agent.dns.observed import ScopedResolver

        resolve = ScopedResolver(self, stop)

        with ExitStack() as stack:
            pairs = [stack.enter_context(_listeners(resolve, host, 53, concurrent=True))
                     for host in ("127.0.0.1", "::1")]
            self.endpoints = tuple(pair.endpoint for pair in pairs)
            self.endpoint = self.endpoints[0]
            if self.route is not None:
                stack.callback(self.route.close)
            if self.browser_only and self.observer is not None and self.route is not None:
                from agent.dns.client_trace import monitor
                closed = threading.Event()
                events = threading.Thread(target=monitor, args=(resolve, closed), daemon=True,
                                          name="ogk-dns-scope")
                events.start()
                stack.callback(events.join, 5)
                stack.callback(closed.set)
            check_at = 0
            while not stop.is_set():
                for pair in pairs:
                    pair.check()
                if time.monotonic() >= check_at:
                    self.healthy = self.probe()
                    check_at = time.monotonic() + 10
                    ready.set()
                if self.route is not None:
                    self.route.update(self.healthy and not stop.is_set())
                stop.wait(0.25)

    def run(self, stop, ready):
        if sys.platform != "win32":
            raise OSError("Windows required")
        with self.lock, ExitStack() as stack:
            finished = threading.Event()
            watcher = threading.Thread(target=self.watch_policy_changes, args=(finished,),
                                       name="ogk-dns-policy")
            watcher.start()
            stack.callback(watcher.join, 5)
            stack.callback(finished.set)
            while not stop.is_set():
                try:
                    self.serve(stop, ready)
                except (OSError, RuntimeError):
                    ready.set()
                finally:
                    self.healthy = False
                    self.endpoint, self.endpoints = None, ()
                    self.proxy.close()
                stop.wait(10)
