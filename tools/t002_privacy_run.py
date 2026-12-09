"""Use the exact previously verified Linux locks in disposable environments."""
import json
import sys
import tempfile
from pathlib import Path

from t002_runner import PIP, ROOT, INDEX, command, registry_records, audit, clean_install

RUN = ROOT / "docs/evidence/t002-runner/run-48273938657/server"


def acquire(group, work):
    folder, out = work / (group + "-wheels"), work / (group + "-evidence")
    folder.mkdir()
    out.mkdir()
    lock = RUN / group / "requirements.lock"
    command([sys.executable, *PIP, "download", "--index-url", INDEX + "/simple",
             "--only-binary=:all:", "--require-hashes", "--dest", folder, "-r", lock], out / "download.log")
    rows = registry_records(folder, out)
    old = json.loads((RUN / group / "registry.json").read_text())
    identities = lambda rs: {(r["filename"], r["sha256"]) for r in rs}
    if identities(rows) != identities(old) or len(rows) != len(old):
        raise ValueError("candidate wheel set changed")
    audit(rows, out)
    print("OGK_PRIVACY_LOCK " + json.dumps({"group": group, "count": len(rows),
          "exact_prior_artifacts": True, "audit": json.loads((out / "audit.json").read_text())}), flush=True)
    return folder, lock, out


def main():
    with tempfile.TemporaryDirectory(prefix="ogk-private-lab-") as temp:
        work = Path(temp)
        folder, lock, out = acquire("tooling", work)
        tools = clean_install(folder, lock, work / "tool-env", out)
        folder, lock, out = acquire("runtime", work)
        command([tools, ROOT / "tools/check_dependency_lock.py", "--profile", "server",
                 "--lock", lock, "--wheelhouse", folder], out / "lock-check.log")
        command([tools, "-m", "pytest", "-q"], out / "regression.log")
        print("OGK_PRIVACY_REGRESSION " + json.dumps((out / "regression.log").read_text()), flush=True)
        python = clean_install(folder, lock, work / "runtime-env", out)
        command([python, ROOT / "tools/t002_privacy_canary.py"], out / "canary.log")
        print((out / "canary.log").read_text(), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
