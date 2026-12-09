# T002 — Final Readiness Consolidation & Reviewer Handover

**Disposition (2026-12-09): TECHNICAL HANDOVER READY — T002 BLOCKED / IN PROGRESS.** Baseline 677bb0b2e35b40cdf2394618b8ac77681bc21bc6, branch 001-openguard-kids-mvp, Constitution v0.1.34. Review only; no new functionality, dependency selection, CI, deployment, API key, active restriction or main modification. No new FR/AC/task/gate ID. All approvals remain pending.

## Binding scope and proposed closure boundary

Original tasks.md T002 [SETUP]: “Tạo pyproject.toml, cấu trúc Python agent/server/shared và test runner; kiểm tra Python 3.11+, dependencies và môi trường Windows VM được đồng ý.” Constitution III.1, IV.4–IV.7, IV.9–IV.14, IV.16, V.2/V.8/V.13/V.16 and AGENTS owner directive apply. IV.12 requires a real independent reviewer, not implementer self-review or fabricated human signature; IV.13 preserves existing gates. IV.6 requires native Windows 10 **and** 11 x64 coverage. No one-VM claim of both; maintain target coverage. Python >=3.11 remains requirement; tested candidate is CPython 3.13 x64, not all minor versions. This is a proposed interpretation of T002 SETUP evidence vs later product gates; reviewer and Owner must confirm it, not an automatic narrowing or transfer of a gate.

| T002 exit condition for decision | Present evidence | Status |
|---|---|---|
| pyproject, inert agent/server/shared, pytest bootstrap | bootstrap receipt, actual local installation | PASS scoped |
| Dependency/runtime and platform setup verification, versioned candidates | 30-entry reconciliation, 19 runtime/11 tooling; 16 Linux runtime/3 Windows Server runtime; exact clean installs and dependency smoke/import receipts | PASS for tested hosted targets; candidate only |
| Security and dependency risk review for exact current locks, including new wheel | OSV snapshot no matches; 19/30 entries with cryptographic publisher evidence; 11 pending, no full source-to-wheel or binary review | BLOCKED: package-specific decisions and evidence, reviewer confirmation |
| Setup-level privacy/transport compatibility | actual Linux synthetic ASGI and wire tests, explicit TLS/peer and telemetry policy; no product-level acceptance | PASS scoped synthetic only |
| Authorized Windows client lab and actual dependency readiness | Windows Server ProductType 3, exit 2; no authorized client receipt | BLOCKED |
| Regression / integrity of staged scope | fresh 96 unit tests, 123 BA assertions, 22 blobs matched; no new code | PASS scoped |
| Independent human review and Owner decision on exact candidate, scope and evidence | unsigned worksheets | PENDING / BLOCKED |

To close T002: obtain package-specific evidence and decisions consistent with existing gates; refresh advisory/registry verification before lab; obtain actual authorized Windows 10/11 x64 lab readiness receipts (both client coverage tracked, reviewer confirms required setup coverage under IV.6); review actual dependency installation/import/regression, consent, snapshot/rollback and sanitized receipts; independent human reviewer and Owner explicitly accept the exact candidate and scope. Resolve any applicable mandatory blocker, including privacy/safety issue, before closure. Do not mark a mandatory check PASS if evidence absent. No self-approved risk exception. No requirement to invent source-to-wheel signatures for unsigned artifacts; if existing criteria cannot be met with alternative evidence, keep blocked or use approved replacement process. T002 cannot close simply by editing tasks.md or using hosted Windows Server.

Later product verification is not evidence already obtained and must not be silently moved/waived: T003 safety fixture/evidence convention; T004 interfaces/threat model; T005 schema; T006 detailed TLS lab/rollback; T014/T025 product TLS and AC-038/FR-038 (including invalid/minimum TLS negotiation, pin rotation, correct auth ordering); T015/T026 device auth AC-039, US4 T054–T070 actual sync/heartbeat/command/ACK and offline/security semantics; T086 full regression on Windows 10 and 11, full PQG/Safety/Architecture; T087 official convergence. Product-wide privacy inventory, database/cache/log/IPC and actual external egress canaries, access logs, provider/instrumentation controls remain required in applicable product tasks/gates. T001/QA06 official Spec Kit OPEN. G1 CONDITIONAL/BLOCKED for affected scope, G2/G3 NOT RUN, Q1–Q5 acceptance dependencies and R/S/QA/A remain open. 44 FR/44 AC/90 tasks, 0 checked. No T003 work begun.

## Reconciled evidence index (actual historical executions, reread this turn)

| Evidence | Verified record | Scoped result |
|---|---|---|
| [01 Bootstrap](../t002-bootstrap-01/README.md) | manifest c848b2d7814bac060ffd764c4aa4dbd7460c587b | 5 unit tests and offline bootstrap packaging |
| [02 Environment](../t002-dependencies-02/README.md) | manifest af369bde035acbfc46ad2b5e89284f89104b0ad9 | 27 tests; Linux local server smoke; native blocked |
| [03A Lock](../t002-dependencies-03a/README.md) | manifest 208f594c45bff9f7ae96cb30db3d7b2d4816e192 | 64 tests; synthetic lock validation |
| [03B Advisory](../t002-dependencies-03b/README.md) | manifest 2e6f3b6addda10b632e3d6e57f815b56242be0e8 | 78 tests; historical affected candidates quarantined |
| [Dependency runner](../t002-runner/run-48273938657/README.md) | [48273938657](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48273938657), 775e259942d56f4409f02d47749f4fd9b7e60295, two jobs SUCCESS | base runtime/tooling lock, 28 hash/OSV, clean install; Windows Server not client |
| [Final publisher/telemetry review](../t002-final-review/README.md) | selected source and claims review | source corroboration, privacy risk identified |
| [Privacy/provenance](../t002-privacy-provenance/README.md) | [48286259022](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48286259022), a8a21d96c2e27f949f7d382db3781fcde42704ab, two jobs SUCCESS | ASGI synthetic 5 cases, two negatives; 17 verified target entries, 11 absent |
| [Residual handover](../t002-residual-handover/README.md) | risk matrix 8ad09a18fadfd171e940353ea27ed997c25cd50d | 10 distinct missing-attestation wheels, package source proposals, previous WSS gap |
| [Network transport](../t002-network-transport/README.md) | [48289130328](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48289130328), 3df67d2ff9d1cf472b178df765d8155f06705636, two jobs SUCCESS | 30 exact target entries, TLS 1.2 HTTPS, TLS 1.3 WSS on isolated loopback; new wheel verified |

GitHub run lookup by exact execution commit returned all three run IDs completed/success; six job statuses success. Connector omits head_sha field in these run records; commit association is from commit-scoped lookup and saved receipts, not an independently returned head_sha field. No new hosted run. First original artifact-quota failure remains historical and not rewritten.

## Exact candidate locks and supply-chain reconciliation

| Target/group | Pins | Git blob |
|---|---:|---|
| [server/runtime](../t002-network-transport/server/runtime/requirements.lock) | 16 | `85b64da0392b4ffe3c35ae9da1322ef48ec0274d` |
| [server/tooling](../t002-network-transport/server/tooling/requirements.lock) | 5 | `225fd8e7a049f19ce764a12ab17fe2081412ae27` |
| [agent/runtime](../t002-network-transport/agent/runtime/requirements.lock) | 3 | `655c14d44aa07aa2534b0c42f23604ae543d2a2e` |
| [agent/tooling](../t002-network-transport/agent/tooling/requirements.lock) | 6 | `f00ae520f65a8a43bf0b6b2bec57a1513632e3cd` |

[Lock reconciliation JSON](lock-reconciliation.json) checked all 30 current pins, same exact registry filenames and SHA-256, unique pin identities, non-yanked flag, OSV exact-version queries and results with no returned advisory or pagination, plus prior provenance status by target/digest/filename and new wheel verified receipt. All 28 prior pin identities retained, two entries for the same universal websockets 17.4 artifact. Windows tooling lock blob differs from historical blob because current receipt has LF-normalized line endings; parsed pin identities matched prior provenance rows. New 30 entry audit snapshot 2026-12-09 11:13 UTC; no fresh query in this turn, not proof of no vulnerabilities. 17 inherited verified entries + 2 covered by one shared verified wheel = 19; 11 missing across 10 distinct wheels (8 runtime entries, 3 tooling). [Residual decisions](RESIDUAL-DECISIONS.md) and [machine-readable worksheet](residual-decisions.json) preserve all decisions PENDING. Verifier bootstrap trust as documented in previous runs; no recursive publisher proof. Neither full code audit nor native binary/source-to-wheel equivalence has been performed. Candidate locks not approved for release or Windows execution absent applicable review and consent.

## New local verification (read-only consolidation)

Verified prior local evidence ZIP size 3,562,645, 45 files, SHA-256 8abf93c3ec69c4138e7f3b95eb2e3c83e6e9cde46ab71ea1704ef5f9501f9a05, CRC OK. Extracted project subset (excluded lab-only runner scripts) and exact BA HTML/runner into new staging folder; 21 code/config blobs plus BA blob matched GitHub baseline, 22/22. Actual Python regression 96 passed in 4.80s and actual Chromium 144.0.7559.96 BA 123 assertions/13 screenshots/zero JS errors or blocked external requests. [Local log](local-regression.log), [baseline blob manifest](baseline-blobs.json). This was staged subset, not complete Git checkout, no fresh wheel installs, provenance, OSV, WSS or native execution. No new behavior, so RED/GREEN not applicable. Prior TDD receipts retained. No claim of full-repo 500/40 A09 closure.

## Handover order and decision record

1. Independent qualified human reviewer: use current lock reconciliation and package decision worksheet. Request further evidence if needed; no blanket approval; evaluate source/binary evidence, fresh registry/advisories, actual scoped privacy tests and lock selection. Record the exact digest and authorized scope for every row, including shared verified WebSocket artifact.
2. Owner: identify authorized lab/operator and confirm scope/consent; decide on proposed package dispositions after reviewer assessment. Separate setup acceptance from authorization to execute reviewed packages in lab, and final Owner task acceptance.
3. Lab operator: use the **single current [Windows client runbook](WINDOWS-CLIENT-RUNBOOK.md)**, not historical lock commands. Run only after approvals and safety prerequisites, report actual evidence with Windows client OS/build and exit codes, separate receipts for Windows 10 and 11 as required. No active enforcement.
4. Independent reviewer: evaluate actual receipts, outstanding defects and mandatory gates; Owner explicitly decides T002 closure. [Final acceptance record](ACCEPTANCE-RECORD.md) is blank. No reviewer identity, consent, signature, VM, snapshot, cleanup or closure assumed.

The current blocker is obtaining real review and lab conditions, not adding more product features. No further development or CI initiated. All normative artifacts and gates retained. Stop at consolidated handover.
