"""Scoped loopback DNS listeners with bounded shutdown and worker health."""
import errno
import os
import socket
import socketserver
import sys
import threading
import time
from contextlib import ExitStack,contextmanager

from agent.dns.wire import read_frame,frame,TIMEOUT,MAX_WIRE

EPHEMERAL_ATTEMPTS = 4


def resolve_request(handler, wire, tcp):
    resolver = handler.server.resolve
    scoped = getattr(resolver, "from_peer", None)
    if scoped is not None:
        return scoped(wire, tcp, handler.client_address[:2], handler.server.server_address[:2])
    return resolver(wire, tcp)


class UdpHandler(socketserver.BaseRequestHandler):
    def handle(self):
        wire,sock = self.request
        if len(wire)<=MAX_WIRE:
            reply = resolve_request(self,wire,False)
            try:
                sock.sendto(reply,self.client_address)
            except OSError:
                return


class TcpHandler(socketserver.BaseRequestHandler):
    def handle(self):
        deadline = time.monotonic()+4*TIMEOUT
        try:
            for _ in range(8):
                wire = read_frame(self.request,deadline)
                response = resolve_request(self,wire,True)
                self.request.settimeout(TIMEOUT)
                self.request.sendall(frame(response))
        except (EOFError,OSError,ValueError):
            return


class ExclusiveBind:
    def process_request(self, request, client_address):
        pool = getattr(self, "request_pool", None)
        if pool is None:
            return super().process_request(request, client_address)
        if not self.capacity.acquire(blocking=False):
            self.shutdown_request(request)
            return
        pool.submit(self._serve_one, request, client_address)

    def _serve_one(self, request, client_address):
        try:
            super().process_request(request, client_address)
        except Exception:
            self.handle_error(request, client_address)
            self.shutdown_request(request)
        finally:
            self.capacity.release()

    def server_bind(self):
        if self.address_family==socket.AF_INET6:
            self.socket.setsockopt(socket.IPPROTO_IPV6,socket.IPV6_V6ONLY,1)
        if sys.platform=="win32":
            self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()

    def handle_error(self,request,address):
        # Never persist query names, source addresses, payloads or traceback.
        self.failed.set()


class LabTCP(ExclusiveBind,socketserver.TCPServer):
    allow_reuse_address = False
    request_queue_size = 8


class LabUDP(ExclusiveBind,socketserver.UDPServer):
    max_packet_size = MAX_WIRE+1


class LabTCP6(LabTCP):
    address_family = socket.AF_INET6


class LabUDP6(LabUDP):
    address_family = socket.AF_INET6


def _require_client_listener():
    """Fixed port only for an explicitly enabled isolated Client admin fixture."""
    if (sys.platform != "win32" or os.getenv("GITHUB_ACTIONS") == "true"
            or os.getenv("OGK_CLIENT_NETWORK_LAB") != "1"):
        raise ValueError("explicit isolated Windows Client listener required")
    import ctypes

    version = sys.getwindowsversion()
    if version.major != 10 or version.product_type != 1 or not ctypes.windll.shell32.IsUserAnAdmin():
        raise ValueError("Windows Client administrator required")


def validate_bind(host,port,*,client_lab=False):
    if host not in ("127.0.0.1","::1") or type(port) is not int:
        raise ValueError("loopback-only DNS listener required")
    if client_lab is True:
        if port != 53:
            raise ValueError("fixed Client DNS port required")
        _require_client_listener()
        return
    if client_lab is not False:
        raise ValueError("invalid listener scope")
    if port!=0 and not (port==53 and host=="127.0.0.1" and sys.platform=="win32"
            and os.getenv("GITHUB_ACTIONS")=="true" and os.getenv("OGK_WINDOWS_LAB")=="1"):
        raise ValueError("explicit disposable listener required")


class ListenerPair:
    def __init__(self,tcp,udp,resolve):
        self.endpoint = tcp.server_address[:2]
        self.servers = (tcp,udp)
        self.failed = threading.Event()
        self.workers = []
        for server in self.servers:
            server.resolve,server.failed = resolve,self.failed

    def start(self):
        for server in self.servers:
            worker = threading.Thread(target=server.serve_forever,
                                      kwargs={"poll_interval":0.05},daemon=True)
            worker.start()
            self.workers.append((server,worker))

    def check(self):
        if self.failed.is_set() or any(not worker.is_alive() for _,worker in self.workers):
            raise RuntimeError("DNS listener failed")

    def close(self):
        for server,worker in self.workers:
            server.shutdown()
            worker.join(5)
        if any(worker.is_alive() for _,worker in self.workers):
            raise RuntimeError("DNS Lab shutdown incomplete")


def _windows_collision(error):
    return getattr(error,"winerror",None) in (10013,10048)


def _candidate_collision(error):
    return error.errno==errno.EADDRINUSE or _windows_collision(error)


@contextmanager
def _bound_server(kind,address,handler):
    # Bind without listen/activation; close even if server_bind raises.
    with kind(address,handler,bind_and_activate=False) as server:
        server.server_bind()
        yield server


def _try_ephemeral_pair(host,first_spec,second_spec,owned):
    """Reserve distinct OS-selected candidates; no partial listener is activated."""
    error = None
    with ExitStack() as rejected:
        for _ in range(EPHEMERAL_ATTEMPTS):
            with ExitStack() as candidate:
                first_type,first_handler = first_spec
                first = candidate.enter_context(_bound_server(first_type,(host,0),first_handler))
                try:
                    second_type,second_handler = second_spec
                    second = candidate.enter_context(_bound_server(second_type,first.server_address,second_handler))
                except OSError as failure:
                    if not _candidate_collision(failure):
                        raise
                    error = failure
                    # Keep only our bound, inactive first socket until this
                    # direction ends. The kernel cannot pick it again. Failed
                    # second sockets close immediately; all rejected first
                    # sockets close before either activation or direction change.
                    rejected.enter_context(candidate.pop_all())
                    continue
                owned.enter_context(candidate.pop_all())
                return (first,second),None
    return None,error


@contextmanager
def _socket_pair(host,port):
    tcp_type,udp_type = (LabTCP6,LabUDP6) if host=="::1" else (LabTCP,LabUDP)
    if port!=0:
        # Preserve the exact explicitly approved fixed-port behavior.
        with tcp_type((host,port),TcpHandler) as tcp,udp_type(tcp.server_address,UdpHandler) as udp:
            yield tcp,udp
        return
    tcp_spec,udp_spec = (tcp_type,TcpHandler),(udp_type,UdpHandler)
    with ExitStack() as owned:
        pair,error = _try_ephemeral_pair(host,tcp_spec,udp_spec,owned)
        if pair is None and _windows_collision(error):
            # Windows keeps independent dynamic TCP/UDP pools. If all TCP
            # candidates collide, ask the UDP allocator instead. Only explicit
            # Winsock collision codes qualify; a first-bind or unrelated
            # permission failure still propagates immediately.
            pair,error = _try_ephemeral_pair(host,udp_spec,tcp_spec,owned)
            if pair is not None:
                pair = pair[::-1]
        if pair is None:
            raise error
        tcp,udp = pair
        tcp.server_activate()
        udp.server_activate()
        yield tcp,udp


@contextmanager
def bound_listeners(resolve,*,host="127.0.0.1",port=0,client_lab=False):
    if client_lab is False:
        validate_bind(host,port)
    else:
        validate_bind(host,port,client_lab=client_lab)
    with _listeners(resolve, host, port) as pair:
        yield pair


@contextmanager
def _listeners(resolve, host, port, *, concurrent=False):
    from concurrent.futures import ThreadPoolExecutor
    with _socket_pair(host,port) as (tcp,udp), ExitStack() as workers:
        if concurrent:
            for server in (tcp, udp):
                server.request_pool = workers.enter_context(ThreadPoolExecutor(4))
                server.capacity = threading.BoundedSemaphore(8)
        pair = ListenerPair(tcp,udp,resolve)
        try:
            pair.start()
            pair.check()
            yield pair
            pair.check()
        finally:
            pair.close()


@contextmanager
def listening(resolve,*,host="127.0.0.1",port=0):
    with bound_listeners(resolve,host=host,port=port) as pair:
        yield pair.endpoint
