"""Test exact recorded wheel and expected identity policy without network."""
import hashlib

import pytest

from tools import t002_provenance as verify


def sample():
    filename = "example-1.0-py3-none-any.whl"
    return {"name": "example", "version": "1.0", "filename": filename,
            "url": "https://files.pythonhosted.org/packages/a/" + filename,
            "sha256": hashlib.sha256(b"sample").hexdigest(), "bytes": 6,
            "registry_hash": "MATCH", "yanked": False, "attestation": "PRESENT_UNVERIFIED"}


def test_exact_wheel_record(tmp_path):
    row = sample()
    wheel = tmp_path / row["filename"]
    wheel.write_bytes(b"sample")
    verify.check_bytes(wheel, row)


@pytest.mark.parametrize("change", ["hash", "size", "filename", "url", "yanked", "identity"])
def test_modified_wheel_record_rejected(tmp_path, change):
    row = sample()
    wheel = tmp_path / row["filename"]
    wheel.write_bytes(b"sample")
    if change == "hash": row["sha256"] = "a" * 64
    if change == "size": row["bytes"] += 1
    if change == "filename": row["filename"] = "other.whl"
    if change == "url": row["url"] = "https://example.invalid/" + wheel.name
    if change == "yanked": row["yanked"] = True
    if change == "identity": row["registry_hash"] = "MISMATCH"
    with pytest.raises(ValueError):
        verify.check_bytes(wheel, row)


def test_verification_command_binds_expected_repo_and_local_bytes(tmp_path):
    args = verify.verify_args("python", tmp_path / "example.whl", tmp_path / "proof.json", "owner/repo")
    assert args == ["python", "-m", "pypi_attestations", "verify", "pypi", "--repository",
                    "https://github.com/owner/repo", "--provenance-file", str(tmp_path / "proof.json"),
                    str(tmp_path / "example.whl")]


@pytest.mark.parametrize("repo", ["", "https://example.invalid/repo", "owner/../repo", "owner/repo?token=x"])
def test_invalid_expected_repository_rejected(repo, tmp_path):
    with pytest.raises(ValueError):
        verify.verify_args("python", tmp_path / "x.whl", tmp_path / "proof.json", repo)
