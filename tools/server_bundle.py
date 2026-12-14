"""Build a deterministic Windows Server Lab archive from existing locked candidates."""
import argparse
import re
from pathlib import Path
from zipfile import ZipFile

from packaging.tags import sys_tags
from packaging.utils import canonicalize_name, parse_wheel_filename
from packaging.version import Version
from tools.check_dependency_lock import windows_agent_target
from tools.agent_bundle import safe_source, write_entry
from tools.server_setup import LOCK, digest, manifest, verify
import json

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT/"docs/evidence"
FIXED_LOCKS = (EVIDENCE/"parent-authentication/requirements.lock",
               EVIDENCE/"dns-filtering/requirements.lock")
TOOLING = EVIDENCE/"t002-network-transport/agent/tooling/requirements.lock"
PIN = re.compile(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+-]+)((?: --hash=sha256:[a-f0-9]{64})+)")


def pins_from(lines):
    pins = {}
    for line in lines:
        if not line or line.startswith("#"):
            continue
        match = PIN.fullmatch(line)
        if not match:
            raise ValueError("exact wheel hash lock required")
        name = canonicalize_name(match[1])
        if name in pins:
            raise ValueError("duplicate wheel pin")
        pins[name] = (Version(match[2]), frozenset(re.findall(r"[a-f0-9]{64}", match[3])))
    return pins


def server_lock(generated, output):
    lines = [line for line in Path(generated).read_text(encoding="utf-8").splitlines()
             if line and not line.startswith(("#", "psutil==", "pywin32=="))]
    for path in FIXED_LOCKS:
        lines.extend(line for line in path.read_text(encoding="utf-8").splitlines()
                     if line and not line.startswith("#"))
    lines.extend(line for line in TOOLING.read_text(encoding="utf-8").splitlines()
                 if line.startswith("colorama=="))
    pins_from(lines)
    with Path(output).open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("# Windows amd64 CPython 3.13 - inherited Lab candidates\n" +
                     "\n".join(sorted(lines)) + "\n")


def source_files(root):
    paths = [* (root/"server").rglob("*.py"), * (root/"shared").rglob("*.py")]
    for suffix in ("html", "js", "css"):
        paths.extend((root/"server").rglob("*."+suffix))
    paths.extend(root/name for name in ("fixtures/__init__.py", "fixtures/domain_categories.csv",
                                        "tools/provision_parent.py", "tools/lab_tls.py"))
    result = {"app/"+name: raw for name, raw in (safe_source(root, path) for path in paths)
              if "__pycache__" not in name}
    result["app/tools/__init__.py"] = b""
    result["README-SERVER.md"] = safe_source(root, root/"docs/release/server-setup.md")[1]
    return result


def wheels(folder, lock, *, diagnostic=False):
    """Validate the artifact target, not the possibly different build host."""
    pins = pins_from(lock.decode("utf-8").splitlines())
    allowed = windows_agent_target().tags
    host = set(sys_tags()) if diagnostic else set()
    data = {}
    for path in sorted(Path(folder).iterdir()):
        if (path.is_symlink() or not path.is_file()
                or not re.fullmatch(r"[A-Za-z0-9_.+-]+\.whl", path.name)
                or path.stat().st_size > 32_000_000):
            raise ValueError("unexpected wheelhouse entry")
        name, version, _, tags = parse_wheel_filename(path.name)
        raw = path.read_bytes()
        expected = pins.get(name)
        reason = wheel_mismatch(version, tags, raw, expected, allowed)
        if reason:
            raise ValueError(f"Server wheel rejected: {path.name} ({reason})")
        if diagnostic:
            print(f"Server wheel verified: {path.name} sha256={digest(raw)} "
                  f"host_tag_match={bool(tags & host)} target_tag_match=True")
        pins.pop(name)
        data["wheels/"+path.name] = raw
    if pins:
        raise ValueError("missing locked wheels: "+", ".join(sorted(pins)))
    return data


def wheel_mismatch(version, tags, raw, expected, allowed):
    if expected is None:
        return "unlocked_or_duplicate"
    if version != expected[0]:
        return "version"
    if not tags & allowed:
        return "platform"
    if digest(raw) not in expected[1]:
        return "sha256"
    return None


def build(root, lock, wheelhouse, revision, output):
    root = Path(root).resolve(strict=True)
    locked = Path(lock).read_bytes()
    data = {**source_files(root), **wheels(wheelhouse, locked), LOCK: locked}
    receipt = manifest(data, revision)
    with Path(output).open("xb") as stream, ZipFile(stream, "w") as archive:
        for name, raw in sorted(data.items()):
            write_entry(archive, name, raw)
        write_entry(archive, "MANIFEST.json", json.dumps(receipt, sort_keys=True).encode())
    checksum = digest(Path(output).read_bytes())
    verify(output, checksum, revision)
    return checksum


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--lock-from", type=Path)
    parser.add_argument("--check-wheelhouse", action="store_true")
    parser.add_argument("--lock", required=True, type=Path)
    parser.add_argument("--wheelhouse", type=Path)
    parser.add_argument("--revision")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.lock_from:
        server_lock(args.lock_from, args.lock)
    elif args.check_wheelhouse:
        if not args.wheelhouse:
            parser.error("wheelhouse required")
        data = wheels(args.wheelhouse, args.lock.read_bytes(), diagnostic=True)
        print(f"Verified {len(data)} exact locked Windows CPython 3.13 AMD64 wheels")
    else:
        if not (args.wheelhouse and args.revision and args.output):
            parser.error("build requires wheelhouse, revision and output")
        print(build(ROOT, args.lock, args.wheelhouse, args.revision, args.output))


if __name__ == "__main__":
    main()
