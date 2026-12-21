# Requirements quality checklist

> 21/12/2026 · [Kiểm tra FR/AC-014, 016–018](../../../docs/evidence/windows-stable-quota.md) gồm thời gian chờ xác minh, khóa máy, nghỉ và dùng lại. Chờ kiểm thử Win+L và đo thời gian trên Windows Client đã ghép nối.

> **CURRENT BASELINE — Constitution v0.1.34 · 2026-12-08 (design only).** [Decision Log: current status](../../../docs/decisions.md#current-baseline--2026-12-08). Approved design commit [3a8a3f0](https://github.com/techeback-ctrl/OpenGuard/commit/3a8a3f00db535ac1f1323942fb690995e078f279). I–V/I-01, SC01–SC16, Q1–Q5 design (42/42 groups), SP01–SP07 approved; II.4 instructor confirmation satisfied by Owner attestation; SS03 Safe Lock design selected. 44 FR / 44 AC / 90 tasks (41 MUST, 1 SHOULD, 2 BONUS); 0/90 completed. Q1–Q5 acceptance dependencies and R/S/QA/A blockers OPEN; G1 CONDITIONAL/BLOCKED for dependent scope, G2/G3 and product acceptance NOT RUN. P1 official Spec Kit activation BLOCKED/not executed. No new physical/wire freeze, implementation/CI/deploy/release authorization. Historical snapshots apply only where not superseded; do not reopen approved decisions. [Handover](../../../AGENTS.md) · [Integrator plan](../../../specs/001-openguard-kids-mvp/plan.md#integration-execution-order).

> **Historical amendment snapshot (superseded as to status) v0.1.27 (SC01–SC16):** [Owner decision](https://github.com/techeback-ctrl/OpenGuard/blob/001-openguard-kids-mvp/docs/decisions.md). Independent daily quota per managed device supersedes Q5 B shared budget and offline aggregate-overrun semantics. ADD15 targets selected authorized device. Existing conflicting draft mappings/tests require reconciliation, retain IDs and blockers; no acceptance claimed. No staffing/time design constraint. Cutoff retained pending Q4. SS03 unresolved; Q1–Q5 OPEN; all gates unchanged; no implementation authorized.


**Historical controlling status — Constitution v0.1.26 (2026-12-07):** II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). Full Constitution I–V and I-01 remain ratified at principle/design level only. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory. Earlier II.4 conditional/pending wording in historical decisions, clause annotations, mappings and receipts is superseded ONLY for the instructor confirmation condition; all substantive boundaries, mapping rows and remaining blockers are unchanged. Confirmation is reported by Owner, not independently verified with instructor.

**Historical approval snapshot (2026-12-07):** PRINCIPLE II (II.1–II.10) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; II-FINAL-RATIFICATION); II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). II.9.1–II.9.10 prior approval preserved. Q1–Q5 OPEN; PRINCIPLE III (III.1–III.13 and Review 3A–3D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; III-FINAL-RATIFICATION); PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.26). Specification/Plan not approved as a whole. No physical/wire schema, new TTL, provider, mechanism or quota algorithm freeze. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit remain mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083 and 111 applicable 2D cases NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime test, official speckit-analyze, CI/deploy/release authorized. II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).  Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

Earlier dated review/approval snapshots and verbatim decisions are historical. Prior pending/unapproved wording about II.9, whole II and whole III is superseded only as to Owner principle/design approval by II-2D-FINAL-RATIFICATION, II-FINAL-RATIFICATION, III-3A–3D and III-FINAL-RATIFICATION. All prior decisions, dependencies and exclusions remain unchanged; current approval follows docs/decisions.md. Earlier pending wording for individual IV clauses and whole IV is superseded only as to principle/design approval by IV-4A–4D and IV-FINAL-RATIFICATION; all technical conditions and NOT RUN statuses remain. Earlier pending wording for V clauses and whole V in all dated review/approval sections is historical, superseded only as to principle/design approval by V-5A–5D and V-FINAL-RATIFICATION. I–IV approvals and all technical conditions, exclusions and NOT RUN statuses remain. FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25). Earlier dated review/approval snapshots (including V-FINAL-RATIFICATION and the CP summary), verbatim Owner decisions and earlier validation receipts are historical and retained unchanged; their whole-Constitution pending/not-ratified wording is superseded only by FULL-CONSTITUTION-FINAL-RATIFICATION for principle/design approval. All other conditions, exclusions, technical blockers and execution statuses remain in force.

Reviewer-owned; tất cả chưa được nhóm duyệt. Tick chỉ sau review chất lượng yêu cầu, không đồng nghĩa test pass.

- [ ] CHK001 NT1–NT6, danh mục cấm và F1–F5 được bảo toàn.
- [ ] CHK002 Mỗi MUST có acceptance, test target và task; SHOULD/BONUS tách riêng.
- [ ] CHK003 Q1: thời điểm khóa, ân hạn và NT6 được giải quyết bằng phương án an toàn có thể đo.
- [ ] CHK004 Q2: N ngày và fail-open/closed được chốt, không chạy ẩn.
- [ ] CHK005 Q3: bộ miền an toàn, mẫu 50/20 và 200 mục được chốt.
- [ ] CHK006 Q4: schema và PRIVACY.md, retention, deletion offline, audit/consent có mục đích và thời hạn.
- [ ] CHK007 Q5: quota nhiều thiết bị, timezone, DNS query vs duration được chốt.
- [ ] CHK008 Auth, role/ownership, CSRF, TLS, token, encryption, ACL có tiêu chí test.
- [ ] CHK009 Heartbeat/WS, offline, versioning, idempotency, latency đều đo được.
- [ ] CHK010 Có môi trường Windows 10/11 lab được phép và bằng chứng không thu dữ liệu cấm.
- [ ] CHK011 Review consistency bằng speckit-analyze chính thức; không còn blocker.

- [ ] CHK012 I-01: ba tiến trình nội bộ bảo toàn 5 thành phần đề bài; FR-001/008 và AC/task đủ rõ; không nới lỏng F5. Owner đã duyệt thiết kế, checklist reviewer và test chưa hoàn tất.

- [ ] CHK013 II.7: minh bạch thời hạn 90 ngày từ ts, countdown/expiry hai vai trò, tự dọn server/agent, offline/startup, quyền parent xóa, sync trễ không gia hạn. Owner duyệt II.7; checklist reviewer và test chưa hoàn tất. II.8 Hybrid và II.10 MVP có quyết định riêng; Q4/Q5 chưa đóng.

- [ ] CHK014 II.10: thống kê số truy vấn DNS theo tên miền, nhãn đơn vị rõ, không suy diễn thời lượng website/lượt truy cập/số trang xem; tiêu chí Top 10 chờ Q5. Owner duyệt MVP, reviewer/test chưa hoàn tất.

- [ ] CHK015 II.8: Hybrid generation/cutoff, trusted time, giữ dữ liệu mới xác minh được, reject dữ liệu cũ/không chắc chắn, race/retry/backup, ACK từng thiết bị, không thêm field ActivityEvent; Q4 chi tiết còn mở. Owner duyệt phương án; reviewer/test chưa hoàn tất.

- [ ] CHK016 II-2A: source allowlist, 3 groups, strict 7 keys/9 types, nullable semantics, foreground/lock/idle, local PSL, privacy canary and safe log/backup tests; reviewer/test pending. Owner approved design, not runtime PASS.

- [ ] CHK017 II.5: Argon2id, lock/rate limit, session/CSRF, TLS pin, device token/rotation, AES-256-GCM/DPAPI/ACL, scoped RBAC/IDOR; cases 2C-01–18; Owner design approved, reviewer/test pending.
- [ ] CHK018 II.6: shared report engine, same scoped synchronized dataset, audit, offline freshness/pending, retention/hybrid cache invalidation; cases 2C-19–30; Owner design approved, reviewer/test pending.

- [ ] CHK019 II.4: conditional Railway/LAN + scoped provider/DNS, minimum egress, no unauthorized transfer/telemetry, NT6, no Cloud Backup/Restore feature, operator responsibility and stale snapshot gate, 2B-01–12; instructor confirmation and reviewer/test pending. Owner design approved only.

- [ ] CHK020 II-2D.1 A–J Owner-approved partial Server inventory; field-level coverage, nested/candidate metadata, protection/ownership, no duplicate history, SQLite/WAL deletion and Quality Gate; 22 cases NOT RUN. Q4 retention and 2D.2–2D.4 design reviewed (E excluded). SC02 per-device quota selected; persistence/offline/reset/deletion semantics and instructor review if needed remain OPEN. II.9 principle/design approved; actual checks NOT RUN.

- [ ] CHK021 II-2D.2 A–J Owner-approved partial Agent inventory; L01–L12 candidates, DPAPI/ACL/IPC, 7 fields, outbox, Hybrid Deletion/ACK, offline reports and Quality Gate, 30 cases NOT RUN. Valid per-device remaining quota offline; no regrant; Q5 algorithm and Q4 retention OPEN; 2D.3–2D.4 design reviewed (E excluded). II.9 principle/design approved; actual checks NOT RUN.

- [ ] CHK022 II-2D.3 A–J Owner-approved partial transient/transport inventory; RAM, IPC, DNS, HTTPS/WSS, auth/enrollment/rotation, heartbeat, policy/command/ACK, events/Hybrid, requests/reports/audit/browser/logs and payload Quality Gate; 30 cases NOT RUN. No frozen payload schema or new retention/algorithm; Q4/Q5 OPEN; 2D.4 design reviewed (E excluded); II.9 principle/design approved only.

- [ ] CHK023 II-2D.4 A–J approved with E OUT OF SCOPE; provider inventory INF-01–11, scoped Cloud Lab, primary volume, keys, TLS/pinning, DNS, CA, Git/CI/registry, operator copies and Quality Gate; 29 applicable cases NOT RUN; 2D.4-17 excluded, not PASS; no provider-log-retention requirement. Q4/Q5 OPEN, instructor confirmation pending, final II.9 principle/design approved.

- [ ] CHK024 DM01–DM08 design disposition approved: 426 inventory occurrences, K/C/M/X, four X excluded from default MVP, conditional and derived fields preserve approved functionality, AC-030/T076/T083 verification pending. Q1–Q5 OPEN; final II.9 principle/design approved; no physical schema or runtime PASS.

- [ ] CHK025 M01–M13 approved at design-direction level; all detailed Q1–Q5/Plan dependencies and existing AC/task verification remain open/NOT RUN. No schema, payload, algorithm or new TTL approval; II.9 principle/design approved only. Verify retained DM classifications and privacy boundaries before implementation.

- [ ] CHK026 CP01–CP08 canonical inventory document organization approved; CP-QA01–16 static evidence in docs/draft-validation.md; actual FR-030/AC-030/T076/T083 and final Quality Gate remain NOT RUN/pending. Q1–Q5 OPEN, final II.9 principle/design approved.

- [ ] CHK027 PQG01–PQG12 approved at framework-design level; G1 DG01–DG10, G2 IG01–IG12, G3 lab checks, manual/automatic evidence, hard gate and change control in PRIVACY.md section 10. Actual gate execution, AC-030/T076/T083, 111 applicable 2D cases NOT RUN; Q1–Q5/Plan/instructor/environment dependencies unresolved; final II.9 principle/design approved.

## III-3A–3D — Owner approval of III.1–III.13 (2026-12-07)

**Historical approval snapshot:** III.1–III.13 individual approvals preserved; whole III subsequently ratified at III-FINAL-RATIFICATION. All technical dependencies remain open.

III.1–III.13 (Review 3A–3D) APPROVED BY OWNER — principle and design directions only; whole Principle III NOT RATIFIED, pending separate Final Ratification; IV–V and whole Constitution NOT RATIFIED.

Reviewer-owned 27 checklist rows remain unchecked and unchanged. Review III.1–III.13 at principle/design level is Owner approval, not checklist execution. Safety Gate (consent/scope, visibility, NT6, authorization, safe stop/recovery) and PQG require actual applicable evidence; refer to existing AC/tasks and clause mapping. No checklist/test PASS.

I–II prior approvals preserved; II.4 conditional on instructor confirmation; Q1–Q5 OPEN; no Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, IPC mechanism, DNS provider, lock implementation or quota algorithm selected. No activation, runtime PASS, implementation, CI/deploy/release or official speckit-analyze authorized. All safety and privacy gates remain applicable; dependent scope BLOCKED until resolved.

## III-FINAL-RATIFICATION — Principle III (2026-12-07)

PRINCIPLE III (III.1–III.13 and Review 3A–3D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; III-FINAL-RATIFICATION); IV–V and whole Constitution NOT RATIFIED.

Owner ratification is not reviewer checklist approval or runtime PASS. Preserve 27 unchecked checklist rows and both applicable Safety Gate/PQG requirements.

I–II approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope, R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC implementation, DNS provider, mechanism or quota algorithm freeze. Safety Gate and Privacy Quality Gate both mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083, 111 applicable 2D cases and 13 III mapping rows NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No activation, implementation, official speckit-analyze, runtime PASS, CI/deploy/release authorized. IV–V, whole Constitution, Specification and Plan not approved as a whole.

## IV-4A–4D — Owner approval of IV.1–IV.16 (2026-12-07)

**Historical approval snapshot:** individual IV approvals preserved; whole IV subsequently ratified by IV-FINAL-RATIFICATION. The QA01 mapping correction, QA02 formatting and QA08 status annotation supersede only the erroneous document details; all original requirements and execution statuses remain.

IV.1–IV.16 (Review 4A–4D) APPROVED BY OWNER — principle and design directions only; whole Principle IV NOT RATIFIED, pending separate Final Ratification; V and whole Constitution NOT RATIFIED.

All 27 existing reviewer-owned checklist rows remain unchecked; Owner clause approval and static review are not independent reviewer acceptance. IV.10–IV.13 govern evidence and status when actual execution is authorized.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope; R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, lock/IPC mechanism, DNS provider, quota algorithm, new tool or framework selection. Safety Gate and PQG both mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned review mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole IV, V, Constitution, Specification and Plan not approved as a whole.

## IV-FINAL-RATIFICATION — Principle IV (2026-12-07)

PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); V and whole Constitution NOT RATIFIED.

27 reviewer-owned rows unchanged and unchecked. Owner design ratification and QA document corrections are not independent reviewer or runtime acceptance.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12 and QA03–QA07 remain unresolved for affected scope; R11 prior status alignment preserved. QA01/QA02/QA08 document corrections only, not acceptance or blocker closure for runtime. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, DNS provider, quota algorithm, new tool/framework or KPI measurement protocol selected. Safety Gate and PQG mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. V, whole Constitution, Specification and Plan not approved as a whole.

## V-5A–5D — Owner approval of V.1–V.16 (2026-12-07)

**Historical approval snapshot:** individual clause approvals preserved; whole V subsequently ratified at V-FINAL-RATIFICATION. V.8/V.16 source constraints unchanged. Later V mapping additions are design follow-ups, not execution results.

V.1–V.16 (Review 5A–5D) APPROVED BY OWNER — principle and design directions only; whole Principle V NOT RATIFIED, pending separate Final Ratification; whole Constitution NOT RATIFIED.

27 original reviewer-owned rows unchecked and unchanged. AQ01–AQ10 and V.8 code-size/UI checks are design directions within existing gates, not new checklist IDs or completed evidence.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, lint tool or measurement protocol selected. Safety Gate and PQG mandatory; architecture review integrates with existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole V, Constitution, Specification and Plan not approved as a whole.

## V-FINAL-RATIFICATION — Principle V (2026-12-07)

PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); whole Constitution NOT RATIFIED, pending separate Full Constitution Final Ratification.

All 27 reviewer-owned rows unchanged and unchecked. V.8/V.16/AQ01–AQ10 require later actual review/evidence; design ratification not reviewer acceptance.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing gates, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole Constitution, Specification and Plan remain NOT RATIFIED/NOT APPROVED.

## FULL-CONSTITUTION-FINAL-RATIFICATION — Whole Constitution (2026-12-07)

FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25).

Approved baseline: `9707cdc549b1a8576e7abd81fdd73edded5e0fa6` (Constitution v0.1.24). Version v0.1.25 records the Owner approval and document status alignment only; no principle or technical requirement is changed. Preserve I-01, II.1–II.10 (II.4 conditional), II.9.1–II.9.10, III.1–III.13, IV.1–IV.16, V.1–V.16 and their prior approvals. Mandatory V.8/V.16 source <=500 lines/file, <=40 lines/function or method, small clear functions and small reusable UI components; A09/Plan counting and verification tooling still OPEN.

II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

## II-4-INSTRUCTOR-CONFIRMATION (2026-12-07)

II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).

Baseline: `611e3cbab5a91605b725049854978d07037c28a6` (v0.1.25). v0.1.26 records satisfaction of the instructor-confirmation condition only. Railway PaaS/Persistent Volume may replace VPS Lab; external DNS Resolver may receive only permitted minimal DNS queries after local filtering, without attached child/device IDs, credentials or activity history. Existing synthetic consented lab scope, third-party data prohibition outside the approved boundary, encryption, retention and egress restrictions remain. No direct instructor correspondence was supplied; provenance is Owner attestation. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory.
