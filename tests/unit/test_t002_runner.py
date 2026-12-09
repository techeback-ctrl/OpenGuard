"""Synthetic registry and OSV responses; no network or package execution."""
import hashlib

import pytest

from tools import t002_runner as runner


def sample(tmp_path):
    wheel = tmp_path / "demo_pkg-1.0-py3-none-any.whl"
    wheel.write_bytes(b"synthetic wheel bytes")
    info = {"info": {"name": "demo-pkg", "version": "1.0"}, "urls": [{
        "filename": wheel.name, "url": "https://files.pythonhosted.org/" + wheel.name,
        "yanked": False, "packagetype": "bdist_wheel", "size": wheel.stat().st_size,
        "digests": {"sha256": hashlib.sha256(wheel.read_bytes()).hexdigest()}}]}
    return wheel, info


def test_registry_hash_and_identity(tmp_path):
    wheel, info = sample(tmp_path)
    row = runner.verify_release(wheel, "demo-pkg", "1.0", info)
    assert row["sha256"] == info["urls"][0]["digests"]["sha256"]
    assert row["filename"] == wheel.name
    assert row["name"] == "demo-pkg" and row["version"] == "1.0"


@pytest.mark.parametrize("change", ["hash", "size", "yanked", "url", "missing", "name", "version", "type"])
def test_untrusted_release_rejected(tmp_path, change):
    wheel, info = sample(tmp_path)
    row = info["urls"][0]
    if change == "hash": row["digests"]["sha256"] = "a" * 64
    if change == "size": row["size"] += 1
    if change == "yanked": row["yanked"] = True
    if change == "url": row["url"] = "https://example.invalid/demo.whl"
    if change == "missing": info["urls"] = []
    if change == "name": info["info"]["name"] = "wrong"
    if change == "version": info["info"]["version"] = "2.0"
    if change == "type": row["packagetype"] = "sdist"
    with pytest.raises(ValueError):
        runner.verify_release(wheel, "demo-pkg", "1.0", info)


@pytest.mark.parametrize("response", [{}, {"results": []}, {"results": [None]},
    {"results": [{"next_page_token": "more"}]}, {"results": [{"vulns": "wrong"}]}])
def test_incomplete_audit_rejected(response):
    with pytest.raises(ValueError):
        runner.audit_results([{"name": "demo-pkg", "version": "1.0"}], response)


def test_audit_matches_and_clean_response():
    records = [{"name": "demo-pkg", "version": "1.0"}]
    assert runner.audit_results(records, {"results": [{}]}) == []
    assert runner.audit_results(records, {"results": [{"vulns": [{"id": "OSV-TEST"}]}]}) == [
        {"name": "demo-pkg", "version": "1.0", "id": "OSV-TEST"}]


def test_lock_is_deterministic():
    records = [{"name": "z", "version": "2.0", "sha256": "b" * 64},
               {"name": "a", "version": "1.0", "sha256": "a" * 64}]
    assert runner.lock_text(records, "# ogk-lock: demo") == (
        "# ogk-lock: demo\na==1.0 --hash=sha256:" + "a" * 64 +
        "\nz==2.0 --hash=sha256:" + "b" * 64 + "\n")
