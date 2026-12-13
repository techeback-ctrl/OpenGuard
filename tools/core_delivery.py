"""Build and verify a paired, offline Core source and Standard User UI delivery.

This is an inspectable Lab candidate, not a Service registration or installer.
Use an independently supplied SHA-256 receipt. No configuration, keys, state,
machine changes, or privileged execution are included.
"""
import argparse
import hashlib
import io
import json
import re
import tempfile
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from tools.agent_bundle import build_setup, write_bundle, write_entry
from tools.lab_setup import read_kit

CORE = "OpenGuard-Kids-Core-Lab.zip"
UI = "OpenGuard-Kids-Lab-UI-Setup.pyz"
MANIFEST = "DELIVERY.json"
CORE_KIND = "windows-core-offline-lab-candidate"
MAX_BYTES = 128 * 1024 * 1024
UI_NAMES = {"__main__.py", "ogk_setup_core.py", "ogk_setup_layout.py", "ogk_setup_ui.py", "payload.zip"}
REQUIRED_CORE = {"agent/service/scm.py", "agent/service/product.py", "agent/service/core_host.py",
                 "agent/service/core_installer.py", "agent/sync/key_provisioning.py", "shared/__init__.py"}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def revision_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{40}", value):
        raise ValueError("explicit source revision required")
    return value


def members(raw, expected=None):
    if not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("invalid Lab package size")
    with ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        names = [entry.filename for entry in entries]
        if (len(entries) > 1000 or len(names) != len({name.casefold() for name in names})
                or sum(entry.file_size for entry in entries) > MAX_BYTES
                or any(entry.is_dir() or entry.flag_bits & 1 for entry in entries)
                or (expected is not None and set(names) != expected)):
            raise ValueError("unexpected Lab package members")
        return {entry.filename: archive.read(entry) for entry in entries}


def ui_data(raw):
    values = members(raw, UI_NAMES)
    payload = values["payload.zip"]
    members(payload)  # bound nested expansion before the existing manifest parser
    expected = digest(payload)
    bootstrap = f'from ogk_setup_ui import main\nraise SystemExit(main("{expected}"))\n'.encode()
    if values["__main__.py"] != bootstrap:
        raise ValueError("unexpected UI bootstrap")
    return read_kit(payload, expected)


def core_data(data):
    files = {name: raw for name, raw in data.items() if not name.startswith("agent/tray/")}
    if not REQUIRED_CORE <= files.keys():
        raise ValueError("incomplete Core source")
    return files


def core_manifest(data):
    return {"kind": CORE_KIND, "installable": False,
            "files": [{"path": name, "sha256": digest(raw)} for name, raw in sorted(data.items())]}


def check_core(raw, data):
    files = members(raw, set(data) | {"MANIFEST.json"})
    manifest = json.loads(files.pop("MANIFEST.json"))
    if files != data or manifest != core_manifest(data):
        raise ValueError("Core and UI source or dependency mismatch")


def delivery_manifest(revision, core, ui):
    return {"kind": "windows-core-ui-lab-delivery", "source_revision": revision_id(revision),
            "core_installable": False, "core_role": "administrator-reviewed-source",
            "ui_role": "standard-user-only",
            "files": [{"path": name, "sha256": digest(raw)} for name, raw in ((CORE, core), (UI, ui))]}


def verify_bytes(raw, expected, revision):
    if (not isinstance(expected, str) or not re.fullmatch(r"[a-f0-9]{64}", expected)
            or digest(raw) != expected):
        raise ValueError("independent Lab delivery SHA-256 required")
    values = members(raw, {CORE, UI, MANIFEST})
    core, ui = values[CORE], values[UI]
    manifest = delivery_manifest(revision, core, ui)
    if json.loads(values[MANIFEST]) != manifest:
        raise ValueError("unexpected delivery receipt")
    check_core(core, core_data(ui_data(ui)))
    return manifest


def verify(path, expected, revision):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    return verify_bytes(raw, expected, revision)


def assemble(ui, revision):
    buffer = io.BytesIO()
    write_bundle(buffer, core_data(ui_data(ui)), CORE_KIND)
    core = buffer.getvalue()
    manifest = delivery_manifest(revision, core, ui)
    output = io.BytesIO()
    with ZipFile(output, "w") as archive:
        for name, raw in ((CORE, core), (UI, ui),
                          (MANIFEST, (json.dumps(manifest, sort_keys=True, indent=2)+"\n").encode())):
            write_entry(archive, name, raw)
    raw = output.getvalue()
    verify_bytes(raw, digest(raw), revision)
    return raw


def build(root, destination, wheelhouse, revision):
    revision_id(revision)
    if Path(destination).exists():
        raise FileExistsError("Lab delivery already exists")
    with tempfile.TemporaryDirectory(prefix="ogk-delivery-") as temporary:
        ui = Path(temporary)/UI
        build_setup(root, ui, wheelhouse)
        raw = assemble(ui.read_bytes(), revision)
    with Path(destination).open("xb") as stream:
        stream.write(raw)
    return digest(raw)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--wheelhouse", type=Path)
    mode.add_argument("--expected-sha256")
    args = parser.parse_args(argv)
    try:
        if args.wheelhouse is not None:
            root = Path(__file__).resolve().parents[1]
            print(build(root, args.output, args.wheelhouse, args.revision))
        else:
            verify(args.output, args.expected_sha256, args.revision)
            print("Paired Lab delivery verified. Core is not an installer.")
    except (OSError, ValueError, TypeError, KeyError, BadZipFile):
        print("Lab delivery verification or build failed.")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
