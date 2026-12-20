"""Native entrypoint for an administrator-staged, consent-bound Windows Lab Core.

No registration, auto-start, user-selected executable or secret on the command
line. A first-start receipt prevents loss of the entire vault from becoming
permission to create a second identity. Preserve it on normal removal.
"""
import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path

from agent.service import ipc, scm
from agent.service.product import require_lan_identity
from agent.storage.acl import verify_private
from agent.storage.keys import write_new
from agent.sync.lab_config import checked_domains, checked_stat, inspect_state, local_path, public_file
from shared.lab_address import endpoint
from shared.transport_policy import trusted_pins

CONFIG = "core.json"
RECEIPT = ".ogk-core-first-start"
STAGE_RECEIPT = "core-stage.json"
SITE = Path("python/Lib/site-packages")
REQUIRED_SOURCE = {"agent/service/core_host.py", "agent/service/core_installer.py",
                   "agent/sync/key_provisioning.py", "shared/__init__.py", "fixtures/domain_categories.csv"}
MARKER = b"OGK-Lab-Core-First-Start-v1\n"
NAME = re.compile(r"OpenGuardKidsLab-[a-f0-9]{32}")
FIELDS = {"version", "service_name", "host", "port", "pin", "sid", "session", "domains", "dns_port"}


def protected_directory(path):
    for directory in (*reversed(path.parents), path):
        if not stat.S_ISDIR(checked_stat(directory).st_mode):
            raise ValueError("trusted local directory required")
    verify_private(path, ipc.ADMINISTRATORS, directory=True)
    return path


def protected_file(path, owner=ipc.ADMINISTRATORS):
    path, _ = public_file(path)
    verify_private(path, owner)
    return path


def present(path):
    try:
        checked_stat(path)
        return True
    except FileNotFoundError:
        return False


def unique_object(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("duplicate Core configuration field")
        result[name] = value
    return result


def options(root, value):
    if (not isinstance(value, dict) or set(value) != FIELDS or type(value["version"]) is not int
            or value["version"] not in (1, 2) or not isinstance(value["service_name"], str)
            or not NAME.fullmatch(value["service_name"])):
        raise ValueError("explicit Core Lab configuration required")
    identity = (value["sid"], value["session"])
    require_lan_identity(True, identity)
    ipc.safe_sid(identity[0])
    cloud = value["version"] == 2
    host = endpoint(value["host"], value["port"], cloud)
    port, dns_port = value["port"], value["dns_port"]
    windows_dns = cloud and type(dns_port) is int and dns_port == 53
    if dns_port is not None and not windows_dns and (type(dns_port) is not int or not 1024 <= dns_port <= 65535):
        raise ValueError("invalid Lab port")
    pin = tuple(value["pin"]) if type(value["pin"]) is list else value["pin"]
    if not isinstance(value["domains"], list):
        raise ValueError("explicit Lab domains required")
    return dict(state=root/"state", cafile=root/"public"/"ca.pem", host=host, port=port,
                pin=trusted_pins(pin), service_name=value["service_name"], identity=identity,
                domains=checked_domains(value["domains"]), dns_upstream=("windows", 53) if windows_dns else
                None if dns_port is None else
                ("127.0.0.1", dns_port), synthetic=True, provision_policy_key=True, **({"cloud": True} if cloud else {}))


def configuration(path):
    path = local_path(path)
    if path.name != CONFIG:
        raise ValueError("explicit protected Core configuration required")
    root = protected_directory(path.parent)
    protected_directory(root.parent)
    protected_file(path)
    with path.open("rb") as stream:
        raw = stream.read(4097)
    if not 0 < len(raw) <= 4096:
        raise ValueError("invalid Core configuration size")
    return root, options(root, json.loads(raw, object_pairs_hook=unique_object))


def require_runtime(root):
    """Only a dedicated full CPython installation, never a user venv."""
    python = protected_directory(root/"python")
    executable = protected_file(python/"python.exe")
    if (Path(sys.executable) != executable or Path(sys.prefix) != python
            or Path(sys.base_prefix) != python or not sys.flags.isolated
            or not sys.dont_write_bytecode or sys.implementation.name != "cpython"
            or sys.version_info[:2] != (3, 13)):
        raise PermissionError("dedicated isolated Core interpreter required")
    if any(not Path(entry).is_absolute() or not Path(entry).is_relative_to(python) for entry in sys.path):
        raise PermissionError("unexpected Core import path")
    return executable


def source_manifest(data, revision, checksum):
    if (not isinstance(revision, str) or not re.fullmatch(r"[a-f0-9]{40}", revision)
            or not isinstance(checksum, str) or not re.fullmatch(r"[a-f0-9]{64}", checksum)
            or not REQUIRED_SOURCE <= data.keys()):
        raise ValueError("verified Core staging receipt required")
    return {"kind": "ogk-core-stage-v1", "revision": revision, "delivery_sha256": checksum,
            "sources": {name: hashlib.sha256(raw).hexdigest() for name, raw in sorted(data.items())}}


def staged_sources(root):
    """Inspect live allowlisted source trees, never receipt-supplied paths."""
    site = root/SITE
    sources = {}
    for name in ("agent", "shared", "fixtures"):
        folder = site/name
        pending = [folder]
        while pending:
            directory = pending.pop()
            if not stat.S_ISDIR(checked_stat(directory).st_mode):
                raise ValueError("invalid staged Core source directory")
            verify_private(directory, ipc.ADMINISTRATORS)
            for path in directory.iterdir():
                info = checked_stat(path)
                if stat.S_ISDIR(info.st_mode):
                    pending.append(path)
                    continue
                relative = path.relative_to(site).as_posix()
                if (relative.startswith("agent/tray/") or
                        (relative != "fixtures/domain_categories.csv" and not re.fullmatch(
                            r"(agent|shared)/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+[.]py", relative))):
                    raise ValueError("unexpected staged Core source")
                protected_file(path)
                if not 0 <= info.st_size <= 2_000_000:
                    raise ValueError("invalid staged Core source size")
                sources[relative] = path.read_bytes()
    return sources


def verify_stage(root):
    receipt = protected_file(root/STAGE_RECEIPT)
    with receipt.open("rb") as stream:
        raw = stream.read(262145)
    if not 0 < len(raw) <= 262144:
        raise ValueError("invalid Core stage receipt")
    value = json.loads(raw, object_pairs_hook=unique_object)
    if (not isinstance(value, dict) or value != source_manifest(
            staged_sources(root), value.get("revision"), value.get("delivery_sha256"))):
        raise ValueError("staged Core source changed")
    return value


def claim_first_start(root):
    """Claim once before opening any state; interrupted first start needs review."""
    state, receipt = root/"state", root/RECEIPT
    if present(receipt):
        protected_file(receipt, ipc.SYSTEM)
        with receipt.open("rb") as stream:
            if stream.read(len(MARKER)+1) != MARKER:
                raise ValueError("invalid Core initialization receipt")
        if not inspect_state(state)[1]:
            raise ValueError("original credential vault required")
        return True
    if present(state):
        raise ValueError("unclaimed Core state already exists")
    write_new(receipt, MARKER, ipc.SYSTEM)
    protected_file(receipt, ipc.SYSTEM)
    return False


def run(path):
    scm._require_lan_host()
    root, config = configuration(path)
    require_runtime(root)
    verify_stage(root)
    from agent.sync.lab_server import LabServer
    from agent.sync.lab_config import validate_dns
    from agent.sync.server_bundle import check_core_bundle

    # Validate the entire first-use bundle before consuming the installation grant.
    if not present(root/RECEIPT):
        server = LabServer(config["host"], config["port"], config["cafile"], config["pin"], cloud=config.get("cloud", False))
        scm._guard_public_bundle(server)
        check_core_bundle(server)
        validate_dns(config["dns_upstream"])
    existing = claim_first_start(root)
    scm.dispatch_lan_service(**config, require_existing=existing)


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        run(args.config)
    except Exception:
        print("Core Lab startup rejected. Preserve protected state.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
