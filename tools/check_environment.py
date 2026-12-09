"""T002 local, read-only dependency smoke checks; never starts OGK services."""
import argparse
import json
import platform
import struct
import subprocess
import sys
from importlib import metadata

SCOPE = "dependency smoke only; no product acceptance"
PROFILES = {
    "server": (("fastapi", ("fastapi",)), ("uvicorn", ("uvicorn",)),
               ("SQLAlchemy", ("sqlalchemy",))),
    "agent": (("psutil", ("psutil",)),
              ("pywin32", ("win32api", "win32service", "win32serviceutil", "win32pipe"))),
}
EXIT = {"PASS": 0, "FAIL": 1, "BLOCKED": 2}
IMPORT_SCRIPT = """
import importlib
import os
import sys

def guard(event, args):
    if event.startswith('socket.') or event in {
        'subprocess.Popen', 'os.system', 'os.exec', 'os.posix_spawn',
    }:
        raise RuntimeError('side effect denied during smoke check')
    if event == 'open' and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
        raise RuntimeError('write denied during smoke check')

sys.addaudithook(guard)
for module in sys.argv[1:]:
    importlib.import_module(module)
"""


def sqlite_smoke():
    try:
        import sqlite3
        connection = sqlite3.connect(":memory:")
        try:
            if connection.execute("SELECT 1").fetchone() == (1,):
                return sqlite3.sqlite_version
        finally:
            connection.close()
    except Exception:
        # Driver errors are not emitted into evidence (paths may be sensitive).
        return None
    return None


def tls12_available():
    try:
        import ssl
        return bool(ssl.HAS_TLSv1_2)
    except (ImportError, OSError):
        return False


def system_facts():
    win = sys.getwindowsversion() if sys.platform == "win32" else None
    return {"python": list(sys.version_info[:3]), "system": platform.system(),
            "machine": platform.machine(), "bits": struct.calcsize("P") * 8,
            "windows_major": getattr(win, "major", None),
            "windows_build": getattr(win, "build", None),
            "windows_product_type": getattr(win, "product_type", None),
            "sqlite": sqlite_smoke(), "tls12": tls12_available()}


def windows_target(facts):
    return (facts["system"] == "Windows" and facts["bits"] == 64
            and facts["machine"].lower() in {"amd64", "x86_64"}
            and facts["windows_major"] == 10 and facts["windows_product_type"] == 1
            and isinstance(facts["windows_build"], int)
            and facts["windows_build"] >= 10240)


def outcome(status, reason, version=None):
    return {"version": version, "status": status, "reason": reason}


def probe_dependency(name, modules):
    try:
        version = metadata.version(name)
    except metadata.PackageNotFoundError:
        return outcome("BLOCKED", "distribution_missing")
    except Exception:
        return outcome("FAIL", "metadata_failed")
    try:
        result = subprocess.run([sys.executable, "-I", "-B", "-c", IMPORT_SCRIPT, *modules],
                                capture_output=True, timeout=10, check=False)
    except subprocess.TimeoutExpired:
        return outcome("FAIL", "import_timeout", version)
    except OSError:
        return outcome("FAIL", "probe_launch_failed", version)
    if result.returncode:
        return outcome("FAIL", "import_failed", version)
    return outcome("PASS", "import_ok", version)


def capability(name, available, reason, version=None):
    return {"name": name, **outcome("PASS" if available else "BLOCKED",
                                   "available" if available else reason, version)}


def dependency_checks(profile, python_ok, agent_ok, probe):
    checks = []
    for name, modules in PROFILES[profile]:
        if not python_ok:
            item = outcome("BLOCKED", "python_3_11_required")
        elif name == "pywin32" and not agent_ok:
            item = outcome("BLOCKED", "windows_target_required")
        else:
            item = probe(name, modules)
        checks.append({"name": name, **item})
    return checks


def evaluate(profile, facts, probe):
    if profile not in PROFILES:
        raise ValueError("unsupported profile")
    python_ok = tuple(facts["python"]) >= (3, 11)
    agent_ok = windows_target(facts)
    checks = [capability("python", python_ok, "python_3_11_required",
                         ".".join(map(str, facts["python"]))),
              capability("sqlite", bool(facts["sqlite"]), "sqlite_unavailable", facts["sqlite"]),
              capability("tls12", facts["tls12"], "tls12_unavailable")]
    if profile == "agent":
        checks.append(capability("agent_platform", agent_ok, "windows_10_11_x64_required"))
    checks.extend(dependency_checks(profile, python_ok, agent_ok, probe))
    status = max((item["status"] for item in checks),
                 key={"PASS": 0, "BLOCKED": 1, "FAIL": 2}.get)
    return {"profile": profile, "scope": SCOPE, "facts": facts, "checks": checks,
            "status": status, "native_acceptance": "NOT RUN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=PROFILES, required=True)
    args = parser.parse_args()
    report = evaluate(args.profile, system_facts(), probe_dependency)
    print(json.dumps(report, indent=2))
    return EXIT[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
