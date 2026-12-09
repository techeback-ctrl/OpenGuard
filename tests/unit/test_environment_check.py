"""T002 dependency/environment checker: synthetic inputs, no native actions."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "tools/check_environment.py"
SPEC = importlib.util.spec_from_file_location("ogk_environment", SCRIPT)
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


def facts(**changes):
    return {"python": [3, 13, 5], "system": "Linux", "machine": "x86_64",
            "bits": 64, "windows_major": None, "windows_build": None,
            "windows_product_type": None, "sqlite": "3.46.1", "tls12": True,
            **changes}


def installed(name, modules):
    return {"version": "1.0", "status": "PASS", "reason": "import_ok"}


def check(report, name):
    return next(item for item in report["checks"] if item["name"] == name)


def test_server_profile_checks_only_approved_core_stack():
    probe = Mock(side_effect=installed)
    report = CHECK.evaluate("server", facts(), probe)
    assert report["status"] == "PASS"
    assert [call.args[0] for call in probe.call_args_list] == [
        "fastapi", "uvicorn", "SQLAlchemy"]
    assert report["scope"] == "dependency smoke only; no product acceptance"
    assert report["native_acceptance"] == "NOT RUN"


def test_agent_on_linux_never_probes_pywin32():
    probe = Mock(side_effect=installed)
    report = CHECK.evaluate("agent", facts(), probe)
    assert report["status"] == "BLOCKED"
    assert check(report, "pywin32")["reason"] == "windows_target_required"
    assert [call.args[0] for call in probe.call_args_list] == ["psutil"]


@pytest.mark.parametrize("build", [19045, 22631])
def test_supported_windows_shape_is_not_native_acceptance(build):
    report = CHECK.evaluate("agent", facts(system="Windows", machine="AMD64",
        windows_major=10, windows_build=build, windows_product_type=1), installed)
    assert report["status"] == "PASS"
    assert check(report, "pywin32")["status"] == "PASS"
    assert report["native_acceptance"] == "NOT RUN"


@pytest.mark.parametrize("changes", [{"bits": 32}, {"machine": "ARM64"},
    {"windows_build": 9600}, {"windows_product_type": 3}, {"windows_build": None}])
def test_wrong_windows_shape_blocks(changes):
    host = facts(system="Windows", machine="AMD64", windows_major=10,
                 windows_build=19045, windows_product_type=1)
    host.update(changes)
    report = CHECK.evaluate("agent", host, installed)
    assert report["status"] == "BLOCKED"
    assert check(report, "agent_platform")["status"] == "BLOCKED"


def test_old_python_blocks_without_importing_dependencies():
    probe = Mock(side_effect=installed)
    report = CHECK.evaluate("server", facts(python=[3, 10, 9]), probe)
    assert report["status"] == "BLOCKED"
    assert check(report, "python")["reason"] == "python_3_11_required"
    probe.assert_not_called()


def test_missing_distribution_is_blocked():
    def probe(name, modules):
        return {"version": None, "status": "BLOCKED", "reason": "distribution_missing"}
    report = CHECK.evaluate("server", facts(), probe)
    assert report["status"] == "BLOCKED"
    assert check(report, "fastapi")["reason"] == "distribution_missing"


def test_import_failure_overrides_blocked():
    def probe(name, modules):
        return {"version": "1", "status": "FAIL", "reason": "import_failed"}
    assert CHECK.evaluate("agent", facts(), probe)["status"] == "FAIL"


def test_missing_sqlite_or_tls_blocks_server():
    for changes in ({"sqlite": None}, {"tls12": False}):
        assert CHECK.evaluate("server", facts(**changes), installed)["status"] == "BLOCKED"


def test_probe_missing_metadata(monkeypatch):
    def missing(name):
        raise CHECK.metadata.PackageNotFoundError(name)
    monkeypatch.setattr(CHECK.metadata, "version", missing)
    result = CHECK.probe_dependency("fastapi", ("fastapi",))
    assert result == {"version": None, "status": "BLOCKED", "reason": "distribution_missing"}


def test_probe_failed_import_is_sanitized(monkeypatch):
    monkeypatch.setattr(CHECK.metadata, "version", lambda name: "1.2")
    run = Mock(return_value=subprocess.CompletedProcess([], 1, "PRIVATE", "SECRET"))
    monkeypatch.setattr(CHECK.subprocess, "run", run)
    result = CHECK.probe_dependency("fastapi", ("fastapi",))
    assert result == {"version": "1.2", "status": "FAIL", "reason": "import_failed"}
    assert "PRIVATE" not in json.dumps(result) and "SECRET" not in json.dumps(result)


def test_probe_timeout_is_not_pass(monkeypatch):
    monkeypatch.setattr(CHECK.metadata, "version", lambda name: "1.2")
    monkeypatch.setattr(CHECK.subprocess, "run", Mock(side_effect=subprocess.TimeoutExpired([], 10)))
    assert CHECK.probe_dependency("fastapi", ("fastapi",))["reason"] == "import_timeout"


def test_cli_invalid_profile_rejected():
    run = subprocess.run([sys.executable, str(SCRIPT), "--profile", "unknown"],
                         capture_output=True, text=True, timeout=10)
    assert run.returncode == 2
    assert "invalid choice" in run.stderr


@pytest.mark.parametrize("status, code", [("PASS", 0), ("FAIL", 1), ("BLOCKED", 2)])
def test_cli_status_exit(monkeypatch, capsys, status, code):
    monkeypatch.setattr(sys, "argv", [str(SCRIPT), "--profile", "server"])
    monkeypatch.setattr(CHECK, "system_facts", facts)
    monkeypatch.setattr(CHECK, "evaluate", lambda *args: {"status": status})
    assert CHECK.main() == code
    assert json.loads(capsys.readouterr().out) == {"status": status}


def test_probe_launch_failure_is_not_pass(monkeypatch):
    monkeypatch.setattr(CHECK.metadata, "version", lambda name: "1.2")
    monkeypatch.setattr(CHECK.subprocess, "run", Mock(side_effect=OSError("private path")))
    assert CHECK.probe_dependency("fastapi", ("fastapi",)) == {
        "version": "1.2", "status": "FAIL", "reason": "probe_launch_failed"}


def test_import_audit_guard_denies_simulated_socket_event():
    code = CHECK.IMPORT_SCRIPT + '\nsys.audit("socket.__new__", None)\n'
    run = subprocess.run([sys.executable, "-I", "-B", "-c", code],
                         capture_output=True, text=True, timeout=10)
    assert run.returncode != 0
    assert "side effect denied during smoke check" in run.stderr
