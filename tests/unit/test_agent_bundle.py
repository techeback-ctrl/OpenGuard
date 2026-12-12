"""Inspect the allowlisted deterministic package; never install it."""
import hashlib
import json
import zipfile
from pathlib import Path

import pytest

from tools.agent_bundle import build


def test_source_bundle_manifest_and_no_overwrite(tmp_path):
    root=Path(__file__).resolve().parents[2]
    a,b=tmp_path/"agent-a.zip",tmp_path/"agent-b.zip"
    manifest=build(root,a)
    assert manifest==build(root,b) and a.read_bytes()==b.read_bytes()
    assert manifest["installable"] is False
    with zipfile.ZipFile(a) as archive:
        values=json.loads(archive.read("MANIFEST.json"))
        assert values==manifest
        names=set(archive.namelist())
        assert {"agent/tray/product.py","agent/service/product.py","docs/windows-agent-handover.md"}<=names
        assert names=={row["path"] for row in manifest["files"]}|{"MANIFEST.json"}
        for row in manifest["files"]:
            assert hashlib.sha256(archive.read(row["path"])).hexdigest()==row["sha256"]
        assert not any(name.endswith((".db",".dpapi",".pem",".key",".exe",".msi")) for name in names)
    with pytest.raises(FileExistsError):
        build(root,a)
