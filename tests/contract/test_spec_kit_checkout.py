"""T001/QA06. Verify the pinned Codex integration before running its read-only checks."""

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / ".specify"
FEATURE = ROOT / "specs/001-openguard-kids-mvp"
MANIFESTS = {
    "codex": (9, "949b208db122373fd132229ad6354005e289619c26adbbe2f08aadaacef7fdb9"),
    "speckit": (13, "e44ad22d8ec7758c2f4190f06b6d966a23e1edc18541188e786d2d4273c494fe"),
}


def digest(path):
    assert path.is_file() and not path.is_symlink(), path
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_distribution():
    for name, (size, expected) in MANIFESTS.items():
        path = KIT / f"integrations/{name}.manifest.json"
        assert digest(path) == expected
        data = json.loads(path.read_bytes())
        assert data["integration"] == name and data["version"] == "1.4.8"
        assert len(data["files"]) == size
        for item, checksum in data["files"].items():
            assert digest(ROOT / item) == checksum, item


def test_checkout_has_official_codex_integration():
    check_distribution()
    assert digest(KIT / "LICENSE") == "2510b446bc1f0cf9702453075d20cd88631e20e5642658edb7325d9c1eb534f7"
    config = json.loads((KIT / "integration.json").read_bytes())
    assert config["version"] == "1.4.8"
    assert config["default_integration"] == "codex"
    assert config["integration_settings"]["codex"]["script"] == "sh"
    template = json.loads((KIT / "memory/.constitution-template.json").read_bytes())
    assert template["sha256"] == digest(KIT / "templates/constitution-template.md")
    assert template["sha256"] != digest(KIT / "memory/constitution.md")


def inputs():
    paths = [KIT / "memory/constitution.md", *FEATURE.rglob("*.md")]
    pointer = KIT / "feature.json"
    if pointer.exists():
        paths.append(pointer)
    return {path: digest(path) for path in paths}


def invoke(script, *args):
    env = dict(PATH=os.environ["PATH"], SPECIFY_FEATURE_NO_PERSIST="1",
               SPECIFY_FEATURE_DIRECTORY=FEATURE.relative_to(ROOT).as_posix())
    result = subprocess.run([KIT / "scripts/bash" / script, "--json", *args],
                            cwd=ROOT, env=env, capture_output=True, timeout=20)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


@pytest.mark.skipif(os.name != "posix" or not shutil.which("bash"), reason="needs POSIX Bash")
def test_bash_resolves_existing_feature_without_modifying_it():
    check_distribution()
    before = inputs()
    paths = invoke("check-prerequisites.sh", "--paths-only")
    assert Path(paths["REPO_ROOT"]) == ROOT
    assert paths["BRANCH"] == FEATURE.name
    for key, name in [("FEATURE_SPEC", "spec.md"), ("IMPL_PLAN", "plan.md"), ("TASKS", "tasks.md")]:
        assert Path(paths[key]) == FEATURE / name
    docs = ["research.md", "data-model.md", "contracts/", "quickstart.md"]
    required = invoke("check-prerequisites.sh", "--require-spec", "--require-tasks", "--include-tasks")
    setup = invoke("setup-tasks.sh")
    assert paths["FEATURE_DIR"] == required["FEATURE_DIR"] == setup["FEATURE_DIR"] == str(FEATURE)
    assert required["AVAILABLE_DOCS"] == docs + ["tasks.md"]
    assert setup["AVAILABLE_DOCS"] == docs
    template = KIT / "templates/tasks-template.md"
    assert Path(setup["TASKS_TEMPLATE"]) == template
    assert setup["TASKS_TEMPLATE_CONTENT"] == template.read_text(encoding="utf-8")
    assert inputs() == before
