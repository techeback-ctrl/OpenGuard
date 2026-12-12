"""Per-user offline UI setup for a disposable Windows Lab. No service registration."""
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import stat
import subprocess
import sys
import sysconfig
import tempfile
from zipfile import ZipFile

RECEIPT = ".ogk-ui-lab.json"
LOCK = "requirements/agent-lab-windows-amd64-cp313.lock"
CATALOG = "fixtures/domain_categories.csv"
GUIDE = "docs/windows-agent-handover.md"
KIND = "windows-agent-offline-lab"
SERVICE = re.compile(r"OpenGuardKidsLab(?:-[a-f0-9]{32})?")
RESERVED = re.compile(r"(con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\..*)?", re.I)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def valid_member(name):
    if not isinstance(name, str):
        return False
    if name in (LOCK, CATALOG, GUIDE):
        return True
    if not (re.fullmatch(r"(?:agent|shared)/(?:\w+/)*\w+\.py", name, re.ASCII)
            or re.fullmatch(r"wheels/[A-Za-z0-9_.+-]+\.whl", name)):
        return False
    return all(not RESERVED.fullmatch(part) for part in name.split("/"))


def check_names(names):
    if len(names) != len({name.casefold() for name in names}) or not all(map(valid_member, names)):
        raise ValueError("Unexpected or repeated package path")
    if not {LOCK, CATALOG, "agent/tray/product.py", "shared/__init__.py"} <= set(names):
        raise ValueError("Incomplete Lab payload")


def read_kit(raw, expected):
    if digest(raw) != expected:
        raise ValueError("Unexpected Lab kit")
    with ZipFile(io.BytesIO(raw)) as archive:
        names = archive.namelist()
        names.remove("MANIFEST.json")
        check_names(names)
        manifest = json.loads(archive.read("MANIFEST.json"))
        if manifest["kind"] != KIND or manifest["installable"] is not False:
            raise ValueError("Incorrect Lab package")
        data = {name: archive.read(name) for name in names}
    entries = [{"path": n, "sha256": digest(data[n])} for n in sorted(data)]
    if entries != manifest["files"] or sum(n.startswith("wheels/") for n in data) != 13:
        raise ValueError("Incorrect Lab manifest")
    return data


def attributes(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise ValueError("Reparse points are not supported")
    if stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
        return "file"
    if stat.S_ISDIR(info.st_mode):
        return "directory"
    raise ValueError("Unsupported filesystem entry")


def check_parent(root):
    if not root.is_absolute() or ".." in root.parts or root == root.parent:
        raise ValueError("Expected an absolute local destination")
    for parent in reversed(root.parents):
        if attributes(parent) != "directory":
            raise ValueError("Invalid Lab directory")


def inventory(root):
    check_parent(root)
    if attributes(root) != "directory":
        raise ValueError("Invalid Lab root")
    pending, entries = [root], {}
    while pending:
        for path in pending.pop().iterdir():
            kind = attributes(path)
            key = path.relative_to(root).as_posix()
            if key == RECEIPT:
                if kind != "file":
                    raise ValueError("Invalid receipt")
                continue
            if kind == "directory":
                pending.append(path)
                entries[key] = None
            else:
                entries[key] = digest(path.read_bytes())
    return entries


def verify(root, *, trusted=None):
    actual = inventory(root)
    receipt = json.loads((root / RECEIPT).read_bytes())
    if (not {"Scripts/pythonw.exe", "Lib/site-packages/agent/tray/product.py"} <= actual.keys()
            or receipt != {"kind": KIND, "entries": actual}):
        raise ValueError("Lab files changed. No removal authorized")
    if trusted is not None:
        for name, raw in trusted.items():
            if name.startswith(("agent/", "shared/")) or name == CATALOG:
                if actual.get("Lib/site-packages/" + name) != digest(raw):
                    raise ValueError("Installed source does not match this setup")
    return actual


def remove_owned(root, entries):
    # Traverse only paths from the live inventory, never path strings supplied by the receipt.
    for name in sorted(entries, key=lambda n: n.count("/"), reverse=True):
        path = root / name
        if entries[name] is None:
            continue
        if attributes(path) != "file" or digest(path.read_bytes()) != entries[name]:
            raise ValueError("Lab file changed during removal")
        path.unlink()
    for name in sorted(entries, key=lambda n: n.count("/"), reverse=True):
        if entries[name] is None:
            (root / name).rmdir()
    (root / RECEIPT).unlink(missing_ok=True)
    root.rmdir()


def uninstall(root, *, trusted):
    remove_owned(root, verify(root, trusted=trusted))


def require_client():
    if sys.platform != "win32" or sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 13):
        raise RuntimeError("Windows x64 CPython 3.13 required")
    import ctypes

    win = sys.getwindowsversion()
    if (win.major != 10 or win.product_type != 1 or win.build < 10240
            or platform.machine().lower() not in ("amd64", "x86_64") or sys.maxsize <= 2**32
            or sysconfig.get_config_var("Py_GIL_DISABLED") or ctypes.windll.shell32.IsUserAnAdmin()):
        raise RuntimeError("Windows 10/11 x64 standard session required")


def run(args, directory):
    env = {k:v for k,v in os.environ.items() if not k.upper().startswith(("PIP_", "PYTHON"))}
    env["PIP_CONFIG_FILE"] = os.devnull
    result = subprocess.run(args, cwd=directory, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=240, check=False)
    if result.returncode:
        raise RuntimeError("Lab environment check failed")


def provision_runtime(root, wheels, lock):
    import venv

    venv.EnvBuilder(with_pip=True, symlinks=False).create(root)
    python = root / "Scripts/python.exe"
    pip = [python, "-I", "-B", "-m", "pip", "--isolated", "--disable-pip-version-check", "--no-cache-dir"]
    run([*pip, "install", "--no-index", "--no-deps", "--only-binary=:all:", "--require-hashes", "--no-compile",
         "--find-links", str(wheels), "-r", str(lock)], root)
    run([*pip, "check"], root)


PROBE = """
from zoneinfo import ZoneInfo
import tkinter, tkinter.ttk, pywintypes, win32api, win32gui, win32security, win32service, win32crypt
import win32pipe, win32file, win32ts, win32process, win32serviceutil, psutil, sqlite3, ssl, dnslib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from websockets.sync.client import connect
from agent.tray.product import clients_for
from agent.tray.child_dashboard import require_standard_user
from agent.service.product import ProductRuntime
from shared.domain_categories import load_catalog
from shared.events import ActivityEvent
require_standard_user()
ZoneInfo("Asia/Ho_Chi_Minh")
tkinter.Tcl()
if len(load_catalog()) != 216 or not ssl.HAS_TLSv1_2 or sqlite3.sqlite_version_info < (3,37):
    raise RuntimeError("runtime prerequisites unavailable")
"""


def probe_runtime(root):
    run([root / "Scripts/python.exe", "-I", "-B", "-c", PROBE], root.parent)


def materialize(base, name, raw):
    path = base / name
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("xb") as stream:
        stream.write(raw)


def install(root, data, *, provision=provision_runtime, probe=probe_runtime):
    check_names(list(data))
    check_parent(root)
    root.mkdir(mode=0o700)
    prepared = {}
    receipt_written = False
    try:
        with tempfile.TemporaryDirectory(dir=root.parent, prefix=".ogk-wheels-") as tmp:
            for name, raw in data.items():
                if name.startswith("wheels/") or name == LOCK:
                    materialize(Path(tmp), name, raw)
            provision(root, Path(tmp) / "wheels", Path(tmp) / LOCK)
        if (root / RECEIPT).exists():
            raise ValueError("Unexpected receipt")
        site = root / "Lib/site-packages"
        for name, raw in data.items():
            if name.startswith(("agent/", "shared/")) or name == CATALOG:
                materialize(site, name, raw)
        prepared = inventory(root)
        probe(root)
        if prepared != inventory(root):
            raise ValueError("Unexpected changes during validation")
        receipt = {"kind": KIND, "entries": prepared}
        materialize(root, RECEIPT, json.dumps(receipt, sort_keys=True).encode())
        receipt_written = True
        verify(root, trusted=data)
    except Exception:
        if inventory(root) == prepared and ((root / RECEIPT).exists() == receipt_written):
            remove_owned(root, prepared)
        raise


def launch(root, name, *, trusted):
    if not SERVICE.fullmatch(name):
        raise ValueError("Invalid service name")
    verify(root, trusted=trusted)
    return subprocess.Popen([root / "Scripts/pythonw.exe", "-I", "-B", "-m", "agent.tray.product",
                             "--service", name], cwd=root)
