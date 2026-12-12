"""Trusted CPython and wheel layout for the offline Windows Lab installer."""
import hashlib
import io
import sys
import sysconfig
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile

SITE = "Lib/site-packages/"
GENERATED = object()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def wheel_layout(archive, *, bootstrap=False):
    """Derive the installed files from trusted wheels, never from a writable RECORD."""
    layout = {}
    for member in archive.namelist():
        if member.endswith("/"):
            continue
        if member.endswith(".dist-info/RECORD"):
            base = SITE + member.rpartition("/")[0]
            for name in ("RECORD", "INSTALLER", "REQUESTED"):
                layout[base + "/" + name] = GENERATED
            continue
        if ".data/" in member:
            prefix, separator, script = member.partition(".data/scripts/")
            if not separator or "/" in prefix or "/" in script:
                raise ValueError("Unexpected wheel layout")
            path = "Scripts/" + script
        else:
            path = SITE + member
        layout[path] = digest(archive.read(member))
        if bootstrap and path.endswith(".py"):
            folder, _, file = path.rpartition("/")
            layout[f"{folder}/__pycache__/{file[:-3]}.{sys.implementation.cache_tag}.pyc"] = GENERATED
    return layout


class PythonSetupError(RuntimeError):
    """The trusted host interpreter lacks a required installation component."""


def bootstrap_layout(*, installing=False):
    # venv uses the pip wheel bundled with the trusted host interpreter.
    folder = Path(sysconfig.get_path("stdlib")) / "ensurepip/_bundled"
    wheels = list(folder.glob("pip-*.whl"))
    if installing:
        import ensurepip

        name = "pip-" + ensurepip.version()
        if wheels != [folder / (name + "-py3-none-any.whl")]:
            raise ValueError("Expected the bundled pip wheel")
        info = SITE + name + ".dist-info/"
        required = {SITE + "pip/__init__.py", SITE + "pip/__main__.py",
                    info + "WHEEL", info + "METADATA", info + "RECORD"}
        layout = pip_layout(wheels[0].read_bytes())
        if not required <= layout.keys():
            raise ValueError("Incomplete pip")
        return layout
    if len(wheels) != 1:
        return {}
    return pip_layout(wheels[0].read_bytes())


@lru_cache(maxsize=1)
def pip_layout(raw):
    with ZipFile(io.BytesIO(raw)) as archive:
        if archive.testzip() is not None:
            raise ValueError("Damaged pip wheel")
        return wheel_layout(archive, bootstrap=True)


def interpreter_layout(installing):
    try:
        import venv

        if not callable(venv.EnvBuilder):
            raise ValueError("Missing venv")
        files = bootstrap_layout(installing=installing).copy()
        scripts = Path(venv.__file__).parent / "scripts/nt"
        for name, launcher in (("python", "venvlauncher"), ("pythonw", "venvwlauncher")):
            raw = (scripts / (launcher + ".exe")).read_bytes()
            if not raw:
                raise ValueError("Missing launcher")
            files[f"Scripts/{name}.exe"] = digest(raw)
        return files
    except Exception:
        raise PythonSetupError("Incomplete Python installation") from None
