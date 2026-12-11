"""Disposable UDP/TCP listeners sharing one explicit Lab port; bounded lifetime."""
import socketserver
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


class LabTCP(socketserver.TCPServer):
    allow_reuse_address = False
    request_queue_size = 8


class LabUDP(socketserver.UDPServer):
    max_packet_size = MAX_WIRE+1


@contextmanager
def listening(resolve):
    """No privileged port, public bind, startup registration or OS DNS setting."""
    with LabTCP(("127.0.0.1",0),TcpHandler) as tcp:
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
