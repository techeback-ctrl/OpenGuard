"""T009/T020. Synthetic filesystem only, no installer, subprocess or Windows service."""
import pytest

from tools import lab_setup as setup
from test_lab_setup import fake_runtime, payload, trusted_venv

SITE = "Lib/site-packages/"
FOREIGN = ["notes.txt", "Scripts/notes.txt", "Lib/notes.txt", SITE+"notes.txt",
           SITE+"agent/tray/notes.txt", SITE+"shared/local.py", SITE+"fixtures/notes.csv",
           SITE+"unexpected/docs.txt", SITE+"pip/unrelated.py"]


def write_extra(root, name):
    path = root / name
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(b"preserve")


@pytest.mark.parametrize("name", FOREIGN)
@pytest.mark.parametrize("fail", [True, False])
def test_provision_cannot_claim_a_foreign_file_for_rollback_or_removal(tmp_path, name, fail):
    root = tmp_path / "lab"
    probes = []

    def provision(*args):
        fake_runtime(*args)
        write_extra(root, name)

    def probe(_):
        probes.append(True)
        if fail:
            raise RuntimeError("probe failed")

    with pytest.raises((ValueError, RuntimeError)):
        setup.install(root, payload(), provision=provision, probe=probe)
    assert (root / name).read_bytes() == b"preserve"
    assert not probes and not (root / setup.RECEIPT).exists()
    assert not (root / SITE / "agent/tray/product.py").exists()


@pytest.mark.parametrize("name", FOREIGN)
def test_rewritten_receipt_cannot_expand_ownership(tmp_path, name):
    root = tmp_path / "lab"
    setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    write_extra(root, name)
    receipt = root / setup.RECEIPT
    receipt.write_bytes(setup.encode_receipt(setup.inventory(root)))
    before = setup.inventory(root)
    with pytest.raises(ValueError):
        setup.uninstall(root, trusted=payload())
    assert setup.inventory(root) == before
    assert (root / name).read_bytes() == b"preserve"


@pytest.mark.parametrize("relative", [SITE, SITE+"agent", SITE+"agent/tray", SITE+"shared", SITE+"fixtures"])
def test_no_source_written_through_a_provisioned_directory_link(tmp_path, relative, monkeypatch):
    root = tmp_path / "lab"
    outside = tmp_path / "outside"
    outside.mkdir()

    def provision(*args):
        fake_runtime(*args)
        link = root / relative
        if link.exists():
            link.rmdir()
        link.parent.mkdir(exist_ok=True, parents=True)
        try:
            link.symlink_to(outside, target_is_directory=True)
        except OSError as error:
            if getattr(error, "winerror", None) != 1314:
                raise
            # Windows accounts without symlink permission use a synthetic reparse marker.
            link.mkdir()
            native = setup.attributes
            def marked(path):
                if path == link:
                    raise ValueError("reparse point")
                return native(path)
            monkeypatch.setattr(setup, "attributes", marked)

    with pytest.raises(ValueError):
        setup.install(root, payload(), provision=provision, probe=lambda _: None)
    assert not list(outside.iterdir())
    assert not list((root / relative).iterdir())


@pytest.mark.parametrize("op", ["uninstall", "launch"])
def test_missing_trusted_package_never_authorizes_mutation(tmp_path, monkeypatch, op):
    root = tmp_path / "lab"
    setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    monkeypatch.setattr(setup.subprocess, "Popen", lambda *_args, **_kwargs: pytest.fail("unexpected launch"))
    with pytest.raises(ValueError):
        if op == "uninstall":
            setup.uninstall(root, trusted=None)
        else:
            setup.launch(root, "OpenGuardKidsLab", trusted=None)
    assert (root / "Scripts/pythonw.exe").exists()


def test_directory_changed_after_verification_never_removes_an_external_copy(tmp_path, monkeypatch):
    root, outside = tmp_path / "lab", tmp_path / "outside"
    setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    real = setup.remove_owned

    def swap(*args, **kwargs):
        tray = root / SITE / "agent/tray"
        tray.rename(outside)
        try:
            tray.symlink_to(outside, target_is_directory=True)
        except OSError as error:
            if getattr(error, "winerror", None) != 1314:
                raise
            tray.mkdir()
            (tray / "product.py").write_bytes(b"# fixture")
            native = setup.attributes
            def marked(path):
                if path == tray:
                    raise ValueError("reparse point")
                return native(path)
            monkeypatch.setattr(setup, "attributes", marked)
        return real(*args, **kwargs)

    monkeypatch.setattr(setup, "remove_owned", swap)
    with pytest.raises((ValueError, OSError)):
        setup.uninstall(root, trusted=payload())
    assert (outside / "product.py").read_bytes() == b"# fixture"
    assert (root / SITE / "agent/tray/product.py").read_bytes() == b"# fixture"


@pytest.mark.parametrize("operation", ["uninstall", "rollback"])
def test_receipt_replaced_after_verification_survives_removal(tmp_path, monkeypatch, operation):
    root = tmp_path / "lab"
    real = setup.remove_owned

    def swap(*args, **kwargs):
        (root / setup.RECEIPT).write_bytes(b"other receipt")
        return real(*args, **kwargs)

    def fail(_):
        raise RuntimeError("probe failed")

    monkeypatch.setattr(setup, "remove_owned", swap)
    if operation == "uninstall":
        setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
        with pytest.raises(ValueError):
            setup.uninstall(root, trusted=payload())
    else:
        with pytest.raises((RuntimeError, ValueError)):
            setup.install(root, payload(), provision=fake_runtime, probe=fail)
    assert (root / setup.RECEIPT).read_bytes() == b"other receipt"
    assert (root / "Scripts/pythonw.exe").exists()


def wheel_runtime(directory, wheels, lock):
    fake_runtime(directory, wheels, lock)
    site = directory / SITE
    (site / "fixture").mkdir()
    (site / "fixture/__init__.py").write_bytes(b"# wheel")
    info = site / "fixture-1.dist-info"
    info.mkdir()
    (info / "RECORD").write_bytes(b"installed inventory")
    (info / "INSTALLER").write_bytes(b"pip\n")
    (directory / "Scripts/tool.py").write_bytes(b"# script")
    (directory / "Include").mkdir()


def test_wheel_files_and_generated_metadata_remain_removable(tmp_path):
    root = tmp_path / "lab"
    setup.install(root, payload(), provision=wheel_runtime, probe=lambda _: None)
    setup.uninstall(root, trusted=payload())
    assert not root.exists()


@pytest.mark.parametrize("relative", [SITE+"fixture/__init__.py", "Scripts/tool.py"])
def test_same_name_changed_wheel_content_does_not_become_owned(tmp_path, relative):
    root = tmp_path / "lab"

    def provision(*args):
        wheel_runtime(*args)
        (root / relative).write_bytes(b"foreign")

    with pytest.raises(ValueError):
        setup.install(root, payload(), provision=provision, probe=lambda _: None)
    assert (root / relative).read_bytes() == b"foreign"
    assert not (root / setup.RECEIPT).exists()


@pytest.mark.parametrize("action", ["add", "replace"])
def test_runtime_tree_cannot_change_while_sources_are_copied(tmp_path, monkeypatch, action):
    root = tmp_path / "lab"
    real = setup.materialize
    target = root / "Scripts" / ("pythonw.exe" if action == "replace" else "pip3.13.exe")

    def inject(base, name, raw):
        real(base, name, raw)
        if name == "agent/tray/product.py":
            target.write_bytes(b"not from provision")

    monkeypatch.setattr(setup, "materialize", inject)
    with pytest.raises(ValueError):
        setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    assert target.read_bytes() == b"not from provision"
    assert not (root / setup.RECEIPT).exists()


def test_changed_receipt_is_not_removed_when_final_check_fails(tmp_path, monkeypatch):
    root = tmp_path / "lab"
    real = setup.verify

    def changed(folder, *, trusted):
        (folder / setup.RECEIPT).write_bytes(b"not from setup")
        real(folder, trusted=trusted)

    monkeypatch.setattr(setup, "verify", changed)
    with pytest.raises(ValueError):
        setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    assert (root / setup.RECEIPT).read_bytes() == b"not from setup"
    assert (root / "Scripts/pythonw.exe").exists()


@pytest.mark.parametrize("name", ["Scripts/python.exe", "Scripts/pythonw.exe", "pyvenv.cfg"])
def test_rewritten_receipt_cannot_authorize_another_interpreter(tmp_path, monkeypatch, name):
    root = tmp_path / "lab"
    setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    (root / name).write_bytes(b"home = OTHER\ninclude-system-site-packages = true\n")
    (root / setup.RECEIPT).write_bytes(setup.encode_receipt(setup.inventory(root)))
    calls = []
    monkeypatch.setattr(setup.subprocess, "Popen", lambda *args, **kwargs: calls.append(args))
    with pytest.raises(ValueError):
        setup.launch(root, "OpenGuardKidsLab", trusted=payload())
    assert not calls
    with pytest.raises(ValueError):
        setup.uninstall(root, trusted=payload())
    assert (root / name).exists()
