# T002 Increment 03A — Dependency Lock Validator

**Disposition: local validator and regression PASS; actual locks/provenance BLOCKED; vulnerability audit and Windows native NOT RUN; T002 IN PROGRESS.** Owner requested continuation of T002, following the prior 03A/03B/03C proposal and mandatory small-increment test/commit/report rule. Base `9b6ff5f92ba1c724f5719a5e7dec740b5cbe7e8b` on `001-openguard-kids-mvp`. Constitution v0.1.34; existing 44 FR/44 AC/90 tasks and mandatory gates unchanged. No product behavior or schema implemented. Developer self-check only, no independent review.

## Scope and design

T002 SETUP / Plan Technical Context / IV.1–IV.5, IV.10–IV.14, V.2/V.3/V.5/V.6/V.8; all existing mappings unchanged. `tools/check_dependency_lock.py` verifies a narrow per-target pip-compatible lock and dedicated wheelhouse: exact pins, SHA-256, compatible filename tags, metadata identity/Python requirement, active marker/transitive closure (including transitive extras), no unrelated packages, URLs or unresolved root markers. Reads metadata without installing or extracting wheels. Profile Server is Linux x86_64, Agent is Windows AMD64; Python >=3.11 with explicit minor-bound header. Windows profile shape is not proof of Windows client build/consent/VM readiness. The checker is not a general resolver, package-signature validator, source scanner, sandbox or proof of wheel installability. `packaging>=25` declared explicitly in existing test extra, no new product runtime dependencies; packaging 25.0 was installed. `requirements/candidates.json` lists 15 observed Server versions, psutil observed on Linux, pywin32 unresolved; 5 public reference wheel hashes are recorded with links. These are not approved lock pins or verified download hashes; web results were crawled about four months before this turn. Re-fetch current official metadata and audit before use. No fake digest or placeholder installable lock. `requirements/README.md` documents the remaining authorized target validation workflow.

## Actual execution

Staged 8 baseline source files from previous CRC/SHA-256 verified archive and matched Git blobs; not a full checkout. Linux 6.18.64 x86_64, CPython 3.13.5, pytest 9.0.2, packaging 25.0, setuptools 82.0.1. Synthetic metadata-only wheel fixtures never installed or executed. No child data or live restriction.

| Phase | Actual result |
|---|---|
| Baseline `python -m pytest -q` | 27 passed in 4.04s |
| RED `python -m pytest -q tests/unit/test_dependency_lock.py` | 29 target assertion failures in 1.34s, exit 1; interface-only scaffold NOT RUN, not collection failure |
| GREEN same command | 29 passed in 1.18s |
| Additional RED direct dev dependency declaration | 1 target assertion failed in 0.12s, exit 1 |
| Regression `python -m pytest -q` | 64 passed in 4.69s (37 new, 27 old), exit 0 |
| Source limits (physical lines/AST) | 264 max lines/file, 25 max lines/function across staged handwritten Python, PASS local only; A09 OPEN |
| Offline wheel build/clean install | Bootstrap wheel 1822 bytes, installed in fresh venv, agent/server/shared imports PASS; optional tool/test deps not installed, full runtime install NOT RUN |
| Actual Linux Server environment | PASS exit 0 (import/capability only) |
| Actual Agent environment | BLOCKED exit 2 (Linux, pywin32 target unavailable) |
| Installed metadata closure | 22 distributions/21 active edges, PASS exit 0; not fresh vulnerability audit |
| Actual Server lock validator | BLOCKED exit 2, lock_missing, zero verified real wheels |
| Actual Agent lock validator | BLOCKED exit 2, target_platform_or_python_unavailable, zero verified real wheels |
| BA regression | Exact HTML blob 65ea38ffba426f56621375f8b501a20a39d74c35; 123 assertions PASS, Chromium 144.0.7559.96, 13 screenshots, 0 uncaught JS errors and 0 external requests |
| PyPI access | curl exit 6, Could not resolve host: pypi.org. Direct public wheel download also failed. |
| Vulnerability audit | NOT RUN, pip-audit unavailable (python -m pip_audit --version exit 1), no current audit feed |
| Windows lab/native and product AC | NOT RUN; no authorized Windows VM available |

## Evidence and integrity

[Manifest](manifest.json) contains the actual tested source byte digests, plus wheel/test results. [Selected console output](test-output.txt) and actual lock status summaries [Server](server-lock.json), [Agent](agent-lock.json) are committed. Full local `OpenGuard_T002_03A_Evidence.zip`: 49 entries, 3563869 bytes, CRC verified, SHA-256 `d1fc984195243eb683e2788991041c250f7c7c8f381d768909120a03ad8a210f`. Binary archive and screenshots delivered separately to Owner, not uploaded to Git. Wheel SHA-256 `068c7e8f7919f72360c59dacfcb14656f60e37fbb26dca63b8df3ee3f18ae435`.

No T002 checkbox, FR/AC acceptance, gate or blocker closed. T001/QA06 OPEN, P1 not rerun. G1 CONDITIONAL/BLOCKED for dependent scope; G2/G3 NOT RUN. No main change, API key, CI/deploy or active restriction. Next T002 work: 03B complete source-verified locks/audit/clean target installs; 03C actual consented Windows VM validation. This turn stops after 03A commit and full Owner report; no next increment begun.
