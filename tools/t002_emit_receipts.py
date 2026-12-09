"""Bounded console fallback for public dependency evidence; no pip raw logs."""
import base64
import hashlib
import json
import sys
from pathlib import Path

MAX_FILE = 512 * 1024
MAX_TOTAL = 4 * 1024 * 1024
ROOT_NAMES = {"receipt.json", "lock-check.log", "regression.log", "smoke.log", "native-gate.log"}
GROUP_NAMES = {"registry.json", "audit.json", "osv-raw.json", "requirements.lock", "pip-check.log"}


def allowed(relative):
    parts = relative.parts
    if len(parts) == 1:
        return parts[0] in ROOT_NAMES
    return (len(parts) == 2 and parts[0] in {"runtime", "tooling"}
            and (parts[1] in GROUP_NAMES or parts[1].endswith(".whl.provenance.json")))


def select(root):
    if not root.is_dir() or root.is_symlink():
        raise ValueError("evidence directory missing")
    paths = []
    for path in sorted(root.rglob("*")):
        if not allowed(path.relative_to(root)):
            continue
        if path.is_symlink() or not path.is_file() or path.resolve().parent != path.parent.resolve():
            raise ValueError("unexpected evidence entry")
        paths.append(path)
    return paths


def frames(root, path):
    relative = path.relative_to(root).as_posix()
    if path.is_symlink() or not path.is_file() or not 0 < path.stat().st_size <= MAX_FILE:
        raise ValueError("invalid evidence size or path")
    raw = path.read_bytes()
    if not 0 < len(raw) <= MAX_FILE:
        raise ValueError("invalid evidence size")
    encoded = base64.b64encode(raw).decode("ascii")
    chunks = [encoded[i:i + 3000] for i in range(0, len(encoded), 3000)]
    return [{"kind": "meta", "path": relative, "size": len(raw),
             "sha256": hashlib.sha256(raw).hexdigest(), "chunks": len(chunks)},
            *[{"kind": "chunk", "path": relative, "seq": i, "data": value}
              for i, value in enumerate(chunks)]]


def main():
    root = Path(sys.argv[1]).resolve()
    paths = select(root)
    if not paths or sum(p.stat().st_size for p in paths) > MAX_TOTAL:
        raise ValueError("missing or oversized evidence set")
    for path in paths:
        for frame in frames(root, path):
            print("OGK_EVIDENCE_V1 " + json.dumps(frame, separators=(",", ":")), flush=True)
    print("OGK_EVIDENCE_COMPLETE " + str(len(paths)), flush=True)


if __name__ == "__main__":
    main()
