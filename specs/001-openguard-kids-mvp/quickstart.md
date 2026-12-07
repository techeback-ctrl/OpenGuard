# Quickstart — implementation and acceptance plan

**Current approval (2026-12-07):** PRINCIPLE II (II.1–II.10) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; II-FINAL-RATIFICATION); II.4 remains CONDITIONAL on instructor confirmation. II.9.1–II.9.10 prior approval preserved. Q1–Q5 OPEN; PRINCIPLE III (III.1–III.13 and Review 3A–3D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; III-FINAL-RATIFICATION); PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); whole Constitution NOT RATIFIED, pending separate Full Constitution Final Ratification. Specification/Plan not approved as a whole. No physical/wire schema, new TTL, provider, mechanism or quota algorithm freeze. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit remain mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083 and 111 applicable 2D cases NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime test, official speckit-analyze, CI/deploy/release authorized.

Earlier dated review/approval snapshots and verbatim decisions are historical. Prior pending/unapproved wording about II.9, whole II and whole III is superseded only as to Owner principle/design approval by II-2D-FINAL-RATIFICATION, II-FINAL-RATIFICATION, III-3A–3D and III-FINAL-RATIFICATION. All prior decisions, dependencies and exclusions remain unchanged; current approval follows docs/decisions.md. Earlier pending wording for individual IV clauses and whole IV is superseded only as to principle/design approval by IV-4A–4D and IV-FINAL-RATIFICATION; all technical conditions and NOT RUN statuses remain. Earlier pending wording for V clauses and whole V in all dated review/approval sections is historical, superseded only as to principle/design approval by V-5A–5D and V-FINAL-RATIFICATION. I–IV approvals and all technical conditions, exclusions and NOT RUN statuses remain. Whole Constitution NOT RATIFIED; separate Full Constitution Final Ratification pending.

**Chưa có ứng dụng chạy được.** Chỉ sử dụng VM Windows 10/11 x64 có snapshot và sự đồng ý; tài khoản giả và người trưởng thành đóng vai. Không chạy chức năng hạn chế khi Q1 hoặc safety gate còn mở. Không dùng trẻ em thật, thiết bị của người khác chưa đồng ý, nội dung người lớn hay gọi dịch vụ khẩn cấp thật.

1. Cài Spec Kit chính thức theo README, chép overlay tài liệu sau khi init, kiểm tra branch và feature path. Review Q1–Q5 và checklist.
2. Chuẩn bị Python 3.11+, dependencies theo pyproject.toml sẽ được tạo, VM Windows 10/11, server lab có chứng chỉ TLS hợp lệ. Dùng snapshot và có quyền gỡ cài đặt/khôi phục.
3. Sau setup/foundation, chạy unit và contract tests bằng `python -m pytest tests/unit tests/contract` (đường dẫn dự kiến). Chạy integration tests khi fixture và server local sẵn sàng. Lệnh chưa chạy trong gói này.
4. Demo US1: tài khoản giả, mã ghép, Status UI luôn hiện; ba tiến trình và quyền, đóng/lỗi Child Dashboard, lỗi Status UI/Service, phục hồi công khai có giới hạn, tự dừng theo F5 khi không thể hiển thị; logout/revoke, wrong ownership. Gate: không chạy ẩn; không vô hiệu hóa công cụ quản trị.
5. Demo D1/US2: quota 3 phút, bộ test cảnh báo đủ dài 10/5/1 phút, lịch 7x48, idle và lock, lùi đồng hồ 3 giờ trong VM; đo sai số, ân hạn và NT6 theo Q1.
6. Demo US3: ứng dụng lab và các miền neutral, lý do chặn; >=48/50, 0/20 giáo dục, 200 mục, SafeSearch. Không dùng miền người lớn thật.
7. Demo US4: update policy <=60s, command <5s online, request/reply, ngắt mạng, đồng bộ lô không trùng, reject policy altered; expiry Q2.
8. Demo US5: đối chiếu parent/child-view, report/audit, retention 90 ngày từ ts, countdown/expiry hai vai trò, sync trễ/offline/startup, không báo cáo/gửi dữ liệu hết hạn, quyền parent chủ động xóa (II.7); xóa online/offline bằng Hybrid (II.8), test cutoff trước/tại/sau, dữ liệu mới đáng tin, clock rollback/reboot/mất anchor, concurrent sync/delete, backup và ACK; Q4 chi tiết còn mở; kiểm tra quyền chéo. Demo thống kê số truy vấn DNS riêng với thời lượng ứng dụng (II.10 MVP), không suy diễn lượt truy cập/số trang/thời lượng website; tiêu chí Top 10 chờ Q5.
9. Chạy Windows regression riêng trên 10 và 11, review privacy/ACL/transport, ghi evidence theo AC. Chỉ PASS khi có kết quả, commit, môi trường, ngày và log đã lọc. Chạy $speckit-converge sau implement; bổ sung việc còn thiếu và lặp.

Review 2A lab: cases 2A-01–22 per spec; use synthetic canaries, test foreground/lock/idle, hash/PSL, schema, reject forbidden payload without log, inspect cache/traffic/backup. No real child data. Native validation pending.

Review 2C: execute cases 2C-01–30 per spec and traceability, including crypto tampering/missing key, expired/revoked session/token, rotation, invalid pin, cross-scope/ACL, parent/child parity, offline/reconnect, expiry/deletion cache. Use synthetic data in consented lab only. No real credentials or activity in evidence.

## Target environments (design only)
Local/LAN for development and controlled acceptance; Railway selected as Cloud Lab using the same backend and SQLite/SQLAlchemy on persistent storage. Deployment instructions, trusted certificates/pins and verification receipts remain to implement after approval gates. No Railway project or deployed endpoint has been verified. Use synthetic data only.

## Review 2B acceptance guidance
Run 2B-01–12 from spec and traceability on consented synthetic lab; Railway tests only after required instructor confirmation and explicit deploy authorization. Verify persistent volume, scoped TLS/pin, DNS, OGK-controlled log sanitation and egress/NT6. Railway internal Logs/provider retention are OUT OF SCOPE (2D.4 E/C02); F4 audit remains mandatory. No Cloud Backup/Restore feature; operator checks infra backup settings and any copies. 2B-10 uses synthetic stale snapshot and restore gate only; no old activity restore if current generation/cutoff cannot be proved. Do not run tests with actual children.

## 2D.1 and Q5 acceptance guidance (design only)
Review 2D.1-01–22 against PRIVACY.md, actual migration, SQLite files and API in consented synthetic lab; no cloud backup feature. Q5 B selected: demonstrate one shared child budget across devices, switching devices does not allocate a separate budget; define simultaneous/offline/reconnect/clock/reset/deletion scenarios and expected results in Q5 before implementation. Q1/Q2/Q4 and 2D.2–2D.4 remain open. No deployment or tests run.

## 2D.2 acceptance guidance (design only)
Review 2D.2-01–30 on consented Windows 10/11 lab VMs; test local DB/config/DPAPI/ACL, scope/IPC, policy cache, outbox crash/retry, deletion/ACK and report freshness. Offline quota example 90 min shared, confirmed used 70, two devices cache remaining 20 each; sequential offline use up to 20 each yields 110 total; accepted overrun. Do not reset cached allowance on restart/clock rollback; verify reconcile/reset/expiry and simultaneous usage after Q5/Q2/Q1/Q4 design approval. No claim of strict global cap while offline. No deployment or tests run.

## 2D.3 acceptance guidance (design only)
Run 2D.3-01–30 on consented synthetic Windows lab and scoped Server only after relevant approvals. Inspect RAM collection boundaries, IPC scope, DNS attribution and egress, actual pinned HTTPS/WSS connections, token rotation/expiry, heartbeat, command replay, event envelope, deletion ordering, browser storage/logout and sanitized logs. Keep cached remaining offline allowance and accepted aggregate overrun; Q4/Q5 protocol/TTL unresolved. Review provider behavior separately at 2D.4. No tests or deployment run.

## 2D.4 acceptance guidance (design only)
Review applicable 2D.4 cases with synthetic lab fixtures and explicit authorization. No standalone Railway provider-log retention test; 2D.4-17 excluded; 15/16 only OGK-controlled output/egress. Preserve app privacy, F4 audit, retention/Hybrid, no Cloud Backup. Verify provider settings needed for in-scope deployment, no provider log TTL gate. 29 applicable cases NOT RUN; Q4/Q5 OPEN; II.9 and whole Principle II ratified at principle/design level only (II.4 conditional).

## III-3A–3D — Owner approval of III.1–III.13 (2026-12-07)

**Historical approval snapshot:** III.1–III.13 individual approvals preserved; whole III subsequently ratified at III-FINAL-RATIFICATION. All technical dependencies remain open.

III.1–III.13 (Review 3A–3D) APPROVED BY OWNER — principle and design directions only; whole Principle III NOT RATIFIED, pending separate Final Ratification; IV–V and whole Constitution NOT RATIFIED.

Future lab only: authorized Windows VM with restore path, adult role-play and synthetic fixtures; test enrollment/scope, NT6 and blocked lock, scoped app/DNS, least privilege and IPC, visible icon loss, admin stop/uninstall and safe recovery against existing AC/tasks. No real emergency calls, real children, real activity or uncontrolled deployment. Safety Gate and PQG must be verified before affected functionality; Q1–Q5 still open. No demo or lab run yet.

I–II prior approvals preserved; II.4 conditional on instructor confirmation; Q1–Q5 OPEN; no Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, IPC mechanism, DNS provider, lock implementation or quota algorithm selected. No activation, runtime PASS, implementation, CI/deploy/release or official speckit-analyze authorized. All safety and privacy gates remain applicable; dependent scope BLOCKED until resolved.

## III-FINAL-RATIFICATION — Principle III (2026-12-07)

PRINCIPLE III (III.1–III.13 and Review 3A–3D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; III-FINAL-RATIFICATION); IV–V and whole Constitution NOT RATIFIED.

No test, demo, build or activation performed. Consented synthetic Windows lab only; OS lock BLOCKED Q1, safe stop and scope evidence required; no actual emergency calls. All Safety Gate/PQG applicable checks pending.

I–II approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope, R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC implementation, DNS provider, mechanism or quota algorithm freeze. Safety Gate and Privacy Quality Gate both mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083, 111 applicable 2D cases and 13 III mapping rows NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No activation, implementation, official speckit-analyze, runtime PASS, CI/deploy/release authorized. IV–V, whole Constitution, Specification and Plan not approved as a whole.

## IV-4A–4D — Owner approval of IV.1–IV.16 (2026-12-07)

**Historical approval snapshot:** individual IV approvals preserved; whole IV subsequently ratified by IV-FINAL-RATIFICATION. The QA01 mapping correction, QA02 formatting and QA08 status annotation supersede only the erroneous document details; all original requirements and execution statuses remain.

IV.1–IV.16 (Review 4A–4D) APPROVED BY OWNER — principle and design directions only; whole Principle IV NOT RATIFIED, pending separate Final Ratification; V and whole Constitution NOT RATIFIED.

Future testing only, after authorization and applicable gates: TDD, distinct test layers, negative cases, quantitative results, receipts and reviewer per IV.1–IV.16. No real children, real emergency calls, hidden monitoring, or actual unsafe enforcement. Provider internal logs are excluded, OGK-controlled outputs/F4 audit remain; operator stale snapshot fixture only, no Cloud Backup. No lab run, no CI/deploy.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope; R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, lock/IPC mechanism, DNS provider, quota algorithm, new tool or framework selection. Safety Gate and PQG both mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned review mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole IV, V, Constitution, Specification and Plan not approved as a whole.

## IV-FINAL-RATIFICATION — Principle IV (2026-12-07)

PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); V and whole Constitution NOT RATIFIED.

All runtime tests remain NOT RUN. Prior Railway internal Logs exclusion preserved; OGK logs and F4 audit mandatory. No lab, CI/deploy or release performed.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12 and QA03–QA07 remain unresolved for affected scope; R11 prior status alignment preserved. QA01/QA02/QA08 document corrections only, not acceptance or blocker closure for runtime. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, DNS provider, quota algorithm, new tool/framework or KPI measurement protocol selected. Safety Gate and PQG mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. V, whole Constitution, Specification and Plan not approved as a whole.

## V-5A–5D — Owner approval of V.1–V.16 (2026-12-07)

**Historical approval snapshot:** individual clause approvals preserved; whole V subsequently ratified at V-FINAL-RATIFICATION. V.8/V.16 source constraints unchanged. Later V mapping additions are design follow-ups, not execution results.

V.1–V.16 (Review 5A–5D) APPROVED BY OWNER — principle and design directions only; whole Principle V NOT RATIFIED, pending separate Final Ratification; whole Constitution NOT RATIFIED.

No runtime execution. Future lab preserves visibility/NT6, scope, safe recovery, native evidence and data boundaries. V.8 coding standard applies to authorized build/review; no code or tool run. Railway internal Logs excluded; OGK sanitation and F4 audit mandatory.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, lint tool or measurement protocol selected. Safety Gate and PQG mandatory; architecture review integrates with existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole V, Constitution, Specification and Plan not approved as a whole.

## V-FINAL-RATIFICATION — Principle V (2026-12-07)

PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); whole Constitution NOT RATIFIED, pending separate Full Constitution Final Ratification.

No actual lab execution. Future authorized tests preserve I-01 visibility/NT6, safe lifecycle, privacy, transactions and source constraints. V mappings supplemented as design follow-ups only; no tool or environment chosen. Provider logs exclusions preserved.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing gates, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole Constitution, Specification and Plan remain NOT RATIFIED/NOT APPROVED.
