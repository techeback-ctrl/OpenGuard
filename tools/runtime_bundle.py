"""Package a pinned, attested CPython 3.13.18 Windows Lab archive.

The dedicated producer verifies the Astral release and publisher attestation
before any candidate execution. The ZIP is bound to Setup.exe by SHA-256.
This remains a Lab candidate, not an independent security or release approval.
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
from tools import patched_runtime, runtime_licenses

VERSION = "3.13.18"
ATTESTATION = "OGK-UPSTREAM-ATTESTATION.json"
MAX_BYTES = 256 * 1024 * 1024
MAX_FILES = 20000
INFO = "OGK-RUNTIME.json"
REQUIRED = {"python.exe", "pythonw.exe", "python313.dll", "python3.dll", "LICENSE.txt",
            "Lib/os.py", "Lib/venv/__init__.py", "Lib/ensurepip/__init__.py",
            "Lib/tkinter/__init__.py", "DLLs/_tkinter.pyd", "DLLs/_ssl.pyd", ATTESTATION}
REQUIRED |= {"licenses/"+name for name in runtime_licenses.PINNED}
ROOT_NAMES = {"python.exe", "pythonw.exe", "python313.dll", "python3.dll", "LICENSE.txt",
              "NEWS.txt", "README.txt", "vcruntime140.dll", "vcruntime140_1.dll", INFO, ATTESTATION}
PART = re.compile(r"[A-Za-z0-9_.+ -]+")
RESERVED = re.compile(r"(con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\..*)?", re.I)
PROBE = patched_runtime.PROBE


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_name(name):
    parts = name.split("/")
    if any(not PART.fullmatch(p) or p in (".", "..") or p.endswith((".", " "))
           or RESERVED.fullmatch(p) for p in parts):
        return False
    if len(parts) == 1:
        return name in ROOT_NAMES
    if parts[0] == "licenses":
        return len(parts) == 2 and parts[1] in runtime_licenses.PINNED
    return (parts[0] in ("Lib", "DLLs", "tcl", "include", "libs")
            and not any(p.casefold() in ("site-packages", "__pycache__") for p in parts)
            and not name.lower().endswith((".pyc", ".pyo", ".pth")))


def metadata():
    return {"kind": "ogk-cpython-windows-amd64-lab", "version": VERSION,
            "upstream_repository": patched_runtime.REPOSITORY,
            "upstream_release": patched_runtime.TAG, "upstream_asset": patched_runtime.ASSET,
            "upstream_archive_sha256": patched_runtime.SHA256,
            "upstream_notice_commit": runtime_licenses.SOURCE_COMMIT,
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
        proof = json.loads(archive.read(ATTESTATION))
        if not isinstance(proof, (list, dict)) or not proof:
            raise ValueError("missing publisher attestation evidence")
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
    for name in ROOT_NAMES - {INFO, ATTESTATION}:
        path = root/name
        if path.is_file():
            files[name] = checked_file(path)
    for folder in ("Lib", "DLLs", "tcl", "include", "libs"):
        if not (root/folder).exists() and folder in ("include", "libs"):
            continue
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
                elif not name.lower().endswith((".pyc", ".pyo", ".pdb")):
                    if not safe_name(name):
                        raise ValueError("unexpected runtime source name: "+name)
                    files[name] = checked_file(path)
    files[INFO] = json.dumps(metadata(), sort_keys=True).encode()
    return files


def build(archive, destination, root, attestation, notices):
    # CI has verified the actual archive with gh attestation verify. Retain
    # that proof; this parser is not a replacement for signature verification.
    proof = Path(attestation).read_bytes()
    value = json.loads(proof)
    if not isinstance(value, (list, dict)) or not value or len(proof) > 2*1024*1024:
        raise ValueError("missing publisher attestation evidence")
    notice_files = runtime_licenses.verified_notices(notices)
    root = patched_runtime.extract(archive, root).resolve(strict=True)
    subprocess.run([str(root/"python.exe"), "-I", "-B", "-c", PROBE],
                   cwd=root, check=True, timeout=60)
    data = source_files(root)
    data.update(notice_files)
    data[ATTESTATION] = proof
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
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--attestation", required=True, type=Path)
    parser.add_argument("--notices", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    print(build(args.archive, args.output, args.root, args.attestation, args.notices))


if __name__ == "__main__":
    main()
