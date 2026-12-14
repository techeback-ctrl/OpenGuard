"""Revision-bound transfer of the Lab runtime between fresh CI workers.

The consumer receives expected digests from the producer's job outputs, not
from the downloaded directory alone. Neither worker may execute files from
the transfer before verification.
"""
import argparse
import json
import re
import stat
from pathlib import Path

from tools import runtime_bundle as runtime

ARCHIVE = "OpenGuard-Python-Runtime.zip"
RECEIPT = "RUNTIME-PROVENANCE.json"
MAX_RECEIPT = 4096


def directory(path):
    path = Path(path)
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or getattr(info,"st_file_attributes",0) & 0x400:
        raise ValueError("ordinary handoff directory required")
    return path


def read_file(path,limit):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink!=1
            or getattr(info,"st_file_attributes",0) & 0x400
            or not 0<info.st_size<=limit):
        raise ValueError("invalid handoff file")
    with path.open("rb") as stream:
        raw=stream.read(limit+1)
    if len(raw)!=info.st_size:
        raise ValueError("handoff file changed")
    return raw


def receipt_bytes(raw,revision,checksum):
    if not isinstance(revision,str) or not re.fullmatch(r"[a-f0-9]{40}",revision):
        raise ValueError("exact source revision required")
    runtime.verify(raw,checksum)
    value={"kind":"ogk-runtime-ci-handoff-v1","source_revision":revision,
           "runtime_sha256":checksum,"runtime_bytes":len(raw),"runtime":runtime.metadata()}
    return (json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode("ascii")


def write_new(path,data):
    with path.open("xb") as stream:
        stream.write(data)


def produce(folder,revision):
    folder=directory(folder)
    if (folder/RECEIPT).exists():
        raise FileExistsError("runtime receipt exists")
    if {path.name for path in folder.iterdir()}!={ARCHIVE}:
        raise ValueError("unexpected producer contents")
    raw=read_file(folder/ARCHIVE,runtime.MAX_BYTES)
    checksum=runtime.digest(raw)
    receipt=receipt_bytes(raw,revision,checksum)
    write_new(folder/RECEIPT,receipt)
    return {"runtime_sha256":checksum,"receipt_sha256":runtime.digest(receipt)}


def accept(source,destination,revision,receipt_sha,runtime_sha):
    source,destination=directory(source),directory(destination)
    if {path.name for path in source.iterdir()}!={ARCHIVE,RECEIPT}:
        raise ValueError("unexpected runtime transfer contents")
    for name in (ARCHIVE,RECEIPT):
        if (destination/name).exists() or (destination/name).is_symlink():
            raise FileExistsError("delivery file exists")
    raw=read_file(source/ARCHIVE,runtime.MAX_BYTES)
    receipt=read_file(source/RECEIPT,MAX_RECEIPT)
    if (not re.fullmatch(r"[a-f0-9]{64}",receipt_sha)
            or runtime.digest(receipt)!=receipt_sha):
        raise ValueError("runtime receipt SHA-256 mismatch")
    if receipt!=receipt_bytes(raw,revision,runtime_sha):
        raise ValueError("runtime receipt revision or metadata mismatch")
    write_new(destination/ARCHIVE,raw)
    write_new(destination/RECEIPT,receipt)
    print("Runtime handoff verified: exact revision, archive and receipt SHA-256")


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    parser.add_argument("mode",choices=("produce","accept"))
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--revision",required=True)
    parser.add_argument("--destination",type=Path)
    parser.add_argument("--receipt-sha")
    parser.add_argument("--runtime-sha")
    args=parser.parse_args()
    if args.mode=="produce":
        print(json.dumps(produce(args.source,args.revision),sort_keys=True))
    else:
        if not (args.destination and args.receipt_sha and args.runtime_sha):
            parser.error("accept requires destination and both producer digests")
        accept(args.source,args.destination,args.revision,args.receipt_sha,args.runtime_sha)


if __name__=="__main__":
    main()
