"""T002: verify a non-enforcing, installable Python foundation."""
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = ("agent", "server", "shared")


def project_metadata():
    path = ROOT / "pyproject.toml"
    assert path.is_file(), "T002 requires project packaging metadata"
    return tomllib.loads(path.read_text(encoding="utf-8"))


def test_project_metadata():
    metadata = project_metadata()["project"]
    assert metadata["name"] == "openguard-kids"
    assert metadata["requires-python"] == ">=3.11"
    assert metadata["dependencies"] == []


def test_wire_modules_are_discovered_as_regular_packages():
    discovery = project_metadata()["tool"]["setuptools"]["packages"]["find"]
    assert discovery["namespaces"] is False
    assert "agent.*" in discovery["include"]
    for package in ("agent", "server", "shared"):
        for source in (ROOT / package).rglob("*.py"):
            assert (source.parent / "__init__.py").is_file(), source.relative_to(ROOT)


def test_wheel_includes_only_required_catalog_data():
    settings = project_metadata()["tool"]["setuptools"]
    assert "fixtures" in settings["packages"]["find"]["include"]
    assert (ROOT / "fixtures" / "__init__.py").is_file()
    assert settings["package-data"]["fixtures"] == ["domain_categories.csv"]
    assert settings["include-package-data"] is False


def test_pytest_configuration():
    config = project_metadata()["tool"]["pytest"]["ini_options"]
    assert config["testpaths"] == ["tests"]
    assert "--strict-markers" in config["addopts"]
    assert "--strict-config" in config["addopts"]


@pytest.mark.parametrize("package", PACKAGES)
def test_package_import_is_inert(package, tmp_path):
    path = ROOT / package / "__init__.py"
    assert path.is_file(), f"T002 requires the {package} package"
    script = '''
import importlib
import os
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
def guard(event, args):
    if event in {"socket.__new__", "subprocess.Popen", "os.system"}:
        raise AssertionError(event)
    if event == "open" and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
        raise AssertionError("write during import")
sys.addaudithook(guard)
module = importlib.import_module(sys.argv[2])
assert Path(module.__file__).resolve() == Path(sys.argv[3]).resolve()
'''
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-c", script, str(ROOT), package, str(path)],
        cwd=tmp_path, capture_output=True, text=True, timeout=10,
    )
    assert result.returncode == 0, result.stderr
    assert not result.stdout and not result.stderr
    assert list(tmp_path.iterdir()) == []
