"""Read-only verifier for the pinned 507afd3 Lab ZIP. Never extract or execute."""
import hashlib
import io
import json
import sys
from pathlib import Path
from zipfile import ZipFile

REVISION = "507afd3cd38e4a913b9151d7643ad7cbc523b980"
ARCHIVE = "8b0a5af3241de440b594c008388fb82f9406a74cafc5a1aeb2d20d5186a14aae"
RECEIPT = "75e7d811065b592046af8b47422bc2a3b186526b28aa63aaa0b64fb0dc2fb52c"
PAIR = "OpenGuard-Kids-Core-UI-Lab.zip"
RUNTIME = "OpenGuard-Python-Runtime.zip"
FILES = {PAIR, RUNTIME, "Core-Setup.ps1", "CORE-HANDOVER.md", "CLIENT-LAN-ACCEPTANCE.md",
         "INTEGRATED-SETUP.md", "OpenGuard-Core-Admin-Tools.zip", "OpenGuard-Kids-Setup.exe",
         "OpenGuard-Server.zip", "RELEASE-NOTES.md", "RUNTIME-PROVENANCE.json",
         "server_setup.py", "SOURCE.txt"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inventory(package, expected, files):
    names = package.namelist()
    if len(names) != len(files) + 1 or set(names) != files | {"SHA256SUMS"}:
        raise ValueError("unexpected or duplicate inventory")
    receipt = package.read("SHA256SUMS")
    if digest(receipt) != expected:
        raise ValueError("receipt mismatch")
    rows = receipt.decode("ascii").splitlines()
    actual = {digest(package.read(name)) + "  " + name for name in files}
    if len(rows) != len(files) or set(rows) != actual:
        raise ValueError("payload mismatch")


def verify_pair(package):
    with ZipFile(io.BytesIO(package.read(PAIR))) as pair:
        info = json.loads(pair.read("DELIVERY.json"))
        if info["source_revision"] != REVISION or len(info["files"]) != 2:
            raise ValueError("Core/UI revision mismatch")
        for item in info["files"]:
            payload = pair.read(item["path"])
            if digest(payload) != item["sha256"]:
                raise ValueError("Core/UI digest mismatch")
            with ZipFile(io.BytesIO(payload)) as nested:
                if nested.testzip() is not None:
                    raise ValueError("invalid Core/UI archive")


def verify(path):
    if path.stat().st_size != 86805324:
        raise ValueError("wrong archive size")
    data = path.read_bytes()
    if digest(data) != ARCHIVE:
        raise ValueError("wrong GitHub artifact")
    with ZipFile(io.BytesIO(data)) as package:
        inventory(package, RECEIPT, FILES)
        meta = json.loads(package.read("RUNTIME-PROVENANCE.json"))
        runtime = package.read(RUNTIME)
        if (package.read("SOURCE.txt").decode("ascii").strip() != REVISION
                or meta["source_revision"] != REVISION or meta["runtime"]["version"] != "3.13.18"
                or meta["runtime"]["production_release_allowed"] is not False
                or len(runtime) != meta["runtime_bytes"] or digest(runtime) != meta["runtime_sha256"]):
            raise ValueError("source or runtime mismatch")
        for name in FILES:
            if name.endswith(".zip"):
                with ZipFile(io.BytesIO(package.read(name))) as nested:
                    if nested.testzip() is not None:
                        raise ValueError("invalid nested ZIP")
        verify_pair(package)
    return {"source": REVISION, "files_verified": len(FILES), "archive_sha256": ARCHIVE,
            "receipt_sha256": RECEIPT, "python": "3.13.18", "windows_client": "NOT RUN",
            "physical_lan": "NOT RUN", "production_release_allowed": False}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python -I client_delivery_check.py candidate.zip")
    print(json.dumps(verify(Path(sys.argv[1])), indent=2))
