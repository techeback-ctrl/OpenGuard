# T003 — Synthetic fixture and lab safety starter, 2026-12-09

Owner directive: start T003, note bottlenecks, favor product and architecture; avoid redundant process. Baseline a6dad37b7cf90c20f7a1c1f5e00941458156e1de, existing 90 task IDs unchanged. T003 is setup only; no primary FR/AC PASS claimed.

## Execution receipt

- Local isolated staging: Linux 6.18.64 x86_64, Python 3.13.5, pytest 9.0.2. GitHub direct clone unavailable (DNS could not resolve github.com); existing repo full regression not rerun. Existing T002 96/96 Python and 123/123 BA results are historical baseline evidence only.
- Command: python -m pytest -q --strict-markers --strict-config tests/unit/test_synthetic_fixtures.py
- Initial attempt with absent fixture: 6 setup errors, exit 1 (not behavior RED).
- RED control: replace fixture with intentionally invalid synthetic manifest (invalid dataset/actors, documentation IP 192.0.2.1, conflicting .test lists, empty clock, one invalid marker, unsafe flags); same command plus --tb=no. Actual 6 assertion failures in 0.06s, exit 1. No network or active restrictions were executed.
- GREEN: restore valid manifest; actual 6 passed in 0.04s, exit 0. Test checks fixture shape and approved constants only; no product DNS, privacy, time behavior or OS isolation tested. No native/CI/deploy.
- Tested Git blob SHAs: fixtures/scenarios.json 0119af6fb2a937a3a9af384a07c9597d00e0e75e; tests/unit/test_synthetic_fixtures.py 6f5880961f3d42ec6f8c5895ef58d45a25e6503b. Compare to committed blobs.
- T003 documents: fixtures/README.md, docs/lab-safety.md; reuse current evidence convention. No new dependencies or product code. Full regression NOT RUN, native NOT RUN, independent review/closure PENDING; task unchecked.

## Inherited blockers, scoped rather than duplicated

| Issue | Practical handling |
|---|---|
| T001/QA06 official CLI blocked | Record in existing ledger; does not prevent authorized independent fixture work; official convergence remains open. |
| T002 residual 11 entries | Reuse existing unsigned worksheet; no dependency promotion until evidence and decisions. |
| Windows client lab | Dependency smoke and native product gates remain open; do not use Server runner as client evidence. |
| Reviewer/Owner decisions | Preserve existing required independent acceptance; combine meaningful review evidence, do not invent new approvals or waive gates. |
| Privacy, NT6, safety, auth, architecture | Mandatory for affected scope; no live enforcement before applicable gates. |
| Direct Git DNS | Use authorized GitHub connector for repository updates; do not claim local full repo regression. |

Source: [T002 final readiness](../t002-readiness-consolidation/README.md), [residual decisions](../t002-readiness-consolidation/RESIDUAL-DECISIONS.md), [acceptance record](../t002-readiness-consolidation/ACCEPTANCE-RECORD.md). No change to release criteria, Constitution, architecture or thresholds. T004 pure interfaces/mock preparation is the next existing task, subject to applicable prerequisite/Owner scope. No task checkbox changed and no self-approval.
