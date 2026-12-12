"""Build an offline wheel from lab sources and exercise an isolated pip install."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
BUILD = """
import setuptools, sys
from setuptools.build_meta import build_wheel
assert int(setuptools.__version__.split('.')[0]) >= 77
build_wheel(sys.argv[1])
"""
PROBE = """
import sys
from pathlib import Path
target = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(target))
from agent.dns import service
from server import runtime
from shared import domain_categories as catalog
for module in (service, runtime, catalog):
    assert Path(module.__file__).resolve().is_relative_to(target)
assert len(catalog.load_catalog()) == 216
assert catalog.FIXTURE.resolve().is_relative_to(target)
assert (target / 'server/templates/profile_form.html').is_file()
assert (target / 'server/static/dashboard.js').is_file()
assert not (target / 'fixtures/scenarios.json').exists()
"""


def stage(source):
    paths = [ROOT / "pyproject.toml", ROOT / "fixtures/domain_categories.csv"]
    for package in ("agent", "shared", "server", "fixtures"):
        paths.extend((ROOT / package).rglob("*.py"))
    for pattern in ("templates/*.html", "static/*.css", "static/*.js"):
        paths.extend((ROOT / "server").glob(pattern))
    for path in paths:
        assert not path.is_symlink() and path.resolve().is_relative_to(ROOT)
        destination = source / path.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, destination)
    (source / "fixtures/scenarios.json").write_text("{}", encoding="utf-8")
    return {p.relative_to(ROOT).as_posix(): p for p in paths if p.name != "pyproject.toml"}


def inspect(wheel, sources):
    with zipfile.ZipFile(wheel) as archive:
        names = archive.namelist()
        assert len(names) == len(set(names))
        files = {name for name in names if ".dist-info/" not in name}
        assert files == sources.keys(), (sorted(sources.keys()-files), sorted(files-sources.keys()))
        for name, path in sources.items():
            assert archive.read(name) == path.read_bytes(), name
        assert archive.testzip() is None


def check(builder, root):
    source, target = root / "source", root / "target"
    sources = stage(source)
    subprocess.run([builder, "-I", "-B", "-c", BUILD, str(root)], cwd=source, check=True,
                   env={**os.environ, "SOURCE_DATE_EPOCH": "1704067200"},
                   stdout=subprocess.DEVNULL, timeout=60)
    wheel, = root.glob("*.whl")
    inspect(wheel, sources)
    python = [sys.executable, "-I", "-B"]
    subprocess.run([*python, "-m", "pip", "--isolated", "--disable-pip-version-check", "install",
                    "--no-index", "--no-cache-dir", "--no-compile", "--no-deps", "--target",
                    str(target), str(wheel)], cwd=root, check=True, timeout=60, stdout=subprocess.DEVNULL)
    subprocess.run([*python, "-c", PROBE, str(target)], cwd=root, check=True, timeout=30)
    print(wheel.name, hashlib.sha256(wheel.read_bytes()).hexdigest(), len(sources), "files verified")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("Run without -O and supply a Python with setuptools >=77.")
    with tempfile.TemporaryDirectory(prefix="ogk-wheel-") as folder:
        check(str(Path(sys.argv[1]).resolve(strict=True)), Path(folder))
