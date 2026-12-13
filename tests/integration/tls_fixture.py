"""Own a bounded HTTPS/WSS Lab server lifetime, including Windows TLS shutdown.

The Windows selector loop is local to this socket-only fixture thread. Never
change the process-wide asyncio policy or suppress a transport exception.
"""
import asyncio
import logging
import socket
import ssl
import sys
import threading
import time
from contextlib import contextmanager

import uvicorn

STARTUP_SECONDS = 8
GRACEFUL_SECONDS = 8
JOIN_SECONDS = 15


def crlf_pem(raw):
    """Create CRLF test input from an LF or CRLF fixture, never CRCRLF."""
    return raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


def windows_loop():
    loop = asyncio.SelectorEventLoop()
    asyncio.set_event_loop(loop)
    return loop


class ShutdownWatch(logging.Handler):
    def __init__(self, errors):
        super().__init__(logging.ERROR)
        self.errors = errors
        self.worker = threading.get_ident()

    def emit(self, record):
        if record.thread == self.worker and "timeout graceful shutdown exceeded" in record.getMessage().lower():
            self.errors.append("graceful shutdown timed out")


async def serve(server, listener, errors):
    loop = asyncio.get_running_loop()

    def on_error(_, context):
        error = context.get("exception")
        # Retain only type and numeric Windows error, never request context.
        errors.append(("asyncio callback", type(error).__name__, getattr(error, "winerror", None)))

    loop.set_exception_handler(on_error)
    await server.serve(sockets=[listener])


def run_server(server, listener, errors):
    logger = logging.getLogger("uvicorn.error")
    watch = ShutdownWatch(errors)
    logger.addHandler(watch)
    try:
        factory = windows_loop if sys.platform == "win32" else None
        with asyncio.Runner(loop_factory=factory) as runner:
            runner.run(serve(server, listener, errors))
    except Exception as error:
        errors.append(("server thread", type(error).__name__, getattr(error, "winerror", None)))
    finally:
        logger.removeHandler(watch)
        if sys.platform == "win32":
            asyncio.set_event_loop(None)


def await_start(server, worker, errors):
    deadline = time.monotonic()+STARTUP_SECONDS
    while not server.started and worker.is_alive() and time.monotonic()<deadline:
        time.sleep(0.02)
    assert server.started and worker.is_alive() and not errors, ("TLS startup", errors)


def shutdown(server, worker, errors):
    # A client context may have finished its close handshake while the TLS
    # transport is still awaiting connection_lost on the server loop.
    deadline = time.monotonic() + 1
    while (server.server_state.connections and worker.is_alive()
           and not errors and time.monotonic() < deadline):
        time.sleep(.01)
    server.should_exit = True
    worker.join(JOIN_SECONDS)
    assert not worker.is_alive(), "TLS fixture thread did not stop"
    assert not errors, ("TLS lifecycle errors", errors)
    assert not server.server_state.connections, "TLS connections remain"
    assert not server.server_state.tasks, "ASGI tasks remain"


@contextmanager
def tls_endpoint(app, root, *, select_certificate=None, check_origin=False):
    context = ssl.create_default_context(cafile=str(root/"ca.pem"))
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        if check_origin:
            from server.lab_endpoint import LabEndpoint
            app = LabEndpoint.parse(port).protect(app)
        config = uvicorn.Config(app, ssl_certfile=str(root/"server.pem"),
                                ssl_keyfile=str(root/"server.key"), lifespan="off",
                                access_log=False, proxy_headers=False, timeout_graceful_shutdown=GRACEFUL_SECONDS)
        if select_certificate is not None:
            config.load()
            config.ssl.sni_callback = select_certificate
        server = uvicorn.Server(config)
        errors = []
        worker = threading.Thread(target=run_server,args=(server,listener,errors),
                                  name="ogk-lab-tls",daemon=True)
        worker.start()
        try:
            await_start(server,worker,errors)
            yield port,context
        finally:
            shutdown(server,worker,errors)
