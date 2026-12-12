"""Check the distributable Lab candidate separately from the T002 core profile."""
from pathlib import Path
from zipfile import ZipFile

import pytest

from tools import agent_bundle, check_dependency_lock as check
from test_dependency_lock import target, make_wheel, write_lock, line

ROOT = Path(__file__).resolve().parents[2]
LOCK = "requirements/agent-lab-windows-amd64-cp313.lock"
PROFILE = "agent-lab"
ROOTS = {"psutil", "pywin32", "websockets", "dnslib", "cryptography", "pydantic", "tzdata"}


def test_handover_contains_one_closure_for_agent_and_no_server_dependencies(tmp_path):
    path = tmp_path / "agent.zip"
    agent_bundle.build(ROOT, path)
    with ZipFile(path) as archive:
        assert LOCK in archive.namelist()
        assert archive.read(LOCK) == (ROOT / LOCK).read_bytes()
        assert "agent/tray/child_dashboard.py" in archive.namelist()
        assert "shared/pairing.py" in archive.namelist()
    resolved = check.read_pins(ROOT / LOCK, check.target_header(PROFILE, target("agent")))
    assert set(resolved) == ROOTS | {"annotated-types", "pydantic-core", "typing-extensions",
                                    "typing-inspection", "cffi", "pycparser"}
    assert not check.known_advisory_matches(resolved)
    assert len({pin.digest for pin in resolved.values()}) == len(resolved)


def test_old_transport_lock_cannot_pass_for_lab_runtime(tmp_path):
    lock = ROOT / "docs/evidence/t002-network-transport/agent/runtime/requirements.lock"
    result = check.evaluate(PROFILE, lock, tmp_path, target("agent"))
    assert result["status"] == "BLOCKED"
    assert result["issues"] == ["lock_target_not_matched"]


@pytest.mark.parametrize("missing", [None, *sorted(ROOTS)])
def test_profile_has_all_runtime_roots_without_changing_core(tmp_path, missing):
    assert check.selected_roots("agent", True) == {"psutil", "pywin32", "websockets"}
    wheels = tmp_path / "wheels"
    wheels.mkdir()
    lock = tmp_path / "lab.lock"
    lines = []
    for name in sorted(ROOTS - {missing}):
        version = "17.4" if name == "websockets" else "1.0"
        lines.append(line(make_wheel(wheels, name, version), name, version))
    write_lock(lock, lines, target("agent"), PROFILE)
    result = check.evaluate(PROFILE, lock, wheels, target("agent"))
    assert result["status"] == ("FAIL" if missing else "PASS")
    assert result["issues"] == (["required_root_missing"] if missing else [])
    assert result["native_acceptance"] == result["installation"] == "NOT RUN"


def test_cross_target_uses_windows_marker_environment_and_exact_tags():
    from packaging.tags import Tag

    host = check.windows_agent_target()
    assert host.env["os_name"] == "nt" and host.env["sys_platform"] == "win32"
    assert host.python == "3.13" and host.env["platform_machine"] == "AMD64"
    assert Tag("cp311", "abi3", "win_amd64") in host.tags
    assert Tag("cp313", "cp313", "win_amd64") in host.tags
    assert Tag("py3", "none", "any") in host.tags
    assert not any(t.platform in ("win32", "win_arm64") for t in host.tags)
    assert Tag("cp313", "cp313t", "win_amd64") not in host.tags


def test_offline_kit_rejects_missing_or_unpinned_wheels_before_writing(tmp_path):
    output = tmp_path / "offline.zip"
    wheels = tmp_path / "wheels"
    wheels.mkdir()
    with pytest.raises(ValueError, match="locked_wheel_missing"):
        agent_bundle.build(ROOT, output, wheelhouse=wheels)
    assert not output.exists()
    make_wheel(wheels, "websockets", "17.4")
    with pytest.raises(ValueError, match="wheel_hash_mismatch"):
        agent_bundle.build(ROOT, output, wheelhouse=wheels)
    assert not output.exists()


def test_deterministic_offline_kit_keeps_dependencies_separate_from_source(tmp_path):
    import shutil

    root, wheels = tmp_path / "source", tmp_path / "wheels"
    wheels.mkdir()
    for name in agent_bundle.FIXED:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, root / name)
    lines = []
    for name in sorted(ROOTS):
        version = "17.4" if name == "websockets" else "1.0"
        lines.append(line(make_wheel(wheels, name, version), name, version))
    write_lock(root / LOCK, lines, target("agent"), PROFILE)
    first, second = tmp_path / "one.zip", tmp_path / "two.zip"
    result = agent_bundle.build(root, first, wheelhouse=wheels)
    assert result == agent_bundle.build(root, second, wheelhouse=wheels)
    assert first.read_bytes() == second.read_bytes()
    assert result["kind"] == "windows-agent-offline-lab" and not result["installable"]
    with ZipFile(first) as archive:
        for path in wheels.iterdir():
            assert archive.read("wheels/" + path.name) == path.read_bytes()
        assert not any("tooling" in name or name.startswith("server/") for name in archive.namelist())
