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
from contextlib import contextmanager, nullcontext
from functools import lru_cache
from zipfile import ZipFile

RECEIPT = ".ogk-ui-lab.json"
LOCK = "requirements/agent-lab-windows-amd64-cp313.lock"
CATALOG = "fixtures/domain_categories.csv"
GUIDE = "docs/windows-agent-handover.md"
KIND = "windows-agent-offline-lab"
SERVICE = re.compile(r"OpenGuardKidsLab(?:-[a-f0-9]{32})?")
RESERVED = re.compile(r"(con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\..*)?", re.I)
SITE = "Lib/site-packages/"
GENERATED = object()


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


def wheel_layout(archive, *, bootstrap=False):
    """Derive the installed files from trusted wheels, never from a writable RECORD."""
    layout = {}
    for member in archive.namelist():
        if member.endswith("/"):
            continue
        if member.endswith(".dist-info/RECORD"):
            base = SITE + member.rpartition("/")[0]
            for name in ("RECORD", "INSTALLER", "REQUESTED"):
                layout[base + "/" + name] = GENERATED
            continue
        if ".data/" in member:
            prefix, separator, script = member.partition(".data/scripts/")
            if not separator or "/" in prefix or "/" in script:
                raise ValueError("Unexpected wheel layout")
            path = "Scripts/" + script
        else:
            path = SITE + member
        layout[path] = digest(archive.read(member))
        if bootstrap and path.endswith(".py"):
            folder, _, file = path.rpartition("/")
            layout[f"{folder}/__pycache__/{file[:-3]}.{sys.implementation.cache_tag}.pyc"] = GENERATED
    return layout


@lru_cache(maxsize=1)
def bootstrap_layout():
    # venv uses the pip wheel bundled with the trusted host interpreter.
    folder = Path(sysconfig.get_path("stdlib")) / "ensurepip/_bundled"
    wheels = list(folder.glob("pip-*.whl"))
    if len(wheels) != 1:
        return {}
    with ZipFile(wheels[0]) as archive:
        return wheel_layout(archive, bootstrap=True)


def runtime_layout(trusted):
    import venv

    if not isinstance(trusted, dict):
        raise ValueError("Trusted Lab kit required")
    check_names(list(trusted))
    scripts = ("activate", "activate.bat", "Activate.ps1",
               "deactivate.bat", "activate.fish", "pip.exe", "pip3.exe", "pip3.13.exe",
               "websockets.exe", "cffi-gen-src.exe", "pywin32_postinstall.exe", "pywin32_testall.exe")
    files = {"Scripts/" + name: GENERATED for name in scripts}
    launchers = Path(venv.__file__).parent / "scripts/nt"
    for name, launcher in (("python", "venvlauncher"), ("pythonw", "venvwlauncher")):
        files[f"Scripts/{name}.exe"] = digest((launchers / (launcher + ".exe")).read_bytes())
    files.update({"Include": None, "Lib": None, "Lib/site-packages": None, "Scripts": None})
    files["pyvenv.cfg"] = GENERATED
    files.update(bootstrap_layout())
    for name, raw in trusted.items():
        if name.startswith("wheels/"):
            with ZipFile(io.BytesIO(raw)) as archive:
                files.update(wheel_layout(archive))
    return files


def verify_interpreter(root, actual, runtime):
    missing = runtime.keys() - actual.keys() - bootstrap_layout().keys()
    if any(isinstance(runtime[name], str) for name in missing):
        raise ValueError("Missing required Lab runtime file")
    required = {"Scripts/python.exe", "Scripts/pythonw.exe", "pyvenv.cfg"}
    if not required <= actual.keys():
        raise ValueError("Incomplete Lab interpreter")
    values = {}
    for line in (root / "pyvenv.cfg").read_text(encoding="utf-8").splitlines():
        key, separator, value = line.partition(" = ")
        if not separator or key not in {"home", "include-system-site-packages", "version", "executable", "command"}:
            raise ValueError("Unexpected interpreter setting")
        if key in values or "\0" in value:
            raise ValueError("Invalid interpreter setting")
        values[key] = value
    if (values.get("home") != str(Path(sys._base_executable).parent)
            or values.get("include-system-site-packages") != "false"):
        raise ValueError("Unexpected base interpreter")


def source_layout(trusted):
    return {SITE + name: digest(raw) for name, raw in trusted.items()
            if name.startswith(("agent/", "shared/")) or name == CATALOG}


def allowed_tree(files):
    allowed = {}
    for path in files:
        parent = path.rpartition("/")[0]
        while parent and parent not in allowed:
            allowed[parent] = None
            parent = parent.rpartition("/")[0]
    return {**allowed, **files}


def inspect_entry(path, key, kind, allowed):
    if allowed is not None and (key not in allowed or (allowed[key] is None) != (kind == "directory")):
        raise ValueError("Unexpected Lab entry")
    if kind == "directory":
        return None
    actual = digest(path.read_bytes())
    if allowed is not None and allowed[key] not in (GENERATED, actual):
        raise ValueError("Installed content does not match the trusted package")
    return actual


def inventory(root, allowed=None, *, locked_receipt=False):
    check_parent(root)
    if attributes(root) != "directory":
        raise ValueError("Invalid Lab root")
    pending, entries = [root], {}
    while pending:
        directory = pending.pop()
        if attributes(directory) != "directory":
            raise ValueError("Unexpected directory change")
        for path in directory.iterdir():
            key = path.relative_to(root).as_posix()
            if locked_receipt and key == RECEIPT:
                continue  # Already checked via the exclusive handle.
            kind = attributes(path)
            if key == RECEIPT:
                if kind != "file":
                    raise ValueError("Invalid receipt")
                continue
            entries[key] = inspect_entry(path, key, kind, allowed)
            if kind == "directory":
                pending.append(path)
    return entries


def encode_receipt(entries):
    return json.dumps({"kind": KIND, "entries": entries}, sort_keys=True).encode()


def require_receipt(root, expected):
    path = root / RECEIPT
    check_parent(path)
    try:
        kind = attributes(path)
    except FileNotFoundError:
        if expected is None:
            return
        raise ValueError("Missing Lab receipt") from None
    if expected is None or kind != "file" or path.read_bytes() != expected:
        raise ValueError("Unexpected Lab receipt")


def verify(root, *, trusted):
    runtime = runtime_layout(trusted)
    sources = source_layout(trusted)
    actual = inventory(root, allowed_tree(runtime | sources))
    require_receipt(root, encode_receipt(actual))
    verify_interpreter(root, actual, runtime)
    if not sources.keys() <= actual.keys():
        raise ValueError("Incomplete Lab source")
    return actual


def windows_receipt(path):
    """Open the existing receipt read-only, without sharing or following a reparse point."""
    import ctypes
    from ctypes import wintypes as w
    import msvcrt

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    open_file = kernel.CreateFileW
    open_file.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID, w.DWORD, w.DWORD, w.HANDLE]
    open_file.restype = w.HANDLE
    read, existing, open_reparse = 0x80000000, 3, 0x00200000
    handle = open_file(str(path), read, 0, None, existing, open_reparse, None)
    if handle == w.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY | os.O_NOINHERIT)
    except BaseException:
        kernel.CloseHandle(w.HANDLE(handle))
        raise


@contextmanager
def exclusive_use(root, entries, written):
    path = root / RECEIPT
    check_parent(path)
    if attributes(path) != "file":
        raise ValueError("Invalid receipt")
    before = path.lstat()
    fd = windows_receipt(path) if os.name == "nt" else os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as receipt:
        if os.name != "nt":
            # POSIX is used only for the synthetic installer tests.
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        current = os.fstat(fd)
        if (not os.path.samestat(current, before) or current.st_nlink != 1
                or not stat.S_ISREG(current.st_mode) or receipt.read() != written):
            raise ValueError("Lab receipt changed")
        if inventory(root, entries, locked_receipt=os.name == "nt") != entries:
            raise ValueError("Lab directory changed")
        yield fd


def remove_owned(root, entries, written):
    require_receipt(root, written)
    guard = exclusive_use(root, entries, written) if written is not None else nullcontext()
    with guard:
        if written is None and inventory(root, entries) != entries:
            raise ValueError("Lab directory changed before rollback")
        remove_files(root, entries)
    require_receipt(root, written)
    if written is not None:
        (root / RECEIPT).unlink()
    root.rmdir()


def remove_files(root, entries):
    # Traverse only paths from the live inventory, never path strings supplied by the receipt.
    for name in sorted(entries, key=lambda n: n.count("/"), reverse=True):
        path = root / name
        if entries[name] is None:
            continue
        check_parent(path)
        if attributes(path) != "file" or digest(path.read_bytes()) != entries[name]:
            raise ValueError("Lab file changed during removal")
        path.unlink()
    for name in sorted(entries, key=lambda n: n.count("/"), reverse=True):
        if entries[name] is None:
            path = root / name
            check_parent(path)
            if attributes(path) != "directory":
                raise ValueError("Lab directory changed during removal")
            path.rmdir()


def uninstall(root, *, trusted):
    entries = verify(root, trusted=trusted)
    remove_owned(root, entries, encode_receipt(entries))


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


def check_runtime(root, *, trusted):
    entries = verify(root, trusted=trusted)
    with exclusive_use(root, entries, encode_receipt(entries)):
        probe_runtime(root)


def materialize(base, name, raw):
    path = base / name
    folder = base
    if attributes(folder) != "directory":
        raise ValueError("Local directory required")
    for part in name.split("/")[:-1]:
        folder /= part
        folder.mkdir(exist_ok=True)
        if attributes(folder) != "directory":
            raise ValueError("Invalid Lab destination")
    with path.open("xb") as stream:
        stream.write(raw)


def copy_sources(root, data, runtime):
    before = inventory(root, allowed_tree(runtime))
    verify_interpreter(root, before, runtime)
    if (root / RECEIPT).exists():
        raise ValueError("Unexpected receipt")
    expected = before | allowed_tree(source_layout(data))
    for name, raw in data.items():
        if name.startswith(("agent/", "shared/")) or name == CATALOG:
            materialize(root / SITE, name, raw)
    if inventory(root, expected) != expected:
        raise ValueError("Unexpected changes during copy")
    return expected


def rollback(root, prepared, written):
    if prepared is None:
        try:
            root.rmdir()  # Empty only. Never infer ownership from a partial tree.
        except OSError:
            pass
        return
    remove_owned(root, prepared, written)


def install(root, data, *, provision=provision_runtime, probe=probe_runtime):
    runtime = runtime_layout(data)
    check_parent(root)
    root.mkdir(mode=0o700)
    prepared = None
    written = None
    try:
        with tempfile.TemporaryDirectory(dir=root.parent, prefix=".ogk-wheels-") as tmp:
            for name, raw in data.items():
                if name.startswith("wheels/") or name == LOCK:
                    materialize(Path(tmp), name, raw)
            provision(root, Path(tmp) / "wheels", Path(tmp) / LOCK)
        prepared = copy_sources(root, data, runtime)
        probe(root)
        if prepared != inventory(root, prepared):
            raise ValueError("Unexpected changes during validation")
        receipt = encode_receipt(prepared)
        materialize(root, RECEIPT, receipt)
        written = receipt
        verify(root, trusted=data)
    except Exception:
        rollback(root, prepared, written)
        raise


def launch(root, name, *, trusted):
    if not SERVICE.fullmatch(name):
        raise ValueError("Invalid service name")
    entries = verify(root, trusted=trusted)
    args = [root / "Scripts/pythonw.exe", "-I", "-B", "-m", "agent.tray.product", "--service", name]
    with exclusive_use(root, entries, encode_receipt(entries)) as fd:
        if os.name != "nt":
            return subprocess.Popen(args, cwd=root, pass_fds=(fd,))
        return launch_windows(root, args, fd)


def launch_windows(root, args, fd):
    import msvcrt

    handle = msvcrt.get_osfhandle(fd)
    startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [handle]})
    os.set_handle_inheritable(handle, True)
    try:
        return subprocess.Popen(args, cwd=root, close_fds=True, startupinfo=startup)
    finally:
        os.set_handle_inheritable(handle, False)
