"""Native entrypoint for an administrator-staged, consent-bound Windows Lab Core.

No registration, auto-start, user-selected executable or secret on the command
line. A first-start receipt prevents loss of the entire vault from becoming
permission to create a second identity. Preserve it on normal removal.
"""
import argparse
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
from shared.lab_address import private_ipv4
from shared.transport_policy import trusted_pins

CONFIG = "core.json"
RECEIPT = ".ogk-core-first-start"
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
            or value["version"] != 1 or not isinstance(value["service_name"], str)
            or not NAME.fullmatch(value["service_name"])):
        raise ValueError("explicit Core Lab configuration required")
    identity = (value["sid"], value["session"])
    require_lan_identity(True, identity)
    ipc.safe_sid(identity[0])
    host = private_ipv4(value["host"])
    port, dns_port = value["port"], value["dns_port"]
    if (type(port) is not int or not 1024 <= port <= 65535 or
            (dns_port is not None and (type(dns_port) is not int or not 1024 <= dns_port <= 65535))):
        raise ValueError("invalid Lab port")
    pin = tuple(value["pin"]) if type(value["pin"]) is list else value["pin"]
    if not isinstance(value["domains"], list):
        raise ValueError("explicit Lab domains required")
    return dict(state=root/"state", cafile=root/"public"/"ca.pem", host=host, port=port,
                pin=trusted_pins(pin), service_name=value["service_name"], identity=identity,
                domains=checked_domains(value["domains"]), dns_upstream=None if dns_port is None else
                ("127.0.0.1", dns_port), synthetic=True, provision_policy_key=True)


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
    from agent.sync.lab_server import LabServer
    from agent.sync.lab_config import validate_dns
    from agent.sync.server_bundle import check_core_bundle

    # Validate the entire first-use bundle before consuming the installation grant.
    if not present(root/RECEIPT):
        server = LabServer(config["host"], config["port"], config["cafile"], config["pin"])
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
