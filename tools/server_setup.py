"""Verify and install a fresh offline Windows Server Lab package, without starting it."""
import argparse
import hashlib
import io
import json
import os
import platform
import re
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

MAX_BYTES = 128 * 1024 * 1024
KIND = "ogk-server-windows-amd64-cp313-lab"
LOCK = "requirements.lock"
REQUIRED = {LOCK, "README-SERVER.md", "app/server/runtime.py", "app/server/app.py",
            "app/shared/__init__.py", "app/fixtures/__init__.py",
            "app/fixtures/domain_categories.csv", "app/tools/__init__.py",
            "app/tools/provision_parent.py", "app/tools/lab_tls.py"}
PATTERN = re.compile(r"app/(?:server|shared)/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.py")
ASSET = re.compile(r"app/server/(?:static|templates)/[A-Za-z0-9_-]+\.(?:html|js|css)")
WHEEL = re.compile(r"wheels/[A-Za-z0-9_.+-]+\.whl")
RESERVED = re.compile(r"(con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\..*)?", re.I)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def valid_member(name):
    if any(RESERVED.fullmatch(part) for part in name.split("/")):
        return False
    return name in REQUIRED or any(pattern.fullmatch(name) for pattern in (PATTERN, ASSET, WHEEL))


def manifest(entries, revision):
    if not isinstance(revision, str) or not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("explicit Git revision required")
    if not REQUIRED <= entries.keys() or not any(WHEEL.fullmatch(name) for name in entries):
        raise ValueError("incomplete Server package")
    if not all(valid_member(name) for name in entries):
        raise ValueError("unexpected package member")
    return {"kind": KIND, "source_revision": revision, "files":
            [{"path": name, "sha256": digest(raw)} for name, raw in sorted(entries.items())]}


def read_package(raw, expected, revision):
    if (not isinstance(expected, str) or not re.fullmatch(r"[a-f0-9]{64}", expected)
            or not 0 < len(raw) <= MAX_BYTES or digest(raw) != expected):
        raise ValueError("independent package SHA-256 required")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        names = [entry.filename for entry in entries]
        if (len(entries) > 1000 or len(names) != len({name.casefold() for name in names})
                or sum(entry.file_size for entry in entries) > MAX_BYTES
                or any(entry.is_dir() or entry.flag_bits & 1 for entry in entries)
                or any(name != "MANIFEST.json" and not valid_member(name) for name in names)):
            raise ValueError("unexpected package members")
        data = {entry.filename: archive.read(entry) for entry in entries}
    actual = json.loads(data.pop("MANIFEST.json"))
    if actual != manifest(data, revision):
        raise ValueError("Server receipt mismatch")
    return data


def verify(path, expected, revision):
    with Path(path).open("rb") as stream:
        return read_package(stream.read(MAX_BYTES+1), expected, revision)


def local_destination(value):
    root = Path(value)
    if not root.is_absolute() or ".." in root.parts or str(root).startswith("\\\\"):
        raise ValueError("new local destination required")
    if root.exists() or root.is_symlink():
        raise FileExistsError("destination already exists")
    for path in (*reversed(root.parent.parents), root.parent):
        info = path.lstat()
        if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("destination parent is not a normal directory")
    return root


def run(command, root):
    env = {key: value for key, value in os.environ.items()
           if not key.upper().startswith(("PIP_", "PYTHON"))}
    env["PIP_CONFIG_FILE"] = os.devnull
    # venv may launch ensurepip without -B; do not mutate a shared base runtime.
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    subprocess.run([str(arg) for arg in command], cwd=root, env=env,
                   stdin=subprocess.DEVNULL, check=True, timeout=240)


def write_files(root, data):
    for name, raw in sorted(data.items()):
        path = root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)


def require_windows():
    if (sys.platform != "win32" or sys.version_info[:2] != (3, 13) or sys.maxsize <= 2**32
            or platform.machine().lower() not in ("amd64", "x86_64")):
        raise ValueError("Windows x64 and CPython 3.13 required")


def install(package, expected, revision, destination):
    require_windows()
    data = verify(package, expected, revision)
    root = local_destination(destination)
    root.mkdir()
    write_files(root, {name: raw for name, raw in data.items() if not name.startswith("app/")})
    run([sys.executable, "-I", "-B", "-m", "venv", root/"runtime"], root)
    python = root/"runtime"/"Scripts"/"python.exe"
    pip = [python, "-I", "-B", "-m", "pip", "--isolated", "--disable-pip-version-check", "--no-cache-dir"]
    run([*pip, "install", "--no-index", "--no-deps", "--only-binary=:all:", "--no-compile",
         "--require-hashes", "--find-links", root/"wheels", "-r", root/LOCK], root)
    run([*pip, "check"], root)
    site = root/"runtime"/"Lib"/"site-packages"
    if any((site/name).exists() for name in ("server", "shared", "tools", "fixtures")):
        raise ValueError("unexpected installed source namespace")
    write_files(site, {name[4:]: raw for name, raw in data.items() if name.startswith("app/")})
    run([python, "-I", "-B", "-c",
         "import server.runtime, server.auth, shared.policy, tools.provision_parent; "
         "from zoneinfo import ZoneInfo; ZoneInfo('Asia/Ho_Chi_Minh')"], root)
    receipt = {"kind": KIND, "revision": revision, "package_sha256": expected, "installed": True}
    write_files(root, {"INSTALL-RECEIPT.json": json.dumps(receipt, sort_keys=True).encode()})
    return python


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--package", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--destination", type=Path, help="Install into a new local directory; omit to verify only.")
    args = parser.parse_args()
    try:
        if args.destination is None:
            verify(args.package, args.sha256, args.revision)
            print("Server package verified. No installation or deployment.")
        else:
            install(args.package, args.sha256, args.revision, args.destination)
            print("Server runtime installed offline; no database, key or listener created.")
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, subprocess.SubprocessError):
        print("Server setup not confirmed. Preserve partial files for review.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
