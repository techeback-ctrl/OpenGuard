"""Disposable UDP/TCP listeners sharing one explicit Lab port; bounded lifetime."""
import os
import socket
import socketserver
import sys
import threading
import time
from contextlib import contextmanager

from agent.dns.wire import read_frame,frame,TIMEOUT,MAX_WIRE


class UdpHandler(socketserver.BaseRequestHandler):
    def handle(self):
        wire,sock = self.request
        if len(wire)<=MAX_WIRE:
            reply = self.server.resolve(wire,False)
            sock.sendto(reply,self.client_address)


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
        if sys.platform=="win32":
            self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()


class LabTCP(ExclusiveBind,socketserver.TCPServer):
    allow_reuse_address = False
    request_queue_size = 8


class LabUDP(ExclusiveBind,socketserver.UDPServer):
    max_packet_size = MAX_WIRE+1


@contextmanager
def listening(resolve,*,port=0):
    """Ephemeral by default; port 53 only in explicitly opted-in hosted Windows Lab."""
    if type(port) is not int or (port!=0 and not (port==53 and sys.platform=="win32"
            and os.getenv("GITHUB_ACTIONS")=="true" and os.getenv("OGK_WINDOWS_LAB")=="1")):
        raise ValueError("explicit disposable listener required")
    with LabTCP(("127.0.0.1",port),TcpHandler) as tcp:
        with LabUDP(tcp.server_address,UdpHandler) as udp:
            servers = (tcp,udp)
            workers = []
            try:
                for server in servers:
                    server.resolve = resolve
                    thread = threading.Thread(target=server.serve_forever,
                                              kwargs={"poll_interval":0.05},daemon=True)
                    thread.start()
                    workers.append((server,thread))
                yield tcp.server_address
            finally:
                for server,thread in workers:
                    server.shutdown()
                    thread.join(5)
                    if thread.is_alive():
                        raise RuntimeError("DNS Lab shutdown incomplete")
