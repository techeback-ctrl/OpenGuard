# NT3 — evidence receipt · 2026-12-17

- Functional candidate on GitHub: `218d512cc318945bacde35d03ba62a6b7a31941b`.
- T054/T062, FR-003/AC-003. NT2 and NT6 safeguards remain mandatory.
- `nt3-red.txt`: local TDD against `140aab8bbb88cf1e9e947d10b290dfbc0a7990a1`; 2 failures, 1 import error, 1 passed. The baseline lacks the new API/behavior.
- `nt3-green.txt`: unittest on the candidate, 4/4 passed. Run `python -m unittest discover -s tests/unit -p test_nt3_functional.py -v`.
- `local_service_check.py` and `local_service_check.txt`: direct local service and temporary SQLite database with synthetic enrolled parent/child/device, explicit registered-domain report and policy grant, encrypted request subject, no new ActivityEvent fields/types, 103 actual stored requests, 100+3 pages for each scope, other parent rejected. Run `PYTHONPATH=. python reports/acceptance/evidence/NT3/local_service_check.py` from repository root. This exercises existing service classes and migrations without an HTTP listener, actual OS actions or queries to the reported domain.
- `test_requests.txt` and `test_request_retry.txt` are historical evidence from the baseline, not proof of the new candidate.
- Local PSL uses the Mozilla Public Suffix List snapshot from OpenJDK, source revision `823beb1425def931c8b0b170a6bc33b424c3f9b0`. ICANN and private rules, no runtime external lookup. The notice and license URL are in `shared/public_suffix_data.py`. Public registrable domain labels can be manually reported but are not automatically collected.

## Runner on candidate

- [Foundation regression](https://github.com/techeback-ctrl/OpenGuard/actions/runs/50018620135)
- [Windows native foundation](https://github.com/techeback-ctrl/OpenGuard/actions/runs/50018620086)
- [Windows SCM lifecycle Lab](https://github.com/techeback-ctrl/OpenGuard/actions/runs/50018620129)
- [Lab packaging and isolated LAN](https://github.com/techeback-ctrl/OpenGuard/actions/runs/50018620124)

Historical snapshot only. Superseded by the verified f6bc3c4 receipt below. The interactive HTML demo is simulation only. Windows Client D01 and W01–W03 remain NOT RUN. No deployment or release is claimed.

## Final evidence 2026-12-18

Verified **f6bc3c4b0c3c49a70ba4feb85db6f1958b18f016** via GitHub connector: 4/4 workflows success, 12 jobs success and 4 conditional skips. Foundation 2043 passed/41 skipped; native 7/7; SCM quota 10/10 and deterministic GREEN 16/16; packaging three jobs success. [Job manifest](ci-f6bc3c4/jobs.json) and [selected actual logs](ci-f6bc3c4/log-excerpts.txt). Recovery job raw log unavailable through connector (transport closed), its status/steps verified. Four real browser screenshots alongside manifest. [Scoped source review + OPEN findings](ci-f6bc3c4/SOURCE_REVIEW.md); [local SQLite reproduction](ci-f6bc3c4/source-reproduction.txt). No independent approval or Windows Client PASS. No merge, deploy or release.
