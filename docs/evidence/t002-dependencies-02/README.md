# T002 / Increment 02 — Dependency & Environment Validation (2026-12-09)

**Disposition: local implementation and scoped dependency checks PASS; Windows Agent BLOCKED; T002 IN PROGRESS.** Owner instructed this isolated increment, not a new task/FR/AC. Base `8b58cef5e13725c4461d3e9904e6d42b88a8d9ab`, branch `001-openguard-kids-mvp`, Constitution v0.1.34. No change to approved stack, design, contracts or mandatory gates. Developer self-check only, no independent reviewer or product AC acceptance.

## Scope and traceability
T002 SETUP / Plan Technical Context / IV.1–IV.5, IV.10–IV.14, V.2/V.3/V.5/V.6/V.8; existing mappings unchanged. Three files: `tools/check_environment.py` developer-only profile checker; `tests/unit/test_environment_check.py` test-first cases; `verify_installed_closure.py` installed metadata evidence probe (uses already installed packaging). No runtime code, schema, dependency lock or native enforcement. No change to pyproject or existing tests; observed versions are not approved release pins. No 44 product AC accepted.

## Executed TDD and regression
Local Linux x86_64, Python 3.13.5, pytest 9.0.2, setuptools 82.0.1; UTC 2026-12-09. Staged six base source files from verified prior evidence ZIP, each matched Git blob, not a full checkout. New sources matched local tested bytes in Git blobs (see [manifest.json](manifest.json)).
| Phase | Command / evidence | Actual |
|---|---|---|
| RED | python -m pytest -q tests/unit/test_environment_check.py | 17 target assertion failures, 0.74s, exit 1. Interface-only scaffold had NOT RUN placeholders, no collection/setup failure |
| GREEN | python -m pytest -q | 22 passed, 2.73s, exit 0 (17 new and 5 prior) |
| REFACTOR / regression | simplified error handling; 5 extra CLI/launch/audit regression cases; python -m pytest -q | 27 passed, 4.61s, exit 0 (22 new and 5 prior) |
| Actual server | python -I -B tools/check_environment.py --profile server | [PASS, exit 0](server.json) |
| Actual agent | python -I -B tools/check_environment.py --profile agent | [BLOCKED, exit 2](agent.json); psutil import PASS, no pywin32 import on Linux |
| Scoped closure | python -I -B docs/evidence/t002-dependencies-02/verify_installed_closure.py | [22 installed distributions, 21 active dependency edges, PASS exit 0](closure.json); no root extras |
| Global pip check | python -m pip check | FAIL exit 1, unrelated MoviePy 2.2.1 needs Pillow <12.0, installed 12.3.0; environment untouched |
| Offline bootstrap build | python -m pip wheel --no-build-isolation --no-deps --no-index --wheel-dir dist . | Wheel built, 1803 bytes; excludes dev tools/tests |
| Clean venv | python -m venv; pip install --no-index --no-deps local wheel; isolated imports | agent/server/shared installed wheel imports PASS; [clean server profile correctly BLOCKED exit 2](clean-server.json), missing FastAPI/Uvicorn/SQLAlchemy |
| Source limits | AST physical line counts in staged Python files and evidence probe | max 148 lines/file, 32 lines/function, local PASS; A09 OPEN |
| BA regression | python verify_readiness.py from byte-verified prior BA archive | exact HTML blob 65ea38ffba426f56621375f8b501a20a39d74c35; Chromium 144.0.7559.96; 123/123 assertions, 13 screenshots; zero uncaught JS errors/blocked requests |
| Native/primary AC | No authorized Windows VM; no native enforcement | NOT RUN |

Expected behavior: correct profile checks, Python >=3.11, Windows 10/11 x64 client platform shape, missing metadata BLOCKED, import/timeout/launch failures FAIL, sanitized reason codes; no pywin32 import on non-target; exit 0/1/2. Windows 10/11 cases in tests use synthetic facts, not Windows machines. Checker uses known module imports in bounded isolated subprocesses with selected audit-event denials; these are not a security sandbox. No service/listener/real restriction. SQLite SELECT 1 in memory, TLS 1.2 capability flag only (no handshake), no SQLAlchemy schema or runtime WSS tests. Metadata closure is not an upstream hash/provenance check, vulnerability scan, dependency lock, full clean runtime install, or proof of support on other Python/OS versions. Root extras and future modules not covered. Evidence probe itself is a one-off local execution, not a separately unit-tested product feature.

## Evidence
[Selected actual output](test-output.txt) and byte-matched JSON receipts committed. Full local evidence archive `OpenGuard_T002_02_Evidence.zip`, 3551773 bytes, 41 entries, SHA-256 `14745a052fc5f57de874828f9ffa21cd672354815ad552508bf349b068d91f54`, ZIP CRC verified. Raw logs, source, wheel, BA HTML/runner, receipt and screenshots delivered separately to Owner; binary archive not uploaded to Git. Wheel SHA-256 `1efda63ef4ca505a431842101e411442fae7f2d735d88f096b8ebdc0936cd32e`. No API key, real child data, new external provider, CI/deploy or main change.

## Stop and gate decision
T002 remains unchecked: runtime dependency lock/provenance and authorized Windows VM verification remain outstanding. T001/QA06 OPEN, P1 not rerun this increment. G1 CONDITIONAL/BLOCKED for dependent scope, G2/G3 NOT RUN, R/S/QA/A remain open. 44 FR/44 AC/90 task IDs; 0/90 complete. No product AC PASS. Next proposed step: T002 remaining dependency lock and Windows lab readiness, separately verify on authorized environment; if unavailable, Owner may authorize independent T003 synthetic fixture/lab evidence preparation. Stop after verified commit and full Owner report; no next increment started.
