"""Create deterministic source-only Windows Agent handover ZIP; never install."""
import argparse
import hashlib
import json
import stat
import zipfile
from pathlib import Path

FIXED = (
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


def build(root,destination):
    root=Path(root).resolve(strict=True)
    destination=Path(destination).absolute()
    values=entries(root)
    manifest={"kind":"windows-agent-source-handover","installable":False,
              "files":[{"path":name,"sha256":hashlib.sha256(raw).hexdigest()}
                       for name,raw in sorted(values.items())]}
    with destination.open("xb") as stream:
        with zipfile.ZipFile(stream,"w") as archive:
            for name,raw in sorted(values.items()):
                write_entry(archive,name,raw)
            write_entry(archive,"MANIFEST.json",(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode())
    return manifest


def main():
    parser=argparse.ArgumentParser(description="Stage source bundle for Windows Agent review (not installer).")
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    manifest=build(Path(__file__).resolve().parents[1],args.output)
    print("Source-only bundle: "+str(len(manifest["files"]))+" files; no service registration.")


if __name__=="__main__":
    main()
