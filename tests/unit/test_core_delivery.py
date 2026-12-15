"""Paired Core/UI package checks; inert synthetic wheels, no installation."""
import io
import json
from zipfile import ZipFile

import pytest

from tools import core_delivery as delivery
from tools.agent_bundle import write_bundle, write_entry

REVISION = "a"*40


def zip_bytes(values):
    out = io.BytesIO()
    with ZipFile(out, "w") as archive:
        for name, raw in sorted(values.items()):
            write_entry(archive, name, raw)
    return out.getvalue()


def synthetic_ui():
    files = {"agent/service/scm.py": b"# host", "agent/service/product.py": b"# core",
             "agent/service/core_host.py": b"# core host", "agent/service/core_installer.py": b"# installer",
             "agent/sync/key_provisioning.py": b"# provisioning",
             "agent/tray/product.py": b"# standard user", "shared/__init__.py": b"",
             "fixtures/domain_categories.csv": b"domain,category",
             "requirements/agent-lab-windows-amd64-cp313.lock": b"# inert test lock"}
    files.update({f"wheels/fixture{i}-1-py3-none-any.whl": b"inert" for i in range(13)})
    out = io.BytesIO()
    write_bundle(out, files, "windows-agent-offline-lab")
    payload = out.getvalue()
    bootstrap = f'from ogk_setup_ui import main\nraise SystemExit(main("{delivery.digest(payload)}"))\n'
    return zip_bytes({"__main__.py": bootstrap.encode(), "payload.zip": payload,
                      "ogk_setup_core.py": b"# UI setup", "ogk_setup_layout.py": b"",
                      "ogk_setup_ui.py": b""})


def check(raw, revision=REVISION):
    return delivery.verify_bytes(raw, delivery.digest(raw), revision)


def test_separate_roles_and_same_locked_source_are_reproducible():
    ui = synthetic_ui()
    raw = delivery.assemble(ui, REVISION)
    assert raw == delivery.assemble(ui, REVISION)
    manifest = check(raw)
    assert manifest["source_revision"] == REVISION and not manifest["core_installable"]
    values = delivery.members(raw)
    core = delivery.members(values[delivery.CORE])
    assert values[delivery.UI] == ui
    assert "agent/service/scm.py" in core and "agent/tray/product.py" not in core
    assert not any(name.startswith(("tools/", "server/")) for name in core)
    assert len([name for name in core if name.startswith("wheels/")]) == 13


def test_external_digest_and_revision_are_required():
    raw = delivery.assemble(synthetic_ui(), REVISION)
    with pytest.raises(ValueError, match="SHA-256"):
        delivery.verify_bytes(raw, "0"*64, REVISION)
    with pytest.raises(ValueError, match="receipt"):
        check(raw, "b"*40)


@pytest.mark.parametrize("fault", ["core-code", "core-extra", "core-wheel", "ui-bootstrap"])
def test_rewritten_receipt_does_not_accept_mismatched_components(fault):
    values = delivery.members(delivery.assemble(synthetic_ui(), REVISION))
    if fault == "ui-bootstrap":
        ui = delivery.members(values[delivery.UI])
        ui["__main__.py"] = b"raise SystemExit(0)"
        values[delivery.UI] = zip_bytes(ui)
    else:
        core = delivery.members(values[delivery.CORE])
        core.pop("MANIFEST.json")
        name = {"core-code": "agent/service/scm.py", "core-extra": "agent/tray/product.py",
                "core-wheel": "wheels/fixture0-1-py3-none-any.whl"}[fault]
        core[name] = b"unexpected bytes"
        out = io.BytesIO()
        write_bundle(out, core, delivery.CORE_KIND)
        values[delivery.CORE] = out.getvalue()
    receipt = delivery.delivery_manifest(REVISION, values[delivery.CORE], values[delivery.UI])
    values[delivery.MANIFEST] = json.dumps(receipt).encode()
    with pytest.raises(ValueError):
        check(zip_bytes(values))


def test_build_writes_once_and_verification_is_read_only(tmp_path, monkeypatch):
    def fake_setup(root, target, wheelhouse):
        target.write_bytes(synthetic_ui())
    monkeypatch.setattr(delivery, "build_setup", fake_setup)
    path = tmp_path/"pair.zip"
    checksum = delivery.build(tmp_path, path, tmp_path, REVISION)
    before = path.read_bytes()
    assert delivery.verify(path, checksum, REVISION)["source_revision"] == REVISION
    with pytest.raises(FileExistsError):
        delivery.build(tmp_path, path, tmp_path, REVISION)
    assert path.read_bytes() == before and list(tmp_path.iterdir()) == [path]


def test_admin_toolkit_contains_same_core_and_no_tray(tmp_path):
    from tools import build_core_admin_kit as admin
    root = tmp_path/"source"
    for name in admin.TOOLS:
        path = root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"# staged tool")
    raw = delivery.assemble(synthetic_ui(), REVISION)
    package = tmp_path/"paired.zip"
    package.write_bytes(raw)
    target = tmp_path/"admin.zip"
    digest = admin.build(root, package, delivery.digest(raw), REVISION, target)
    files = delivery.members(target.read_bytes())
    assert delivery.digest(target.read_bytes()) == digest
    assert all(name in files for name in admin.TOOLS)
    assert {"tools/patched_runtime.py", "tools/runtime_licenses.py", "tools/runtime_bundle.py"} <= files.keys()
    assert "agent/service/core_installer.py" in files
    assert not any(name.startswith("agent/tray/") for name in files)


def test_setup_compiler_embeds_exact_ui_and_never_overwrites(tmp_path, monkeypatch):
    from tools import build_windows_setup as builder
    package = tmp_path/"paired.zip"
    raw = delivery.assemble(synthetic_ui(), REVISION)
    package.write_bytes(raw)
    target, work = tmp_path/"Setup.exe", tmp_path/"build"
    calls = []

    def fake_compile(args, **kwargs):
        calls.append(args)
        assert "/platform:x64" in args and "/target:winexe" in args
        assert any(item.endswith(",OGK.UI.pyz") for item in args)
        assert (work/"payload.pyz").read_bytes() == delivery.members(raw)[delivery.UI]
        target.write_bytes(b"inert PE fixture")

    monkeypatch.setattr(builder.subprocess, "run", fake_compile)
    with pytest.raises(ValueError, match="SHA-256"):
        builder.compile_setup(package, "0"*64, REVISION, target, "compiler", work)
    assert not work.exists() and not target.exists()
    assert builder.compile_setup(package, delivery.digest(raw), REVISION, target, "compiler", work)
    assert len(calls) == 1
    with pytest.raises(FileExistsError):
        builder.compile_setup(package, delivery.digest(raw), REVISION, target, "compiler", tmp_path/"repeat")
    assert len(calls) == 1 and target.read_bytes() == b"inert PE fixture"
