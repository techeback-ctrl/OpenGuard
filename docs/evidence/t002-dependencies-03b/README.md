# T002 Increment 03B — selected dependency advisory screening

**Local code/test PASS; historical Server candidate screen FAIL; real locks, package provenance and clean runtime installation BLOCKED; full vulnerability audit and Windows native NOT RUN. T002 IN PROGRESS.** Base `38c2cdb38a33fd3c9bc38020a4ecdda09de0d34b`, branch `001-openguard-kids-mvp`. Constitution v0.1.34 and existing 44 FR/44 AC/90 task IDs/Quality Gates unchanged. Developer self-check only.

## Scope and security results

T002 SETUP, IV.1–5, IV.10–14, V.2/V.3/V.5/V.6/V.8. No product behavior or new runtime dependency. [Ten selected publisher advisories](../../../requirements/known-advisories.json) include affected ranges, dates, patched versions and source URLs. [Actual candidate-screen JSON](candidate-screen.json) matches 10 selected ranges across the historical 15-pin Server inventory: FastAPI 0.128.2, Starlette 0.50.0 and Pydantic 2.13.5. The application-specific conditions differ, including a Windows-only StaticFiles issue. Conservative pin exclusion is not proof of exploitation or a full audit. No OGK product runtime deployed. Agent psutil observed on Linux only, pywin32 unresolved; absence of selected matches is not Agent security acceptance.

The old inventory is explicitly quarantined, not deleted. Existing lock validator rejects matching pins before reading wheelhouse, missing advisory snapshot BLOCKED, malformed snapshot FAIL. No match can lead to integrity/closure PASS only, never full vulnerability/provenance/install/native PASS. [Resolver inputs and remediation constraints](../../../requirements/README.md) keep initial approved core stack: minimum versions addressing these selected findings FastAPI >=0.163.2, Starlette >=1.3.1, Pydantic >=2.14.2. They are not exact selected lock pins or proof of security. Source-level compatibility check: [FastAPI 0.163.2 pyproject](https://github.com/fastapi/fastapi/blob/0.163.2/pyproject.toml) blob 4fbe20a26b8c037ccec201452b4f76043307773c (Python >=3.11; starlette>=0.46.0, anyio>=4.1.0, pydantic>=2.9.0); [Starlette 1.3.1 pyproject](https://github.com/Kludex/starlette/blob/1.3.1/pyproject.toml) blob 8f35a204b2461a905890fd57ef88c90f14277ddb (Python >=3.10; anyio>=3.6.2,<5); [Pydantic 2.14.2 pyproject](https://github.com/pydantic/pydantic/blob/v2.14.2/pyproject.toml) blob ccb1399622b3d8eb87e7e97c3415f79f88bd463a (Python >=3.10; pydantic-core==2.50.2). Full dependency resolution/installation still required. Public PyPI lists pywin32 312 CPython 3.13 AMD64 wheel; no Agent pin selected or native verification. No upgrade or real wheel install performed.

## Actual TDD and regression

Staging from prior byte-verified source, not full checkout. Linux x86_64 CPython 3.13.5; 12 baseline staged files and exact BA HTML matched remote Git blobs. Unit wheel fixtures synthetic and never installed/executed.

| Check | Actual |
|---|---|
| Baseline python -m pytest -q | 64 passed in 4.96s |
| RED python -m pytest -q tests/unit/test_dependency_advisories.py | 13 target assertion failures, 1 prior-safe boundary pass in 0.13s, exit 1 |
| GREEN same command | 14 passed in 0.08s |
| Regression python -m pytest -q | 78 passed in 5.47s |
| Local AST / physical line count | max 264 lines/file, 26 lines/function; PASS local, A09 OPEN |
| BA regression | exact blob 65ea38ffba426f56621375f8b501a20a39d74c35; 123 assertions, 13 screenshots, Chromium 144.0.7559.96, 0 JS errors/requests |
| Actual scoped candidate screen | Server FAIL 10 selected matches; Agent BLOCKED |
| Actual isolated pip download | exit 1 ResolutionImpossible; zero wheels; no verified index access, not proof of patched-version incompatibility |
| Network | [DNS probe](network-readiness.log) failed on pypi.org, files.pythonhosted.org, api.osv.dev, github.com; direct wheel download failed |
| pip-audit | [Tool missing](audit.log); full audit NOT RUN |
| Windows native and product AC | NOT RUN; authorized Windows client VM absent |

[Manifest](manifest.json) binds the eight changed source/config files to tested byte digests; actual candidate/network/audit receipts byte-matched. Full Owner evidence archive `OpenGuard_T002_03B_Evidence.zip`: 46 entries, 3561348 bytes, CRC verified, SHA-256 `2dd7147e0ecbb06de5bbf7e1a13d1602b631e7cc26179349ee56d6772a58dcd7`. Raw RED/GREEN/regression logs, source, screenshots and local receipt in ZIP; ZIP binary not uploaded to Git. No claim of real wheel source verification.

## Stop decision

T002 stays unchecked. T001/QA06 OPEN, P1 not rerun; G1 CONDITIONAL/BLOCKED, G2/G3 and 44 product AC NOT RUN; existing R/S/QA/A blockers remain. No main change, API key, CI/deploy/release or active restriction. Next work requires actual network-capable Linux and consented Windows 10/11 x64 target: resolve refreshed core stack, verify wheel byte hashes and publisher/available attestations, run fresh full audit, clean installs and dependency/native readiness, independent review. Do not repeat local-only tooling instead of obtaining real environment evidence. Stop after this increment's commit/report; no next increment started.
