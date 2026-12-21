"""Create deterministic Agent source or offline Lab kits without installing them."""
import argparse
import io
import hashlib
import json
import re
import stat
import zipfile
from pathlib import Path

LAB_LOCK = "requirements/agent-lab-windows-amd64-cp313.lock"
FIXED = (
    LAB_LOCK,
    "agent/tray/art/clock.png",
    "agent/tray/art/calendar.png",
    "agent/tray/art/shield.png",
    "fixtures/domain_categories.csv",
    "docs/windows-agent-handover.md",
    "docs/evidence/t002-network-transport/agent/runtime/requirements.lock",
    "docs/evidence/t002-network-transport/agent/tooling/requirements.lock",
    "docs/evidence/dns-filtering/requirements.lock",
)


def safe_source(root,path):
    relative=path.relative_to(root)
    for candidate in (path,*path.parents):
        if candidate==root:
            break
        info=candidate.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info,"st_file_attributes",0)&0x400:
            raise ValueError("source links and reparse points forbidden")
    if not path.is_file() or path.stat().st_size>2_000_000:
        raise ValueError("invalid handover source")
    return relative.as_posix(),path.read_bytes()


def entries(root):
    paths=[root/name for name in FIXED]
    for part in ("agent","shared"):
        paths.extend((root/part).rglob("*.py"))
    return dict(safe_source(root,path) for path in sorted(paths)
                if "__pycache__" not in path.parts)


def write_entry(archive,name,raw):
    info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
    info.compress_type=zipfile.ZIP_DEFLATED
    info.external_attr=0o100644<<16
    archive.writestr(info,raw)


def offline_entries(root, wheelhouse, sources):
    from tools import check_dependency_lock as check
    from packaging.utils import parse_wheel_filename

    target = check.windows_agent_target()
    lock = root / LAB_LOCK
    report = check.evaluate("agent-lab", lock, wheelhouse, target)
    if report["status"] != "PASS":
        raise ValueError(report["issues"][0])
    pins = check.read_pins(lock, check.target_header("agent-lab", target))
    if lock.read_bytes() != sources[LAB_LOCK]:
        raise ValueError("lab_lock_changed")
    data = {k:v for k,v in sources.items() if not k.endswith(".lock") or k == LAB_LOCK}
    for path in sorted(wheelhouse.iterdir()):
        if (not re.fullmatch(r"[A-Za-z0-9_.+-]+\.whl", path.name) or path.is_symlink()
                or not path.is_file() or path.stat().st_size > 32_000_000):
            raise ValueError("unsafe_wheel")
        name, version, _, tags = parse_wheel_filename(path.name)
        raw = path.read_bytes()
        pin = pins.pop(name, None)
        if (pin is None or version != pin.version or not tags & target.tags
                or hashlib.sha256(raw).hexdigest() != pin.digest):
            raise ValueError("wheel_changed")
        data["wheels/" + path.name] = raw
    if pins:
        raise ValueError("wheel_missing")
    return data


def build(root,destination,*,wheelhouse=None):
    root=Path(root).resolve(strict=True)
    destination=Path(destination).absolute()
    values=entries(root)
    kind="windows-agent-source-handover"
    if wheelhouse is not None:
        values=offline_entries(root,Path(wheelhouse),values)
        kind="windows-agent-offline-lab"
    with destination.open("xb") as stream:
        return write_bundle(stream, values, kind)


def write_bundle(stream, values, kind):
    manifest={"kind":kind,"installable":False,
              "files":[{"path":name,"sha256":hashlib.sha256(raw).hexdigest()}
                       for name,raw in sorted(values.items())]}
    with zipfile.ZipFile(stream,"w") as archive:
        for name,raw in sorted(values.items()):
            write_entry(archive,name,raw)
        write_entry(archive,"MANIFEST.json",(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode())
    return manifest


def build_setup(root, destination, wheelhouse):
    from tools.lab_setup import read_kit

    root = Path(root).resolve(strict=True)
    data = offline_entries(root, Path(wheelhouse), entries(root))
    buffer = io.BytesIO()
    manifest = write_bundle(buffer, data, "windows-agent-offline-lab")
    payload = buffer.getvalue()
    expected = hashlib.sha256(payload).hexdigest()
    read_kit(payload, expected)
    main = f'from ogk_setup_ui import main\nraise SystemExit(main("{expected}"))\n'
    core = safe_source(root, root / "tools/lab_setup.py")[1]
    layout = safe_source(root, root / "tools/lab_setup_layout.py")[1]
    ui = safe_source(root, root / "tools/lab_setup_ui.py")[1]
    with Path(destination).open("xb") as stream, zipfile.ZipFile(stream,"w") as archive:
        write_entry(archive, "__main__.py", main.encode())
        write_entry(archive, "ogk_setup_core.py", core)
        write_entry(archive, "ogk_setup_layout.py", layout)
        write_entry(archive, "ogk_setup_ui.py", ui)
        write_entry(archive, "payload.zip", payload)
    return manifest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--wheelhouse",type=Path,help="Include the verified CPython 3.13 x64 Lab wheels")
    parser.add_argument("--ui-setup",action="store_true",help="Build the per-user Windows Lab UI setup .pyz")
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    if args.ui_setup:
        if args.wheelhouse is None or args.output.suffix != ".pyz":
            parser.error("--ui-setup requires --wheelhouse and a new .pyz path")
        build_setup(root,args.output,args.wheelhouse)
        print("Lab UI setup built. No service registration.")
        return
    manifest=build(root,args.output,wheelhouse=args.wheelhouse)
    print(manifest["kind"],len(manifest["files"]),"files, no service registration.")


if __name__=="__main__":
    main()
