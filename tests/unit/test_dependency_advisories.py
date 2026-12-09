"""T002: known advisory exclusion, not a complete vulnerability audit."""
import json
from pathlib import Path

import pytest

from tools import check_dependency_lock as check
from test_dependency_lock import fixture, line, make_wheel, run, write_lock


@pytest.mark.parametrize("name,version,advisory", [
    ("fastapi", "0.128.2", "GHSA-f56c-v883-vx8r"),
    ("fastapi", "0.163.1", "GHSA-f56c-v883-vx8r"),
    ("starlette", "0.50.0", "GHSA-82w8-qh3p-5jfq"),
    ("starlette", "1.3.0", "GHSA-82w8-qh3p-5jfq"),
    ("pydantic", "2.13.5", "GHSA-qpmf-fgh3-ff25"),
    ("pydantic", "2.14.1", "GHSA-3r8g-cqwr-jr29"),
])
def test_known_affected_version_rejected(tmp_path, name, version, advisory):
    lock, folder, paths = fixture(tmp_path, dependency=() if name == "fastapi" else (name,))
    if name in paths:
        paths[name].unlink()
    paths[name] = make_wheel(folder, name, version=version)
    write_lock(lock, [line(p, n, version if n == name else "1.0") for n, p in paths.items()])
    result = run(lock, folder)
    assert result["status"] == "FAIL"
    assert f"known_advisory:{advisory}" in result["issues"]
    assert result["vulnerability_audit"] == "NOT RUN"


def test_known_advisory_blocks_before_missing_wheel(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    paths["fastapi"].unlink()
    write_lock(lock, ["fastapi==0.128.2 --hash=sha256:" + "a" * 64,
                      line(paths["uvicorn"], "uvicorn"), line(paths["sqlalchemy"], "sqlalchemy")])
    result = run(lock, folder)
    assert result["status"] == "FAIL"
    assert "known_advisory:GHSA-f56c-v883-vx8r" in result["issues"]


def test_patched_boundaries_are_not_a_full_security_pass(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    paths["fastapi"].unlink()
    paths["fastapi"] = make_wheel(folder, "fastapi", "0.163.2", requires=("starlette", "pydantic"))
    paths["starlette"] = make_wheel(folder, "starlette", "1.3.1")
    paths["pydantic"] = make_wheel(folder, "pydantic", "2.14.2")
    versions = {"fastapi": "0.163.2", "starlette": "1.3.1", "pydantic": "2.14.2"}
    write_lock(lock, [line(p, n, versions.get(n, "1.0")) for n, p in paths.items()])
    result = run(lock, folder)
    assert result["status"] == "PASS"
    assert result["vulnerability_audit"] == result["provenance"] == "NOT RUN"
    assert result["installation"] == result["native_acceptance"] == "NOT RUN"


def test_advisory_snapshot_missing_blocks(tmp_path, monkeypatch):
    lock, folder, _ = fixture(tmp_path)
    monkeypatch.setattr(check, "ADVISORIES", tmp_path / "missing.json", raising=False)
    result = run(lock, folder)
    assert result["status"] == "BLOCKED"
    assert result["issues"] == ["advisory_snapshot_missing"]


@pytest.mark.parametrize("contents", ["not-json", "{}", '{"entries": []}',
    '{"entries": [{"id": "unsafe secret", "package": "fastapi", "affected": ">=0"}]}'])
def test_bad_advisory_snapshot_fails_closed(tmp_path, monkeypatch, contents):
    lock, folder, _ = fixture(tmp_path)
    path = tmp_path / "advisories.json"
    path.write_text(contents, encoding="utf-8")
    monkeypatch.setattr(check, "ADVISORIES", path, raising=False)
    result = run(lock, folder)
    assert result["status"] == "FAIL"
    assert "unsafe secret" not in json.dumps(result)
    assert result["vulnerability_audit"] == "NOT RUN"


def test_historical_candidates_are_not_installable():
    path = Path(__file__).resolve().parents[2] / "requirements/candidates.json"
    candidate = json.loads(path.read_text(encoding="utf-8"))
    assert candidate["status"] == "QUARANTINED_KNOWN_ADVISORIES_NOT_A_LOCK"
    assert candidate["vulnerability_audit"] == "NOT RUN"
    assert candidate["verified_wheel_bytes"] == 0
