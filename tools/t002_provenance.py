"""Verify exact recorded artifacts with PyPI attestations; no target imports."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "docs/evidence/t002-runner/run-48273938657"
REVIEW = ROOT / "docs/evidence/t002-final-review"
VERIFIER = "pypi-attestations==0.0.32"
VERIFIER_SHA256 = "ec7bc5919783964a2b4605fc10e2167a2031daa1efbc04bfadc4a653cda480e6"


def validate_record(row):
    url = urlsplit(row["url"])
    name = row["filename"]
    if (not re.fullmatch(r"[A-Za-z0-9_.+-]+\.whl", name)
            or url.scheme != "https" or url.netloc != "files.pythonhosted.org"
            or url.query or url.fragment or not url.path.endswith("/" + name)
            or row["yanked"] is not False or row["registry_hash"] != "MATCH"
            or not re.fullmatch(r"[a-f0-9]{64}", row["sha256"])
            or not 0 < row["bytes"] <= 100 * 1024 * 1024):
        raise ValueError("untrusted recorded artifact")


def check_bytes(path, row):
    validate_record(row)
    if path.name != row["filename"] or path.stat().st_size != row["bytes"]:
        raise ValueError("wheel identity or size mismatch")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != row["sha256"]:
            raise ValueError("wheel hash mismatch")


def verify_args(python, wheel, proof, repo):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo or ""):
        raise ValueError("invalid expected repository")
    return [str(python), "-m", "pypi_attestations", "verify", "pypi", "--repository",
            "https://github.com/" + repo, "--provenance-file", str(proof), str(wheel)]


def acquire(row, folder):
    from t002_runner import NoRedirect, fetch_json, verify_release

    validate_record(row)
    path = folder / row["filename"]
    if not path.exists():
        request = Request(row["url"], headers={"User-Agent": "OGK-T002-lab"})
        with build_opener(NoRedirect()).open(request, timeout=45) as response:
            raw = response.read(row["bytes"] + 1)
        path.write_bytes(raw)
    check_bytes(path, row)
    release = fetch_json(row["registry"])
    current = verify_release(path, row["name"], row["version"], release)
    if current["sha256"] != row["sha256"]:
        raise ValueError("registry digest changed")
    return path


def verify_one(python, wheel, proof, repo):
    result = subprocess.run(verify_args(python, wheel, proof, repo), capture_output=True,
                            text=True, encoding="utf-8", errors="replace", timeout=90)
    return result.returncode, (result.stdout + result.stderr)[-1800:]


def negative_controls(python, wheel, proof, repo, temp):
    wrong, _ = verify_one(python, wheel, proof, "wrong-owner/wrong-repo")
    tampered = temp / "tampered"
    tampered.mkdir()
    path = tampered / wheel.name
    shutil.copyfile(wheel, path)
    with path.open("ab") as stream:
        stream.write(b"synthetic mutation")
    changed, _ = verify_one(python, path, proof, repo)
    if wrong == 0 or changed == 0:
        raise ValueError("negative control accepted")
    return {"wrong_repository_exit": wrong, "tampered_wheel_exit": changed}


def load_review():
    rows = json.loads((REVIEW / "server-runtime-claims.json").read_text())["records"]
    rows = [{**r, "group": "server/runtime"} for r in rows]
    rows.extend(json.loads((REVIEW / "agent-and-tooling-claims.json").read_text())["records"])
    return {(r["group"], r["filename"]): r for r in rows}


def bootstrap(work):
    from t002_runner import resolve, clean_install

    out, wheels = work / "verifier-evidence", work / "verifier-wheels"
    lock = resolve([VERIFIER], wheels, out, "# verifier tooling only")
    rows = json.loads((out / "registry.json").read_text())
    root = next(r for r in rows if r["name"] == "pypi-attestations")
    if root["version"] != "0.0.32" or root["sha256"] != VERIFIER_SHA256:
        raise ValueError("verifier bootstrap digest mismatch")
    print("OGK_VERIFIER " + json.dumps({"root": root, "registry": rows,
          "audit": json.loads((out / "audit.json").read_text()),
          "osv": json.loads((out / "osv-raw.json").read_text()),
          "lock": lock.read_text()}), flush=True)
    return clean_install(wheels, lock, work / "verifier-env", out)


def review_group(group, reviews, python, folder, cache):
    for row in json.loads((RUN / group / "registry.json").read_text()):
        claim = reviews[(group, row["filename"])]
        if claim["sha256"] != row["sha256"]:
            raise ValueError("review digest mismatch")
        wheel = acquire(row, folder)
        item = {"group": group, "name": row["name"], "version": row["version"],
                "filename": row["filename"], "sha256": row["sha256"], "registry": "MATCH",
                "repository": claim["expected_repository"], "status": "BLOCKED_NO_ATTESTATION"}
        if claim["status"] == "CLAIMS_MATCH_UNVERIFIED":
            proof = RUN / group / (wheel.name + ".provenance.json")
            key = (row["sha256"], hashlib.sha256(proof.read_bytes()).hexdigest(), item["repository"])
            if key not in cache:
                cache[key] = verify_one(python, wheel, proof, item["repository"])
            code, output = cache[key]
            item.update(status="VERIFIED" if code == 0 else "FAIL_VERIFY", exit=code, output=output)
        print("OGK_PROVENANCE " + json.dumps(item), flush=True)
        yield item


def main():
    reviews = load_review()
    with tempfile.TemporaryDirectory(prefix="ogk-provenance-") as temp:
        work = Path(temp)
        python = bootstrap(work)
        folder = work / "target-wheels"
        folder.mkdir()
        cache, rows = {}, []
        for group in ("server/runtime", "agent/runtime", "server/tooling", "agent/tooling"):
            rows.extend(review_group(group, reviews, python, folder, cache))
        good = next((r for r in rows if r["status"] == "VERIFIED"), None)
        if not good:
            raise ValueError("no verified positive control")
        proof = RUN / good["group"] / (good["filename"] + ".provenance.json")
        controls = negative_controls(python, folder / good["filename"], proof, good["repository"], work)
        counts = {status: sum(r["status"] == status for r in rows)
                  for status in ("VERIFIED", "BLOCKED_NO_ATTESTATION", "FAIL_VERIFY")}
        print("OGK_PROVENANCE_SUMMARY " + json.dumps({"counts": counts, "entries": len(rows),
              "negative_controls": controls, "status": "PARTIAL"}), flush=True)
        return 0 if len(rows) == 28 and counts["VERIFIED"] == 17 and not counts["FAIL_VERIFY"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
