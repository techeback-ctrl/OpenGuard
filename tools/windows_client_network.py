"""Local admin bridge for the fixed isolated Windows Client network lease.

This is not invoked by the installer, remote IPC, or GitHub-hosted runners.
The operator records the plan before any mutation and retains console/snapshot
recovery. Never log raw cmdlet output or real browsing data.
"""
import ctypes
import json
import os
import platform
from pathlib import Path
import re
import subprocess
import sys
import threading
from contextlib import contextmanager

from dnslib import DNSError, QTYPE, RCODE

from agent.dns.service import DnsService

from agent.dns.wire import clean_query, exchange
from agent.policy.client_network import NetworkLease, RecoveryRequired, Rule, make_plan
from tools.windows_lab_dns import _system_directory
from tools.windows_client_receipt import RecoveryReceipt

CONFIRMATION = "ISOLATED-CLIENT-SNAPSHOT-AND-CONSOLE-RECOVERY"
SCRIPT = Path(__file__).with_suffix(".ps1")


def require_client_admin(confirmation):
    if (confirmation != CONFIRMATION or sys.platform != "win32"
            or os.getenv("GITHUB_ACTIONS") == "true"
            or os.getenv("OGK_CLIENT_NETWORK_LAB") != "1"):
        raise PermissionError("explicit Client Lab admin authorization required")
    version = sys.getwindowsversion()
    if (version.major != 10 or version.product_type != 1 or sys.maxsize <= 2**32
            or platform.machine().lower() not in ("amd64", "x86_64")
            or not ctypes.windll.shell32.IsUserAnAdmin()):
        raise PermissionError("Windows 10/11 x64 local admin required")


def resolver_ready():
    """Check both owned fixed-port listeners and synthetic NT6 answers."""
    try:
        for host in ("127.0.0.1", "::1"):
            for tcp in (False, True):
                for name in ("school.test", "emergency.test", "ogk-server.test"):
                    query = clean_query(name, QTYPE.AAAA if host == "::1" else QTYPE.A)
                    reply = exchange(query, (host, 53), tcp)
                    expected = "::1" if host == "::1" else "127.0.0.1"
                    if (reply.header.rcode != RCODE.NOERROR
                            or not any(str(rr.rdata) == expected for rr in reply.rr)):
                        return False
        return True
    except (OSError, EOFError, ValueError, DNSError):
        return False


class WindowsClientBackend:
    """Native cmdlet bridge, with exact scope and read-back verification."""
    def __init__(self, plan, child_sid, program_hash, confirmation):
        require_client_admin(confirmation)
        if plan != make_plan(plan.adapter, plan.run_id):
            raise ValueError("fixed Client Lab plan required")
        if (type(child_sid) is not str or not re.fullmatch(r"S-1-5-21-\d+-\d+-\d+-\d+", child_sid)
                or type(program_hash) is not str or not re.fullmatch(r"[a-f0-9]{64}", program_hash)):
            raise ValueError("local child SID and trusted fixture hash required")
        self.plan, self.confirmation = plan, confirmation
        self.receipt = None
        self.scope = dict(adapter=plan.adapter, run_id=plan.run_id,
                          child_sid=child_sid, program_hash=program_hash)

    def _invoke(self, action, **fields):
        require_client_admin(self.confirmation)
        directory = _system_directory()
        executable = directory / "WindowsPowerShell" / "v1.0" / "powershell.exe"
        # Fixed local script, structured data on stdin. No interpolated shell command.
        try:
            result = subprocess.run([str(executable), "-NoLogo", "-NoProfile",
                "-NonInteractive", "-File", str(SCRIPT.resolve())],
                input=json.dumps(dict(self.scope, action=action, **fields)).encode("ascii"),
                cwd=str(directory), capture_output=True, timeout=30, check=False)
            if result.returncode == 0 and not result.stderr:
                return json.loads(result.stdout)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            pass
        raise RecoveryRequired("native adapter operation unverified")

    def preflight(self):
        if self._invoke("preflight") != {"ok": True} or not resolver_ready():
            raise RecoveryRequired("isolated native scope or NT6 resolver unavailable")

    def _item(self, item):
        if item not in self.plan.changes:
            raise ValueError("unowned change")

    @staticmethod
    def _wire(value):
        if isinstance(value, Rule):
            return "owned"
        return "absent" if value is None else value

    def _decode(self, item, result):
        if type(result) is not dict or set(result) != {"value"}:
            raise RecoveryRequired("unexpected adapter receipt")
        value = result["value"]
        if item.key in ("dns4", "dns6"):
            if type(value) is not list or not all(type(v) is str for v in value):
                raise RecoveryRequired("unexpected DNS receipt")
            return tuple(value)
        if value == "absent":
            return None
        if value == "owned":
            return item.after
        if value == "foreign":
            return "foreign"
        raise RecoveryRequired("unexpected firewall receipt")

    def read(self, item):
        self._item(item)
        return self._decode(item, self._invoke("read", key=item.key))

    def restored(self, item):
        self._item(item)
        if self.receipt is None:
            raise RecoveryRequired("protected recovery record required")
        self.receipt.clear(item.key)

    def change(self, item, before, after):
        self._item(item)
        if (before, after) not in ((item.before, item.after), (item.after, item.before)):
            raise ValueError("invalid native transition")
        if before == item.before and after == item.after and not resolver_ready():
            raise RecoveryRequired("NT6 resolver unavailable")
        if self.receipt is None:
            raise RecoveryRequired("protected recovery record required")
        if before == item.before:
            self.receipt.mark(item.key)
        elif item.key not in self.receipt.attempted():
            raise RecoveryRequired("unrecorded recovery operation")
        result = self._invoke("change", key=item.key, before=self._wire(before), after=self._wire(after))
        if self._decode(item, result) != after:
            raise RecoveryRequired("native read-back mismatch")


def recover(plan, child_sid, program_hash, confirmation):
    """Explicit recovery with the pre-recorded plan; no fresh scope adoption."""
    backend = WindowsClientBackend(plan, child_sid, program_hash, confirmation)
    receipt = RecoveryReceipt(backend.scope, [item.key for item in plan.changes])
    backend.receipt = receipt
    NetworkLease(plan, backend).recover(receipt.attempted())
    receipt.finish()


class ClientNetworkSession:
    """Opt-in local composition, driven by the existing verified quota snapshot."""
    def __init__(self, lease, state, authorized, stop, errors):
        self.lease, self.state, self.authorized = lease, state, authorized
        self.stop, self.errors = stop, errors

    def reconcile(self):
        try:
            snapshot = self.state()

            def current():
                return (not self.stop.is_set() and not self.errors
                        and self.authorized() is True and self.state() == snapshot
                        and resolver_ready())

            self.lease.reconcile(snapshot, current)
        except BaseException as error:
            try:
                self.lease.close()
            except RecoveryRequired:
                error.add_note("independent Client recovery required")
            raise


@contextmanager
def client_network_session(plan, child_sid, program_hash, confirmation, upstream, state, authorized):
    """Hold the resolver open until all owned native mutations are restored.

    Call only from the independently authorized Client Lab supervisor. The
    supplied state and authorization are trusted local callbacks, never an
    HTTP/IPC caller, and must reflect consent, visible session and NT6 health.
    """
    backend = WindowsClientBackend(plan, child_sid, program_hash, confirmation)
    if not callable(state) or not callable(authorized) or authorized() is not True:
        raise PermissionError("live local Lab authorization required")
    service = DnsService(upstream, state, synthetic=True, port=53, dual_stack=True, client_lab=True)
    stop, ready = threading.Event(), threading.Event()
    errors = []
    lease = NetworkLease(plan, backend)

    def serve():
        try:
            service.run(stop, ready)
        except Exception:
            errors.append("resolver")
            stop.set()
            ready.set()

    worker = threading.Thread(target=serve, name="ogk-client-network-lab")
    receipt = None
    worker.start()
    try:
        if not ready.wait(5) or errors or stop.is_set():
            raise RecoveryRequired("Client resolver startup failed")
        backend.preflight()
        if any(backend.read(item) != item.before for item in plan.changes):
            raise RecoveryRequired("Client baseline unavailable")
        candidate = RecoveryReceipt(backend.scope, [item.key for item in plan.changes])
        candidate.begin()
        backend.receipt = receipt = candidate
        yield ClientNetworkSession(lease, state, authorized, stop, errors)
    finally:
        try:
            lease.close()
            if receipt is not None:
                receipt.finish()
        finally:
            stop.set()
            worker.join(15)
            if worker.is_alive():
                raise RecoveryRequired("Client resolver shutdown incomplete")
        if errors:
            raise RecoveryRequired("Client resolver failed")
