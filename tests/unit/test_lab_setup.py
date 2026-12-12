"""T002/T020 Windows Lab setup tests. No real service, UI or system configuration."""
import io
import os
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from tools import agent_bundle, lab_setup_layout


def write_pip(path, missing=None):
    with ZipFile(path, "w") as archive:
        for entry in ("pip/__init__.py", "pip/__main__.py", "pip-1.dist-info/METADATA",
                      "pip-1.dist-info/WHEEL", "pip-1.dist-info/RECORD"):
            if missing != entry:
                archive.writestr(entry, b"inert fixture")


@pytest.fixture(autouse=True)
def trusted_venv(tmp_path_factory, monkeypatch):
    import venv

    folder = tmp_path_factory.mktemp("standard-library") / "venv"
    scripts = folder / "scripts/nt"
    scripts.mkdir(parents=True)
    (scripts / "venvlauncher.exe").write_bytes(b"console fixture")
    (scripts / "venvwlauncher.exe").write_bytes(b"inert")
    monkeypatch.setattr(venv, "__file__", str(folder / "__init__.py"))
    bundle = folder.parent / "ensurepip" / "_bundled"
    bundle.mkdir(parents=True)
    write_pip(bundle / "pip-1-py3-none-any.whl")
    paths = SimpleNamespace(get_path=lambda _: str(folder.parent))
    monkeypatch.setattr(lab_setup_layout, "sysconfig", paths)
    monkeypatch.setitem(sys.modules, "ensurepip", SimpleNamespace(version=lambda: "1"))
    return scripts


def test_setup_artifact_is_distinct_from_source_and_starts_in_inspection_mode(tmp_path):
    root = Path(__file__).resolve().parents[2]
    archive = tmp_path / "lab.pyz"
    source = tmp_path / "source.zip"
    agent_bundle.build(root, source)
    with ZipFile(source) as bundle:
        assert "__main__.py" not in bundle.namelist()
    assert hasattr(agent_bundle, "build_setup"), "No runnable offline Lab setup target"
    with pytest.raises(ValueError):
        agent_bundle.build_setup(root, archive, tmp_path / "missing")
    assert not archive.exists()


def fixture_wheel():
    out = io.BytesIO()
    with ZipFile(out, "w") as archive:
        archive.writestr("fixture/__init__.py", b"# wheel")
        archive.writestr("fixture-1.dist-info/RECORD", b"")
        archive.writestr("fixture-1.data/scripts/tool.py", b"# script")
    return out.getvalue()


def payload():
    return {"agent/__init__.py": b"", "agent/tray/product.py": b"# fixture",
            "shared/__init__.py": b"", "fixtures/domain_categories.csv": b"domain,category",
            agent_bundle.LAB_LOCK: b"# fixture", "wheels/fixture-1-py3-none-any.whl": fixture_wheel()}


def fake_runtime(directory, wheels, lock):
    with ZipFile(wheels / "fixture-1-py3-none-any.whl") as archive:
        assert archive.read("fixture/__init__.py") == b"# wheel"
    assert lock.read_bytes() == b"# fixture"
    scripts = directory / "Scripts"
    scripts.mkdir()
    (scripts / "pythonw.exe").write_bytes(b"inert")
    (scripts / "python.exe").write_bytes(b"console fixture")
    (directory / "pyvenv.cfg").write_text(
        f"home = {Path(sys._base_executable).parent}\ninclude-system-site-packages = false\n",
        encoding="utf-8")
    package = directory / "Lib/site-packages/fixture"
    package.mkdir(parents=True)
    (package / "__init__.py").write_bytes(b"# wheel")
    (scripts / "tool.py").write_bytes(b"# script")


def test_new_private_folder_install_check_and_remove(tmp_path):
    from tools import lab_setup as setup

    root = tmp_path / "Góc của em"
    setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    setup.verify(root, trusted=payload())
    assert (root / "Lib/site-packages/agent/tray/product.py").read_bytes() == b"# fixture"
    assert not list(root.rglob("*.whl"))
    with pytest.raises(FileExistsError):
        setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    assert len(list(tmp_path.iterdir())) == 1
    setup.uninstall(root, trusted=payload())
    assert not root.exists()


@pytest.mark.parametrize("stage", ["provision", "probe"])
def test_partial_install_undo_is_limited_to_fresh_directory(tmp_path, stage):
    from tools import lab_setup as setup

    protected = tmp_path / "before.txt"
    protected.write_bytes(b"preserve")
    root = tmp_path / "lab"

    def failed(*args):
        raise RuntimeError("controlled failure")

    with pytest.raises(RuntimeError):
        setup.install(root, payload(), provision=failed if stage == "provision" else fake_runtime,
                      probe=failed)
    assert not root.exists()
    assert protected.read_bytes() == b"preserve"


@pytest.mark.parametrize("change", ["modified","unknown","receipt","directory","missing","link"])
def test_uninstall_refuses_changes_before_deleting_anything(tmp_path, change):
    from tools import lab_setup as setup

    root = tmp_path / "lab"
    setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    external = tmp_path / "keep"
    external.write_bytes(b"untouched")
    if change == "modified":
        (root / "Scripts/pythonw.exe").write_bytes(b"foreign")
    if change == "unknown":
        (root / "notes.txt").write_bytes(b"other data")
    if change == "receipt":
        (root / setup.RECEIPT).write_text('{"files":{"../keep":"bad"}}')
    if change == "directory":
        (root / "other").mkdir()
    if change == "missing":
        (root / "Scripts/pythonw.exe").unlink()
    if change == "link":
        os.link(external, root / "linked")
    names = {p.relative_to(root) for p in root.rglob("*")}
    with pytest.raises((ValueError, OSError)):
        setup.uninstall(root, trusted=payload())
    assert external.read_bytes() == b"untouched"
    assert {p.relative_to(root) for p in root.rglob("*")} == names


@pytest.mark.parametrize("name", ["../other", "agent/../other", "agent/x.py:ads", "C:/other",
                                  "agent/CON.py", "agent/a\\b.py", "agent/x.py.", "agent//bad.py"])
def test_reject_unsafe_member_before_writing(tmp_path, name):
    from tools import lab_setup as setup

    root = tmp_path / "lab"
    with pytest.raises(ValueError):
        setup.install(root, {**payload(), name:b"wrong"}, provision=fake_runtime, probe=lambda _:None)
    assert not list(tmp_path.iterdir())


def test_unverified_platform_cannot_install_or_launch(monkeypatch):
    from tools import lab_setup as setup

    monkeypatch.setattr(sys, "platform", "darwin")
    with pytest.raises(RuntimeError):
        setup.require_client()


def test_launcher_only_accepts_existing_lab_service_and_verified_tree(tmp_path, monkeypatch):
    from tools import lab_setup as setup

    root = tmp_path / "lab"
    calls = []
    monkeypatch.setattr(subprocess, "Popen", lambda *args, **kw: calls.append((args,kw)))
    setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    with pytest.raises(ValueError):
        setup.launch(root, "Other Service --admin", trusted=payload())
    assert not calls
    name = "OpenGuardKidsLab-" + "0"*32
    setup.launch(root, name, trusted=payload())
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args[0][1:] == ["-I", "-B", "-m", "agent.tray.product", "--service", name]
    assert not kwargs.get("shell")
    (root / "Scripts/pythonw.exe").write_bytes(b"modified")
    with pytest.raises(ValueError):
        setup.launch(root, name, trusted=payload())
    assert len(calls) == 1


def test_foreign_file_during_failed_probe_survives_rollback(tmp_path):
    from tools import lab_setup as setup

    def fail(root):
        (root / "user-notes.txt").write_bytes(b"must remain")
        raise RuntimeError("failed probe")

    root = tmp_path / "new"
    with pytest.raises((RuntimeError, ValueError)):
        setup.install(root, payload(), provision=fake_runtime, probe=fail)
    assert (root / "user-notes.txt").read_bytes() == b"must remain"


def test_uninstall_refuses_rewritten_receipt_and_changed_application(tmp_path):
    from tools import lab_setup as setup

    root = tmp_path / "new"
    setup.install(root, payload(), provision=fake_runtime, probe=lambda _:None)
    (root / "Lib/site-packages/agent/tray/product.py").write_bytes(b"other")
    receipt = root / setup.RECEIPT
    result = json.loads(receipt.read_bytes())
    result["entries"] = setup.inventory(root)
    receipt.write_text(json.dumps(result, sort_keys=True))
    with pytest.raises(ValueError):
        setup.uninstall(root, trusted=payload())
    assert (root / "Scripts/pythonw.exe").exists()


def test_pip_is_offline_and_restricted_to_hashed_wheels(monkeypatch, tmp_path):
    import venv
    from tools import lab_setup as setup

    calls = []
    monkeypatch.setattr(venv.EnvBuilder, "create", lambda *_:None)
    monkeypatch.setattr(setup, "run", lambda cmd, _:calls.append(cmd))
    setup.provision_runtime(tmp_path, tmp_path / "wheels", tmp_path / "lock")
    assert {"--no-deps","--no-index","--require-hashes","--only-binary=:all:",
            "--no-cache-dir","--no-compile","--isolated"} <= set(calls[0])
    assert calls[1][-1] == "check"


@pytest.mark.parametrize("product,build,machine,elevated,gil_disabled,allowed", [
    (1, 10240, "AMD64", False, 0, True), (1, 22631, "AMD64", False, 0, True),
    (3, 20348, "AMD64", False, 0, False), (1, 9600, "AMD64", False, 0, False),
    (1, 22631, "ARM64", False, 0, False), (1, 22631, "AMD64", True, 0, False),
    (1, 22631, "AMD64", False, 1, False),
])
def test_host_preconditions(monkeypatch, product, build, machine, elevated, gil_disabled, allowed):
    import ctypes
    from types import SimpleNamespace as Obj
    from tools import lab_setup as setup

    win = Obj(product_type=product, build=build, major=10)
    fake = Obj(platform="win32", version_info=(3, 13), implementation=Obj(name="cpython"),
               maxsize=2**63 - 1, getwindowsversion=lambda:win)
    monkeypatch.setattr(setup, "sys", fake)
    monkeypatch.setattr(setup, "platform", Obj(machine=lambda:machine))
    monkeypatch.setattr(setup, "sysconfig", Obj(get_config_var=lambda _:gil_disabled))
    monkeypatch.setattr(ctypes, "windll", Obj(shell32=Obj(IsUserAnAdmin=lambda:elevated)), raising=False)
    if allowed:
        setup.require_client()
    else:
        with pytest.raises(RuntimeError):
            setup.require_client()


@pytest.mark.parametrize("fault", ["case", "digest", "manifest", "short"])
def test_offline_kit_rejects_changed_or_incomplete_input(fault):
    import io
    from tools import lab_setup as setup

    data = payload()
    for i in range(12):
        data[f"wheels/extra{i}-1-py3-none-any.whl"] = b"wheel"
    if fault == "case":
        data["agent/tray/Product.py"] = b"duplicate"
    if fault == "short":
        data.pop("wheels/extra0-1-py3-none-any.whl")
    buffer = io.BytesIO()
    agent_bundle.write_bundle(buffer, data, setup.KIND)
    raw = buffer.getvalue()
    if fault == "manifest":
        broken = io.BytesIO()
        with ZipFile(io.BytesIO(raw)) as original, ZipFile(broken, "w") as modified:
            for name in original.namelist():
                modified.writestr(name, b"changed" if name == setup.CATALOG else original.read(name))
        raw = broken.getvalue()
    with pytest.raises(ValueError):
        setup.read_kit(raw, "0"*64 if fault == "digest" else setup.digest(raw))


@pytest.mark.parametrize("operation", ["open", "remove"])
def test_pending_ui_prevents_opening_again_or_removal(monkeypatch, operation):
    import importlib
    from types import SimpleNamespace as Obj
    from tools import lab_setup as setup

    monkeypatch.setitem(sys.modules, "ogk_setup_core", setup)
    monkeypatch.setitem(sys.modules, "tkinter", Obj(messagebox=Obj()))
    module = importlib.import_module("tools.lab_setup_ui")
    messages = []
    submitted = []
    window = Obj(future=None, ui=Obj(poll=lambda:None), notice=Obj(configure=lambda text:messages.append(text)),
                 buttons=[], executor=Obj(submit=lambda *args:submitted.append(args)), root=None, data=None,
                 service=Obj(get=lambda:"OpenGuardKidsLab"), window=Obj(after=lambda *_:None), poll=None)
    module.SetupWindow.start(window, operation)
    assert not submitted
    assert len(messages) == 1
    assert "đang mở" in messages[0] if operation == "open" else "đóng" in messages[0]


def test_partial_provision_preserves_unknown_output(tmp_path):
    from tools import lab_setup as setup

    def fail(root, *_):
        (root / "notes.txt").write_bytes(b"preserve")
        raise RuntimeError("interrupted")

    root = tmp_path / "new"
    with pytest.raises(RuntimeError):
        setup.install(root, payload(), provision=fail)
    assert (root / "notes.txt").read_bytes() == b"preserve"
