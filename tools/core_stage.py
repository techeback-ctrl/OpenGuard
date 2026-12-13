"""Stage one externally verified offline Core candidate into a dedicated Python.

Run from a separately trusted checkout/environment as the authorized Lab admin.
The target is a fresh administrator-protected full CPython 3.13, not a venv.
No SCM operation, CA installation, secrets, internet fetch or UI elevation.
"""
import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

from agent.service import core_host, core_installer, ipc
from agent.storage.acl import verify_private
from agent.storage.keys import write_new
from agent.sync.lab_config import local_path
from tools import core_delivery

PROBE = """
import importlib.metadata as m
from pathlib import Path
import sys
if (sys.version_info[:2] != (3, 13) or sys.maxsize <= 2**32 or
        Path(sys.prefix) != Path(sys.executable).parent or sys.prefix != sys.base_prefix
        or {d.metadata['Name'].lower() for d in m.distributions()} != {'pip'}):
    raise SystemExit(2)
"""


def run(args, root):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("PIP_", "PYTHON"))}
    env["PIP_CONFIG_FILE"] = os.devnull
    result = subprocess.run(args, cwd=root, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=240, check=False)
    if result.returncode:
        raise RuntimeError("offline Core runtime staging failed")


def package_data(path, checksum, revision):
    with Path(path).open("rb") as stream:
        raw = stream.read(core_delivery.MAX_BYTES + 1)
    core_delivery.verify_bytes(raw, checksum, revision)
    entries = core_delivery.members(core_delivery.members(raw)[core_delivery.CORE])
    entries.pop("MANIFEST.json")
    sources = {name: data for name, data in entries.items()
               if name.startswith(("agent/", "shared/")) or name == "fixtures/domain_categories.csv"}
    wheels = {name: data for name, data in entries.items() if name.startswith("wheels/")}
    return sources, wheels, entries["requirements/agent-lab-windows-amd64-cp313.lock"]


def install_dependencies(root, python, wheels, lock, runner):
    with tempfile.TemporaryDirectory(prefix="ogk-stage-", dir=root) as temporary:
        directory = Path(temporary)
        for name, raw in wheels.items():
            (directory/Path(name).name).write_bytes(raw)
        requirements = directory/"requirements.lock"
        requirements.write_bytes(lock)
        pip = [python, "-I", "-B", "-m", "pip", "--isolated", "--disable-pip-version-check", "--no-cache-dir"]
        runner([*pip, "install", "--no-index", "--no-deps", "--only-binary=:all:", "--require-hashes",
                "--no-compile", "--find-links", str(directory), "-r", str(requirements)], root)
        runner([*pip, "check"], root)


def stage(root, package, checksum, revision, *, runner=run):
    core_installer.require_admin()
    root = core_host.protected_directory(local_path(root))
    core_host.protected_directory(root.parent)
    sources, wheels, lock = package_data(package, checksum, revision)
    receipt = core_host.source_manifest(sources, revision, checksum)
    python = core_host.protected_file(root/"python"/"python.exe")
    core_installer.verify_runtime_tree(root)
    site = root/core_host.SITE
    for path in (root/core_host.STAGE_RECEIPT, root/core_host.RECEIPT, root/"state",
                 site/"agent", site/"shared", site/"fixtures"):
        if core_host.present(path):
            raise ValueError("fresh dedicated Core staging directory required")
    runner([python, "-I", "-B", "-c", PROBE], root)
    install_dependencies(root, python, wheels, lock, runner)
    for name, raw in sorted(sources.items()):
        path = site/name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
    core_installer.verify_runtime_tree(root)
    if core_host.staged_sources(root) != sources:
        raise ValueError("staged Core source mismatch")
    raw = json.dumps(receipt, sort_keys=True).encode()
    write_new(root/core_host.STAGE_RECEIPT, raw, ipc.ADMINISTRATORS)
    verify_private(root/core_host.STAGE_RECEIPT, ipc.ADMINISTRATORS)
    core_host.verify_stage(root)
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--authorized-lab", action="store_true", required=True)
    args = parser.parse_args(argv)
    try:
        stage(args.root, args.package, args.sha256, args.revision)
        print("Core staged and verified. SCM is not registered. Preserve the matching receipt.")
    except Exception:
        print("Core staging not confirmed. No SCM operation; preserve incomplete files for admin review.")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
