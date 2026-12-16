"""One explicit administrator installation sequence for the authorized Client Lab.

The trusted staging bootstrap (separate venv) calls this module from the
independently verified admin kit. Never execute an elevated path from UI.
Registration is the final operation; no consent, start or pairing is implied.
"""
import argparse
import io
import json
import re
import subprocess
from pathlib import Path
from zipfile import ZipFile

from agent.service import core_host, core_installer, ipc, scm
from agent.storage.acl import attributes
from agent.storage.keys import write_new
from agent.sync.lab_config import local_path
from agent.sync.lab_server import LabServer
from agent.sync.server_bundle import check_core_bundle
from tools import core_delivery, core_stage, runtime_bundle


def new_private_directory(path):
    """Create only below an already protected directory, never change an old ACL."""
    import win32file

    parent = core_host.protected_directory(path.parent)
    if core_host.present(path) or parent != path.parent:
        raise FileExistsError("fresh private Core directory required")
    sddl = "O:BAD:P(A;OICI;FA;;;BA)(A;OICI;FA;;;SY)"
    win32file.CreateDirectory(str(path), attributes(sddl))
    return core_host.protected_directory(path)


def read_bounded(path, limit):
    core_host.protected_file(path)
    with path.open("rb") as stream:
        raw = stream.read(limit+1)
    if not 0 < len(raw) <= limit:
        raise ValueError("invalid protected input size")
    return raw


def config_inputs(directory, root):
    directory = core_host.protected_directory(local_path(directory))
    raw = read_bounded(directory/core_host.CONFIG,4096)
    value = json.loads(raw,object_pairs_hook=core_host.unique_object)
    config = core_host.options(root,value)
    names = ["ca.pem","server.pem"]
    if isinstance(config["pin"],tuple):
        names.append("server-next.pem")
    public = core_host.protected_directory(directory/"public")
    material = {name:read_bounded(public/name,131072) for name in names}
    # Verify existing public bundle against explicit pins before making any
    # target directory. No automatic trust-store installation or download.
    server = LabServer(config["host"],config["port"],public/"ca.pem",config["pin"], cloud=config.get("cloud", False))
    scm._guard_public_bundle(server)
    check_core_bundle(server)
    return raw,material


def verified_inputs(delivery, receipt, revision):
    delivery = core_host.protected_directory(local_path(delivery))
    if not re.fullmatch(r"[a-f0-9]{64}",receipt):
        raise ValueError("independent checksum receipt digest required")
    raw = read_bounded(delivery/"SHA256SUMS",32768)
    if runtime_bundle.digest(raw)!=receipt:
        raise ValueError("checksum receipt mismatch")
    entries = {}
    for line in raw.decode("ascii").splitlines():
        digest,sep,name = line.partition("  ")
        if (not sep or not re.fullmatch(r"[a-f0-9]{64}",digest)
                or not re.fullmatch(r"[A-Za-z0-9_.-]+",name) or name in (".","..") or name in entries):
            raise ValueError("invalid checksum receipt")
        entries[name]=digest
    names = ("OpenGuard-Python-Runtime.zip","OpenGuard-Kids-Core-UI-Lab.zip")
    runtime,pair = (read_bounded(delivery/name,runtime_bundle.MAX_BYTES) for name in names)
    runtime_bundle.verify(runtime,entries[names[0]])
    core_delivery.verify_bytes(pair,entries[names[1]],revision)
    return runtime,delivery/names[1],entries[names[1]]


def extract_runtime(raw, root):
    target = new_private_directory(root/"python")
    with ZipFile(io.BytesIO(raw)) as archive:
        # verified_inputs has already authenticated names, sizes, hashes and metadata
        for entry in archive.infolist():
            path = target/entry.filename
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open("xb") as stream:
                stream.write(archive.read(entry))
    core_installer.verify_runtime_tree(root)
    python = target/"python.exe"
    core_stage.run([python,"-I","-B","-m","ensurepip","--upgrade"],root)
    core_installer.verify_runtime_tree(root)
    return python


def prepare(root, raw, config, public):
    new_private_directory(root)
    folder = new_private_directory(root/"public")
    for name,data in public.items():
        write_new(folder/name,data,ipc.ADMINISTRATORS)
    write_new(root/core_host.CONFIG,config,ipc.ADMINISTRATORS)
    return extract_runtime(raw,root)


def register(python, root):
    command = [str(python),"-I","-B","-m","agent.service.core_installer","install",
               "--config",str(root/core_host.CONFIG),"--authorized-lab"]
    subprocess.run(command,cwd=root,check=True,timeout=120,
                   stdin=subprocess.DEVNULL)


def sequence(root, runtime, pair, checksum, revision, config, public):
    """Registration is last; failure before it cannot create an SCM record."""
    python = prepare(root,runtime,config,public)
    core_stage.stage(root,pair,checksum,revision)
    register(python,root)
    return python


def install(root, delivery, receipt, revision, config_dir):
    core_installer.require_admin()
    root = local_path(root)
    core_host.protected_directory(root.parent)
    if core_host.present(root):
        raise FileExistsError("existing Core root cannot be overwritten")
    runtime,pair,checksum = verified_inputs(delivery,receipt,revision)
    config,public = config_inputs(config_dir,root)
    return sequence(root,runtime,pair,checksum,revision,config,public)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    for name in ("root","delivery","config-dir"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--receipt-sha256",required=True)
    parser.add_argument("--revision",required=True)
    parser.add_argument("--authorized-lab",action="store_true",required=True)
    args = parser.parse_args()
    try:
        install(args.root,args.delivery,args.receipt_sha256,args.revision,args.config_dir)
        print("Core staged and SCM registered for manual start. Pairing and acceptance remain separate.")
    except Exception:
        print("Core installation not confirmed. Preserve partial protected files; inspect SCM rollback.")
        return 2
    return 0


if __name__=="__main__":
    raise SystemExit(main())
