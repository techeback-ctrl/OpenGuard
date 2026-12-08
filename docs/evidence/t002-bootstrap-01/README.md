# P2.1 — T002 bootstrap increment 01 (2026-12-08)

**Implementation increment PASS — local unit/packaging only; T002 IN PROGRESS.** Developer self-check, not independent reviewer or product acceptance. Owner authorized unblocked Dev Code and instructed that each small increment must be tested, committed, and fully reported before the next. Base `8fc381d1ae863667bee2438c5caef566c0c6f21e` on `001-openguard-kids-mvp`; Constitution v0.1.34 and all approved FR/AC/task IDs/gates retained. T001/QA06 OPEN. No native enforcement, service, listener, collection, database or actual runtime features implemented.

## Scope, input and traceability

T002 SETUP: package metadata (Python >=3.11), top-level agent/server/shared boundaries and pytest discovery. Plan Project Structure / Technical Context; Constitution IV.1–IV.5, IV.10–IV.14, V.2/V.3/V.5/V.6/V.8; existing traceability mappings preserved. No new FR/AC and no primary product AC directly accepted by this increment. AC-008/AC-038/AC-043/AC-044 etc. retain NOT RUN. This is an increment label within T002, not a new T-ID or feature. T002 remains unchecked because runtime dependency verification and consented Windows VM remain unverified. P1 network blocker does not affect this isolated scope.

| File | Reason |
|---|---|
| pyproject.toml | Minimal package metadata/build configuration and test discovery; version 0.0.0 is a development placeholder, not product release |
| agent/__init__.py | Inert Windows Agent package boundary |
| server/__init__.py | Inert Server package boundary |
| shared/__init__.py | Inert shared package boundary |
| tests/unit/test_bootstrap.py | Five test-first assertions covering metadata, pytest config, and isolated imports |
| .gitignore | Exclude transient build, cache, venv and local env files |

Build backend setuptools >=77 (already installed 82.0.1), optional pytest >=8,<10 (installed 9.0.2). No new product runtime dependency or change to approved FastAPI/Uvicorn/SQLAlchemy/pywin32/psutil stack. Runtime pins/compatibility and Windows lab checks deferred. Explicit package discovery, namespace packages disabled. No empty feature subdirectories or stub business behavior; only tested package boundaries. The empty dependency assertion is scoped to this initial increment; later explicit dependency additions must update it transparently in the relevant increment.

## Executed tests and result

Local isolated staging of the six new files (not a full repository checkout); connector verified the target files absent at base; tested exact source Git blob hashes are recorded in [manifest.json](manifest.json). Linux 6.18.64 x86_64, Python 3.13.5, pytest 9.0.2, setuptools 82.0.1, UTC 2026-12-08 13:49. No child data, Windows consented lab unavailable, no enforcement.

| Phase / layer | Actual command | Expected and actual |
|---|---|---|
| RED / unit | `python -m pytest -q tests/unit/test_bootstrap.py` | 5 target assertions fail for absent required metadata/packages; actual 5 failed, exit 1; not collection/dependency failure |
| GREEN / unit | `python -m pytest -q` | 5 passed (2.44s), exit 0 |
| Build / packaging | `python -m pip wheel --no-build-isolation --no-deps --no-index --wheel-dir dist .` | Built openguard_kids-0.0.0-py3-none-any.whl (1803 bytes); offline existing build dependencies |
| Clean install | `python -m venv .venv`; `.venv/bin/python -m pip install --no-index --no-deps dist/*.whl` | Installed wheel, fresh interpreter -I -B in /tmp imports agent/server/shared from venv, checks metadata; all pass |
| Refactor/review | AST source-size check and wheel member inspection | Max 58 lines/file and 25 lines/function in increment; tests excluded from wheel; no behavior change needed; A09 still OPEN |
| Regression / unit | `python -m pytest -q` | 5 passed (2.44s) |
| Regression / BA browser | `python verify_readiness.py` on exact prior BA HTML Git blob 65ea38f | 123/123 targeted assertions PASS, 13 screenshots, zero JS errors or external requests; prior runner recovered from verified evidence archive, Chromium 144.0.7559.96 |
| Native Windows / actual product | Not run | NOT RUN; do not infer actual OS/FR/AC acceptance |

Import tests run isolated subprocesses with audit guards for selected socket creation, process launch and file writes, no stdout/stderr, empty temp directory. This verifies the current inert modules, not a comprehensive security sandbox or proof of future behavior. Raw test logs and artifacts in local evidence ZIP; [test-output.txt](test-output.txt) contains selected actual output lines, not complete raw logs.

## Evidence and integrity

Wheel SHA-256: `52217a0bccef8b824075fe13023343b33cd4614ada6b30725cd9bbaad94db4fc`.
Owner-delivered `OpenGuard_T002_01_Evidence.zip` (3502239 bytes, 30 entries; ZIP integrity checked): SHA-256 `815d083769f2750da0e340946593987aa0ee9276a0853f9edead16c1e3769335`. Includes unchanged tested source, RED/GREEN/regression/build/install/static logs, wheel, manifest, actual BA receipt and 13 screenshots. Archive/wheel/screenshots delivered separately, not claimed uploaded as Git files. Git commit containing this receipt binds tested blobs; verify against manifest. Source transfer via GitHub connector (no local repository checkout), no CI triggered deliberately, no main/deploy/release changes. No API key.

## Gate and stop decision

Owner-approved design remains v0.1.34; 44 FR/44 AC/90 tasks, 0/90 whole tasks completed. P1 BLOCKED, T001/QA06 OPEN, T002 partial, G1 CONDITIONAL/BLOCKED for dependent scope, G2/G3 NOT RUN; R/S/QA/A remain open. Local development tests PASS is not runtime/native acceptance. Full dependency resolution and Windows VM validation not run; independent reviewer not performed. Existing no-child-data, consent and NT6 restrictions unchanged. Next suggested increment: T002 dependency/environment inventory and compatibility check, without installing active service or native restriction. Stop now after committing and delivering this increment's report; do not start the next increment before reporting to Owner.
