"""Offline evidence probe: active installed dependency metadata, not a lockfile."""
import json
import sys
from importlib import metadata

from packaging.markers import default_environment
from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name

ROOTS = ("fastapi", "uvicorn", "SQLAlchemy", "psutil", "pytest", "setuptools")


def active(req, extras, env):
    return not req.marker or any(req.marker.evaluate({**env, "extra": extra})
                                 for extra in {"", *extras})


def inspect_distribution(name, extras, env):
    dist = metadata.distribution(name)
    version = dist.version
    python_spec = dist.metadata.get("Requires-Python")
    python_ok = not python_spec or SpecifierSet(python_spec).contains(env["python_full_version"])
    requirements = [Requirement(line) for line in (dist.requires or [])]
    deps = [req for req in requirements if active(req, extras, env)]
    return {"name": canonicalize_name(name), "version": version,
            "requires_python": python_spec, "python_ok": python_ok}, deps


def walk_closure(roots):
    env = default_environment()
    queue = [(name, frozenset()) for name in roots]
    seen, records, edges, errors = set(), {}, set(), []
    while queue:
        name, extras = queue.pop(0)
        key = (canonicalize_name(name), extras)
        if key in seen:
            continue
        seen.add(key)
        try:
            record, deps = inspect_distribution(name, extras, env)
        except metadata.PackageNotFoundError:
            errors.append(f"missing:{key[0]}")
            continue
        records[key[0]] = record
        if not record["python_ok"]:
            errors.append(f"requires_python:{key[0]}")
        for req in deps:
            edges.add((key[0], str(req)))
            try:
                version = metadata.version(req.name)
                if req.url or not req.specifier.contains(version, prereleases=True):
                    errors.append(f"unverified_requirement:{key[0]}:{canonicalize_name(req.name)}")
            except metadata.PackageNotFoundError:
                errors.append(f"missing:{canonicalize_name(req.name)}")
            queue.append((req.name, frozenset(req.extras)))
    return {"scope": "installed metadata closure, no root extras, no provenance or CVE claim",
            "roots": roots, "python": env["python_full_version"],
            "distributions": [records[k] for k in sorted(records)],
            "active_requirements": [{"parent": p, "requirement": r} for p, r in sorted(edges)],
            "errors": sorted(set(errors)), "status": "FAIL" if errors else "PASS"}


if __name__ == "__main__":
    result = walk_closure(ROOTS)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["status"] == "PASS" else 1)
