"""Guard the native CI gates against duplicated or malformed workflow steps."""
from pathlib import Path
import json
import re


WORKFLOW = (
    Path(__file__).resolve().parents[2]
    / ".github" / "workflows" / "windows-native-foundation.yml"
)
MATRIX = (
    "recovery", "focused", "loopback", "handover-contract-unit",
    "handover-a", "handover-b", "handover-c",
)


def source():
    return WORKFLOW.read_text(encoding="utf-8")


def named_steps(workflow):
    return re.findall(r"^      - name: (.+)$", workflow, re.MULTILINE)


def step(workflow, name):
    start = "      - name: " + name + "\n"
    assert workflow.count(start) == 1
    return workflow.split(start, 1)[1].split("\n      - ", 1)[0]


def test_native_matrix_and_no_duplicated_steps():
    workflow = source()
    assert "workflow_dispatch:" in workflow and "\n  push:" not in workflow
    assert 'fromJSON(inputs.suite' in workflow
    assert 'inputs.suite == \'all\'' in workflow
    assert json.dumps(list(MATRIX), separators=(",", ":")) in workflow
    names = named_steps(workflow)
    assert len(names) == len(set(names)), "Duplicate native workflow steps"
    assert not any(line.startswith(")") for line in workflow.splitlines())
    assert all(
        "if: matrix.suite" not in line or line.startswith("        if:")
        for line in workflow.splitlines()
    ), "Workflow configuration embedded in a script"


def test_ephemeral_diagnostics_and_acceptance_gate():
    workflow = source()
    diagnostics = step(workflow, "Read only hosted TCP and UDP ephemeral pool diagnostics")
    assert r"':\s*(\d+)\s*$'" in diagnostics
    assert r"'^\s*(\d+)\s+(\d+)\s*\*?\s*$'" in diagnostics
    assert "show dynamicport" in diagnostics and "show excludedportrange" in diagnostics
    gate = step(workflow, "Exhausted ephemeral candidates RED GREEN and 100 socket lifecycles")
    assert "-notmatch '4 failed'" in gate
    assert "Expected four specifically diagnosed exhausted TCP-candidate RED failures" in gate
    assert "git restore --source=HEAD --worktree -- agent/dns/listener.py" in gate
    assert "git diff --exit-code" in gate
    assert "$suite.tests -ne '8'" in gate
    assert "$suite.skipped -ne '0'" in gate
    assert "DNS real socket lifecycle receipt: IPv4=50 IPv6=50 UDP=100 TCP=100 closed=200" in gate


def test_twenty_five_runtime_repetitions_remain_mandatory():
    workflow = source()
    runtime = step(workflow, "Five WSS restart and ten Activity Report acceptance repetitions")
    stopwatch = step(workflow, "Native quota command and stopwatch (ten independent repetitions)")
    assert "$iteration -le 10" in runtime and "$iteration -gt 5" in runtime
    assert "if ($index -eq 0) { 5 } else { 10 }" in runtime
    assert "$iteration -le 10" in stopwatch
    for body in (runtime, stopwatch):
        assert "$suite.tests -ne '1'" in body
        assert "$suite.skipped -ne '0'" in body
        assert "if ($failed) { exit 1 }" in body
