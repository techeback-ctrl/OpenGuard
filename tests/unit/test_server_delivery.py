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

def wheel_fixture(tmp_path,name="argon2_cffi_bindings-25.1.0-cp39-abi3-win_amd64.whl",
                  pin="argon2-cffi-bindings==25.1.0", content=b"inert wheel fixture"):
    path=tmp_path/name
    path.write_bytes(content)
    return path,(pin+" --hash=sha256:"+setup.digest(content)+"\n").encode()


@pytest.mark.parametrize("name,pin",[
    ("argon2_cffi_bindings-25.1.0-cp39-abi3-win_amd64.whl","argon2-cffi-bindings==25.1.0"),
    ("cryptography-51.0.1-cp311-abi3-win_amd64.whl","cryptography==51.0.1"),
    ("pydantic_core-2.50.5-cp313-cp313-win_amd64.whl","pydantic-core==2.50.5"),
    ("colorama-0.4.6-py2.py3-none-any.whl","colorama==0.4.6"),
])
def test_server_wheel_target_is_independent_of_build_host(tmp_path,monkeypatch,name,pin):
    from packaging.tags import Tag
    from tools import server_bundle as bundle

    # Host tags may change after provisioning another Python installation.
    # The artifact contract is still CPython 3.13 Windows AMD64.
    monkeypatch.setattr(bundle,"sys_tags",lambda:iter([Tag("cp314","cp314","manylinux_2_28_x86_64")]))
    path,lock=wheel_fixture(tmp_path,name,pin)
    try:
        actual=bundle.wheels(tmp_path,lock)
    except ValueError:
        pytest.fail("RED: server wheel verification depends on build host tags",pytrace=False)
    assert actual=={"wheels/"+name:path.read_bytes()}


@pytest.mark.parametrize("name,pin,reason",[
    ("inert-1.0-cp313-cp313-win_arm64.whl","inert==1.0","platform"),
    ("inert-1.0-cp313-cp313t-win_amd64.whl","inert==1.0","platform"),
    ("inert-1.0-cp314-cp314-win_amd64.whl","inert==1.0","platform"),
    ("inert-1.0-cp313-cp313-manylinux_2_28_x86_64.whl","inert==1.0","platform"),
    ("inert-1.0-py3-none-any.whl","inert==2.0","version"),
    ("inert-1.0-py3-none-any.whl","other==1.0","unlocked_or_duplicate"),
])
def test_server_wheel_refusal_names_file_and_reason(tmp_path,name,pin,reason):
    from tools import server_bundle as bundle
    path,lock=wheel_fixture(tmp_path,name,pin)
    with pytest.raises(ValueError) as failure:
        bundle.wheels(tmp_path,lock)
    assert path.name in str(failure.value) and reason in str(failure.value)


def test_server_wheel_digest_mismatch_remains_fatal(tmp_path):
    from tools import server_bundle as bundle
    path,lock=wheel_fixture(tmp_path)
    path.write_bytes(b"changed fixture")
    with pytest.raises(ValueError) as failure:
        bundle.wheels(tmp_path,lock)
    assert path.name in str(failure.value) and "sha256" in str(failure.value)


def test_server_pin_version_uses_pep440_equivalence(tmp_path):
    from tools import server_bundle as bundle
    path,lock=wheel_fixture(tmp_path,"inert-1.0-py3-none-any.whl","inert==1.0.0")
    assert bundle.wheels(tmp_path,lock)=={"wheels/"+path.name:path.read_bytes()}
