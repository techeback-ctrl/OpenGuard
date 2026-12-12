# Codex SDD prompts (invoke one at a time, review output)

> **CURRENT BASELINE — Constitution v0.1.34 · 2026-12-08 (design only).** [Decision Log: current status](docs/decisions.md#current-baseline--2026-12-08). Approved design commit [3a8a3f0](https://github.com/techeback-ctrl/OpenGuard/commit/3a8a3f00db535ac1f1323942fb690995e078f279). I–V/I-01, SC01–SC16, Q1–Q5 design (42/42 groups), SP01–SP07 approved; II.4 instructor confirmation satisfied by Owner attestation; SS03 Safe Lock design selected. 44 FR / 44 AC / 90 tasks (41 MUST, 1 SHOULD, 2 BONUS); 0/90 completed. Q1–Q5 acceptance dependencies and R/S/QA/A blockers OPEN; G1 CONDITIONAL/BLOCKED for dependent scope, G2/G3 and product acceptance NOT RUN. P1 official Spec Kit activation BLOCKED/not executed. No new physical/wire freeze, implementation/CI/deploy/release authorization. Historical snapshots apply only where not superseded; do not reopen approved decisions. [Handover](AGENTS.md) · [Integrator plan](specs/001-openguard-kids-mvp/plan.md#integration-execution-order).

> **Historical amendment snapshot (superseded as to status) v0.1.27:** SC01–SC16 Owner approved; see [Decision Log](https://github.com/techeback-ctrl/OpenGuard/blob/001-openguard-kids-mvp/docs/decisions.md). Per-device quota supersedes shared-child quota; no staffing/time design constraint. SS03 unresolved, Q1–Q5 OPEN, blockers unchanged, G1 CONDITIONAL/BLOCKED, G2/G3 NOT RUN. Existing draft details require reconciliation. No code/CI/deploy authorized.


**Historical controlling status — Constitution v0.1.26 (2026-12-07):** II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). Full Constitution I–V and I-01 remain ratified at principle/design level only. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory. Earlier II.4 conditional/pending wording in historical decisions, clause annotations, mappings and receipts is superseded ONLY for the instructor confirmation condition; all substantive boundaries, mapping rows and remaining blockers are unchanged. Confirmation is reported by Owner, not independently verified with instructor.

**Historical approval snapshot:** FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25). II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

The [checkout verification](docs/evidence/spec-kit-activation/README.md#tích-hợp-vào-checkout) covers the official 1.4.8 CLI integration, nine local Codex skills and the existing feature path. Use the [feature environment](README.md#kiểm-tra-spec-kit-trong-checkout) for the prerequisite scripts. The `$` lines below are Codex prompts. Never execute them as shell commands or regenerate the approved records. Review any write scope before invoking a skill.

```text
$speckit-constitution Review .specify/memory/constitution.md against docs/source/ and preserve NT1–NT6, prohibited behavior and lab-only, test-first, privacy, no OpenAI API key. Preserve the Owner-ratified Constitution v0.1.34 and its exact clauses, I–V/I-01, SC01–SC16, approved Q1–Q5 design and SP01–SP07. Resolve status against docs/decisions.md and AGENTS.md; historical snapshots are not active instructions. Propose substantive amendments only for separate Owner review. Do not downgrade ratification or infer implementation approval.
```
```text
$speckit-specify Refine specs/001-openguard-kids-mvp/spec.md from docs/source/MoTa_Doan_QLyViecSuDungPCCuaTre.extracted.md (verify against original DOCX when available) and traceability.md. Preserve FR IDs, MUST/SHOULD/BONUS, all F1–F5 and NT1–NT6. Do not create a duplicate feature; confirm active feature path first.
```
```text
$speckit-clarify Verify approved Q1–Q5 design against the current baseline; report unresolved acceptance dependencies and genuine new conflicts only. Never reopen approved design automatically or weaken NT6, privacy or transparency. Record human decisions only.
```
```text
$speckit-plan Review and refine the existing plan, research, data-model and contracts. Python 3.11+, Windows 10/11 x64 lab, FastAPI, SQLite, SQLAlchemy, Uvicorn, pywin32, psutil, Jinja2 + HTMX proposal. No active restrictions until safety gate passes.
```
```text
$speckit-checklist Review safety, privacy, protocol consistency and acceptance criteria; leave reviewer-owned checkboxes for human approval.
```
```text
$speckit-tasks Refine tasks.md, preserving traceability FR/AC IDs and test-first tasks. Keep optional backlog separate.
```
```text
$speckit-analyze Review spec, plan, tasks and traceability. Report blockers; do not modify code or claim approvals.
```
```text
$speckit-implement Only after actual P1 activation, Owner authorization and applicable reviewer gates, implement the authorized Setup/Foundation scope per the Integrator order in plan.md; preserve approved Q1–Q5 design and OPEN acceptance dependencies; no active restriction, external deploy, CI activation, or API key. Run local tests and document actual results.
```
Repeat implementation by story only after dependencies and gates are satisfied. Keep the following prompt on hold. Version 1.4.8 requires prior implementation on the current task list and appends a new ID for every remaining finding. Preserve the approved 90 IDs. Do not run this write step in the working checkout.
```text
$speckit-converge Check current implementation against spec, plan, tasks; append missing tasks, never self-approve, repeat implement/converge until actual Converged and human review.
```

## II-4-INSTRUCTOR-CONFIRMATION (2026-12-07)

II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).

Baseline: `611e3cbab5a91605b725049854978d07037c28a6` (v0.1.25). v0.1.26 records satisfaction of the instructor-confirmation condition only. Railway PaaS/Persistent Volume may replace VPS Lab; external DNS Resolver may receive only permitted minimal DNS queries after local filtering, without attached child/device IDs, credentials or activity history. Existing synthetic consented lab scope, third-party data prohibition outside the approved boundary, encryption, retention and egress restrictions remain. No direct instructor correspondence was supplied; provenance is Owner attestation. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory.
