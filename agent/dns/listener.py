"""Scoped loopback DNS listeners with bounded shutdown and worker health."""
import errno
import os
import socket
import socketserver
import sys
import threading
import time
from contextlib import contextmanager

from agent.dns.wire import read_frame,frame,TIMEOUT,MAX_WIRE

EPHEMERAL_ATTEMPTS = 4


class UdpHandler(socketserver.BaseRequestHandler):
    def handle(self):
        wire,sock = self.request
        if len(wire)<=MAX_WIRE:
            reply = self.server.resolve(wire,False)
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
                response = self.server.resolve(wire,True)
                self.request.settimeout(TIMEOUT)
                self.request.sendall(frame(response))
        except (EOFError,OSError,ValueError):
            return


class ExclusiveBind:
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


def validate_bind(host,port):
    if host not in ("127.0.0.1","::1") or type(port) is not int:
        raise ValueError("loopback-only DNS listener required")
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


@contextmanager
def _socket_pair(host,port):
    tcp_type,udp_type = (LabTCP6,LabUDP6) if host=="::1" else (LabTCP,LabUDP)
    attempts = EPHEMERAL_ATTEMPTS if port==0 else 1
    for attempt in range(attempts):
        with tcp_type((host,port),TcpHandler) as tcp:
            # A port chosen by TCP may already be in use by another UDP owner.
            try:
                udp = udp_type(tcp.server_address,UdpHandler)
            except OSError as error:
                # Winsock may report a conflicting exclusive/reserved UDP
                # port as WSAEACCES (10013), not just WSAEADDRINUSE (10048).
                # Only the second bind of an OS-selected ephemeral pair can
                # select a different candidate. Keep exclusive ownership,
                # release the partial TCP socket, and propagate the original
                # error if all candidates fail. Never retry a fixed port or
                # an ordinary POSIX permission failure.
                busy = (error.errno==errno.EADDRINUSE or
                        getattr(error,"winerror",None) in (10048,10013))
                if port!=0 or not busy or attempt+1==attempts:
                    raise
                continue
            with udp:
                yield tcp,udp
            return


@contextmanager
def bound_listeners(resolve,*,host="127.0.0.1",port=0):
    validate_bind(host,port)
    with _socket_pair(host,port) as (tcp,udp):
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
