"""Fixed synthetic HTTP proxy for an isolated disposable Chromium profile.

No CONNECT forwarding, external sockets, TLS interception or real search.
The two .test browser routes exercise the actual DNS SafeSearch response.
"""
import html
import threading
from contextlib import contextmanager
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler

from dnslib import QTYPE,RCODE
from dns_fixture import ask

ROUTES = {"http://google.search.test/":"www.google.com",
          "http://bing.search.test/":"www.bing.com"}


class SearchHandler(BaseHTTPRequestHandler):
    # Chromium may preconnect without sending a request. Bound idle sockets
    # without serializing independent Lab navigations behind them.
    timeout = 5

    def log_message(self,*args):
        pass

    def do_CONNECT(self):
        self.send_error(405)

    def do_GET(self):
        name = ROUTES.get(self.path)
        if name is None:
            self.send_error(403)
            return
        reply = ask(self.server.dns,name)
        alias = next((str(rr.rdata).rstrip(".") for rr in reply.rr if rr.rtype==QTYPE.CNAME),"")
        mode = "blocked" if reply.header.rcode==RCODE.REFUSED else (
            "safe" if reply.header.rcode==RCODE.NOERROR and alias else "plain")
        self.server.receipts.append((name,mode,alias))
        body = (f'<main id="search-result" data-mode="{mode}" data-alias="{html.escape(alias)}">'
                f'Synthetic search fixture: {mode}</main>').encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)


@contextmanager
def search_proxy(dns):
    with ThreadingHTTPServer(("127.0.0.1",0),SearchHandler) as server:
        server.dns,server.receipts = dns,[]
        worker = threading.Thread(target=server.serve_forever,
                                  kwargs={"poll_interval":0.05},daemon=True)
        worker.start()
        try:
            yield server.server_port,server.receipts
        finally:
            server.shutdown()
            worker.join(5)
            assert not worker.is_alive()
