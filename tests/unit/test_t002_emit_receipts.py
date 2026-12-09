"""No network: test evidence allowlist and byte-exact framing."""
import base64
import hashlib

import pytest

from tools import t002_emit_receipts as emit


def test_selects_receipts_not_pip_logs(tmp_path):
    (tmp_path / "runtime").mkdir()
    for name in ("receipt.json", "runtime/registry.json", "runtime/requirements.lock",
                 "runtime/a.whl.provenance.json", "runtime/download.log", "secret.txt"):
        (tmp_path / name).write_text("synthetic", encoding="utf-8")
    assert [p.relative_to(tmp_path).as_posix() for p in emit.select(tmp_path)] == [
        "receipt.json", "runtime/a.whl.provenance.json", "runtime/registry.json", "runtime/requirements.lock"]


def test_frames_preserve_bytes_and_order(tmp_path):
    path = tmp_path / "receipt.json"
    raw = b"a" * 8000 + b"\n"
    path.write_bytes(raw)
    meta, *chunks = emit.frames(tmp_path, path)
    assert meta["sha256"] == hashlib.sha256(raw).hexdigest()
    assert meta["size"] == len(raw) and meta["chunks"] == len(chunks)
    assert [c["seq"] for c in chunks] == list(range(len(chunks)))
    assert base64.b64decode("".join(c["data"] for c in chunks), validate=True) == raw


def test_oversized_receipt_rejected(tmp_path, monkeypatch):
    path = tmp_path / "receipt.json"
    path.write_bytes(b"123")
    monkeypatch.setattr(emit, "MAX_FILE", 2, raising=False)
    with pytest.raises(ValueError):
        emit.frames(tmp_path, path)


def test_empty_receipt_is_not_a_success(tmp_path):
    path = tmp_path / "receipt.json"
    path.touch()
    with pytest.raises(ValueError):
        emit.frames(tmp_path, path)


def test_unknown_nested_receipt_not_selected(tmp_path):
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested/receipt.json").write_text("private", encoding="utf-8")
    assert emit.select(tmp_path) == []
