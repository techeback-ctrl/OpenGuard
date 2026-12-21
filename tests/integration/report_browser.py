"""Isolated headless Chromium driver using existing WebSocket dependency."""
import base64
import hashlib
import json
import shutil
import sys
from pathlib import Path
import subprocess
import time
from contextlib import ExitStack
from urllib.request import build_opener, ProxyHandler

from cryptography import x509
from cryptography.hazmat.primitives import serialization
from websockets.sync.client import connect


def wait_until(check, timeout=12):
    deadline = time.monotonic()+timeout
    while time.monotonic()<deadline:
        if check():
            return
        time.sleep(0.05)
    raise AssertionError("browser condition not reached")


def find_browser():
    if sys.platform == "win32":
        for root in ("C:/Program Files", "C:/Program Files (x86)"):
            for path in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
                binary = Path(root) / path
                if binary.is_file():
                    return str(binary)
    return next((shutil.which(name) for name in ("google-chrome","chromium","chromium-browser")
                 if shutil.which(name)),None)


def certificate_spki(cert):
    key = x509.load_pem_x509_certificate(cert.read_bytes()).public_key()
    raw = key.public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
    return base64.b64encode(hashlib.sha256(raw).digest()).decode("ascii")


def await_debug_port(path, process):
    def published():
        nonlocal port
        if process.poll() is not None:
            raise AssertionError("browser process exited")
        try:
            value, newline, _ = path.read_text(encoding="ascii").partition("\n")
        except (FileNotFoundError, PermissionError):
            # Chromium may still hold the file exclusively on Windows. Retry within the existing timeout.
            return False
        if not newline:
            return False
        if not value.isdecimal() or len(value) > 5 or not 1 <= int(value) <= 65535:
            raise AssertionError("invalid browser debug port")
        port = int(value)
        return True

    port = None
    wait_until(published, timeout=40)
    return port


class Browser:
    def __init__(self, binary, profile, cert, *,proxy_port=None):
        self.binary, self.profile, self.cert = binary, profile, cert
        self.process, self.ws, self.seq = None,None,0
        self._resources = ExitStack()
        if proxy_port is not None and (type(proxy_port) is not int or not 1024<=proxy_port<=65535):
            raise ValueError("explicit loopback browser proxy port required")
        self.proxy_port = proxy_port

    def expand_family_devices(self):
        self.wait("document.querySelector('[data-family-toggle]:not([hidden])')?.offsetHeight")
        self.value("document.querySelector('[data-family-toggle]:not([hidden])').click()")
        self.wait("document.querySelector('[data-family-open]')?.offsetHeight")

    def name_device(self):
        from uuid import uuid4

        assert self.value("document.activeElement.id==='device-name'")
        assert self.value("document.querySelector('#pair-step').hidden")
        name = "Máy thử " + uuid4().hex[:6]
        self.value("document.querySelector('#device-name').value=" + json.dumps(name))
        self.value("document.querySelector('#device-save').click()")
        self.wait("!document.querySelector('#pair-step').hidden && document.activeElement.id==='pair-consent'")
        assert self.value("document.querySelector('#pair-name').textContent") == name

    def __enter__(self):
        # Lab runner is non-root, network namespace only loopback, disposable
        # profile, no real data. Explicit SPKI exception only for fixture cert.
        args = [self.binary,"--headless=new","--no-sandbox","--disable-dev-shm-usage",
                "--disable-background-networking","--disable-component-update",
                "--disable-extensions","--disable-sync","--no-first-run",
                "--no-default-browser-check","--remote-debugging-address=127.0.0.1",
                "--remote-debugging-port=0","--user-data-dir="+str(self.profile),
                "--ignore-certificate-errors-spki-list="+certificate_spki(self.cert),"about:blank"]
        if sys.platform == "win32":
            args.remove("--no-sandbox")
            if self.proxy_port is None:
                args[-1:-1] = ["--proxy-server=http://127.0.0.1:1", "--disable-quic",
                              "--host-resolver-rules=MAP localhost 127.0.0.1, MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"]
        if self.proxy_port is not None:
            args[-1:-1] = [f"--proxy-server=http://127.0.0.1:{self.proxy_port}",
                          "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                          "--disable-quic","--disable-features=HttpsUpgrades"]
        self.process = subprocess.Popen(args,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        self._resources.callback(self._stop_process)
        try:
            port = await_debug_port(self.profile/"DevToolsActivePort", self.process)
            opener = build_opener(ProxyHandler({}))
            with opener.open(f"http://127.0.0.1:{port}/json/list",timeout=5) as result:
                targets = json.load(result)
            target = next(t for t in targets if t["type"]=="page")
            self.ws = self._resources.enter_context(connect(
                target["webSocketDebuggerUrl"], proxy=None, open_timeout=5, max_size=4*1024*1024))
            self.call("Page.enable")
            self.call("Network.enable")
            return self
        except BaseException:
            self._resources.close()
            raise

    def __exit__(self,*_):
        self._resources.close()

    def _stop_process(self):
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=5)

    def call(self, method, **params):
        self.seq += 1
        request_id = self.seq
        self.ws.send(json.dumps({"id":request_id,"method":method,"params":params}))
        while True:
            message = json.loads(self.ws.recv(timeout=10))
            if message.get("id")==request_id:
                if "error" in message:
                    raise AssertionError("browser command failed: "+method)
                return message.get("result",{})

    def value(self, expression):
        result = self.call("Runtime.evaluate",expression=expression,returnByValue=True)
        if "exceptionDetails" in result:
            raise AssertionError("browser evaluation failed")
        return result["result"].get("value")

    def wait(self, expression):
        try:
            wait_until(lambda:self.value("Boolean("+expression+")"))
        except AssertionError as exc:
            # Only fixed, non-secret booleans; never report URLs, cookies or DOM text.
            try:
                state = self.value("""({online:navigator.onLine,hidden:document.hidden,
                    complete:document.readyState==='complete',
                    dashboard:!!document.querySelector('#dashboard'),
                    ready:document.querySelector('#dashboard')?.dataset.pairReady==='true'})""")
            except Exception:
                state = "unavailable"
            raise AssertionError(f"browser condition not reached; fixture state={state}") from exc

    def visit(self, url, session):
        result = self.call("Network.setCookie",name="session",value=session,url=url,
                           secure=True,httpOnly=True,sameSite="Lax")
        assert result["success"]
        self.call("Page.navigate",url=url)
        self.wait("location.href==="+json.dumps(url)+" && document.readyState==='complete' && document.querySelector('#app-duration')")

    def mobile(self):
        self.call("Emulation.setDeviceMetricsOverride",width=390,height=844,
                  deviceScaleFactor=1,mobile=True)

    def publish_reviewed(self):
        self.value("document.querySelector('#preview-policy').click()")
        self.wait("document.querySelector('#policy-review').open")
        assert self.value("document.querySelectorAll('#draft-diff tr').length > 0")
        assert self.value("!document.querySelector('#confirm-form').checkValidity()")
        self.value("document.querySelector('#confirm-policy').click();document.querySelector('#publish-policy').click()")
