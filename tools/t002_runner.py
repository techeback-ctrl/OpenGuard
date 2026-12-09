"""T002 runner: verify public wheels and OSV before isolated smoke installs."""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import tempfile
import venv
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

# The hosted Python installation supplies pip; no package is bootstrapped
# from an unverified wheel just to parse wheel filenames.
from pip._vendor.packaging.tags import sys_tags
from pip._vendor.packaging.utils import canonicalize_name, parse_wheel_filename
from pip._vendor.packaging.version import Version

ROOT = Path(__file__).resolve().parents[1]
INDEX = "https://pypi.org"
OSV = "https://api.osv.dev/v1/querybatch"
PIP = ["-m", "pip", "--isolated", "--disable-pip-version-check", "--no-cache-dir",
       "--retries", "1", "--timeout", "30"]


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def fetch_json(url, payload=None, allow_missing=False):
    data = None if payload is None else json.dumps(payload).encode()
    request = Request(url, data=data, headers={"Accept": "application/json",
        "Content-Type": "application/json", "User-Agent": "OpenGuard-T002-lab"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=30) as response:
            raw = response.read(16 * 1024 * 1024 + 1)
    except HTTPError as exc:
        if allow_missing and exc.code == 404:
            return None
        raise
    if len(raw) > 16 * 1024 * 1024:
        raise ValueError("oversized registry or audit response")
    return json.loads(raw)


def verify_release(path, name, version, release):
    info = release["info"]
    if canonicalize_name(info["name"]) != name or Version(info["version"]) != Version(version):
        raise ValueError("registry identity mismatch")
    matches = [row for row in release["urls"] if row["filename"] == path.name]
    if len(matches) != 1:
        raise ValueError("wheel missing or ambiguous in release")
    row = matches[0]
    url = urlsplit(row["url"])
    if (row.get("yanked") is not False or row.get("packagetype") != "bdist_wheel"
            or url.scheme != "https" or url.netloc != "files.pythonhosted.org"
            or not url.path.endswith("/" + path.name) or url.query or url.fragment):
        raise ValueError("untrusted or yanked artifact")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if row["size"] != path.stat().st_size or row["digests"]["sha256"] != digest:
        raise ValueError("registry byte verification failed")
    return {"name": name, "version": version, "filename": path.name,
            "sha256": digest, "bytes": row["size"], "url": row["url"],
            "registry_hash": "MATCH", "yanked": False,
            "project_urls": info.get("project_urls"), "checked_utc": utc_now()}


def registry_records(folder, out, fetch=fetch_json):
    records, names = [], set()
    tags = frozenset(sys_tags())
    for path in sorted(folder.iterdir()):
        if path.is_symlink() or not path.is_file() or path.suffix != ".whl":
            raise ValueError("unexpected wheelhouse entry")
        name, version, _, wheel_tags = parse_wheel_filename(path.name)
        if name in names or not tags & wheel_tags:
            raise ValueError("duplicate or incompatible wheel")
        names.add(name)
        version = str(version)
        release_url = f"{INDEX}/pypi/{quote(name)}/{quote(version)}/json"
        row = verify_release(path, name, version, fetch(release_url))
        provenance_url = f"{INDEX}/integrity/{quote(name)}/{quote(version)}/{quote(path.name)}/provenance"
        provenance = fetch(provenance_url, allow_missing=True)
        if provenance is not None:
            if not isinstance(provenance, dict) or not provenance.get("attestation_bundles"):
                raise ValueError("invalid provenance response")
            save(out / (path.name + ".provenance.json"), provenance)
        row.update(registry=release_url, provenance=provenance_url,
                   attestation="PRESENT_UNVERIFIED" if provenance else "NOT_AVAILABLE")
        records.append(row)
        save(out / "registry.json", records)
    if not records:
        raise ValueError("empty wheelhouse")
    return records


def audit_results(records, response):
    results = response.get("results")
    if not isinstance(results, list) or len(results) != len(records):
        raise ValueError("incomplete OSV response")
    matches = []
    for row, result in zip(records, results):
        if not isinstance(result, dict) or result.get("next_page_token"):
            raise ValueError("incomplete or paginated OSV response")
        vulns = result.get("vulns", [])
        if not isinstance(vulns, list):
            raise ValueError("invalid OSV vulnerabilities")
        for vuln in vulns:
            if not isinstance(vuln, dict) or not isinstance(vuln.get("id"), str) or not vuln["id"]:
                raise ValueError("invalid OSV advisory")
            matches.append({"name": row["name"], "version": row["version"], "id": vuln["id"]})
    return matches


def audit(records, out, fetch=fetch_json):
    queries = [{"package": {"name": row["name"], "ecosystem": "PyPI"},
                "version": row["version"]} for row in records]
    response = fetch(OSV, {"queries": queries})
    save(out / "osv-raw.json", {"queries": queries, "response": response, "utc": utc_now()})
    matches = audit_results(records, response)
    save(out / "audit.json", {"feed": OSV, "queried": len(records), "matches": matches,
                              "status": "FAIL" if matches else "PASS_KNOWN_OSV_ONLY"})
    if matches:
        raise ValueError("OSV advisory match; installation blocked")


def lock_text(records, header):
    return header + "\n" + "".join(f'{r["name"]}=={r["version"]} --hash=sha256:{r["sha256"]}\n'
                                     for r in sorted(records, key=lambda r: r["name"]))


def command(args, log, expected=0):
    print("STEP", log.name, flush=True)
    result = subprocess.run([str(x) for x in args], cwd=ROOT, capture_output=True,
                            text=True, encoding="utf-8", errors="replace", timeout=360)
    log.write_text(result.stdout + "\n" + result.stderr + f"\nEXIT_CODE={result.returncode}\n", encoding="utf-8")
    print(f"RESULT {log.name} EXIT={result.returncode}", flush=True)
    if result.returncode != expected:
        raise ValueError("command failed: " + log.name)


def resolve(args, work, out, header):
    work.mkdir()
    out.mkdir()
    command([sys.executable, *PIP, "download", "--index-url", INDEX + "/simple",
             "--only-binary=:all:", "--dest", work, *args], out / "download.log")
    records = registry_records(work, out)
    audit(records, out)
    lock = out / "requirements.lock"
    lock.write_text(lock_text(records, header), encoding="utf-8")
    return lock


def clean_install(folder, lock, env, out):
    venv.create(env, with_pip=True)
    python = env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    command([python, *PIP, "install", "--no-index", "--only-binary=:all:",
             "--require-hashes", "--find-links", folder, "-r", lock], out / "install.log")
    command([python, *PIP, "check"], out / "pip-check.log")
    return python


def agent_smoke():
    from check_environment import PROFILES, probe_dependency, system_facts
    facts = system_facts()
    if facts["system"] != "Windows" or facts["bits"] != 64:
        raise ValueError("not Windows x64")
    checks = {name: probe_dependency(name, modules) for name, modules in PROFILES["agent"]}
    print(json.dumps({"facts": facts, "checks": checks,
                      "scope": "Windows hosted runner import only", "native_acceptance": "NOT RUN"}))
    return 0 if all(r["status"] == "PASS" for r in checks.values()) else 1


def run_lab(profile, out, work, receipt):
    if sys.platform != {"server": "linux", "agent": "win32"}[profile]:
        raise ValueError("wrong runner platform")
    minor = f"{sys.version_info.major}{sys.version_info.minor}"
    target = {"server": "linux-x86_64", "agent": "windows-amd64"}[profile]
    receipt["stage"] = "runtime_resolve_registry_osv"
    save(out / "receipt.json", receipt)
    args = ["-r", ROOT / "requirements" / (profile + ".in"), "-c", ROOT / "requirements/remediation-constraints.txt"]
    lock = resolve(args, work / "runtime-wheels", out / "runtime", f"# ogk-lock: {profile}-{target}-cp{minor}")
    receipt["stage"] = "tooling_resolve_registry_osv"
    save(out / "receipt.json", receipt)
    dev_lock = resolve(["pytest>=8,<10", "packaging>=25"], work / "tool-wheels", out / "tooling", "# isolated test tooling")
    tool_python = clean_install(work / "tool-wheels", dev_lock, work / "tool-venv", out / "tooling")
    receipt["stage"] = "lock_validation_regression"
    save(out / "receipt.json", receipt)
    command([tool_python, ROOT / "tools/check_dependency_lock.py", "--profile", profile,
             "--lock", lock, "--wheelhouse", work / "runtime-wheels"], out / "lock-check.log")
    command([tool_python, "-m", "pytest", "-q"], out / "regression.log")
    receipt["stage"] = "clean_runtime_install_smoke"
    save(out / "receipt.json", receipt)
    python = clean_install(work / "runtime-wheels", lock, work / "runtime-venv", out / "runtime")
    script = ROOT / "tools/check_environment.py" if profile == "server" else Path(__file__).resolve()
    smoke_args = ["--profile", "server"] if profile == "server" else ["--agent-smoke"]
    command([python, "-B", script, *smoke_args], out / "smoke.log")
    if profile == "agent":
        command([python, ROOT / "tools/check_environment.py", "--profile", "agent"],
                out / "native-gate.log", expected=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("server", "agent"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.profile or not args.output:
        parser.error("--profile and --output required")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    receipt = {"profile": args.profile, "python": platform.python_version(),
               "platform": platform.system(), "machine": platform.machine(),
               "utc": utc_now(), "status": "BLOCKED", "stage": "start",
               "publisher_attestation_verification": "NOT RUN", "native_acceptance": "NOT RUN"}
    try:
        with tempfile.TemporaryDirectory(prefix="ogk-t002-") as temp:
            run_lab(args.profile, out, Path(temp), receipt)
        receipt.update(status="PASS_REGISTRY_HASH_OSV_INSTALL_SMOKE_ONLY", stage="complete")
    except Exception as exc:
        receipt["error_type"] = type(exc).__name__
        print("BLOCKED", receipt["stage"], type(exc).__name__, flush=True)
    finally:
        save(out / "receipt.json", receipt)
        print("OGK_T002_RECEIPT", json.dumps(receipt), flush=True)
    return 0 if receipt["stage"] == "complete" else 1


if __name__ == "__main__":
    raise SystemExit(agent_smoke() if sys.argv[1:] == ["--agent-smoke"] else main())
