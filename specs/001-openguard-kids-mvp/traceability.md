# Traceability & Acceptance Matrix
Mỗi FR ánh xạ AC, file test dự kiến và task. **NOT RUN** nghĩa chưa triển khai/chưa nghiệm thu. MUST/SHOULD/BONUS là mức gốc; các quyết định kỹ thuật đề xuất trong Plan.
| Requirement | Đề bài | Mức | Story | Acceptance | Planned test | Tasks | Result |
|---|---|---|---|---|---|---|---|
| FR-001 | NT1, F5 | MUST | US1 | AC-001 | `tests/lab/test_visibility.py` | T007, T018 | NOT RUN |
| FR-002 | NT2, F3 | MUST | US5 | AC-002 | `tests/contract/test_events.py` | T071, T078 | NOT RUN |
| FR-003 | NT3 | MUST | US4 | AC-003 | `tests/integration/test_requests.py` | T054, T062 | NOT RUN |
| FR-004 | NT4 | MUST | US3 | AC-004 | `tests/lab/test_explanations.py` | T043, T048 | NOT RUN |
| FR-005 | NT5 | MUST | US5 | AC-005 | `tests/integration/test_report_parity.py` | T072, T079 | NOT RUN |
| FR-006 | NT6 | MUST | US2 | AC-006 | `tests/lab/test_safety.py` | T030, T036 | NOT RUN |
| FR-007 | Danh mục cấm, tr.2 | MUST | US1 | AC-007 | `tests/lab/test_safety_scope.py` | T008, T019 | NOT RUN |
| FR-008 | 2.2 | MUST | US1 | AC-008 | `tests/lab/test_runtime.py` | T009, T020 | NOT RUN |
| FR-009 | 2.3 enrollment | MUST | US1 | AC-009 | `tests/integration/test_enrollment.py` | T010, T021 | NOT RUN |
| FR-010 | 2.3 heartbeat | MUST | US4 | AC-010 | `tests/integration/test_heartbeat.py` | T055, T063 | NOT RUN |
| FR-011 | 2.3 WebSocket, F4 | MUST | US4 | AC-011 | `tests/integration/test_commands.py` | T056, T064 | NOT RUN |
| FR-012 | 2.3 offline | MUST | US4 | AC-012 | `tests/integration/test_offline_sync.py` | T057, T065 | NOT RUN |
| FR-013 | 2.3 policy expiry | MUST | US4 | AC-013 | `tests/unit/test_expiry.py` | T058, T066 | NOT RUN |
| FR-014 | F1 quota | MUST | US2 | AC-014 | `tests/lab/test_quota.py` | T031, T037 | NOT RUN |
| FR-015 | F1 schedule | MUST | US2 | AC-015 | `tests/lab/test_schedule.py` | T032, T038 | NOT RUN |
| FR-016 | F1 active time | MUST | US2 | AC-016 | `tests/lab/test_usage.py` | T033, T039 | NOT RUN |
| FR-017 | F1 warnings | MUST | US2 | AC-017 | `tests/lab/test_warnings.py` | T034, T040 | NOT RUN |
| FR-018 | F1 clock rollback | MUST | US2 | AC-018 | `tests/lab/test_clock.py` | T035, T041 | NOT RUN |
| FR-019 | F1 nhóm ứng dụng | SHOULD | US2 | AC-019 | `tests/unit/test_category_quota.py` | T088 | NOT RUN |
| FR-020 | F1 thưởng giờ | BONUS | US4 | AC-020 | `tests/integration/test_rewards.py` | T089 | NOT RUN |
| FR-021 | F2 app rules | MUST | US3 | AC-021 | `tests/lab/test_app_rules.py` | T044, T049 | NOT RUN |
| FR-022 | F2 blocked app | MUST | US3 | AC-022 | `tests/lab/test_app_rules.py` | T044, T049 | NOT RUN |
| FR-023 | F2 DNS | MUST | US3 | AC-023 | `tests/lab/test_dns.py` | T045, T050 | NOT RUN |
| FR-024 | F2 categories | MUST | US3 | AC-024 | `tests/unit/test_categories.py` | T046, T051 | NOT RUN |
| FR-025 | F2 SafeSearch | MUST | US3 | AC-025 | `tests/lab/test_safesearch.py` | T047, T052 | NOT RUN |
| FR-026 | F3 schema | MUST | US5 | AC-026 | `tests/contract/test_events.py` | T071, T078 | NOT RUN |
| FR-027 | F3 dashboard | MUST | US5 | AC-027 | `tests/integration/test_reports.py` | T073, T080 | NOT RUN |
| FR-028 | F3 child UI | MUST | US5 | AC-028 | `tests/lab/test_child_reports.py` | T074, T081 | NOT RUN |
| FR-029 | F3 retention/deletion | MUST | US5 | AC-029 | `tests/integration/test_deletion.py` | T075, T082 | NOT RUN |
| FR-030 | F3 PRIVACY.md | MUST | US5 | AC-030 | `tests/contract/test_privacy_inventory.py` | T076, T083 | NOT RUN |
| FR-031 | F4 data model | MUST | US1 | AC-031 | `tests/integration/test_ownership.py` | T011, T022 | NOT RUN |
| FR-032 | F4 propagation | MUST | US4 | AC-032 | `tests/integration/test_propagation.py` | T059, T067 | NOT RUN |
| FR-033 | F4 integrity | MUST | US4 | AC-033 | `tests/contract/test_policy_integrity.py` | T060, T068 | NOT RUN |
| FR-034 | F4 audit | MUST | US5 | AC-034 | `tests/integration/test_audit.py` | T077, T084 | NOT RUN |
| FR-035 | F5 parent auth | MUST | US1 | AC-035 | `tests/integration/test_auth.py` | T012, T023 | NOT RUN |
| FR-036 | F5 TOTP | BONUS | US1 | AC-036 | `tests/integration/test_totp.py` | T090 | NOT RUN |
| FR-037 | F5 session | MUST | US1 | AC-037 | `tests/integration/test_session.py` | T013, T024 | NOT RUN |
| FR-038 | F5 TLS | MUST | US1 | AC-038 | `tests/lab/test_tls.py` | T014, T025 | NOT RUN |
| FR-039 | F5 device identity | MUST | US1 | AC-039 | `tests/integration/test_device_auth.py` | T015, T026 | NOT RUN |
| FR-040 | F5 storage | MUST | US1 | AC-040 | `tests/unit/test_crypto.py` | T016, T027 | NOT RUN |
| FR-041 | F5 RBAC/IDOR | MUST | US1 | AC-041 | `tests/integration/test_ownership.py` | T011, T022 | NOT RUN |
| FR-042 | F5 local privilege | MUST | US1 | AC-042 | `tests/lab/test_runtime.py` | T009, T020 | NOT RUN |
| FR-043 | 2.2 dashboard | MUST | US4 | AC-043 | `tests/lab/test_dashboard_mobile.py` | T061, T069 | NOT RUN |
| FR-044 | 2.2 server/cache | MUST | US1 | AC-044 | `tests/integration/test_persistence.py` | T017, T028 | NOT RUN |

## I-01
- FR-001 / AC-001 / T007, T018: Status UI minh bạch, Dashboard độc lập; mất biểu tượng thì dừng quản lý và tự dừng nếu không thể hiển thị theo F5.
- FR-008 / AC-008 / T009, T020: Core Service + Status UI + Child Dashboard; đúng quyền, phiên và recovery. FR-007/042 giữ nguyên an toàn, ACL, gỡ bình thường.
- 44 FR/AC và 90 task giữ nguyên ID; mọi runtime acceptance NOT RUN.

## II-07 — partial approval
- F3 / FR-029 / AC-029 / T075, T082: II.7 được Owner duyệt (90 ngày tính từ ts; hiển thị expiry/countdown; parent xóa chủ động; auto-retention server/agent, offline/startup). II.8/Q4 và II.10/Q5 vẫn đang thảo luận, không ratify phương án generation hoặc metric tên miền. ID giữ nguyên; mọi acceptance NOT RUN.

## II-10 — MVP approval
- F2/F3 / FR-027 / AC-027 / T073, T080: thống kê số truy vấn DNS theo tên miền; tách thời lượng ứng dụng, không suy diễn thời lượng website/lượt truy cập/số trang xem. Owner duyệt MVP; tiêu chí Top 10 chờ Q5. NOT RUN. II.8/Q4 vẫn mở.

## II-08 — Hybrid approval
- F3 / FR-029 / AC-029 / T075, T082; FR-012 offline sync: Hybrid generation + cutoff; bảo toàn dữ liệu mới đáng tin, reject dữ liệu cũ/không xác minh, test race/clock/backup/ACK. Q4 chi tiết OPEN. NOT RUN.

## II-2A — approved
- FR-002/026 / AC-002/026 / T071,T078: cases 2A-01–14, strict schema and source minimization; FR-016/AC-016/T033,T039 (foreground, lock/idle), FR-021/AC-021/T044,T049 (hash), FR-023/AC-023 (DNS normalization cross-check).
- FR-007 / AC-007 / T008,T019: 2A-15–22 privacy audit and safe errors. Cases refine existing ACs, all NOT RUN.
