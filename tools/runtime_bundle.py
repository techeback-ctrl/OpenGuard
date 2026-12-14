"""Build an application-local full CPython Lab runtime, no registry or PATH changes.

The input must be a fresh tree from the pinned PSF offline installer. CI checks
its published hash and Authenticode first. Do not ship this older binary as a
security-current production runtime.
"""
import argparse
import hashlib
import io
import json
import re
import stat
import subprocess
from pathlib import Path
from zipfile import ZipFile

from tools.agent_bundle import write_entry

VERSION = "3.13.17"
VENDOR_URL = "https://www.python.org/ftp/python/3.13.17/python-3.13.17-amd64.exe"
VENDOR_SHA = "5da012101ba2e17113a9a1cd901e9ce1441086f2b7ecb5de06ec94163899a190"
MAX_BYTES = 256 * 1024 * 1024
MAX_FILES = 20000
INFO = "OGK-RUNTIME.json"
REQUIRED = {"python.exe", "pythonw.exe", "python313.dll", "python3.dll", "LICENSE.txt",
            "Lib/os.py", "Lib/venv/__init__.py", "Lib/ensurepip/__init__.py",
            "Lib/tkinter/__init__.py", "DLLs/_tkinter.pyd", "DLLs/_ssl.pyd"}
ROOT_NAMES = {"python.exe", "pythonw.exe", "python313.dll", "python3.dll", "LICENSE.txt",
              "NEWS.txt", "README.txt", "vcruntime140.dll", "vcruntime140_1.dll", INFO}
PART = re.compile(r"[A-Za-z0-9_.+-]+")
RESERVED = re.compile(r"(con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\..*)?", re.I)
PROBE = """
import sys, pathlib, venv, ensurepip, tkinter, ssl, sqlite3, sysconfig
root = pathlib.Path(sys.executable).parent
assert sys.version_info[:3] == (3,13,17) and sys.maxsize > 2**32
assert sys.prefix == sys.base_prefix == str(root)
assert sys.flags.isolated and not sysconfig.get_config_var('Py_GIL_DISABLED')
assert all(pathlib.Path(p).is_absolute() and pathlib.Path(p).is_relative_to(root) for p in sys.path)
assert sqlite3.sqlite_version_info >= (3,37) and ssl.HAS_TLSv1_2
assert tkinter.Tcl().eval('info patchlevel')
assert ensurepip.version()
"""


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_name(name):
    parts = name.split("/")
    if any(not PART.fullmatch(p) or p in (".", "..") or p.endswith(".")
           or RESERVED.fullmatch(p) for p in parts):
        return False
    if len(parts) == 1:
        return name in ROOT_NAMES
    return (parts[0] in ("Lib", "DLLs", "tcl", "include", "libs")
            and not any(p.casefold() in ("site-packages", "__pycache__") for p in parts)
            and not name.lower().endswith((".pyc", ".pyo", ".pth")))


def metadata():
    return {"kind": "ogk-cpython-windows-amd64-lab", "version": VERSION,
            "vendor_installer": VENDOR_URL, "vendor_sha256": VENDOR_SHA,
            "security_current": False, "production_release_allowed": False}


def verify(raw, expected):
    if not re.fullmatch(r"[a-f0-9]{64}", expected) or digest(raw) != expected or len(raw) > MAX_BYTES:
        raise ValueError("independent runtime SHA-256 required")
    with ZipFile(io.BytesIO(raw)) as archive:
        items = archive.infolist()
        names = [i.filename for i in items]
        if (len(items) > MAX_FILES or len({n.casefold() for n in names}) != len(names)
                or sum(i.file_size for i in items) > MAX_BYTES
                or any(i.is_dir() or i.flag_bits & 1 or not safe_name(i.filename) for i in items)
                or not REQUIRED | {INFO} <= set(names)):
            raise ValueError("unexpected runtime entries")
        if json.loads(archive.read(INFO)) != metadata():
            raise ValueError("wrong runtime metadata")
        if not any(n.startswith("Lib/ensurepip/_bundled/pip-") and n.endswith(".whl") for n in names):
            raise ValueError("missing bundled pip")
        if not any(n.startswith("tcl/") for n in names):
            raise ValueError("missing Tcl/Tk")
        return {i.filename: digest(archive.read(i)) for i in items}


def checked_file(path):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or getattr(info, "st_file_attributes", 0) & 0x400):
        raise ValueError("runtime source contains a link")
    return path.read_bytes()


def source_files(root):
    files = {}
    for name in ROOT_NAMES - {INFO}:
        path = root/name
        if path.is_file():
            files[name] = checked_file(path)
    for folder in ("Lib", "DLLs", "tcl", "include", "libs"):
        pending = [root/folder]
        while pending:
            directory = pending.pop()
            info = directory.lstat()
            if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                raise ValueError("runtime source directory is not local")
            for path in directory.iterdir():
                name = path.relative_to(root).as_posix()
                if path.name.casefold() in ("__pycache__", "site-packages") or name == "Lib/test":
                    continue
                info = path.lstat()
                if stat.S_ISDIR(info.st_mode):
                    pending.append(path)
                elif not name.lower().endswith((".pyc", ".pyo")):
                    if not safe_name(name):
                        raise ValueError("unexpected runtime source name")
                    files[name] = checked_file(path)
    files[INFO] = json.dumps(metadata(), sort_keys=True).encode()
    return files


def build(root, destination, vendor):
    if digest(Path(vendor).read_bytes()) != VENDOR_SHA:
        raise ValueError("vendor installer SHA-256 mismatch")
    root = Path(root).resolve(strict=True)
    subprocess.run([str(root/"python.exe"), "-I", "-B", "-c", PROBE],
                   cwd=root, check=True, timeout=60)
    data = source_files(root)
    if not REQUIRED <= data.keys() or sum(map(len, data.values())) > MAX_BYTES:
        raise ValueError("incomplete runtime source")
    with Path(destination).open("xb") as stream, ZipFile(stream, "w") as archive:
        for name, raw in sorted(data.items()):
            write_entry(archive, name, raw)
    raw = Path(destination).read_bytes()
    verify(raw, digest(raw))
    return digest(raw)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--vendor", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    print(build(args.root, args.output, args.vendor))


if __name__ == "__main__":
    main()
