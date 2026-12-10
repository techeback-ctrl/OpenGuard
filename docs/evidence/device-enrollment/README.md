# Device Enrollment — integration and CI closure (synthetic Linux lab)

Date: 2026-12-10 UTC+7. Branch: `001-openguard-kids-mvp`.
Baseline: [c472c06](https://github.com/techeback-ctrl/OpenGuard/commit/c472c06540a3c1bbe07fd10f7d81b0c77aca00f8).
Related existing tasks T010/T015/T021/T026; FR-009/AC-009 and FR-039/AC-039; case mappings 2D.1-05/06/08, 2D.3-14/15/16/21, 2C-09/10/18 where exercised. This is scoped server/lab evidence, not full product/native AC closure.

## Actual hosted evidence

| Commit | GitHub Actions run | Outcome |
|---|---|---|
| c472c06 | [48492534716](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48492534716) | 161 passed in 6.11 s; prior regression only |
| 10f9ff8 | [48499463430](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499463430) | 175 passed in 10.61 s; real enrollment integration |
| 676c9be | [48499734976](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499734976) | 175 passed in 14.28 s; static crypto lock |
| 8025a33 | [48499770664](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499770664) | RED: 3 failed, 175 passed; malformed Unicode CSRF, corrupted consent and changed consent actor |
| 8768a96 | [48499832936](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499832936) | GREEN: 178 passed in 15.82 s; job 148991089932 success |
 
Runner Ubuntu 24.04, CPython 3.13.18, SQLite real database, disposable localhost CA, Uvicorn HTTPS/WSS, synthetic parent session seeded in DB. Command: `python -m pytest -q`, executed as unprivileged runner user inside a network namespace with only loopback enabled. No production listener, real child data, OS restriction, deployment or main change. Test code: [tests/integration/test_enrollment.py](../../../tests/integration/test_enrollment.py).

Verified: issue/enroll through HTTPS, one-time code/expiry and replay, ownership/role/session/CSRF denial, AES-GCM consent and tamper rejection, transaction rollback/concurrency, digest persistence, refresh rotation and exact expiry, device mismatch/revocation, WSS token authorization and refusal. WSS still sends a one-shot policy-version message; client certificate pinning on the same authenticated WSS connection is not yet verified in this increment. RED output contained disposable synthetic token values via pytest assertion introspection; subsequent commit cec342f changes that assertion to a fixed failure message. No real credentials were used. Do not reproduce token values from the log.

## Crypto dependencies

[Linux CP313 candidate lock](requirements-linux-cp313.lock) records the three exact wheel hashes obtained in run 48499463430; that run compared wheel digests to PyPI metadata, queried OSV (no matches returned), and installed with require-hashes. Static lock install and pip check succeeded in run 48499832936. Independent publisher attestation review, other platform locks and release acceptance remain open. No dependency risk is self-approved.

## Boundary / next gate

Server integration and regression PASS for the covered synthetic lab cases. Do not tick all T010/T015/T021/T026 or AC-009/AC-039 based only on this receipt: actual parent login/CSRF issuance, device enrollment UI/DPAPI, approved Windows client lab, refresh-loss recovery, production rate limiting and consent lifecycle/audit acceptance remain open. No independent reviewer approval. Preserve T001/T002 and affected privacy/safety/architecture blockers. Next increment: WSS same-connection CA/hostname/TLS/pin verification before any credential, then authenticated heartbeat and policy synchronization with scoped integrity/version checks. No real device enforcement.
