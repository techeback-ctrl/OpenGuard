"""T002 03A: offline lock checks with synthetic, never-installed wheels."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest
from packaging.tags import Tag

from tools import check_dependency_lock as check

SCRIPT = Path(__file__).resolve().parents[2] / "tools/check_dependency_lock.py"


def target(profile="server", python="3.13"):
    linux = profile == "server"
    sys_platform = "linux" if linux else "win32"
    machine = "x86_64" if linux else "AMD64"
    return check.Target("linux-x86_64" if linux else "windows-amd64", python,
        frozenset({Tag("py3", "none", "any"), Tag("cp313", "cp313",
            "manylinux_2_17_x86_64" if linux else "win_amd64")}),
        {"sys_platform": sys_platform, "platform_system": "Linux" if linux else "Windows",
         "platform_machine": machine, "python_version": python,
         "python_full_version": python + ".5", "implementation_name": "cpython"})


def make_wheel(folder, name, version="1.0", tag="py3-none-any", requires=(),
               metadata_name=None, requires_python=">=3.11"):
    normalized = name.replace("-", "_")
    path = folder / f"{normalized}-{version}-{tag}.whl"
    meta = f"Metadata-Version: 2.3\nName: {metadata_name or name}\nVersion: {version}\n"
    if requires_python:
        meta += f"Requires-Python: {requires_python}\n"
    meta += "".join(f"Requires-Dist: {req}\n" for req in requires)
    with ZipFile(path, "w") as wheel:
        wheel.writestr(f"{normalized}-{version}.dist-info/METADATA", meta + "\n")
    return path


def line(path, name, version="1.0"):
    return f"{name}=={version} --hash=sha256:{hashlib.sha256(path.read_bytes()).hexdigest()}"


def write_lock(path, lines, host=None, profile="server"):
    host = host or target(profile)
    path.write_text(f"# ogk-lock: {profile}-{host.platform}-cp{host.python.replace('.', '')}\n"
                    + "\n".join(lines) + "\n", encoding="utf-8")


def fixture(tmp_path, profile="server", dependency=None):
    folder = tmp_path / "wheels"
    folder.mkdir()
    names = ("fastapi", "uvicorn", "sqlalchemy") if profile == "server" else ("psutil", "pywin32")
    paths = {name: make_wheel(folder, name, requires=dependency or () if name == names[0] else ())
             for name in names}
    lock = tmp_path / "requirements.lock"
    write_lock(lock, [line(paths[n], n) for n in names], profile=profile)
    return lock, folder, paths


def run(lock, folder, profile="server", host=None):
    return check.evaluate(profile, lock, folder, host or target(profile))


@pytest.mark.parametrize("profile", ["server", "agent"])
def test_valid_fixture_is_integrity_only(tmp_path, profile):
    lock, folder, _ = fixture(tmp_path, profile)
    result = run(lock, folder, profile)
    assert result["status"] == "PASS"
    assert result["provenance"] == result["vulnerability_audit"] == "NOT RUN"
    assert result["native_acceptance"] == "NOT RUN"
    assert result["installation"] == "NOT RUN"


@pytest.mark.parametrize("bad", ["fastapi>=1.0", "fastapi==1.*", "fastapi==1.0",
    "fastapi==1.0 --hash=sha256:abcd", "fastapi @ https://example.invalid/pkg.whl",
    "--extra-index-url https://example.invalid", "-r other.txt", "fastapi[standard]==1.0",
    "fastapi==1.0 --hash=sha256:" + "a" * 64 + "; sys_platform == 'win32'"])
def test_unresolved_or_unsafe_lock_line_fails(tmp_path, bad):
    lock, folder, _ = fixture(tmp_path)
    with lock.open("a") as stream:
        stream.write(bad + "\n")
    assert run(lock, folder)["status"] == "FAIL"


def test_duplicate_name_fails(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    with lock.open("a") as stream:
        stream.write(line(paths["fastapi"], "FastAPI") + "\n")
    assert run(lock, folder)["status"] == "FAIL"


def test_missing_required_root_fails(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    paths["uvicorn"].unlink()
    write_lock(lock, [line(paths[n], n) for n in ("fastapi", "sqlalchemy")])
    assert run(lock, folder)["status"] == "FAIL"


def test_missing_lock_or_wheel_is_blocked(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    paths["fastapi"].unlink()
    assert run(lock, folder)["status"] == "BLOCKED"
    lock.unlink()
    assert run(lock, folder)["status"] == "BLOCKED"


def test_wrong_target_header_blocks(tmp_path):
    lock, folder, _ = fixture(tmp_path)
    assert run(lock, folder, host=target(python="3.12"))["status"] == "BLOCKED"


def test_cross_profile_host_blocks(tmp_path):
    lock, folder, _ = fixture(tmp_path)
    assert run(lock, folder, host=target("agent"))["status"] == "BLOCKED"


def test_wrong_hash_fails(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    with paths["fastapi"].open("ab") as stream:
        stream.write(b"changed")
    assert run(lock, folder)["status"] == "FAIL"


def test_wrong_wheel_platform_fails(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    paths["fastapi"].unlink()
    paths["fastapi"] = make_wheel(folder, "fastapi", tag="cp313-cp313-win_amd64")
    write_lock(lock, [line(p, n) for n, p in paths.items()])
    assert run(lock, folder)["status"] == "FAIL"


def test_metadata_identity_fails(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    paths["fastapi"] = make_wheel(folder, "fastapi", metadata_name="not-fastapi")
    write_lock(lock, [line(p, n) for n, p in paths.items()])
    assert run(lock, folder)["status"] == "FAIL"


def test_metadata_python_constraint_fails(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    paths["fastapi"] = make_wheel(folder, "fastapi", requires_python=">=3.14")
    write_lock(lock, [line(p, n) for n, p in paths.items()])
    assert run(lock, folder)["status"] == "FAIL"


def test_active_dependency_missing_fails(tmp_path):
    lock, folder, _ = fixture(tmp_path, dependency=("demo-child>=1",))
    assert run(lock, folder)["status"] == "FAIL"


def test_active_dependency_wrong_version_fails(tmp_path):
    lock, folder, paths = fixture(tmp_path, dependency=("demo-child>=2",))
    paths["demo-child"] = make_wheel(folder, "demo-child")
    write_lock(lock, [line(p, n) for n, p in paths.items()])
    assert run(lock, folder)["status"] == "FAIL"


def test_active_and_inactive_markers(tmp_path):
    lock, folder, paths = fixture(tmp_path, dependency=(
        "demo-child>=1; sys_platform == 'linux'", "pywin32; sys_platform == 'win32'"))
    paths["demo-child"] = make_wheel(folder, "demo-child")
    write_lock(lock, [line(p, n) for n, p in paths.items()])
    assert run(lock, folder)["status"] == "PASS"


def test_transitive_extra_expands_dependencies(tmp_path):
    lock, folder, paths = fixture(tmp_path, dependency=("demo-child[extra]>=1",))
    paths["demo-child"] = make_wheel(folder, "demo-child", requires=("demo-extra; extra == 'extra'",))
    write_lock(lock, [line(p, n) for n, p in paths.items()])
    assert run(lock, folder)["status"] == "FAIL"
    paths["demo-extra"] = make_wheel(folder, "demo-extra")
    write_lock(lock, [line(p, n) for n, p in paths.items()])
    assert run(lock, folder)["status"] == "PASS"


def test_unreachable_package_fails(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    paths["unrelated"] = make_wheel(folder, "unrelated")
    write_lock(lock, [line(p, n) for n, p in paths.items()])
    assert run(lock, folder)["status"] == "FAIL"


def test_unlisted_wheel_fails(tmp_path):
    lock, folder, _ = fixture(tmp_path)
    make_wheel(folder, "unlisted")
    assert run(lock, folder)["status"] == "FAIL"


def test_direct_url_in_metadata_fails(tmp_path):
    lock, folder, _ = fixture(tmp_path, dependency=("demo-child @ https://example.invalid/a.whl",))
    result = run(lock, folder)
    assert result["status"] == "FAIL"
    assert "example.invalid" not in json.dumps(result)


def test_sdist_or_unexpected_file_fails(tmp_path):
    lock, folder, _ = fixture(tmp_path)
    (folder / "other.tar.gz").write_bytes(b"not a wheel")
    assert run(lock, folder)["status"] == "FAIL"


def test_cli_missing_lock_is_blocked(tmp_path):
    result = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--profile", "server",
        "--lock", str(tmp_path / "absent.lock"), "--wheelhouse", str(tmp_path)],
        capture_output=True, text=True, timeout=10)
    assert result.returncode == 2
    assert json.loads(result.stdout)["status"] == "BLOCKED"


def test_server_forbids_pywin32_even_if_referenced(tmp_path):
    lock, folder, paths = fixture(tmp_path, dependency=("pywin32",))
    paths["pywin32"] = make_wheel(folder, "pywin32")
    write_lock(lock, [line(p, n) for n, p in paths.items()])
    assert run(lock, folder)["issues"] == ["windows_dependency_in_server_lock"]


def test_agent_requires_pywin32(tmp_path):
    lock, folder, paths = fixture(tmp_path, "agent")
    paths["pywin32"].unlink()
    write_lock(lock, [line(paths["psutil"], "psutil")], profile="agent")
    assert run(lock, folder, "agent")["issues"] == ["required_root_missing"]


def test_malformed_wheel_with_matching_hash_fails(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    paths["fastapi"].write_bytes(b"not a zip")
    write_lock(lock, [line(p, n) for n, p in paths.items()])
    assert run(lock, folder)["status"] == "FAIL"


def test_duplicate_wheel_fails(tmp_path):
    lock, folder, paths = fixture(tmp_path)
    duplicate = folder / "fastapi-1.0-1-py3-none-any.whl"
    duplicate.write_bytes(paths["fastapi"].read_bytes())
    assert run(lock, folder)["status"] == "FAIL"


def test_old_python_blocks(tmp_path):
    lock, folder, _ = fixture(tmp_path)
    assert run(lock, folder, host=target(python="3.10"))["status"] == "BLOCKED"


def test_dependency_cycle_terminates(tmp_path):
    lock, folder, paths = fixture(tmp_path, dependency=("demo-child",))
    paths["demo-child"] = make_wheel(folder, "demo-child", requires=("fastapi",))
    write_lock(lock, [line(p, n) for n, p in paths.items()])
    assert run(lock, folder)["status"] == "PASS"


def test_agent_marker_does_not_include_linux_only_dependency(tmp_path):
    lock, folder, _ = fixture(tmp_path, "agent", dependency=("demo-child; sys_platform == 'linux'",))
    assert run(lock, folder, "agent")["status"] == "PASS"


def test_validator_development_dependency_declared():
    import tomllib
    from packaging.requirements import Requirement
    metadata = tomllib.loads((SCRIPT.parents[1] / "pyproject.toml").read_text(encoding="utf-8"))
    test_dependencies = metadata["project"]["optional-dependencies"]["test"]
    assert "packaging" in {Requirement(item).name.lower() for item in test_dependencies}
    assert metadata["project"]["dependencies"] == []
