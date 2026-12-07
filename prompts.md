# Codex SDD prompts (invoke one at a time, review output)

> **Current controlling amendment v0.1.27:** SC01–SC16 Owner approved; see [Decision Log](https://github.com/techeback-ctrl/OpenGuard/blob/001-openguard-kids-mvp/docs/decisions.md). Per-device quota supersedes shared-child quota; no staffing/time design constraint. SS03 unresolved, Q1–Q5 OPEN, blockers unchanged, G1 CONDITIONAL/BLOCKED, G2/G3 NOT RUN. Existing draft details require reconciliation. No code/CI/deploy authorized.


**Current controlling status — Constitution v0.1.26 (2026-12-07):** II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). Full Constitution I–V and I-01 remain ratified at principle/design level only. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory. Earlier II.4 conditional/pending wording in historical decisions, clause annotations, mappings and receipts is superseded ONLY for the instructor confirmation condition; all substantive boundaries, mapping rows and remaining blockers are unchanged. Confirmation is reported by Owner, not independently verified with instructor.

FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25). II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

Use the official skills installed by `specify init --integration codex`. Prefix `$` is Codex skills syntax. Do not run these lines as shell commands. This package already has draft artifacts: refine them, do not blindly regenerate or duplicate them.

```text
$speckit-constitution Review .specify/memory/constitution.md against docs/source/ and preserve NT1–NT6, prohibited behavior and lab-only, test-first, privacy, no OpenAI API key. Preserve the Owner-ratified v0.1.25 Constitution and its exact clauses; propose amendments only for separate Owner review. Do not downgrade ratification or infer implementation approval.
```
```text
$speckit-specify Refine specs/001-openguard-kids-mvp/spec.md from docs/source/MoTa_Doan_QLyViecSuDungPCCuaTre.extracted.md (verify against original DOCX when available) and traceability.md. Preserve FR IDs, MUST/SHOULD/BONUS, all F1–F5 and NT1–NT6. Do not create a duplicate feature; confirm active feature path first.
```
```text
$speckit-clarify Focus on Q1–Q5 in clarifications.md; never weaken NT6, privacy or transparency. Record human decisions only.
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
$speckit-implement After Q1–Q5 and reviewer gate approval, implement Setup/Foundation only; no active restriction, external deploy, CI activation, or API key. Run local tests and document actual results.
```
Then repeat implement by US1, US2, US3, US4, US5, polish, only after dependencies/gates; use lab evidence. After implementation run:
```text
$speckit-converge Check current implementation against spec, plan, tasks; append missing tasks, never self-approve, repeat implement/converge until actual Converged and human review.
```

## II-4-INSTRUCTOR-CONFIRMATION (2026-12-07)

II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).

Baseline: `611e3cbab5a91605b725049854978d07037c28a6` (v0.1.25). v0.1.26 records satisfaction of the instructor-confirmation condition only. Railway PaaS/Persistent Volume may replace VPS Lab; external DNS Resolver may receive only permitted minimal DNS queries after local filtering, without attached child/device IDs, credentials or activity history. Existing synthetic consented lab scope, third-party data prohibition outside the approved boundary, encryption, retention and egress restrictions remain. No direct instructor correspondence was supplied; provenance is Owner attestation. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory.
