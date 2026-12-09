"""Reacquire exact prior locks plus the reviewed universal wheel; lab only."""
import argparse
import json
import sys
from pathlib import Path
from urllib.request import Request, build_opener

from t002_runner import (PIP, ROOT, INDEX, NoRedirect, command, fetch_json,
                         registry_records, audit, clean_install)

RUN = ROOT / "docs/evidence/t002-runner/run-48273938657"
WHEEL = "websockets-17.4-py3-none-any.whl"
DIGEST = "c6bd2c9781915592b209160d0f017d4c7c82ad53075e6b0c24d2a89299e7f9e9"


def add_transport(folder):
    from t002_provenance import validate_record, check_bytes
    release = fetch_json(INDEX + "/pypi/websockets/17.4/json")
    row = next(r for r in release["urls"] if r["filename"] == WHEEL)
    record = {"filename": WHEEL, "sha256": DIGEST, "bytes": row["size"],
              "url": row["url"], "yanked": row["yanked"], "registry_hash": "MATCH"}
    if row["digests"]["sha256"] != DIGEST:
        raise ValueError("public candidate digest changed")
    validate_record(record)
    request = Request(row["url"], headers={"User-Agent": "OGK-T002-transport"})
    with build_opener(NoRedirect()).open(request, timeout=45) as response:
        raw = response.read(row["size"] + 1)
    path = folder / WHEEL
    path.write_bytes(raw)
    check_bytes(path, record)


def acquire(profile, group, work):
    folder, out = work / (group + "-wheels"), work / (group + "-evidence")
    folder.mkdir()
    out.mkdir()
    old = RUN / profile / group
    command([sys.executable, *PIP, "download", "--index-url", INDEX + "/simple",
             "--only-binary=:all:", "--require-hashes", "--dest", folder,
             "-r", old / "requirements.lock"], out / "download.log")
    if group == "runtime":
        add_transport(folder)
    rows = registry_records(folder, out)
    expected = {(r["filename"], r["sha256"]) for r in json.loads((old / "registry.json").read_text())}
    if group == "runtime":
        expected.add((WHEEL, DIGEST))
    if {(r["filename"], r["sha256"]) for r in rows} != expected:
        raise ValueError("candidate wheel set changed")
    audit(rows, out)
    lock = out / "requirements.lock"
    text = (old / "requirements.lock").read_text(encoding="utf-8")
    if group == "runtime":
        text += f"websockets==17.4 --hash=sha256:{DIGEST}\n"
    lock.write_text(text, encoding="utf-8")
    print("OGK_TRANSPORT_LOCK " + json.dumps({"profile": profile, "group": group, "registry": rows,
          "audit": json.loads((out / "audit.json").read_text()),
          "osv": json.loads((out / "osv-raw.json").read_text()), "lock": text}), flush=True)
    return folder, lock, out


def verify_new_wheel(folder, out, work):
    from t002_provenance import bootstrap, verify_one, negative_controls
    python = bootstrap(work)
    proof = out / (WHEEL + ".provenance.json")
    if not proof.is_file():
        raise ValueError("new transport wheel lacks attestation")
    code, output = verify_one(python, folder / WHEEL, proof, "python-websockets/websockets")
    if code:
        raise ValueError("transport publisher verification failed")
    controls = negative_controls(python, folder / WHEEL, proof, "python-websockets/websockets", work)
    print("OGK_TRANSPORT_PROVENANCE " + json.dumps({"filename": WHEEL, "sha256": DIGEST,
          "repository": "python-websockets/websockets", "exit": code, "output": output,
          "negative_controls": controls, "proof": json.loads(proof.read_text())}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("server", "agent"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    work, profile = args.output.resolve(), args.profile
    if sys.platform != {"server": "linux", "agent": "win32"}[profile]:
        raise ValueError("wrong platform")
    work.mkdir()
    folder, lock, out = acquire(profile, "tooling", work)
    tools = clean_install(folder, lock, work / "tool-env", out)
    folder, lock, out = acquire(profile, "runtime", work)
    if profile == "server":
        verify_new_wheel(folder, out, work)
    command([tools, ROOT / "tools/check_dependency_lock.py", "--profile", profile, "--transport",
             "--lock", lock, "--wheelhouse", folder], out / "lock-check.log")
    command([tools, "-m", "pytest", "-q"], out / "regression.log")
    print("OGK_TRANSPORT_REGRESSION " + json.dumps((out / "regression.log").read_text()), flush=True)
    python = clean_install(folder, lock, work / "runtime-env", out)
    command([python, "-I", "-B", "-c", "from websockets.asyncio.client import connect; import websockets; assert websockets.__version__ == '17.4'"], out / "client-import.log")
    if profile == "agent":
        command([python, ROOT / "tools/check_environment.py", "--profile", "agent"], out / "native-gate.log", expected=2)
        print("OGK_TRANSPORT_NATIVE " + json.dumps((out / "native-gate.log").read_text()), flush=True)
    print("OGK_TRANSPORT_PREP " + json.dumps({"profile": profile, "status": "PASS_DEPENDENCIES_ONLY",
          "new_wheel": WHEEL, "sha256": DIGEST, "native_acceptance": "NOT RUN"}), flush=True)


if __name__ == "__main__":
    main()
