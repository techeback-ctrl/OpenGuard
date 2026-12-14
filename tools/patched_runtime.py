"""Qualification-only Windows CPython 3.13.18 candidate; never install a service."""
import argparse
import hashlib
import json
import re
import shutil
import stat
import subprocess
import sys
import tarfile
from pathlib import Path

VERSION = (3, 13, 18)
TAG = "20261211"
REPOSITORY = "astral-sh/python-build-standalone"
ASSET = "cpython-3.13.18+20261211-x86_64-pc-windows-msvc-install_only.tar.gz"
URL = f"https://github.com/{REPOSITORY}/releases/download/{TAG}/{ASSET}"
SHA256 = "b2beeb6595d743546592a04c476f80b0f840073c04f281993b07499f7c80fa9e"
MAX_ARCHIVE = 100 * 1024 * 1024
MAX_EXPANDED = 512 * 1024 * 1024
MAX_MEMBERS = 35000
REQUIRED = {"python.exe", "python313.dll", "Lib/os.py", "Lib/venv/__init__.py",
            "Lib/ensurepip/__init__.py", "Lib/tkinter/__init__.py"}
PART = re.compile(r"[A-Za-z0-9_.+ -]+")
RESERVED = re.compile(r"(con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\..*)?",re.I)
PROBE = """
import ensurepip, json, pathlib, platform, pyexpat, sqlite3, ssl, sys, sysconfig, tkinter, venv
root = pathlib.Path(sys.executable).resolve().parent
assert sys.platform == 'win32' and sys.version_info[:3] == (3,13,18)
assert sys.implementation.name == 'cpython' and sys.maxsize > 2**32
assert platform.machine().lower() in ('amd64','x86_64')
assert sys.flags.isolated and not sysconfig.get_config_var('Py_GIL_DISABLED')
assert pathlib.Path(sys.prefix).resolve() == pathlib.Path(sys.base_prefix).resolve() == root
assert all(pathlib.Path(p).is_absolute() and pathlib.Path(p).resolve().is_relative_to(root) for p in sys.path)
assert pyexpat.version_info >= (2,9,0) and ssl.HAS_TLSv1_2
assert sqlite3.sqlite_version_info >= (3,37) and ensurepip.version()
window = tkinter.Tk()
try:
    window.withdraw()
    patchlevel = window.tk.call('info','patchlevel')
finally:
    window.destroy()
print(json.dumps({'python': platform.python_version(), 'openssl': ssl.OPENSSL_VERSION,
                  'expat': pyexpat.EXPAT_VERSION, 'sqlite': sqlite3.sqlite_version,
                  'tcl_tk': patchlevel, 'ensurepip': ensurepip.version()},sort_keys=True))
"""


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def member_name(item):
    name=item.name.rstrip("/") if item.isdir() else item.name
    parts=name.split("/")
    if (parts[0]!="python" or any(not PART.fullmatch(p) or p in (".","..")
            or p.endswith(("."," ")) or RESERVED.fullmatch(p) for p in parts)):
        raise ValueError("invalid Windows archive path")
    if len(parts)==1 and not item.isdir():
        raise ValueError("runtime root must be directory")
    if not (item.isdir() or item.isfile()) or item.issparse():
        raise ValueError("nonregular archive member")
    if item.size<0 or (item.isdir() and item.size!=0):
        raise ValueError("invalid archive size")
    return "/".join(parts[1:])


def inventory(archive,required):
    entries={}
    spelling={}
    kinds={}
    total=0
    for index,item in enumerate(archive):
        name=member_name(item)
        key=name.casefold()
        total+=item.size
        if index>=MAX_MEMBERS or total>MAX_EXPANDED or key in entries:
            raise ValueError("archive size or collision")
        entries[key]=(name,item)
        parts=name.split("/")
        for n in range(1,len(parts)+1):
            parent="/".join(parts[:n])
            fold=parent.casefold()
            kind="file" if n==len(parts) and item.isfile() else "directory"
            if spelling.setdefault(fold,parent)!=parent or kinds.setdefault(fold,kind)!=kind:
                raise ValueError("archive path collision")
    names={name for name,item in entries.values() if item.isfile()}
    if not required<=names:
        raise ValueError("required runtime files missing")
    return list(entries.values())


def extract(path,destination,expected=SHA256,*,required=REQUIRED):
    path,destination=Path(path),Path(destination)
    info=path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_size>MAX_ARCHIVE
            or getattr(info,"st_file_attributes",0)&0x400):
        raise ValueError("invalid runtime archive")
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("candidate destination exists")
    with path.open("rb") as source:
        if hashlib.file_digest(source,"sha256").hexdigest()!=expected:
            raise ValueError("candidate digest mismatch")
        source.seek(0)
        with tarfile.open(fileobj=source,mode="r:gz") as archive:
            entries=inventory(archive,required)
            destination.mkdir()
            for name,item in entries:
                target=destination/name
                if item.isdir():
                    target.mkdir(parents=True,exist_ok=True)
                else:
                    target.parent.mkdir(parents=True,exist_ok=True)
                    with archive.extractfile(item) as src,target.open("xb") as dst:
                        shutil.copyfileobj(src,dst,1024*1024)
    return destination


def qualify(archive,destination,revision,receipt):
    if not re.fullmatch(r"[a-f0-9]{40}",revision):
        raise ValueError("explicit source revision required")
    if sys.platform!="win32":
        raise ValueError("Windows qualification runner required")
    root=extract(archive,destination)
    result=subprocess.run([str(root/"python.exe"),"-I","-B","-c",PROBE],
                          cwd=root,check=True,capture_output=True,text=True,timeout=60)
    probe=json.loads(result.stdout)
    value={"kind":"ogk-runtime-qualification-candidate","source_revision":revision,
           "upstream_repository":REPOSITORY,"upstream_release":TAG,"asset":ASSET,
           "archive_sha256":SHA256,"probe":probe,"installer_integrated":False,
           "client_acceptance":False,"production_release_allowed":False}
    with Path(receipt).open("x",encoding="utf-8") as stream:
        json.dump(value,stream,sort_keys=True,indent=2)
    print("Patched CPython 3.13.18 native probe PASS; integrated EXE and Client acceptance remain OPEN")


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    parser.add_argument("--archive",required=True,type=Path)
    parser.add_argument("--destination",required=True,type=Path)
    parser.add_argument("--revision",required=True)
    parser.add_argument("--receipt",required=True,type=Path)
    args=parser.parse_args()
    qualify(args.archive,args.destination,args.revision,args.receipt)


if __name__=="__main__":
    main()
