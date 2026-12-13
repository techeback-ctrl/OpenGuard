"""Structural checks for the existing 001 acceptance matrix, never a product verdict."""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FEATURE = ROOT / "specs/001-openguard-kids-mvp"


def read(name):
    return (FEATURE / name).read_text(encoding="utf-8")


def tasks():
    return re.findall(r"^- \[[ xX]\] (T\d{3}) (.+)$", read("tasks.md"), re.M)


def primary():
    lines = read("traceability.md").splitlines()
    return [[s.strip() for s in line.split("|")[1:-1]]
            for line in lines if re.match(r"^\| FR-\d{3} \|", line)]


def test_primary_trace_is_bidirectional():
    checklist = dict(tasks())
    assert [t for t, _ in tasks()] == [f"T{i:03}" for i in range(1, 91)]
    spec = read("spec.md")
    rows = primary()
    assert [row[0] for row in rows] == [f"FR-{i:03}" for i in range(1, 45)]
    assert [row[0] for row in rows] == re.findall(r"^- \*\*(FR-\d{3}) ", spec, re.M)
    assert [row[4] for row in rows] == sorted(re.findall(r"^- \*\*(AC-\d{3}) ", spec, re.M))
    pairs = set()
    for fr, _, priority, story, ac, _, links, _ in rows:
        assert ac == fr.replace("FR-", "AC-")
        owners = re.findall(r"T\d{3}", links)
        assert len(owners) == (2 if priority == "MUST" else 1)
        for owner in owners:
            assert fr in checklist[owner]
            if priority == "MUST":
                assert f"[{story}]" in checklist[owner]
            pairs.add((owner, fr))
    assert pairs == {(t, fr) for t, entry in checklist.items()
                     for fr in re.findall(r"FR-\d{3}", entry)}


def must_index():
    return re.findall(r"^\| `(AC-\d{3})` \| ([^|]+) \| ([^|]+) \|$",
                      read("traceability.md"), re.M)


def test_must_index_resolves_to_executable_tests():
    rows = must_index()
    must = [row[4] for row in primary() if row[2] == "MUST"]
    assert len(must) == 41
    assert [ac for ac, _, _ in rows] == must
    for ac, links, limit in rows:
        files = re.findall(r"\(\.\./\.\./(tests/[\w/]+/test_\w+\.py)\)", links)
        assert files and len(files) == links.count("](") and limit.strip(), ac
        for path in files:
            module = ast.parse((ROOT / path).read_text(encoding="utf-8"))
            assert any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                       and n.name.startswith("test_") for n in ast.walk(module)), path


def test_must_red_and_implementation_use_the_same_indexed_tests():
    checklist = dict(tasks())
    by_ac = {ac: set(re.findall(r"\(\.\./\.\./(tests/[^)]+)\)", links))
             for ac, links, _ in must_index()}
    failures = {}
    for _, _, priority, _, ac, entry, owners, _ in primary():
        if priority != "MUST":
            continue
        red, implementation = re.findall(r"T\d{3}", owners)
        assert "Viết test RED" in checklist[red] and "chạy lại" in checklist[implementation]
        paths = [re.findall(r"tests/[\w/]+\.py", text)
                 for text in (entry, checklist[red], checklist[implementation])]
        matrix, before, after = paths
        if not matrix or matrix != before or matrix != after or set(matrix) - by_ac[ac]:
            failures[ac] = (red, implementation, paths, sorted(set(matrix) - by_ac[ac]))
    assert not failures, failures


def test_implementing_tasks_cite_logical_fields_without_aliases():
    table = read("data-model.md").split("| Entity | Logical attributes | Constraints |")[1]
    entities = re.findall(r"^\| (\w+) \| ([^|]+) \|", table.split("\n\n")[0], re.M)
    assert len(entities) == 15
    expected = {f"{entity}.{field.strip()}" for entity, fields in entities
                for field in fields.split(",")}
    implementing = [line for _, line in tasks() if "Hiện thực/hoàn thiện" in line]
    cited = {field for task in implementing
             for field in re.findall(r"\[`([^`]+)`\]\(data-model.md\)", task)}
    assert cited == expected
