"""Read-only DNS comparison inside a single authorized Windows Lab test."""
import ctypes
import hmac
import ipaddress
import json
import os
import secrets
import subprocess
import sys
from contextlib import contextmanager
from pathlib import PureWindowsPath


_QUERY = r"""
$ErrorActionPreference = 'Stop'
$env:PSModulePath = "$PSHOME\Modules"
$rows = @(Get-DnsClientServerAddress | ForEach-Object {
    [pscustomobject]@{
        InterfaceIndex = $_.InterfaceIndex
        AddressFamily = [int]$_.AddressFamily
        ServerAddresses = $_.ServerAddresses
    }
})
ConvertTo-Json -InputObject $rows -Depth 4 -Compress
"""
_FAMILIES = {2: "IPv4", 23: "IPv6"}
_STAGES = ("baseline", "interruption", "installed", "checked", "read-only", "shared",
           "stop", "recovery", "exit")


class DnsCheckError(RuntimeError):
    """Only the fixed stage, outcome and affected IP families may leave the probe."""


def _authorize(scope):
    if sys.platform != "win32" or os.getenv("OGK_WINDOWS_LAB") != "1":
        raise PermissionError
    if scope == "hosted":
        if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("OGK_SCM_SECURITY_LAB") != "1":
            raise PermissionError
    elif scope == "client" and os.getenv("OGK_LAB_UI_SETUP") and os.getenv("OGK_LAB_UI_SHA256"):
        from agent.tray.child_dashboard import require_standard_user
        from tools.lab_setup import require_client

        require_client()
        require_standard_user()
    else:
        raise PermissionError


def _system_directory():
    path = ctypes.create_unicode_buffer(32768)
    size = ctypes.windll.kernel32.GetSystemDirectoryW(path, len(path))
    if not 0 < size < len(path):
        raise OSError
    return PureWindowsPath(path.value)


def _read(scope):
    _authorize(scope)
    directory = _system_directory()
    executable = directory / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    result = subprocess.run([str(executable), "-NoLogo", "-NoProfile", "-NonInteractive",
                             "-Command", _QUERY], cwd=str(directory), stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=30, check=False)
    if result.returncode or result.stderr:
        raise ValueError
    return json.loads(result.stdout, object_pairs_hook=_unique_fields)


def _unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError
    return fields


def _address(value, family):
    if type(value) is not str:
        raise ValueError
    ip = ipaddress.ip_address(value)
    if ip.version != (4 if family == 2 else 6):
        raise ValueError
    if ip.version == 6 and ip.scope_id is not None:
        zone = ip.scope_id
        if not zone.isascii() or not zone.isdecimal() or int(zone) > 0xffffffff:
            raise ValueError
    return str(ip)


def _fingerprints(rows, key):
    groups = {family: {} for family in _FAMILIES}
    if type(rows) is not list:
        raise ValueError
    for row in rows:
        if type(row) is not dict or row.keys() != {"InterfaceIndex", "AddressFamily", "ServerAddresses"}:
            raise ValueError
        index, family, servers = row["InterfaceIndex"], row["AddressFamily"], row["ServerAddresses"]
        if type(index) is not int or not 1 <= index <= 0xffffffff:
            raise ValueError
        if type(family) is not int or family not in groups or index in groups[family]:
            raise ValueError
        if type(servers) is not list:
            raise ValueError
        groups[family][index] = [_address(value, family) for value in servers]
    if not all(groups.values()):
        raise ValueError
    return {name: hmac.digest(key, json.dumps([family, groups[family]], sort_keys=True).encode(), "sha256")
            for family, name in _FAMILIES.items()}


class DnsBaseline:
    __slots__ = ("_key", "_initial", "_scope")

    def __init__(self, scope):
        self._scope = scope
        self._key = secrets.token_bytes(32)
        self._initial = self._measure("baseline")

    def _measure(self, stage):
        try:
            return _fingerprints(_read(self._scope), self._key)
        except Exception:
            # Native errors (including pywintypes) can carry untrusted diagnostics.
            pass
        # Raise outside the handler so raw process output cannot survive in __context__.
        raise DnsCheckError(f"DNS {stage} BLOCKED")

    def _changes(self, stage):
        current = self._measure(stage)
        return [name for name, tag in self._initial.items() if current[name] != tag]

    def check(self, stage):
        if self._key is None or type(stage) is not str or stage not in _STAGES or stage == "baseline":
            raise DnsCheckError("DNS BLOCKED")
        changed = self._changes(stage)
        if changed:
            raise DnsCheckError(f"DNS {stage} CHANGED " + " ".join(changed))
        print(f"DNS {stage} MATCH", flush=True)

    def close(self):
        self._key = None
        self._initial.clear()


@contextmanager
def dns_watch(scope):
    baseline = DnsBaseline(scope)
    try:
        yield baseline
    except BaseException as error:
        try:
            baseline.check("exit")
        except DnsCheckError as final:
            error.add_note(str(final))
        raise
    else:
        baseline.check("exit")
    finally:
        baseline.close()


def query_owned_resolver(name, kind, *, tcp=False):
    """Native Windows DNS client against only the explicitly owned port 53.

    No adapter setting, DNS cache flush, public resolution or registry edit.
    The caller verifies synthetic wire receipts, not localized stdout.
    """
    _authorize("hosted")
    if (type(name) is not str or name not in ("ordinary.test", "school.test", "ogk-server.test")
            or type(kind) is not str or kind not in ("A", "AAAA") or type(tcp) is not bool):
        raise ValueError("fixed synthetic resolver query required")
    directory = _system_directory()
    executable = directory / "nslookup.exe"
    args = [str(executable), "-nosearch", "-timeout=2", "-retry=1",
            "-vc" if tcp else "-novc", "-type=" + kind, name + ".", "127.0.0.1"]
    try:
        return subprocess.run(args, cwd=str(directory), stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=15, check=False).returncode
    except (OSError, subprocess.TimeoutExpired):
        raise DnsCheckError("DNS native resolver BLOCKED") from None
