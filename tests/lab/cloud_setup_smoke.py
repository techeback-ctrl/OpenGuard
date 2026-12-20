"""Exercise an extracted candidate in a temporary directory, without installing or starting SCM."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from tools import runtime_bundle
from tools.cloud_setup.admin import unpack_wheels

PROVISION = """
import sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from tools.lab_setup import provision_runtime
provision_runtime(*map(Path,sys.argv[2:]))
"""

CORE = """
import sys
sys.path.insert(0,sys.argv[1])
from tools.integrated_core import install
import win32api,win32security,win32service,win32crypt,win32ts,ssl,psutil,dnslib,tkinter
from agent.service.core_installer import require_admin
from agent.sync.server_bundle import check_core_bundle
from agent.sync.lab_server import LabServer
import cloud_build
from pathlib import Path
check_core_bundle(LabServer(sys.argv[2],443,Path(sys.argv[1]).with_name("ca.pem"),cloud_build.PIN,cloud=True))
print("Core imports and public certificates verified",sys.version.split()[0])
"""

USER = """
import sys
from pathlib import Path
from zipfile import ZipFile
sys.path.insert(0,sys.argv[1])
import ogk_setup_core as ui
from ui_build import PAYLOAD_SHA
data=ui.read_kit(ZipFile(sys.argv[1]).read('payload.zip'),PAYLOAD_SHA)
layout=ui.runtime_layout(data,installing=True)
root=Path(sys.argv[2])
prep=ui.verified_runtime(root,layout)
ui.copy_sources(root,data,prep)
assert ui.inventory(root,prep)==prep
print('Standard UI layout and sources verified',len(prep))
"""


def run(root, args):
    from tools.cloud_setup.admin import HOST

    with tempfile.TemporaryDirectory(prefix="ogk fixture ") as tmp:
        work = Path(tmp).resolve()
        archive = root/"runtime.zip"
        verified = runtime_bundle.verify(archive.read_bytes(), args.runtime_sha256)
        with ZipFile(archive) as file:
            file.extractall(work/"python")
        pair = (root/"pair.zip").read_bytes()
        wheels, lock = unpack_wheels(pair, args.revision, args.pair_sha256, work)
        assert len(list(wheels.iterdir())) == 13
        base = work/"python/python.exe"
        venv = work/"venv"
        for python, code, inputs in (
            (base, PROVISION, [root/"core.pyz", venv, wheels, lock]),
            (venv/"Scripts/python.exe", CORE, [root/"core.pyz", HOST]),
            (base, USER, [root/"ui.pyz", venv]),
        ):
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PIP_CONFIG_FILE="NUL")
            subprocess.run([python, "-I", "-B", "-c", code, *inputs], cwd=work, env=env, check=True, timeout=240)
        installed = {p.relative_to(base.parent).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in base.parent.rglob("*") if p.is_file()}
        if installed != verified:
            raise ValueError(f"Shared base runtime changed during provisioning ({len(installed.keys() - verified.keys())} extra files)")
        print("Base runtime unchanged", len(verified))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    for name in ("revision", "runtime-sha256", "pair-sha256"):
        parser.add_argument("--"+name, required=True)
    options = parser.parse_args()
    run(options.root.resolve(), options)
