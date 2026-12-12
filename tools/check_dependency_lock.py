"""Read-only T002 wheel-lock integrity and dependency closure validation."""
import argparse
import hashlib
import json
import re
import struct
import sys
from dataclasses import dataclass
from email.parser import BytesParser
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from packaging.markers import default_environment
from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.tags import compatible_tags, cpython_tags, sys_tags
from packaging.utils import canonicalize_name, parse_wheel_filename
from packaging.version import Version

ROOTS = {"server": {"fastapi", "uvicorn", "sqlalchemy"},
         "agent": {"psutil", "pywin32"},
         "agent-lab": {"psutil", "pywin32", "websockets", "dnslib", "cryptography",
                       "pydantic", "tzdata"}}
PLATFORMS = {"server": "linux-x86_64", "agent": "windows-amd64", "agent-lab": "windows-amd64"}
LINE = re.compile(r"([A-Za-z0-9][A-Za-z0-9_.-]*)==([A-Za-z0-9.!+_-]+) --hash=sha256:([a-f0-9]{64})")
EXIT = {"PASS": 0, "FAIL": 1, "BLOCKED": 2}
SCOPE = "wheel integrity and metadata closure only; no product acceptance"
ADVISORIES = Path(__file__).resolve().parents[1] / "requirements/known-advisories.json"


@dataclass(frozen=True)
class Target:
    platform: str
    python: str
    tags: frozenset
    env: dict


@dataclass(frozen=True)
class Pin:
    version: Version
    digest: str


class InvalidLock(ValueError):
    """Sanitized lock error without untrusted contents or filesystem paths."""


class MissingInput(ValueError):
    """Prerequisite unavailable, not an integrity failure."""


def host_target():
    env = default_environment()
    machine = env["platform_machine"].lower()
    platform = "unsupported"
    if struct.calcsize("P") == 8 and machine in {"x86_64", "amd64"}:
        platform = {"linux": "linux-x86_64", "win32": "windows-amd64"}.get(sys.platform, platform)
    return Target(platform, env["python_version"], frozenset(sys_tags()), env)


def windows_agent_target():
    """Static metadata target from the 428135d runner, not a native execution."""
    platforms = ["win_amd64"]
    tags = set(cpython_tags((3, 13), abis=["cp313"], platforms=platforms))
    tags.update(compatible_tags((3, 13), interpreter="cp313", platforms=platforms))
    env = {"implementation_name": "cpython", "implementation_version": "3.13.17",
           "os_name": "nt", "platform_machine": "AMD64", "platform_system": "Windows",
           "platform_release": "2022Server", "platform_version": "10.0.20348",
           "platform_python_implementation": "CPython", "python_version": "3.13",
           "python_full_version": "3.13.17", "sys_platform": "win32"}
    return Target("windows-amd64", "3.13", frozenset(tags), env)


def target_header(profile, target):
    if (profile not in ROOTS or target.platform != PLATFORMS[profile]
            or target.env.get("implementation_name") != "cpython"
            or Version(target.python) < Version("3.11")):
        raise MissingInput("target_platform_or_python_unavailable")
    return f"# ogk-lock: {profile}-{target.platform}-cp{target.python.replace('.', '')}"


def read_pins(lock, header):
    if not lock.exists():
        raise MissingInput("lock_missing")
    if not lock.is_file() or lock.is_symlink() or lock.stat().st_size > 262144:
        raise InvalidLock("invalid_lock_file")
    lines = lock.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != header:
        raise MissingInput("lock_target_not_matched")
    pins = {}
    for line in lines[1:]:
        if not line.strip() or line.startswith("#"):
            continue
        match = LINE.fullmatch(line)
        if not match:
            raise InvalidLock("invalid_pin_or_unresolved_marker")
        raw_name, version, digest = match.groups()
        name = canonicalize_name(raw_name, validate=True)
        if name in pins:
            raise InvalidLock("duplicate_pin")
        pins[name] = Pin(Version(version), digest)
    return pins


def selected_roots(profile, transport):
    return ROOTS[profile] | ({"websockets"} if transport else set())


def check_roots(profile, pins, transport=False):
    if not selected_roots(profile, transport) <= pins.keys():
        raise InvalidLock("required_root_missing")
    if profile == "server" and "pywin32" in pins:
        raise InvalidLock("windows_dependency_in_server_lock")


def known_advisory_matches(pins):
    """Reject reviewed affected ranges; this is not a fresh or exhaustive audit."""
    if not ADVISORIES.exists():
        raise MissingInput("advisory_snapshot_missing")
    if (not ADVISORIES.is_file() or ADVISORIES.is_symlink()
            or ADVISORIES.stat().st_size > 262144):
        raise InvalidLock("advisory_snapshot_invalid")
    data = json.loads(ADVISORIES.read_text(encoding="utf-8"))
    entries = data.get("entries") if isinstance(data, dict) else None
    if not isinstance(entries, list) or not entries:
        raise InvalidLock("advisory_snapshot_invalid")
    matches, seen = [], set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise InvalidLock("advisory_snapshot_invalid")
        ident, package, affected = (entry.get(k) for k in ("id", "package", "affected"))
        if (not all(isinstance(x, str) and x for x in (ident, package, affected))
                or not re.fullmatch(r"GHSA-[a-z0-9]{4}-[a-z0-9]{4}-[a-z0-9]{4}", ident)
                or ident in seen):
            raise InvalidLock("advisory_snapshot_invalid")
        seen.add(ident)
        name = canonicalize_name(package, validate=True)
        spec = SpecifierSet(affected)
        if name in pins and spec.contains(pins[name].version, prereleases=True):
            matches.append("known_advisory:" + ident)
    return sorted(matches)


def wheel_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def index_wheels(folder, pins, target):
    if not folder.exists():
        raise MissingInput("wheelhouse_missing")
    if not folder.is_dir() or folder.is_symlink():
        raise InvalidLock("invalid_wheelhouse")
    wheels = {}
    for path in sorted(folder.iterdir()):
        if path.is_symlink() or not path.is_file() or path.suffix != ".whl":
            raise InvalidLock("unexpected_wheelhouse_entry")
        name, version, _, tags = parse_wheel_filename(path.name)
        if name not in pins or name in wheels:
            raise InvalidLock("unexpected_or_duplicate_wheel")
        if version != pins[name].version or not tags & target.tags:
            raise InvalidLock("wheel_version_or_platform_mismatch")
        if wheel_digest(path) != pins[name].digest:
            raise InvalidLock("wheel_hash_mismatch")
        wheels[name] = path
    if pins.keys() != wheels.keys():
        raise MissingInput("locked_wheel_missing")
    return wheels


def read_metadata(path):
    with ZipFile(path) as wheel:
        entries = [item for item in wheel.infolist()
                   if item.filename.count("/") == 1
                   and item.filename.endswith(".dist-info/METADATA")]
        if len(entries) != 1 or entries[0].file_size > 1048576:
            raise InvalidLock("wheel_metadata_invalid")
        return BytesParser().parsebytes(wheel.read(entries[0]))


def wheel_requirements(name, pin, path, target):
    meta = read_metadata(path)
    names = meta.get_all("Name", [])
    versions = meta.get_all("Version", [])
    python_specs = meta.get_all("Requires-Python", [])
    if (len(names) != 1 or len(versions) != 1 or len(python_specs) > 1
            or canonicalize_name(names[0], validate=True) != name
            or Version(versions[0]) != pin.version):
        raise InvalidLock("wheel_metadata_identity_mismatch")
    if python_specs and not SpecifierSet(python_specs[0]).contains(target.env["python_full_version"]):
        raise InvalidLock("wheel_requires_python_mismatch")
    return [Requirement(req) for req in meta.get_all("Requires-Dist", [])]


def active_requirement(req, extras, target):
    return not req.marker or any(req.marker.evaluate({**target.env, "extra": extra})
                                 for extra in {"", *extras})


def validate_closure(profile, pins, requirements, target, transport=False):
    queue = [(name, frozenset()) for name in sorted(selected_roots(profile, transport))]
    seen, reached = set(), set()
    while queue:
        name, extras = queue.pop()
        if (name, extras) in seen:
            continue
        seen.add((name, extras))
        reached.add(name)
        for req in requirements[name]:
            if not active_requirement(req, extras, target):
                continue
            child = canonicalize_name(req.name)
            if req.url:
                raise InvalidLock("direct_url_dependency")
            if child not in pins:
                raise InvalidLock("transitive_pin_missing")
            if not req.specifier.contains(pins[child].version, prereleases=True):
                raise InvalidLock("transitive_version_mismatch")
            queue.append((child, frozenset(req.extras)))
    if reached != pins.keys():
        raise InvalidLock("unreachable_pin")


def report(profile, status, issues, count=0):
    return {"profile": profile, "scope": SCOPE, "status": status, "issues": issues,
            "verified_wheels": count, "provenance": "NOT RUN", "vulnerability_audit": "NOT RUN",
            "installation": "NOT RUN", "native_acceptance": "NOT RUN"}


def evaluate(profile, lock, wheelhouse, target, transport=False):
    try:
        header = target_header(profile, target)
        pins = read_pins(lock, header)
        check_roots(profile, pins, transport)
        matches = known_advisory_matches(pins)
        if matches:
            return report(profile, "FAIL", matches)
        wheels = index_wheels(wheelhouse, pins, target)
        requirements = {name: wheel_requirements(name, pins[name], path, target)
                        for name, path in wheels.items()}
        validate_closure(profile, pins, requirements, target, transport)
    except MissingInput as exc:
        return report(profile, "BLOCKED", [str(exc)])
    except InvalidLock as exc:
        return report(profile, "FAIL", [str(exc)])
    except (OSError, ValueError, BadZipFile, RuntimeError, KeyError):
        return report(profile, "FAIL", ["input_or_metadata_invalid"])
    return report(profile, "PASS", [], len(wheels))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=ROOTS, required=True)
    parser.add_argument("--lock", type=Path, required=True)
    parser.add_argument("--wheelhouse", type=Path, required=True)
    parser.add_argument("--transport", action="store_true", help="Require WebSocket transport root")
    parser.add_argument("--windows-cp313", action="store_true",
                        help="Inspect Windows x64 Lab wheel metadata without running it")
    args = parser.parse_args()
    if args.windows_cp313 and args.profile != "agent-lab":
        parser.error("--windows-cp313 requires the agent-lab profile")
    target = windows_agent_target() if args.windows_cp313 else host_target()
    result = evaluate(args.profile, args.lock, args.wheelhouse, target, args.transport)
    if args.windows_cp313:
        result["metadata_target"] = "Windows AMD64 CPython 3.13.17, cross-check only"
    print(json.dumps(result, indent=2))
    return EXIT[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
