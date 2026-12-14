"""Offline Server package validation; no real installation outside CI."""
import io
import json
from zipfile import ZipFile

import pytest

from tools import server_setup as setup
from tools.server_bundle import pins_from
from tools.agent_bundle import write_entry

REVISION = "a"*40


def sources():
    return {**{name: b"fixture" for name in setup.REQUIRED}, "wheels/inert-1-py3-none-any.whl": b"wheel"}


def archive(data, receipt):
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as output:
        for name, raw in data.items():
            write_entry(output, name, raw)
        write_entry(output, "MANIFEST.json", json.dumps(receipt).encode())
    return buffer.getvalue()


def read(data):
    raw = archive(data, setup.manifest(data, REVISION))
    return setup.read_package(raw, setup.digest(raw), REVISION)


def test_server_package_complete_and_receipt_bound():
    data = sources()
    assert read(data) == data
    raw = archive(data, setup.manifest(data, REVISION))
    with pytest.raises(ValueError, match="SHA-256"):
        setup.read_package(raw, "0"*64, REVISION)
    with pytest.raises(ValueError, match="receipt"):
        setup.read_package(raw, setup.digest(raw), "b"*40)


@pytest.mark.parametrize("name", ["../evil.py", "app/server/../bad.py", "app/server/CON.py",
                                  "app/server/secret.key", "wheels/../x.whl",
                                  "app/agent/service/core_host.py", "app/server/family.db",
                                  "app/server/templates/a.exe", "app/server/x.py:stream"])
def test_unexpected_member_cannot_enter_archive(name):
    data = sources()
    receipt = setup.manifest(data, REVISION)
    data[name] = b"unexpected"
    raw = archive(data, receipt)
    with pytest.raises(ValueError, match="members"):
        setup.read_package(raw, setup.digest(raw), REVISION)


def test_receipt_rejects_changed_bytes_even_with_updated_outer_hash():
    data = sources()
    receipt = setup.manifest(data, REVISION)
    data["app/server/runtime.py"] = b"changed"
    raw = archive(data, receipt)
    with pytest.raises(ValueError, match="receipt"):
        setup.read_package(raw, setup.digest(raw), REVISION)


def test_casefold_collision_rejected():
    data = sources()
    data["app/server/Runtime.py"] = b"collision"
    raw = archive(data, setup.manifest(data, REVISION))
    with pytest.raises(ValueError, match="members"):
        setup.read_package(raw, setup.digest(raw), REVISION)


def test_missing_required_source_rejected():
    data = sources()
    data.pop("app/server/runtime.py")
    with pytest.raises(ValueError, match="incomplete"):
        setup.manifest(data, REVISION)


def test_local_destination_never_overwrites(tmp_path):
    with pytest.raises(FileExistsError):
        setup.local_destination(tmp_path)
    assert setup.local_destination(tmp_path/"new") == tmp_path/"new"
    with pytest.raises(ValueError):
        setup.local_destination(tmp_path/".."/"other")


def test_install_verifies_before_creating_destination(tmp_path, monkeypatch):
    monkeypatch.setattr(setup, "require_windows", lambda: None)
    package = tmp_path/"candidate.zip"
    package.write_bytes(b"invalid")
    target = tmp_path/"new"
    with pytest.raises(ValueError, match="SHA-256"):
        setup.install(package, "a"*64, REVISION, target)
    assert not target.exists()


@pytest.mark.parametrize("line", ["pkg>=1", "pkg==1", "pkg==1 --hash=sha256:bad",
                                 "pkg==1 --extra-index-url=https://invalid"])
def test_lock_requires_exact_versions_and_hashes(line):
    with pytest.raises(ValueError):
        pins_from([line])
