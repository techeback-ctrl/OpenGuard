# Feature Specification: OpenGuard Kids MVP

> **Phạm vi nghiệm thu 16/12/2026** · [OpenGuard Kids trên Railway](../../docs/final/README.md) · Một máy Windows 11 x64 của trẻ, phụ huynh dùng trình duyệt qua mạng khác, Server trên Railway. Local/LAN phục vụ hồi quy. Chưa triển khai Cloud và chưa đạt C01–C14. FR-009–013, FR-032–033, FR-038–039 và FR-043 được kiểm chứng qua Internet. Cổng công khai 443. Kết quả CI không thay thế kiểm tra tác động tại máy trẻ.

> **CURRENT BASELINE — Constitution v0.1.34 · 2026-12-08 (design only).** [Decision Log: current status](../../docs/decisions.md#current-baseline--2026-12-08). Approved design commit [3a8a3f0](https://github.com/techeback-ctrl/OpenGuard/commit/3a8a3f00db535ac1f1323942fb690995e078f279). I–V/I-01, SC01–SC16, Q1–Q5 design (42/42 groups), SP01–SP07 approved; II.4 instructor confirmation satisfied by Owner attestation; SS03 Safe Lock design selected. 44 FR / 44 AC / 90 tasks (41 MUST, 1 SHOULD, 2 BONUS); 0/90 completed. Q1–Q5 acceptance dependencies and R/S/QA/A blockers OPEN; G1 CONDITIONAL/BLOCKED for dependent scope, G2/G3 and product acceptance NOT RUN. P1 official Spec Kit activation BLOCKED/not executed. No new physical/wire freeze, implementation/CI/deploy/release authorization. Historical snapshots apply only where not superseded; do not reopen approved decisions. [Handover](../../AGENTS.md) · [Integrator plan](../../specs/001-openguard-kids-mvp/plan.md#integration-execution-order).

> **Historical amendment snapshot (superseded as to status) v0.1.27 (SC01–SC16):** See [Owner decision](https://github.com/techeback-ctrl/OpenGuard/blob/001-openguard-kids-mvp/docs/decisions.md). Independent daily quota per managed device replaces shared-child quota, including offline semantics; ADD15 targets selected authorized device; no regrant. Earlier conflicting draft rows require reconciliation before approval. No staffing/time design constraint. Retain generation and cutoff pending Q4, all inventory and controls, Q1–Q5 OPEN, SS03 unresolved, blockers and gates unchanged. No schema or protocol freeze. Spec/Plan NOT APPROVED.


**Historical controlling status — Constitution v0.1.26 (2026-12-07):** II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). Full Constitution I–V and I-01 remain ratified at principle/design level only. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory. Earlier II.4 conditional/pending wording in historical decisions, clause annotations, mappings and receipts is superseded ONLY for the instructor confirmation condition; all substantive boundaries, mapping rows and remaining blockers are unchanged. Confirmation is reported by Owner, not independently verified with instructor.

**Historical approval snapshot (2026-12-07):** PRINCIPLE II (II.1–II.10) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; II-FINAL-RATIFICATION); II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). II.9.1–II.9.10 prior approval preserved. Q1–Q5 OPEN; PRINCIPLE III (III.1–III.13 and Review 3A–3D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; III-FINAL-RATIFICATION); PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.26). Specification/Plan not approved as a whole. No physical/wire schema, new TTL, provider, mechanism or quota algorithm freeze. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit remain mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083 and 111 applicable 2D cases NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime test, official speckit-analyze, CI/deploy/release authorized. II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).  Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

Earlier dated review/approval snapshots and verbatim decisions are historical. Prior pending/unapproved wording about II.9, whole II and whole III is superseded only as to Owner principle/design approval by II-2D-FINAL-RATIFICATION, II-FINAL-RATIFICATION, III-3A–3D and III-FINAL-RATIFICATION. All prior decisions, dependencies and exclusions remain unchanged; current approval follows docs/decisions.md. Earlier pending wording for individual IV clauses and whole IV is superseded only as to principle/design approval by IV-4A–4D and IV-FINAL-RATIFICATION; all technical conditions and NOT RUN statuses remain. Earlier pending wording for V clauses and whole V in all dated review/approval sections is historical, superseded only as to principle/design approval by V-5A–5D and V-FINAL-RATIFICATION. I–IV approvals and all technical conditions, exclusions and NOT RUN statuses remain. FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25). Earlier dated review/approval snapshots (including V-FINAL-RATIFICATION and the CP summary), verbatim Owner decisions and earlier validation receipts are historical and retained unchanged; their whole-Constitution pending/not-ratified wording is superseded only by FULL-CONSTITUTION-FINAL-RATIFICATION for principle/design approval. All other conditions, exclusions, technical blockers and execution statuses remain in force.

**Feature Branch**: `001-openguard-kids-mvp` (đã tạo)  
**Created**: 2026-12-05  
**Status**: SP01–SP07 approved at design level (v0.1.34); Q1–Q5 design approved, acceptance dependencies OPEN; official CLI and product tests NOT RUN.  
**Input**: Đề bài DOCX 8 trang; [bản trích xuất trong repo](../../docs/source/MoTa_Doan_QLyViecSuDungPCCuaTre.extracted.md), [provenance](../../docs/source/README.md). DOCX nhị phân chưa có trong repo.

## User Scenarios & Testing

Tất cả 5 user story thuộc phạm vi bắt buộc; P1 không có nghĩa thực hiện song song không cần nền tảng chung. Mỗi story có fixture/contract độc lập để demo sau nền tảng. SHOULD/BONUS không được thay thế MUST.

### US1 — Ghép đôi có đồng ý và nền tảng an toàn (Priority: P1)

Phụ huynh ghép đôi máy lab và trẻ nhìn thấy Agent hoạt động.

**Why this priority**: thuộc yêu cầu bắt buộc hoặc nguyên tắc NT trong đề.

**Independent Test**: Tạo tài khoản giả, ghép thiết bị VM, kiểm tra UI, phiên, quyền sở hữu và thu hồi.

**Acceptance Scenarios (Given / When / Then)**:

- **AC-001 (FR-001)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Quan sát Status UI và thông báo khởi động; đóng/lỗi Child Dashboard, xác nhận quản lý tiếp tục chỉ khi Status UI vẫn hiển thị và gate an toàn đạt; giả lập mất Status UI, xác nhận dừng thu thập và hạn chế, phục hồi UI công khai có giới hạn; nếu không thể hiển thị, xác nhận Agent tự dừng theo F5. Chỉ tiếp tục khi trạng thái minh bạch được xác nhận trở lại. Review 2D.2: 2D.2-15. See final case mapping. Review 2D.3: 2D.3-06. See final case mapping.

- **AC-007 (FR-007)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Review mã, cấu hình, log và đường truyền; xác nhận phạm vi đồng ý và gỡ cài đặt bình thường trong VM. 2A-15–22: fixture tài liệu/keystroke/URL có canary giả; reject payload và không echo log; review source/dependencies; traffic lab; lỗi collector; cache/backup không chứa dữ liệu cấm. Review 2B: 2B-07 Dependency/source/traffic review không truyền telemetry ngoài phạm vi; 2B-08 Log, lỗi, build output, URL/header và egress do OGK kiểm soát không được làm lộ token/key/history hoặc nội dung bị cấm; kiểm tra cấu hình triển khai cần thiết trong phạm vi được duyệt, không kiểm tra/quản lý retention hay log nội bộ Railway (2D.4 E OUT OF SCOPE); 2B-11 OGK từ chối kết nối ra ngoài allowlist; không fallback trái phạm vi. Review 2D.2: 2D.2-14. See final case mapping. Review 2D.3: 2D.3-29. See final case mapping. Review 2D.4: 2D.4-01, 2D.4-03, 2D.4-04, 2D.4-15, 2D.4-16, 2D.4-24, 2D.4-25, 2D.4-26, 2D.4-27, 2D.4-28. See scoped case mapping; 2D.4-17 out of scope.

- **AC-008 (FR-008)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Kiểm tra ba tiến trình và quyền/phiên; giả lập lỗi Dashboard, Status UI, Service trong VM; kiểm tra SCM Recovery Options và không hoạt động ẩn khi phục hồi; IPC từ phiên không được phép bị từ chối. Review 2D.2: 2D.2-04, 2D.2-05. See final case mapping. Review 2D.3: 2D.3-04, 2D.3-05, 2D.3-07. See final case mapping. M review: M02 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-009 (FR-009)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Mã đúng dùng được trong hạn; mã hết hạn, đã dùng, sai hoặc không thuộc phụ huynh bị từ chối; có biên nhận đồng ý. Review 2D.1: 2D.1-05, 2D.1-06. See final case mapping. Review 2D.3: 2D.3-14. See final case mapping. M review: M03, M12 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-031 (FR-031)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Hai phụ huynh và nhiều trẻ/thiết bị; truy vấn chéo bị từ chối. M review: M02, M12 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-035 (FR-035)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Thử độ dài, 5 lần sai, hạn khóa 15 phút bằng clock giả, rate limit; không lưu mật khẩu thô. Review 2C: 2C-01 Mật khẩu dưới 10 ký tự bị từ chối; 2C-02 DB chỉ giữ Argon2id hash mật khẩu, không raw; 2C-03 5 lần đăng nhập sai khóa 15 phút; 2C-04 Rate limit theo IP hoạt động. Review 2D.1: 2D.1-04. See final case mapping. M review: M01 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-037 (FR-037)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Kiểm tra thuộc tính cookie, phiên hết hạn, logout, yêu cầu ghi thiếu CSRF bị từ chối. Review 2C: 2C-05 Session hết hạn 12h bị từ chối; 2C-06 Logout thu hồi session server-side; 2C-07 Thao tác ghi thiếu CSRF bị từ chối. Review 2D.1: 2D.1-07. See final case mapping. Review 2D.3: 2D.3-27, 2D.3-28. See final case mapping. M review: M02 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-038 (FR-038)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Kiểm tra TLS tối thiểu và kết nối pin đúng/sai trong lab; không có fallback kết nối không an toàn. Review 2C: 2C-08 TLS pin sai bị từ chối, không downgrade. Review 2B: 2B-01 Đồng bộ Agent chỉ đến OGK-Server Railway đã xác thực; không gửi token/event ngoài scope; 2B-03 TLS/pin đúng, sai hoặc chứng chỉ không hợp lệ: reject khi sai, không downgrade. Review 2D.3: 2D.3-13. See final case mapping. Review 2D.4: 2D.4-12, 2D.4-13, 2D.4-23. See scoped case mapping; 2D.4-17 out of scope.

- **AC-039 (FR-039)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Hết hạn access, làm mới token, từ chối token sai device_id và thiết bị đã thu hồi. Review 2C: 2C-09 Access token quá 15 phút bị từ chối; 2C-10 Refresh token đã thu hồi bị từ chối; 2C-18 Refresh token cũ sau rotation không dùng lại. Review 2D.1: 2D.1-08. See final case mapping. Review 2D.2: 2D.2-08. See final case mapping. Review 2D.3: 2D.3-15, 2D.3-16, 2D.3-21. See final case mapping. Review 2D.4: 2D.4-11. See scoped case mapping; 2D.4-17 out of scope. M review: M05, M12 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-040 (FR-040)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Review dữ liệu lưu và config, test mã hóa/giải mã và thiếu khóa fail an toàn. Review 2C: 2C-11 DB copy thiếu khóa không đọc được field đã mã hóa; 2C-12 Ciphertext bị sửa không giải mã thành công; 2C-17 Thiếu khóa không fallback plaintext. Review 2B: 2B-09 Field nhạy cảm trong SQLite mã hóa AES-256-GCM, thiếu khóa không plaintext. Review 2D.1: 2D.1-11, 2D.1-12. See final case mapping. Review 2D.2: 2D.2-06, 2D.2-07, 2D.2-09, 2D.2-28. See final case mapping. Review 2D.4: 2D.4-08, 2D.4-09, 2D.4-10. See scoped case mapping; 2D.4-17 out of scope. M review: M13 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-041 (FR-041)**: Dùng hai gia đình giả lập. Parent A đọc/ghi đúng scope của A nhưng không của B; Child-view A chỉ xem của mình/gửi yêu cầu, không sửa policy/xóa activity. Test backend với device/report/audit IDs khác scope. Không có màn hình, API hoặc cấp phiên admin; tài khoản admin lịch sử không thể đăng nhập hay được chuyển thành parent. Cài đặt Windows và cập nhật NT6 ngoài ứng dụng không tạo vai trò người dùng thứ ba. Nghiệm thu theo đề bài gốc ba vai trò vẫn khác phạm vi, không đánh PASS cho tiêu chí gốc.

- **AC-042 (FR-042)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Kiểm chứng ACL trong VM bằng tài khoản chuẩn; người quản trị được phép gỡ và khôi phục cấu hình. Review 2C: 2C-16 Standard User không ghi config/cache. Review 2D.2: 2D.2-01, 2D.2-02, 2D.2-03, 2D.2-29. See final case mapping. M review: M02 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-044 (FR-044)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Khởi động lại lab với fixture; chính sách/queue còn hợp lệ; truy vấn phân trang và vượt rate limit được xử lý.

### US2 — Quản lý thời gian có giải thích và ngoại lệ an toàn (Priority: P1)

Phụ huynh đặt hạn mức/lịch; trẻ thấy thời gian còn lại và cảnh báo.

**Why this priority**: thuộc yêu cầu bắt buộc hoặc nguyên tắc NT trong đề.

**Independent Test**: Dùng luật fixture độc lập, quota 3 phút, lịch và thời gian giả; đo trên VM đã cho phép.

**Acceptance Scenarios (Given / When / Then)**:

- **AC-006 (FR-006)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Thử chính sách mâu thuẫn và trạng thái hết quota; tài nguyên an toàn luôn tiếp cận được; chỉ dùng mô phỏng, không gọi thật. Review 2B: 2B-12 Egress không ảnh hưởng ngoại lệ an toàn/giáo dục, test NT6 an toàn lab. Review 2D.4: 2D.4-22 NT6, liên kết AC-006/T030 cùng AC-023/T045; chỉ mô phỏng, không gọi thật 111/dịch vụ khẩn cấp. See scoped case mapping; 2D.4-17 out of scope. M review: M09 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-014 (FR-014)**: Lab được phép: quota 3 phút, cảnh báo, ân hạn và hạn chế theo Q1; hai thiết bị cùng Child có quota độc lập, sử dụng máy A không trừ máy B; offline/reconnect/retry/restart/rollback không cấp lại quota từng máy. Reset/deletion interaction theo Q5/Q4/Q1/Q2. Review 2D.2-19/21/22, 2D.3-18/19, M04; xem traceability. NOT RUN.

- **AC-015 (FR-015)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Thử ranh giới ô và ngày; đo thời gian từ ranh giới đến áp dụng, tối đa 5 giây, tuân NT6. M review: M09 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-016 (FR-016)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Phiên 60 phút đối chiếu đồng hồ bấm tay, sai số tuyệt đối không quá 30 giây; gồm khóa và idle. 2A-12: process nền không tính thời gian app; foreground, lock/idle, không cộng trùng, đối chiếu stopwatch. Review 2D.3: 2D.3-03. See final case mapping.

- **AC-017 (FR-017)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Demo D1 với quota đủ dài cho cả ba mốc; đo ân hạn 60 giây; quota ngắn không phát cảnh báo đã qua. Q1 cần xác nhận.

- **AC-018 (FR-018)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Lùi đồng hồ 3 giờ trong VM; quota không tăng, có nhật ký kỹ thuật tối thiểu, không thêm type ngoài F3. Review 2D.2: 2D.2-20. See final case mapping. M review: M04, M07 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

### US3 — Lọc ứng dụng và tên miền minh bạch (Priority: P1)

Trẻ hiểu vì sao tài nguyên bị hạn chế và vẫn vào được tài nguyên an toàn.

**Why this priority**: thuộc yêu cầu bắt buộc hoặc nguyên tắc NT trong đề.

**Independent Test**: Dùng luật fixture và ứng dụng/miền thử an toàn; đối chiếu tiêu chí F2.

**Acceptance Scenarios (Given / When / Then)**:

- **AC-004 (FR-004)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Demo cả hai trường hợp chặn, kiểm tra lý do, người đặt luật, đường gửi phản hồi. M review: M09 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-021 (FR-021)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Đổi tên tệp ứng dụng lab, ví dụ notepad.exe thành game.exe, vẫn nhận diện theo hash; không dùng tiến trình hệ thống quan trọng để thử. 2A-03: hash executable cục bộ, không lưu nội dung hoặc đường dẫn lịch sử. Review 2D.3: 2D.3-02. See final case mapping. M review: M09 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-022 (FR-022)**: Trong môi trường lab được phép với dữ liệu giả lập, khi chính sách chặn hợp lệ đã được áp dụng và các điều kiện consent/scope/visibility/an toàn đạt, ứng dụng thử nghiệm bị chặn thuộc phiên trẻ phải được xác minh đã thực sự kết thúc. Trẻ thấy thông báo giải thích lý do và người đặt luật. Tiến trình hệ thống, công cụ quản trị, tiến trình ngoài phạm vi và tài nguyên an toàn NT6 không bị ảnh hưởng. Nếu tiến trình mục tiêu chưa kết thúc hoặc không xác minh được, không báo chặn thành công. S04/QA07/R04 và nghiệm thu Windows vẫn OPEN/NOT RUN.

- **AC-023 (FR-023)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Chặn ít nhất 48/50 miền trong bộ kiểm thử chặn (>=95%); 0/20 miền giáo dục bị chặn nhầm. Q3 xác nhận mẫu. Review 2B: 2B-04 DNS bị chặn xử lý cục bộ, không forward đến resolver; 2B-05 DNS được phép phân giải đúng bằng resolver đã cấu hình; Q3 fixture; 2B-06 DNS query không đính kèm child_id/device_id/fingerprint/credential/history từ OGK. Review 2D.3: 2D.3-08, 2D.3-09, 2D.3-10, 2D.3-11. See final case mapping. Review 2D.4: 2D.4-21, 2D.4-22. See scoped case mapping; 2D.4-17 out of scope. M review: M09 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-024 (FR-024)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Kiểm tra số mục duy nhất, đủ 6 nhóm và mặc định; nhóm không phù hợp chỉ dùng miền mô phỏng trung tính. M review: M09 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-025 (FR-025)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Kiểm chứng bản ghi qua nslookup và trình duyệt trong lab an toàn; không tuyên bố lọc được mọi DoH/ứng dụng. Review 2D.3: 2D.3-12. See final case mapping. M review: M09 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

### US4 — Điều khiển từ xa, yêu cầu của trẻ và đồng bộ (Priority: P1)

Phụ huynh thay luật, xử lý yêu cầu, gửi lệnh; trẻ nhận phản hồi và thấy trạng thái offline.

**Why this priority**: thuộc yêu cầu bắt buộc hoặc nguyên tắc NT trong đề.

**Independent Test**: Dùng agent giả có hợp đồng và server lab; thử offline, gửi lại, phiên bản, độ trễ.

**Acceptance Scenarios (Given / When / Then)**:

- **AC-003 (FR-003)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Gửi cả hai loại yêu cầu, xem trạng thái, duyệt/từ chối, phản hồi hiển thị. M review: M10 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-010 (FR-010)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Heartbeat có đủ trường, phiên bản cũ nhận tín hiệu cập nhật và tải luật mới. Review 2D.1: 2D.1-09. See final case mapping. Review 2D.3: 2D.3-17. See final case mapping. M review: M04 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-011 (FR-011)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Đo thời gian từ hành động được chấp nhận đến xác nhận áp dụng cho từng lệnh; dưới 5 giây; lệnh trái quyền bị từ chối. Review 2D.2: 2D.2-23. See final case mapping. Review 2D.3: 2D.3-22. See final case mapping. M review: M10 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-012 (FR-012)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Ngắt mạng, phát sinh sự kiện giả, gửi lại lô hai lần, tổng không tăng trùng; kết nối lại đồng bộ. Review 2B: 2B-02 Redeploy BE giữ SQLite/WAL trên Persistent Volume; reconnect/idempotency; test Cloud Lab sau gate giảng viên. Review 2D.1: 2D.1-14, 2D.1-21. See final case mapping. Review 2D.2: 2D.2-16, 2D.2-17, 2D.2-18. See final case mapping. Review 2D.3: 2D.3-24. See final case mapping. Review 2D.4: 2D.4-05, 2D.4-06. See scoped case mapping; 2D.4-17 out of scope. M review: M06 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-013 (FR-013)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Đồng hồ giả vượt N ngày; kết quả đúng quyết định được duyệt và có thông báo. BLOCKED: Q2. Review 2D.2: 2D.2-12. See final case mapping.

- **AC-032 (FR-032)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Đo end-to-end theo đồng hồ đơn điệu, kiểm tra phiên bản đã áp dụng; offline hiển thị pending.

- **AC-033 (FR-033)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Thay một trường trong luật fixture và thử phát lại phiên bản cũ; luật bị từ chối và không thay cache hợp lệ. Review 2D.1: 2D.1-10. See final case mapping. Review 2D.2: 2D.2-10, 2D.2-11. See final case mapping. Review 2D.3: 2D.3-20. See final case mapping. M review: M09 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-043 (FR-043)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Kiểm tra thao tác trên viewport điện thoại với dữ liệu giả, không có thao tác bắt buộc bị khuất.

### US5 — Báo cáo hai chiều và vòng đời dữ liệu (Priority: P1)

Trẻ và phụ huynh xem dữ liệu tương đương, phụ huynh quản lý việc xóa dữ liệu.

**Why this priority**: thuộc yêu cầu bắt buộc hoặc nguyên tắc NT trong đề.

**Independent Test**: Nạp fixture tổng hợp, đối chiếu hai vai trò, audit, retention và xóa offline.

**Acceptance Scenarios (Given / When / Then)**:

- **AC-002 (FR-002)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Payload có trường ngoài allowlist hoặc subject chứa URL đầy đủ bị từ chối; kiểm tra log không chứa dữ liệu cấm. 2A-01–05: app metadata, idle/lock không nội dung phím, hash executable không lưu nội dung, DNS domain chuẩn hóa, SQLite/API chỉ 7 field; kiểm tra raw payload không lọt log. Review 2D.3: 2D.3-01. See final case mapping.

- **AC-005 (FR-005)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: So sánh cùng dữ liệu tổng hợp và audit giữa hai vai trò trên cùng trẻ. Review 2C: 2C-19 Parity báo cáo ngày cùng dữ liệu đã đồng bộ; 2C-20 Parity báo cáo tuần; 2C-23 Cùng số liệu/lý do chặn; 2C-27 Báo cáo hội tụ sau sync thành công. Review 2D.2: 2D.2-27. See final case mapping. Review 2D.3: 2D.3-26. See final case mapping. M review: M11 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-026 (FR-026)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Kiểm tra schema strict, đủ allowlist type, từ chối trường lạ và URL đầy đủ. 2A-06–14: 7 keys, 9 types, reject extra/unknown/negative/wrong type, domain PSL multi-level, foreground, DNS duration null, hybrid metadata ngoài schema. Review 2D.1: 2D.1-03. See final case mapping. Review 2D.2: 2D.2-13. See final case mapping. Review 2D.3: 2D.3-23. See final case mapping. M review: M06 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-027 (FR-027)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Dữ liệu fixture có kết quả tính tay; kiểm tra biểu đồ, thứ hạng và danh sách; dashboard dùng trên điện thoại. Kiểm tra số truy vấn DNS theo tên miền và nhãn đơn vị riêng, không suy diễn thời lượng website/lượt truy cập/số trang xem; tiêu chí Top 10 xác nhận tại Q5 (II.10 MVP đã duyệt). Review 2C: 2C-21 Parity Top 10 app; 2C-22 Parity Top 10 DNS query, tiêu chí Q5.

- **AC-028 (FR-028)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: So sánh số liệu cùng khoảng thời gian; review UI bằng người trưởng thành đóng vai trong lab. Review 2C: 2C-24 Trẻ xem yêu cầu và phản hồi; 2C-26 Offline hiện trạng thái và last sync, local pending riêng.

- **AC-029 (FR-029)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Fixture 89/90/91 ngày: kiểm tra countdown và ngày giờ hết hạn từ ts, parent/child-view cùng thông tin; kiểm tra retention cả server/agent, offline/startup, sync trễ không gia hạn, không báo cáo/gửi sự kiện hết hạn; parent được yêu cầu xóa đúng scope và child-view không có quyền xóa dành cho parent (II.7 đã duyệt). II.8: kiểm thử xóa online/offline nhiều Agent, trước/tại/sau cutoff, dữ liệu mới đáng tin được bảo toàn, lô cũ/retry bị từ chối, nhiều lần xóa, race upload/delete, clock rollback/reboot/mất anchor, khoảng thời lượng vắt qua cutoff, kiểm tra fixture bản sao cũ/restore gate không hồi sinh (backup hạ tầng do người triển khai chịu trách nhiệm; không xây Cloud Backup/Restore), ACK từng thiết bị; không báo hoàn tất trước mọi ACK liên quan. Chi tiết Q4 chưa chốt. Review 2C: 2C-28 Dữ liệu quá 90 ngày không xuất hiện hai bên; 2C-29 Hybrid Deletion không hồi sinh dữ liệu/report cache. Review 2B: 2B-10 Không có chức năng Cloud Backup/Restore trong MVP; operator review snapshot; stale fixture restore gate không hồi sinh activity đã xóa/hết hạn, không rollback generation/cutoff. Review 2D.1: 2D.1-16, 2D.1-17, 2D.1-18, 2D.1-19, 2D.1-22. See final case mapping. Review 2D.2: 2D.2-24, 2D.2-25, 2D.2-26. See final case mapping. Review 2D.3: 2D.3-25. See final case mapping. Review 2D.4: 2D.4-18, 2D.4-19. See scoped case mapping; 2D.4-17 out of scope. M review: M06, M07, M08, M11, M12, M13 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

- **AC-030 (FR-030)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Review PRIVACY.md đối chiếu schema thực tế, không có trường vô mục đích. 2D.1 A–J: per-field Server inventory, nested schema, migration/SQLite/API cross-check, location, retention, purpose, access, protection and deletion, fail gate for unapproved fields; Q4 TTL unresolved; 2D.2 A–J approved for Agent inventory; 2D.3 A–J approved for transient/transport inventory, including IPC/API/browser/logs and nested fields; physical payload schema unresolved; 2D.4 approved with E outside product scope; final II.9 approved at principle/design level only. Provider data inventory and operator responsibility remain; no provider log-retention acceptance requirement. Review 2D.1: 2D.1-01, 2D.1-02, 2D.1-20. See final case mapping. Review 2D.2: 2D.2-30. See final case mapping. Review 2D.3: 2D.3-30. See final case mapping. Review 2D.4: 2D.4-02, 2D.4-20, 2D.4-29, 2D.4-30. See scoped case mapping; 2D.4-17 out of scope. DM01–DM08 approved: apply PRIVACY.md row classifications, reject X in default MVP and unapproved/unjustified C or new fields; M preserves mandatory semantics and evidence, K at approved processing/storage boundary. Q4/Q5/Plan unresolved; final II.9 not approved. M review: M09, M13 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN. CP01–CP08 canonical inventory preserved; CP-QA01–16 static document checks only; AC-030 remains NOT RUN. See PRIVACY.md and docs/draft-validation.md. PQG01–PQG12 approved design: G1 design, G2 actual implementation, G3 lab acceptance, hard gate and manual/automatic evidence under PRIVACY.md section 10. DG01–DG10 and IG01–IG12 are document controls; no new FR/AC/case ID. Applicable Q1–Q5/Plan and instructor/environment prerequisites remain; AC-030 NOT RUN.

> **QA08 — Current-status annotation (2026-12-07):** The words `final II.9 not approved` in the retained AC-030 line above are a historical review snapshot, superseded only as to design approval by II-2D-FINAL-RATIFICATION and II-FINAL-RATIFICATION. II.9 and Principle II are Owner-ratified at principle/design level; II.4 conditional; Q1–Q5 OPEN. All substantive AC-030 criteria, PQG, actual inventory checks and T076/T083 are unchanged; AC-030 remains NOT RUN. No schema freeze or runtime PASS.


- **AC-034 (FR-034)**: Với dữ liệu giả lập và môi trường lab đã được cho phép, khi thực hiện hành vi tương ứng, thì: Thay quota/lịch, kiểm tra audit đủ trường và không truy cập được audit trẻ khác. Review 2C: 2C-25 Cả hai xem audit đúng scope, đủ F4 fields. Review 2D.1: 2D.1-15. See final case mapping. Review 2D.3: 2D.3-26 audit scope. See final case mapping. Review 2D.4: 2D.4-14. See scoped case mapping; 2D.4-17 out of scope. M review: M09 — approved directions, detailed gates open; see M01–M13 mapping in traceability. NOT RUN.

## Edge Cases

- Agent không có phiên người dùng / UI lỗi: không thực thi quản lý ẩn; trạng thái và phục hồi minh bạch.
- Mất mạng, đồng hồ lùi, đổi ngày, sleep/resume, khóa/idle, nhiều thiết bị, policy cũ/sai toàn vẹn, lệnh trùng, DNS lỗi, xung đột luật an toàn.
- Yêu cầu xóa trong khi thiết bị offline; báo pending và ngăn đồng bộ lại dữ liệu đã xóa.
- Trẻ yêu cầu ngoại lệ; phụ huynh từ chối; luôn phản hồi.
- Không tạo dữ liệu thử nghiệm từ trẻ thật, không truy cập nội dung người lớn.

## Requirements

### Functional Requirements

- **FR-001 [MUST]** (NT1, F5; US1). Agent hiển thị thông báo khởi động và duy trì dấu hiệu Trạng thái trong phiên người dùng. Nút X thu về khay, nút – thu nhỏ xuống thanh tác vụ. Theo [quy ước hiển thị](contracts/interfaces.md#kiểm-tra-hiển-thị-trước-khi-lấy-mẫu), khi biểu tượng bị che hoặc nằm trong menu ^ đã đóng, quản lý tiếp tục. Mất khay không tự bật lại cửa sổ. Đóng hoặc lỗi Child Dashboard không làm gián đoạn nếu Trạng thái còn hiển thị và các điều kiện an toàn đạt. Khi mất mọi dấu hiệu hợp lệ, dừng thu thập và hạn chế theo F5. Chỉ tiếp tục sau khi xác nhận lại trạng thái minh bạch.

- **FR-002 [MUST]** (NT2, F3; US5): Chỉ ghi siêu dữ liệu được đề bài cho phép. II.1: phân loại A (ActivityEvent, tối đa 90 ngày), B (xử lý tức thời: PID, đường dẫn executable chỉ để hash, SHA-256 ứng dụng kiểm tra, trạng thái lock/idle, DNS name đầy đủ chỉ để phân giải/đối chiếu F2; không lưu lịch sử các trường này), C (quản trị: tài khoản, thiết bị, fingerprint digest, policy gồm hash danh sách, audit IP thay đổi luật, metadata đồng bộ/xóa tối thiểu; inventory riêng, TTL chờ Q4). Thu thập tối thiểu ngay tại nguồn, kiểm tra trước lưu cục bộ, upload và ghi server; không dùng bảng phụ để mở rộng theo dõi.

- **FR-003 [MUST]** (NT3; US4): Trẻ gửi yêu cầu xin thêm giờ và báo chặn nhầm; mỗi yêu cầu được ghi nhận và có phản hồi mà trẻ xem được.

- **FR-004 [MUST]** (NT4; US3): Khi chặn ứng dụng hoặc website, trẻ nhìn thấy lý do và người đặt luật, không giả lỗi mạng.

- **FR-005 [MUST]** (NT5; US5): Trẻ xem cùng dữ liệu báo cáo với phụ huynh, theo quyền của chính mình, và lịch sử thay đổi luật. Shared Report Engine dùng chung logic và contract; parity cùng tập dữ liệu hợp lệ đã đồng bộ, cùng kỳ/múi giờ; offline hiển thị last sync, tách local pending; invalidate/recompute cache theo II.7/II.8 (II.6).

- **FR-006 [MUST]** (NT6; US2): Danh sách miễn chặn vĩnh viễn gồm cổng trường học, dịch vụ bảo vệ trẻ em 111, dịch vụ khẩn cấp; mọi hạn chế phải bảo toàn đường tiếp cận khẩn cấp của hệ điều hành.

- **FR-007 [MUST]** (Danh mục cấm, tr.2; US1): II.3: II.3: không triển khai đọc nội dung tài liệu/tin nhắn/email, title, full URL, keystroke, screenshot, lịch sử trình duyệt, clipboard, microphone/webcam hoặc giải mã HTTPS để giám sát. Kiểm soát nhiều lớp từ source, privacy boundary, cache, transport, server đến audit; lỗi chỉ log mã lỗi, thời điểm, component và scope tối thiểu; không log nguyên payload, debug/crash dump hoặc backup chứa nội dung bị cấm. Test bằng fixture giả lập và review source/dependencies, DB/cache/log/traffic/backup, không thử trẻ thật. Không đọc tin nhắn/email/tài liệu; không ẩn tiến trình/dịch vụ, rootkit hoặc chống gỡ kiểu mã độc; không gửi dữ liệu tới bên thứ ba theo Danh mục cấm; II.4 Owner duyệt cách diễn giải hạ tầng cần thiết có điều kiện xác nhận giảng viên, xem II-2B bên dưới; chỉ dùng thiết bị lab được phép và dữ liệu giả lập, không thử nghiệm trẻ thật.

- **FR-008 [MUST]** (2.2; US1): Agent giữ Service và Tray UI theo đề bài; phân rã nội bộ Core Service (LocalSystem; pywin32/psutil, SCM Recovery Options), Status UI và Child Dashboard (hai tiến trình Standard User thuộc Tray UI Subsystem). IPC cục bộ có xác thực, phân quyền; cache giữ nguyên; phục hồi hợp lệ không chạy ẩn. Tuân FR-001 và FR-007.

- **FR-009 [MUST]** (2.3 enrollment; US1): Phụ huynh tạo mã ghép đôi 8 ký tự hiệu lực 10 phút; thiết bị gửi mã và định danh thiết bị; hệ thống ghi nhận sự đồng ý và cấp device_id, access/refresh token.

- **FR-010 [MUST]** (2.3 heartbeat; US4): Thiết bị gửi trạng thái, quota đã dùng và policy_version theo chu kỳ 60 giây; nhận phiên bản mới và lệnh chờ, đồng bộ khi lệch phiên bản.

- **FR-011 [MUST]** (2.3 WebSocket, F4; US4): Phụ huynh có thể yêu cầu khóa ngay, mở khóa, cộng 15 phút qua kênh lệnh khẩn; lệnh có xác thực và trạng thái kết quả, hiệu lực dưới 5 giây khi online.

- **FR-012 [MUST]** (2.3 offline; US4): Mất mạng vẫn áp dụng chính sách cache hợp lệ, đếm giờ và đệm sự kiện; khi có mạng đồng bộ theo lô có idempotency, không đếm trùng.

- **FR-013 [MUST]** (2.3 policy expiry; US4): Nhóm quyết định và ghi rõ hành vi sau N ngày mất kết nối; không được làm mất quyền tiếp cận an toàn, phải thông báo trạng thái.

- **FR-014 [MUST]** (F1 quota; US2): Phụ huynh thiết lập hạn mức ngày thường/cuối tuần độc lập theo thiết bị (SC02). Offline dùng số dư cục bộ hợp lệ; không reset/cấp lại do restart/clock rollback. Reset, expiry, persistence và nghiệm thu chờ Q5/Q1/Q2/Q4.

- **FR-015 [MUST]** (F1 schedule; US2): Lịch tuần có 7 x 48 ô 30 phút; ngoài khung được phép, hạn chế có hiệu lực trong 5 giây.

- **FR-016 [MUST]** (F1 active time; US2): Đếm thời gian sử dụng thực, không tính khi máy khóa hoặc không thao tác quá 5 phút. Đo phiên sử dụng ứng dụng foreground, monotonic clock, không tính process nền hoặc đọc tiêu đề cửa sổ (II.2).

- **FR-017 [MUST]** (F1 warnings; US2): Cảnh báo trước 10, 5, 1 phút; ân hạn 60 giây để lưu bài.

- **FR-018 [MUST]** (F1 clock rollback; US2): Việc lùi đồng hồ hệ thống không làm tăng quota; sự kiện bất thường được ghi nhận.

- **FR-019 [SHOULD]** (F1 nhóm ứng dụng; US2): Hạn mức độc lập theo nhóm ứng dụng, ví dụ học tập không giới hạn, game 45 phút.

- **FR-020 [BONUS]** (F1 thưởng giờ; US4): Phụ huynh thưởng thêm giờ theo nhiệm vụ hoàn thành.

- **FR-021 [MUST]** (F2 app rules; US3): Kiểm soát ứng dụng theo danh sách cho phép/chặn, dựa trên tên tiến trình và mã băm SHA-256 của tệp thực thi.

- **FR-022 [MUST]** (F2 blocked app; US3): Hành động chặn ứng dụng lab bị áp dụng theo luật, có kết thúc tiến trình khi thích hợp và hiển thị cửa sổ giải thích.

- **FR-023 [MUST]** (F2 DNS; US3): Lọc tên miền và tên miền con qua DNS proxy cục bộ theo cấu hình đề bài; xử lý chặn trước khi forward; resolver đã cấu hình chỉ phân giải, không đính kèm định danh/lịch sử hoặc fallback ngoài cấu hình, phạm vi giảng viên/Q3 cần xác nhận; dùng danh sách miền an toàn để thử.

- **FR-024 [MUST]** (F2 categories; US3): Có ít nhất 200 mục phân vào 6 nhóm: giáo dục, giải trí, mạng xã hội, trò chơi, không phù hợp lứa tuổi, chưa phân loại; có chính sách mặc định cho 6-11 tuổi.

- **FR-025 [MUST]** (F2 SafeSearch; US3): Áp dụng chế độ SafeSearch cho công cụ tìm kiếm hỗ trợ bằng cấu hình DNS; không truy cập nội dung người lớn để kiểm thử.

- **FR-026 [MUST]** (F3 schema; US5): Sự kiện hoạt động chỉ gồm ts, device_id, child_id, type, subject, duration_sec, policy_id; type chỉ thuộc 9 giá trị đề bài; subject chỉ tên ứng dụng hoặc tên miền cấp hai khi áp dụng. II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo usage cục bộ theo thiết bị cho quota độc lập theo thiết bị (SC02), không đếm trùng sự kiện; Q5 OPEN. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.

- **FR-027 [MUST]** (F3 dashboard; US5): Dashboard phụ huynh có biểu đồ ngày/tuần, top 10 ứng dụng, top 10 miền, số lần chặn, danh sách yêu cầu trẻ. II.10 đã duyệt cho MVP: thống kê tên miền theo số truy vấn DNS quan sát được, tách khỏi thời lượng ứng dụng; không suy diễn thời lượng website, lượt truy cập hoặc số trang xem. Tiêu chí Top 10 cần xác nhận tại Q5.

- **FR-028 [MUST]** (F3 child UI; US5): Màn hình Hôm nay em đã dùng gì diễn đạt dữ liệu chung bằng ngôn ngữ đơn giản và hình minh họa; báo cáo ngày/tuần, top app/domain, chặn, yêu cầu/phản hồi, lịch sử luật; chỉ khác trình bày/quyền thao tác, trạng thái đồng bộ rõ ràng (II.6).

- **FR-029 [MUST]** (F3 retention/deletion; US5): Xóa tự động dữ liệu hoạt động hết hạn 90 ngày trên server và cache agent; cho phép phụ huynh xóa toàn bộ dữ liệu hoạt động của con trên cả hai nơi, không hồi sinh dữ liệu từ lô cũ. II.7 đã duyệt: tính hạn từ ts phát sinh, không gia hạn khi sync trễ; parent và child-view thấy thời gian còn lại và ngày giờ hết hạn; parent có thao tác xóa đúng scope; Agent kiểm tra hết hạn cả offline và khi khởi động lại, loại dữ liệu hết hạn khỏi báo cáo và đồng bộ. II.8 đã duyệt phương án Hybrid Deletion Generation: Hybrid Deletion Generation: mỗi trẻ có generation hiện hành và deleted_through (mốc xóa UTC do Server xác định); không lưu nhiều phiên bản lịch sử, không thêm trường vào ActivityEvent. Server tăng generation và cập nhật mốc xóa không lùi trong giao dịch xóa. Agent nhận trạng thái mới trước upload, loại dữ liệu trước hoặc tại mốc xóa, chỉ chuyển sự kiện mới được xác minh đáng tin cậy sang lô thế hệ hiện hành. Server kiểm tra độc lập generation, cutoff, thời hạn 90 ngày, scope và idempotency. Dùng mốc giờ Server đã xác thực kết hợp monotonic clock và kiểm tra sai lệch; không chuyển sự kiện nếu không chứng minh được nằm hoàn toàn sau mốc xóa (kể cả khoảng thời lượng vắt qua mốc, reboot, mất anchor hoặc clock rollback). Không cam kết giữ mọi dữ liệu mới khi thời gian không đáng tin. Hiển thị ACK từng thiết bị; chỉ xác nhận hoàn tất khi Server và tất cả Agent liên quan đã xác nhận. Không cho backup/retry làm hồi sinh dữ liệu; chi tiết backup, TTL metadata, audit/consent, quota, phạm vi xóa và protocol/clock tolerance chờ Q4. Không lưu nội dung hoạt động trong metadata chống hồi sinh.

- **FR-030 [MUST]** (F3 PRIVACY.md; US5): Mỗi trường dữ liệu phải có mục đích, thời hạn lưu và đối tượng được xem; trường không giải thích được phải loại.

- **FR-031 [MUST]** (F4 data model; US1): Một phụ huynh quản lý nhiều trẻ; một trẻ có nhiều thiết bị; quyền chỉ giới hạn trong quan hệ đã cấp.

- **FR-032 [MUST]** (F4 propagation; US4): Luật đổi trên dashboard có hiệu lực trong 60 giây khi online; lệnh khẩn dưới 5 giây.

- **FR-033 [MUST]** (F4 integrity; US4): Chính sách có phiên bản và xác thực toàn vẹn; agent từ chối luật bị sửa hoặc phiên bản cũ không hợp lệ.

- **FR-034 [MUST]** (F4 audit; US5): Mọi thay đổi luật được ghi ai, khi nào, IP nguồn, giá trị cũ/mới; trẻ có quyền xem audit thuộc mình.

- **FR-035 [MUST]** (F5 parent auth; US1): Mật khẩu >=10 ký tự, băm Argon2id với salt riêng (II.5 đã duyệt; đề bài cho phép Argon2id hoặc scrypt); khóa tạm 15 phút sau 5 lần sai, rate limit theo IP.

- **FR-036 [BONUS]** (F5 TOTP; US1): Hỗ trợ xác thực hai yếu tố TOTP cho phụ huynh.

- **FR-037 [MUST]** (F5 session; US1): Cookie HttpOnly, Secure, SameSite=Lax; phiên 12 giờ; logout hủy phía server; chống CSRF mọi thao tác ghi dùng session.

- **FR-038 [MUST]** (F5 TLS; US1): Dùng TLS 1.2+; agent kiểm tra ghim chứng chỉ, từ chối chứng chỉ không khớp; CA lab tự ký được phép.

- **FR-039 [MUST]** (F5 device identity; US1): Access token thiết bị hạn 15 phút, refresh token, liên kết device_id; có thu hồi khi gỡ thiết bị; rotation cấp refresh mới và vô hiệu token cũ (II.5), chi tiết TTL/recovery chờ Q4.

- **FR-040 [MUST]** (F5 storage; US1): Mã hóa trường nhạy cảm AES-256-GCM với nonce không lặp theo khóa; khóa Server từ môi trường, khóa Agent bảo vệ DPAPI + ACL, độc lập, không hardcode; bí mật thiết bị băm/digest. Giải mã sau scope check để tổng hợp trong bộ nhớ, không tạo plaintext history (II.5).

- **FR-041 [MUST]** (F5 RBAC/IDOR; US1; phạm vi đồ án điều chỉnh): Chỉ hai vai trò ứng dụng: `parent` và `child-view`. Server kiểm tra quyền sở hữu thiết bị, báo cáo, nhật ký và yêu cầu tại tầng truy vấn, không chỉ ẩn UI. `parent` quản lý trẻ thuộc mình; `child-view` xem của mình và gửi yêu cầu, không sửa policy hoặc xóa activity. Không đăng nhập, cấp phiên, giao diện hoặc API cho vai trò ứng dụng thứ ba. Tác vụ triển khai (gồm xuất bản danh mục NT6) chạy ngoài ứng dụng, không mở quyền cho phụ huynh. Đây là điều chỉnh khác với đề bài gốc ba vai trò; xem [quyết định phạm vi](../../docs/design/TWO-ROLE-SCOPE.md).

- **FR-042 [MUST]** (F5 local privilege; US1): Tài khoản trẻ không phải Administrator; cấu hình/cache trong ProgramData chỉ SYSTEM và Administrators được ghi; không chống gỡ kiểu mã độc.

- **FR-043 [MUST]** (2.2 dashboard; US4): Dashboard phụ huynh dùng được trên trình duyệt điện thoại, cấu hình quota, lịch, ứng dụng/miền và duyệt yêu cầu; báo cáo thuộc US5.

- **FR-044 [MUST]** (2.2 server/cache; US1): Server lưu dữ liệu có cấu trúc, hỗ trợ phân trang và rate limit; cache giữ chính sách mới nhất hợp lệ và hàng đợi sự kiện; có thể phục hồi sau restart.

### Key Entities

Parent, Child, Device, Enrollment, Session, DeviceCredential, PolicyVersion, ActivityEvent, ChildRequest, RemoteCommand, AuditEntry, DeletionReceipt. Xem `data-model.md`.

## Success Criteria

- **SC-001**: Mọi MUST đạt bằng chứng tương ứng; không thiếu NT1–NT6 hoặc F5.
- **SC-002**: Quota 3 phút đúng quy tắc đã duyệt; lịch <=5 giây; đo 60 phút sai số <=30 giây; cảnh báo 10/5/1 và ân hạn 60 giây; lùi đồng hồ không tăng quota.
- **SC-003**: >=95% (tối thiểu 48/50) miền thử chặn, 0/20 miền giáo dục chặn nhầm; >=200 mục an toàn, đủ 6 nhóm; SafeSearch được chứng minh trên trình duyệt/NSLOOKUP.
- **SC-004**: Policy online <=60 giây; lệnh khẩn <5 giây; không đếm sự kiện trùng, kiểm tra offline và toàn vẹn.
- **SC-005**: Báo cáo hai chiều khớp; xóa 90 ngày và xóa theo yêu cầu có biên nhận, không hồi sinh; security/ACL/TLS/IDOR pass; bằng chứng trên Windows 11 x64 qua Railway, phụ huynh và máy trẻ dùng hai mạng khác nhau.
- **SC-006**: Không thu dữ liệu cấm, không chạy ẩn, không thử trên trẻ thật, không làm mất tiếp cận khẩn cấp.

## Assumptions & Clarifications

Mọi phương án chưa nêu trong đề bài là đề xuất, không phải yêu cầu được duyệt. Xem `clarifications.md` (Q1–Q5). Không bật cơ chế khóa OS thật khi Q1 chưa chốt. Không coi tài liệu này là chứng nhận tuân thủ pháp luật.

## Optional acceptance scenarios (sau khi toàn bộ MUST đạt)
- **AC-019 (FR-019)**: Với fixture nhóm ứng dụng, hai bộ đếm hạn mức hoạt động độc lập (T088).
- **AC-020 (FR-020)**: Với fixture nhiệm vụ hoàn thành đã được phụ huynh duyệt, thưởng giờ được cộng đúng một lần (T089).
- **AC-036 (FR-036)**: Kiểm tra đăng nhập TOTP với mã đúng/sai, không ghi seed vào log (T090).
Ba AC trên ghi lại tiêu chí đã có trong traceability/tasks; không mở rộng phạm vi hoặc tăng ưu tiên.

## Review 2A — event semantics (approved design)
II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo usage cục bộ theo thiết bị cho quota độc lập theo thiết bị (SC02), không đếm trùng sự kiện; Q5 OPEN. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.

| type | subject | duration_sec |
|---|---|---|
| app_start | application name | null |
| app_stop | application name | nonnegative integer seconds of actual use |
| domain_query | normalized domain | null |
| blocked_app | application name | null |
| blocked_domain | normalized domain | null |
| quota_warning | null | null |
| locked | null | null |
| unlock_request | null | null |
| override_granted | application/domain or null | null |

`policy_id`, `device_id`, `child_id` identify authorized scope; validate both Agent and Server. Null semantics and registrable domain interpretation are Owner-approved design, not explicit instructor schema details.

## Review 2C — approved design
II.5.1–II.5.9: chọn Argon2id với salt riêng, mật khẩu tối thiểu 10 ký tự, khóa tài khoản 15 phút sau 5 lần sai và rate limit theo IP. Session 12h, cookie HttpOnly/Secure/SameSite=Lax, logout thu hồi phía server, CSRF cho thao tác ghi bằng session. Agent credential độc lập, access 15 phút gắn device_id, thu hồi thiết bị và Refresh Token Rotation: token cũ không dùng lại sau rotation; Server lưu digest/hash, Agent bảo vệ refresh credential bằng DPAPI. TLS 1.2+ với xác minh chứng chỉ và certificate pinning, không fallback không an toàn. AES-256-GCM cho trường nhạy cảm, nonce không lặp với cùng khóa, thư viện chuẩn; khóa Server từ môi trường và khóa Agent bảo vệ DPAPI theo danh tính Service kết hợp ACL, hai khóa độc lập, không hardcode. Không lưu password/token/key thô trong DB server hoặc log/source. Mã hóa subject ứng dụng/miền, định danh cá nhân nhạy cảm, yêu cầu/phản hồi, trường audit nhạy cảm gồm IP; các ID/thời điểm dùng truy vấn vẫn cần bảo vệ ACL/quyền truy cập và mã hóa ổ đĩa nếu có. Giải mã/tổng hợp trong bộ nhớ sau khi kiểm tra scope, không tạo lịch sử plaintext. RBAC parent/child-view/admin + ownership tại tầng truy vấn (IDOR), thiết bị chỉ scope đã ghép; parent quản lý con mình; child-view chỉ xem dữ liệu/chính sách/audit của mình và gửi yêu cầu; admin ứng dụng quản trị theo nhiệm vụ, mặc định không xem lịch sử hoạt động, sửa luật hay xóa dữ liệu. Windows Standard User không được ghi cấu hình/cache ProgramData, SYSTEM/Administrators được ghi, giữ quyền gỡ bình thường. TOTP vẫn BONUS. Không tuyên bố chống được OS Administrator hoặc Server đã bị xâm phạm. Chi tiết key lifecycle, pin rotation, refresh TTL/rotation recovery, xác thực child-view và danh mục field mã hóa chính xác chờ Q4/Plan và II.9.

II.6.1–II.6.6: Shared Report Engine/hợp đồng báo cáo chung cho parent và child-view đúng scope, cùng dữ liệu đã đồng bộ, kỳ báo cáo và múi giờ; khác cách trình bày và quyền thao tác. Child UI thân thiện, xem ngày/tuần, top 10 ứng dụng, top 10 miền theo số truy vấn DNS (II.10, tiêu chí Q5), số lần/lý do chặn, yêu cầu/phản hồi, chính sách và audit gồm actor, ts, IP nguồn thay đổi luật, giá trị cũ/mới. Không thu thập thêm dữ liệu. Khi offline hiển thị rõ last sync và tách dữ liệu cục bộ chưa đồng bộ khỏi snapshot đồng bộ gần nhất; không hứa bằng nhau tức thời; so sánh parity trên cùng dữ liệu hợp lệ đã đồng bộ, hội tụ sau sync thành công. Áp dụng retention II.7 và Hybrid Deletion II.8 trước khi hiển thị/đồng bộ; invalidate/recompute aggregate/cache để không hồi sinh dữ liệu; không giữ plaintext history phục vụ báo cáo. Chi tiết cache, offline scope/xác thực và timezone/multi-device/Top 10 chờ Q4/Q5/Plan.

### Cases (refinement of existing AC, all NOT RUN)
| Case | Acceptance expected | AC | Test task |
|---|---|---|---|
| 2C-01 | Mật khẩu dưới 10 ký tự bị từ chối | AC-035 | T012 |
| 2C-02 | DB chỉ giữ Argon2id hash mật khẩu, không raw | AC-035 | T012 |
| 2C-03 | 5 lần đăng nhập sai khóa 15 phút | AC-035 | T012 |
| 2C-04 | Rate limit theo IP hoạt động | AC-035 | T012 |
| 2C-05 | Session hết hạn 12h bị từ chối | AC-037 | T013 |
| 2C-06 | Logout thu hồi session server-side | AC-037 | T013 |
| 2C-07 | Thao tác ghi thiếu CSRF bị từ chối | AC-037 | T013 |
| 2C-08 | TLS pin sai bị từ chối, không downgrade | AC-038 | T014 |
| 2C-09 | Access token quá 15 phút bị từ chối | AC-039 | T015 |
| 2C-10 | Refresh token đã thu hồi bị từ chối | AC-039 | T015 |
| 2C-11 | DB copy thiếu khóa không đọc được field đã mã hóa | AC-040 | T016 |
| 2C-12 | Ciphertext bị sửa không giải mã thành công | AC-040 | T016 |
| 2C-13 | Parent A không truy cập Child B | AC-041 | T011 |
| 2C-14 | Child-view không sửa policy | AC-041 | T011 |
| 2C-15 | Child-view không xóa activity | AC-041 | T011 |
| 2C-16 | Standard User không ghi config/cache | AC-042 | T009 |
| 2C-17 | Thiếu khóa không fallback plaintext | AC-040 | T016 |
| 2C-18 | Refresh token cũ sau rotation không dùng lại | AC-039 | T015 |
| 2C-19 | Parity báo cáo ngày cùng dữ liệu đã đồng bộ | AC-005 | T072 |
| 2C-20 | Parity báo cáo tuần | AC-005 | T072 |
| 2C-21 | Parity Top 10 app | AC-027 | T073 |
| 2C-22 | Parity Top 10 DNS query, tiêu chí Q5 | AC-027 | T073 |
| 2C-23 | Cùng số liệu/lý do chặn | AC-005 | T072 |
| 2C-24 | Trẻ xem yêu cầu và phản hồi | AC-028 | T074 |
| 2C-25 | Cả hai xem audit đúng scope, đủ F4 fields | AC-034 | T077 |
| 2C-26 | Offline hiện trạng thái và last sync, local pending riêng | AC-028 | T074 |
| 2C-27 | Báo cáo hội tụ sau sync thành công | AC-005 | T072 |
| 2C-28 | Dữ liệu quá 90 ngày không xuất hiện hai bên | AC-029 | T075 |
| 2C-29 | Hybrid Deletion không hồi sinh dữ liệu/report cache | AC-029 | T075 |
| 2C-30 | Truy cập dữ liệu trẻ khác bị từ chối | AC-041 | T011 |

## II-2B — approved conditional infrastructure and data boundary
II.4.1–II.4.10: giữ nguyên Danh mục cấm của đề bài (không gửi dữ liệu tới dịch vụ bên thứ ba). Owner duyệt cách diễn giải có điều kiện: phân biệt hạ tầng kỹ thuật cần thiết cho OGK với tổ chức khai thác dữ liệu cho mục đích riêng. Railway Cloud Lab chạy OGK-Server (FastAPI/Uvicorn, Python 3.11+, SQLite WAL + SQLAlchemy trên Persistent Volume); giữ Local/LAN cùng source. DNS Resolver chỉ phục vụ phân giải tên miền được phép qua DNS proxy cục bộ; xử lý chặn trước khi forward, không đính kèm child_id, device_id, fingerprint, lịch sử hoặc credential; không fallback sang upstream ngoài cấu hình. Chỉ truyền dữ liệu tối thiểu cần thiết, dùng đúng mục đích đã xác nhận; không bán/chia sẻ dữ liệu, quảng cáo, analytics hành vi hoặc AI training bên ngoài. GitHub/CI/dependency tooling chỉ source, tài liệu, fixture giả lập và dữ liệu build cần thiết; không gửi lịch sử trẻ/secret. Tài nguyên tĩnh bên ngoài nếu cần phải được kiểm soát, không tracking; ưu tiên đóng gói cục bộ. Kiểm kê provider/luồng dữ liệu, mục đích, quyền, log, retention tại PRIVACY.md (II.9 approved at principle/design level only). AES-256-GCM, TLS 1.2+, certificate pinning, RBAC, 90 ngày và Hybrid Deletion giữ nguyên. Kiểm soát egress do OGK thực hiện theo allowlist, không mở rộng giám sát toàn máy hoặc ảnh hưởng NT6. Xác minh bằng test và review source, dependency, provider config và lưu lượng lab.

Điều chỉnh Owner về Cloud Backup: KHÔNG tích hợp tính năng Cloud Backup/Restore vào MVP, không có UI/API/lịch tự động sao lưu cloud hoặc tác vụ OGK gọi backup provider. Người triển khai chịu trách nhiệm cấu hình hạ tầng, kiểm tra backup/snapshot tự động của Railway hoặc bản sao do mình tạo, chính sách lưu/xóa, kiểm soát truy cập và phục hồi an toàn. Persistent Volume là lưu trữ chính, không phải tính năng backup. Không tự bật hoặc cấu hình backup chứa activity trong phạm vi OGK. Không miễn trừ II.7/II.8: nếu bản sao/snapshot tồn tại ngoài ứng dụng, không đưa database phục hồi vào hoạt động khi chưa xác minh retention, cutoff/generation hiện hành từ nguồn đáng tin không bị rollback cùng snapshot và không hồi sinh dữ liệu; khi không chứng minh được thì không phục hồi dữ liệu hoạt động cũ. Dùng fixture stale snapshot trong lab để kiểm chứng quy trình/gate, không xây Cloud Backup/Restore. Chi tiết trách nhiệm triển khai, snapshot mặc định/provider, TTL và restore fence vẫn OPEN tại Q4/II.9/Plan; chưa xác minh cấu hình Railway thực tế.

Owner duyệt II.4 có điều kiện xác nhận phạm vi hạ tầng với giảng viên (PaaS thay VPS lab và dữ liệu tối thiểu qua provider/DNS). Không coi Railway/DNS không phải bên thứ ba theo nghĩa tổ chức; không tuyên bố đã được giảng viên chấp nhận. Trước xác nhận, dùng Local/LAN/fixture an toàn cho phần nghiệm thu cần thiết; không tự mở rộng phạm vi xử lý ngoài lab. Chỉ dữ liệu giả lập và môi trường có đồng ý. Provider DNS, pin rotation/TLS termination, gói/vùng/domain và cấu hình triển khai trong phạm vi OGK chưa chốt. Quản lý/retention Railway Logs nội bộ OUT OF SCOPE; OGK-controlled log sanitation và F4 audit giữ nguyên. Q1–Q5 OPEN. Nguyên tắc II và III đã được Owner ratify cấp nguyên tắc/thiết kế, II.4 vẫn có điều kiện xác nhận giảng viên; IV–V, toàn bộ Constitution/Plan chưa duyệt; không triển khai/CI/deploy.

### Review 2B final cases (existing AC/task; NOT RUN)
| Case | Acceptance expected | AC | Test task |
|---|---|---|---|
| 2B-01 | Đồng bộ Agent chỉ đến OGK-Server Railway đã xác thực; không gửi token/event ngoài scope | AC-038 | T014 |
| 2B-02 | Redeploy BE giữ SQLite/WAL trên Persistent Volume; reconnect/idempotency; test Cloud Lab sau gate giảng viên | AC-012 | T057 |
| 2B-03 | TLS/pin đúng, sai hoặc chứng chỉ không hợp lệ: reject khi sai, không downgrade | AC-038 | T014 |
| 2B-04 | DNS bị chặn xử lý cục bộ, không forward đến resolver | AC-023 | T045 |
| 2B-05 | DNS được phép phân giải đúng bằng resolver đã cấu hình; Q3 fixture | AC-023 | T045 |
| 2B-06 | DNS query không đính kèm child_id/device_id/fingerprint/credential/history từ OGK | AC-023 | T045 |
| 2B-07 | Dependency/source/traffic review không truyền telemetry ngoài phạm vi | AC-007 | T008 |
| 2B-08 | Log, lỗi, build output, URL/header và egress do OGK kiểm soát không được làm lộ token/key/history hoặc nội dung bị cấm; kiểm tra cấu hình triển khai cần thiết trong phạm vi được duyệt, không kiểm tra/quản lý retention hay log nội bộ Railway (2D.4 E OUT OF SCOPE) | AC-007 | T008 |
| 2B-09 | Field nhạy cảm trong SQLite mã hóa AES-256-GCM, thiếu khóa không plaintext | AC-040 | T016 |
| 2B-10 | Không có chức năng Cloud Backup/Restore trong MVP; operator review snapshot; stale fixture restore gate không hồi sinh activity đã xóa/hết hạn, không rollback generation/cutoff | AC-029 | T075 |
| 2B-11 | OGK từ chối kết nối ra ngoài allowlist; không fallback trái phạm vi | AC-007 | T008 |
| 2B-12 | Egress không ảnh hưởng ngoại lệ an toàn/giáo dục, test NT6 an toàn lab | AC-006 | T030 |

## II-2D.1 — approved partial server inventory and Q5 quota scope
Review 2D.1 A–J được Owner duyệt về thiết kế inventory Server: (A) giữ 14 thực thể logic Railway/Local-LAN, chưa chốt số bảng vật lý; (B) giữ đúng 7 field/9 type ActivityEvent; (C) đặc tả metadata kỹ thuật tối thiểu có mục đích; (D) kiểm kê từng thuộc tính lồng nhau (policy/consent/receipt); (E) AES-256-GCM cho field nhạy cảm, Argon2id/digest đúng mục đích, RBAC/ownership, không plaintext secret; (F) không tạo lịch sử heartbeat hoặc báo cáo trùng lặp; (G) kiểm soát xóa SQLite, WAL/SHM và dữ liệu phục hồi; (H) Privacy Inventory Quality Gate đối chiếu model, migration, schema, API và PRIVACY.md, fail khi thiếu mục đích/retention/quyền hoặc field chưa duyệt; (I) không phát triển Cloud Backup/Restore, người triển khai chịu trách nhiệm bản sao; (J) không chốt retention mới, Q4 OPEN. Inventory theo vị trí lưu/xử lý, luồng dữ liệu, quyền, bảo vệ và cơ chế xóa. Các tên field vật lý, candidate metadata, lựa chọn SQLAlchemy Core/rowid, pragma secure_delete/checkpoint/VACUUM, TTL và cấu trúc lồng nhau chi tiết vẫn cần Plan/Q4 review, không tự coi đã duyệt triển khai. Không cam kết xóa vật lý tuyệt đối khỏi hạ tầng/snapshot.

Q5 — SC02: quota ngày thường/cuối tuần độc lập theo Device; parent cấu hình theo thiết bị, Agent đo usage cục bộ. F4 vẫn 1:n:m. Không lưu lịch sử heartbeat hay thêm ActivityEvent field. Q5 OPEN về reset/múi giờ, persistence, policy changes, cộng giờ, deletion interaction, report và nghiệm thu.

Trạng thái lịch sử tại thời điểm duyệt 2D.1 — II.9 PARTIAL REVIEW: chỉ 2D.1 A–J được duyệt; 2D.2 Windows Agent, 2D.3 Transient/Transport, 2D.4 Infrastructure Provider chưa review/duyệt. Không phê duyệt toàn bộ II.9, Nguyên tắc II, III–V, Constitution/Spec/Plan. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab được phép. Không chạy implementation, CI, deploy, test hoặc speckit-analyze.

### 2D.1 case mapping (NOT RUN)
| Case | Acceptance expected | AC | Test task |
|---|---|---|---|
| 2D.1-01 | SQLAlchemy Models khớp inventory từng field | AC-030 | T076 |
| 2D.1-02 | SQLite sau migration không có cột nghiệp vụ chưa duyệt; kiểm kê metadata vật lý | AC-030 | T076 |
| 2D.1-03 | ActivityEvent đúng 7 field/9 type | AC-026 | T071 |
| 2D.1-04 | Không lưu mật khẩu thô | AC-035 | T012 |
| 2D.1-05 | Mã ghép sai/hết hạn/đã dùng bị từ chối | AC-009 | T010 |
| 2D.1-06 | Ghép sai child scope bị từ chối | AC-009 | T010 |
| 2D.1-07 | Session hết hạn/thu hồi không dùng được | AC-037 | T013 |
| 2D.1-08 | Refresh token cũ bị từ chối | AC-039 | T015 |
| 2D.1-09 | Heartbeat chỉ trạng thái cần thiết, không lịch sử theo dõi | AC-010 | T055 |
| 2D.1-10 | Kiểm tra version/integrity policy | AC-033 | T060 |
| 2D.1-11 | DB copy thiếu khóa không đọc field ENC | AC-040 | T016 |
| 2D.1-12 | Không tạo index/bản sao plaintext field ENC | AC-040 | T016 |
| 2D.1-13 | Cross-child/parent truy cập bị từ chối | AC-041 | T011 |
| 2D.1-14 | Retry không tạo event trùng | AC-012 | T057 |
| 2D.1-15 | Audit actor, timestamp, IP, old/new, scope đúng | AC-034 | T077 |
| 2D.1-16 | Xóa activity 90 ngày từ ts | AC-029 | T075 |
| 2D.1-17 | Hybrid không hồi sinh dữ liệu cũ | AC-029 | T075 |
| 2D.1-18 | Không báo xóa hoàn tất trước ACK đầy đủ | AC-029 | T075 |
| 2D.1-19 | Kiểm tra DB/WAL/SHM không chứa plaintext cấm và xóa an toàn; không cam kết xóa vật lý tuyệt đối | AC-029 | T075 |
| 2D.1-20 | Quality Gate reject field thiếu mục đích/retention/quyền hoặc chưa duyệt | AC-030 | T076 |
| 2D.1-21 | Redeploy Railway giữ dữ liệu hợp lệ trên volume sau gate giảng viên | AC-012 | T057 |
| 2D.1-22 | Không có feature Cloud Backup/Restore; operator restore gate | AC-029 | T075 |

## II-2D.2 — approved partial Agent inventory and offline quota exception
Review 2D.2 A–J được Owner duyệt ở mức thiết kế inventory Agent: (A) Core Service LocalSystem quản lý SQLite trong ProgramData, Status UI/Child Dashboard Standard User nhận dữ liệu qua IPC xác thực và đúng scope, ACL hạn chế đọc/ghi DB/WAL/SHM/secret; giữ I-01, gỡ bình thường; (B) 12 nhóm logic L01–L12, chỉ lưu field/bảng thực sự cần, không chốt số bảng vật lý; (C) device binding tối thiểu, chỉ phiên Windows được phép, cache chính sách hợp lệ gần nhất, xác minh scope/version/integrity, không sao chép toàn bộ history Server; (D) đúng 7 field/9 type ActivityEvent, outbox metadata riêng, tham chiếu ổn định, tránh sao chép payload, retry idempotent; (E) AES-256-GCM cho field nhạy cảm, khóa Agent độc lập với Server, DPAPI theo danh tính Service kết hợp ACL, access token RAM, refresh credential được bảo vệ, IPC đúng phạm vi; (F) quota độc lập theo thiết bị với số dư offline hợp lệ, thuật toán Q5 OPEN; (G) 90 ngày từ ts, Hybrid Deletion local, đối soát trước upload, transaction xóa/outbox/cache, ACK sau commit, kiểm tra SQLite/WAL/SHM, không cam kết xóa vật lý tuyệt đối; (H) báo cáo offline tối thiểu, phân biệt snapshot đồng bộ và local pending, ưu tiên RAM, report_cache chỉ nếu cần qua restart; (I) không thu/lưu nội dung cấm, không lịch sử heartbeat/quota chi tiết, không Cloud Backup/Restore hoặc replica đầy đủ database Railway; (J) Privacy Inventory Quality Gate kiểm kê field/tệp/config/secret/metadata/schema, 30 case 2D.2, retention mới Q4 OPEN. Tên bảng, đường dẫn, trường ứng viên, Windows user binding cụ thể, IPC, stable event_ref, local journal mode/secure_delete/checkpoint/VACUUM, cấu trúc lồng nhau, khóa/credential lifecycle và TTL còn phải đặc tả và nghiệm thu, không mặc nhiên phê duyệt schema vật lý. Không tuyên bố ngăn OS Administrator hoặc xóa mọi dấu vết SSD/pagefile/snapshot.

SC02 — Offline: mỗi Device dùng số dư cục bộ hợp lệ của chính nó, không cấp lại khi restart/reconnect/rollback; hiển thị offline/last sync. Không cần ngân sách chung, lease/reservation hay đối soát vượt quota liên thiết bị. Q1/Q2/Q4/Q5 OPEN.

Trạng thái lịch sử tại thời điểm duyệt 2D.2 — II.9 PARTIAL: 2D.1 và 2D.2 A–J đã được Owner duyệt; 2D.3 Transient/Transport và 2D.4 Infrastructure Provider còn pending. Không phê duyệt toàn bộ II.9, Nguyên tắc II, III–V, Constitution/Spec/Plan. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab được phép. Không thực hiện implementation, CI, deploy, test hoặc speckit-analyze.

### 2D.2 case mapping (NOT RUN)
| Case | Acceptance expected | AC | Test task |
|---|---|---|---|
| 2D.2-01 | ProgramData ACL đúng phạm vi, gồm DB/WAL/SHM/secret/log/temp | AC-042 | T009 |
| 2D.2-02 | Standard User không ghi DB/config | AC-042 | T009 |
| 2D.2-03 | Standard User không đọc trực tiếp DB/secret theo ACL thiết kế | AC-042 | T009 |
| 2D.2-04 | Child Dashboard chỉ nhận dữ liệu đúng scope qua IPC | AC-008 | T009 |
| 2D.2-05 | Phiên Windows ngoài binding không bị thu thập hoạt động | AC-008 | T009 |
| 2D.2-06 | DPAPI theo danh tính Service giải mã được qua restart | AC-040 | T016 |
| 2D.2-07 | Copy DPAPI blob sang máy khác không giải mã bằng thông tin thông thường | AC-040 | T016 |
| 2D.2-08 | Không có refresh token thô trong DB/log | AC-039 | T015 |
| 2D.2-09 | Mất khóa AES/DPAPI không fallback plaintext, báo lỗi minh bạch | AC-040 | T016 |
| 2D.2-10 | Policy sai integrity/scope bị từ chối | AC-033 | T060 |
| 2D.2-11 | Policy version rollback trái phép bị từ chối | AC-033 | T060 |
| 2D.2-12 | Policy cache offline tuân Q2 sau duyệt | AC-013 | T058 |
| 2D.2-13 | Local ActivityEvent đúng 7 field/9 type | AC-026 | T071 |
| 2D.2-14 | Dữ liệu cấm không lưu DB/log/outbox | AC-007 | T008 |
| 2D.2-15 | Mất Status UI dừng thu thập và hạn chế | AC-001 | T007 |
| 2D.2-16 | Mất mạng đệm sự kiện hợp lệ | AC-012 | T057 |
| 2D.2-17 | Retry cùng lô không tạo event trùng | AC-012 | T057 |
| 2D.2-18 | Restart sau send trước ACK phục hồi lô đúng, không đổi payload/key tùy tiện | AC-012 | T057 |
| 2D.2-19 | Restart không tự reset quota hoặc cấp lại snapshot | AC-014 | T031 |
| 2D.2-20 | Clock rollback không tăng quota | AC-018 | T035 |
| 2D.2-21 | Đổi máy online không nhận lại quota độc lập | AC-014 | T031 |
| 2D.2-22 | Nhiều máy offline: mỗi máy dùng số dư cục bộ hợp lệ của chính nó, không cấp lại; kiểm tra reconnect/idempotency, reset/expiry theo Q5/Q2 | AC-014 | T031 |
| 2D.2-23 | Retry add15 không cộng trùng, scope thiết bị được chọn theo SC02/Q5 | AC-011 | T056 |
| 2D.2-24 | Activity quá 90 ngày tự dọn offline/startup | AC-029 | T075 |
| 2D.2-25 | Hybrid generation/cutoff mới: xóa scope và vô hiệu lô cũ/cache | AC-029 | T075 |
| 2D.2-26 | Mất mạng sau commit xóa trước ACK: retry ACK không hồi sinh | AC-029 | T075 |
| 2D.2-27 | Báo cáo offline có last sync và local pending, không giả số dư live | AC-005 | T072 |
| 2D.2-28 | DB/WAL/SHM/log không chứa plaintext nhạy cảm bị cấm; kiểm tra xóa | AC-040 | T016 |
| 2D.2-29 | Gỡ Agent được ủy quyền bình thường, xử lý dữ liệu theo phạm vi đã duyệt | AC-042 | T009 |
| 2D.2-30 | Privacy Quality Gate kiểm kê field/tệp/metadata, reject mục chưa duyệt | AC-030 | T076 |

## II-2D.3 — approved partial transient/transport inventory
Review 2D.3 A–J được Owner duyệt ở mức nguyên tắc và inventory giao tiếp: (A) dữ liệu RAM tối thiểu theo mục đích, không tạo lịch sử từ PID/path/hash/idle/session/full DNS qname hoặc debug dump; (B) IPC xác thực theo danh tính/phiên Windows, đúng binding, allowlist thao tác, không tiết lộ bí mật, không tin scope tự khai; ưu tiên đánh giá Named Pipe có ACL nhưng chưa chọn giao thức; giữ visibility gate I-01; (C) DNS proxy cục bộ, lọc trước khi forward, resolver đã cấu hình, không đính kèm định danh OGK hoặc metadata không cần thiết, không fallback trái phạm vi, chỉ ghi nhận ActivityEvent DNS khi có căn cứ phạm vi trẻ; quy kết DNS theo phiên và upstream còn cần nghiệm thu Q3/Plan/2D.4; không đọc nội dung tìm kiếm hay giải mã HTTPS để giám sát; (D) TLS >=1.2, CA/hostname/hạn chứng chỉ và pinning trên chính HTTPS/WSS connection trước khi gửi credential/payload, reject mismatch, không downgrade/tự học pin mới; (E) auth/enrollment/refresh theo yêu cầu F5 và II.5, code 8 ký tự/10 phút, consent, fingerprint tối thiểu, token riêng Agent, rotation, no raw secrets in logs/Server DB; (F) heartbeat 60 giây và quota độc lập theo thiết bị, giữ số dư offline hợp lệ, chỉ trạng thái hiện hành, không lưu lịch sử heartbeat; (G) policy version/scope/integrity, remote command allowlist lock/unlock/add15, ACK thực tế, chống replay/expiry, kiểm tra hết hạn/thu hồi credential trên WSS, không cộng giờ trùng; (H) ActivityEvent đúng 7 field/9 type, batch envelope riêng, retry idempotent, Hybrid Deletion đối soát trước upload và ACK sau local commit; (I) request/report/audit đúng scope, structured request, minh bạch hai chiều, browser session/CSRF, không lưu secret/activity trong Web Storage/IndexedDB/service worker cache, no-store phản hồi nhạy cảm, dọn UI khi logout, log/error sanitize; (J) Privacy Quality Gate cho RAM/IPC/API/transport/browser/logs và field lồng nhau, 30 case 2D.3 theo review, Q4/Q5 OPEN.

Phê duyệt inventory/ngữ nghĩa, KHÔNG đóng băng JSON/OpenAPI/IPC message schema, tên trường vật lý, loại token, endpoint mới, HTTP error cụ thể, Named Pipe vs localhost, fingerprint, policy signing key/rotation, WSS re-auth protocol, DNS attribution/upstream, batch ACK semantics, clock proof, retry window, cache/log TTL, quota checkpoint/reconcile/đồng thời/reset hoặc cách xử lý phần vượt. Mọi ứng viên metadata chỉ triển khai nếu cần thiết và kiểm kê purpose/location/recipient/access/protection/retention/deletion; không thêm trường/type ActivityEvent. 2D.2 cached remaining quota giữ nguyên: mỗi thiết bị offline chỉ dùng số dư hợp lệ đã lưu trừ usage local chưa tính, không có ngân sách chung do nhiều máy offline, không tái cấp số dư do restart/lùi đồng hồ; Q1/Q2/NT6/visibility/retention/Hybrid không bị nới lỏng. Không cam kết RAM không bao giờ xuất hiện trong pagefile/crash dump hoặc xóa tuyệt đối dữ liệu do trình duyệt/OS/người dùng tự lưu. Phạm vi hạ tầng và xác nhận giảng viên tại II.4 vẫn là điều kiện; provider thực tế review 2D.4. Không mở rộng phạm vi thu thập, theo dõi ẩn hoặc thực thi lệnh tùy ý.

Trạng thái lịch sử tại thời điểm duyệt 2D.3 (đã được cập nhật bởi các review sau): II.9 PARTIAL — 2D.1–2D.3 A–J approved; 2D.4 pending at that time. II.9 và toàn bộ Nguyên tắc II chưa được phê duyệt; III–V/Constitution/Spec/Plan chưa ratify toàn bộ. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab có đồng ý. Không implementation, CI, deploy, test hoặc speckit-analyze.

### 2D.3 case mapping (NOT RUN)
| Case | Acceptance expected | AC | Test task |
|---|---|---|---|
| 2D.3-01 | PID/path chỉ xử lý tạm thời, không lịch sử/truyền Railway | AC-002 | T071 |
| 2D.3-02 | Hash executable đang kiểm tra chỉ phục vụ so khớp policy, không lịch sử hash | AC-021 | T044 |
| 2D.3-03 | Idle/lock không đọc nội dung người dùng | AC-016 | T033 |
| 2D.3-04 | IPC từ phiên Windows không được phép bị từ chối | AC-008 | T009 |
| 2D.3-05 | IPC vượt quyền/scope bị từ chối | AC-008 | T009 |
| 2D.3-06 | Mất Status UI dừng thu thập và hạn chế theo I-01 | AC-001 | T007 |
| 2D.3-07 | IPC không lộ token/key/raw DB | AC-008 | T009 |
| 2D.3-08 | DNS bị chặn không forward | AC-023 | T045 |
| 2D.3-09 | DNS được phép phân giải qua resolver đã cấu hình | AC-023 | T045 |
| 2D.3-10 | DNS không đính kèm định danh OGK hoặc metadata dư thừa | AC-023 | T045 |
| 2D.3-11 | Không gán DNS ngoài scope/không xác định cho trẻ; attribution cần Windows lab | AC-023 | T045 |
| 2D.3-12 | SafeSearch DNS hoạt động không đọc từ khóa tìm kiếm | AC-025 | T047 |
| 2D.3-13 | HTTPS/WSS kiểm tra TLS/CA/hostname/expiry/pin trước credential, reject sai | AC-038 | T014 |
| 2D.3-14 | Enrollment đúng/sai/hết hạn/dùng lại/sai scope | AC-009 | T010 |
| 2D.3-15 | Credential không trong URL/log/request error | AC-039 | T015 |
| 2D.3-16 | Refresh rotation: token cũ không dùng lại; recovery Q4 | AC-039 | T015 |
| 2D.3-17 | Heartbeat 60s đúng metadata cần thiết; không lịch sử heartbeat | AC-010 | T055 |
| 2D.3-18 | Offline cap = cached valid remaining trừ usage local chưa tính; không cấp lại snapshot | AC-014 | T031 |
| 2D.3-19 | Hai máy offline có quota độc lập; mỗi máy tuân cap riêng, không cấp lại hoặc đếm trùng | AC-014 | T031 |
| 2D.3-20 | Policy sai integrity/version/scope bị từ chối | AC-033 | T060 |
| 2D.3-21 | WSS credential hết hạn/thu hồi không tiếp tục quyền trái phép | AC-039 | T015 |
| 2D.3-22 | Command replay/expired không thực thi lại; add15 không cấp trùng | AC-011 | T056 |
| 2D.3-23 | ActivityEvent đúng 7 fields/9 types; strict scope/schema | AC-026 | T071 |
| 2D.3-24 | Retry cùng lô idempotent, không tạo sự kiện trùng | AC-012 | T057 |
| 2D.3-25 | Hybrid deletion không upload dữ liệu đã xóa, ACK sau commit | AC-029 | T075 |
| 2D.3-26 | Report parity/audit đúng scope và minh bạch hai chiều; audit AC-034/T077 | AC-005 | T072 |
| 2D.3-27 | Browser session/CSRF/revoke đúng quyền | AC-037 | T013 |
| 2D.3-28 | Browser no-store và không chủ động lưu secret/history nhạy cảm | AC-037 | T013 |
| 2D.3-29 | Log/error không lộ bí mật/dữ liệu cấm | AC-007 | T008 |
| 2D.3-30 | Privacy Quality Gate reject IPC/API/payload/metadata chưa kiểm kê hoặc chưa duyệt | AC-030 | T076 |

## II-2D.4 — reviewed provider scope and E exclusion
Owner duyệt Review 2D.4 A–J với điều chỉnh phạm vi E theo ý kiến nguyên văn. (A) Railway Cloud Lab (FastAPI/Uvicorn, cùng source Local/LAN, dữ liệu giả lập, không public DB); (B) SQLite + SQLAlchemy trên Persistent Volume, bảo vệ DB/WAL/SHM, kiểm tra persistence/redeploy và retention/Hybrid Deletion; (C) biến môi trường cho khóa Server, ưu tiên đánh giá Sealed Variables, không hardcode/ghi log/đưa khóa vào SQLite, Git hoặc build image, kiểm soát quyền runtime/deploy và rotation; (D) Railway Edge kết thúc TLS tại endpoint public, Agent xác minh TLS>=1.2/CA/hostname/expiry/pin trên HTTPS/WSS thực tế, không coi Edge TLS là bằng chứng mã hóa end-to-end tới FastAPI, audit IP từ proxy tin cậy, rotation chờ Plan; (E) điều chỉnh ngoài phạm vi như bên dưới; (F) không Cloud Backup/Restore UI/API/job, người triển khai chịu trách nhiệm bản sao/snapshot và restore gate; (G) DNS Resolver chỉ nhận truy vấn được phép cần phân giải, không đính kèm định danh OGK hoặc dữ liệu dư thừa, không fallback trái phạm vi, chưa chọn resolver/upstream, kiểm tra NT6/SafeSearch/Q3; (H) CA nhận metadata cấp chứng chỉ, dùng tên miền chung không chứa định danh trẻ, CT logs và thời hạn CA là đặc tính hạ tầng, pin rotation chưa chốt; (I) GitHub private, Actions và registry chỉ source/tài liệu/build/fixture giả lập, quyền tối thiểu, không secret hoặc dữ liệu hoạt động thật trong Git/log/cache/artifact, dependency có version/hash phù hợp, không telemetry trái phép; (J) inventory provider và luồng dữ liệu, phân định trách nhiệm, Quality Gate, Q4/Q5 OPEN. Không tự chọn gói/vùng/domain Railway, DNS provider, TTL, khóa/token/pin rotation, cơ chế quota, hoặc thêm dịch vụ ngoài phạm vi.

Điều chỉnh E — Railway Logs và retention của provider: Owner ghi rõ “Không cần quan tâm đến \"E — Railway Logs và retention của provider\"”. Ghi nhận E là OUT OF SCOPE theo ý kiến Owner: không đưa quản trị, giám sát, cấu hình, đo thời hạn lưu, hoặc yêu cầu kiểm thử retention nội bộ Railway Logs thành chức năng hay gate nghiệm thu riêng của OGK; không chọn gói dựa trên retention log, không yêu cầu chứng minh xóa log do provider tự sinh. Chỉ giữ ghi chú minh bạch rằng provider có thể xử lý metadata/log theo chính sách riêng, không tuyên bố không có log hoặc đã xóa vật lý. Điều chỉnh này KHÔNG bãi bỏ II.1–II.8, NT2/F3/F4/F5, 2D.1–2D.3, hoặc nghĩa vụ không phát tán dữ liệu cấm: OGK vẫn sanitize stdout/stderr/build log/error, không ghi raw request/response, credential/key, activity/report/audit vào log vận hành; AuditEntry nghiệp vụ F4 giữ nguyên; giảm dữ liệu nhạy cảm trong URL/header và kiểm soát lookup do Backend tạo. Không triển khai log forwarding bên thứ ba. Các biện pháp kiểm soát dữ liệu do OGK phát sinh thuộc scope sản phẩm, không phải quản lý log của Railway. Case 2D.4-15 và -16 chỉ kiểm tra phần dữ liệu/log/lưu lượng do OGK kiểm soát; case 2D.4-17 loại khỏi nghiệm thu (OUT OF SCOPE, không PASS). Case 2B-08 và các yêu cầu log trước đây được hiểu theo phạm vi OGK kiểm soát, không yêu cầu kiểm chứng TTL hoặc truy xuất log nội bộ Railway. Retention dữ liệu nghiệp vụ 90 ngày và các TTL Q4 khác không đổi.

Cloud Backup vẫn không thuộc MVP. Persistent Volume là lưu trữ chính. Không tự bật backup chứa activity hoặc tạo backup service. Người triển khai chịu trách nhiệm bản sao hạ tầng, quyền, retention/xóa và restore gate; chỉ đưa database phục hồi vào hoạt động khi xác minh generation/cutoff hiện hành từ nguồn tin cậy không rollback cùng snapshot, áp dụng retention và chống hồi sinh; không chứng minh được thì không phục hồi activity cũ. Test bằng stale synthetic fixture, không xây tính năng restore. Không cam kết xóa vật lý tuyệt đối khỏi provider/SSD/bản sao.

Trạng thái lịch sử tại thời điểm duyệt 2D.4 — II.9 PARTIAL: 2D.1–2D.4 đã hoàn tất review từng nhóm và Owner duyệt phạm vi A–J (2D.4 E ngoài phạm vi theo Owner); chờ vòng tổng kết/phê duyệt II.9 riêng. KHÔNG tự phê duyệt toàn bộ II.9, Nguyên tắc II, III–V hoặc Constitution/Spec/Plan. Q1–Q5 OPEN, II.4 vẫn có điều kiện xác nhận giảng viên (PaaS/DNS và phạm vi hạ tầng). Chỉ dữ liệu giả lập trong lab có đồng ý. Chưa xác minh Railway Project/gói/vùng/domain/backup/permissions hoặc DNS provider thực tế; GitHub private đã xác minh, Actions permissions/cache chưa xác minh. Không implementation, CI, deploy, test hoặc speckit-analyze.

### 2D.4 final case mapping
| Case | Acceptance expected | AC | Task | State |
|---|---|---|---|---|
| 2D.4-01 | Xác nhận phạm vi Railway PaaS/DNS với giảng viên | AC-007 | T008 | NOT RUN |
| 2D.4-02 | Inventory provider/luồng dữ liệu, mục đích và trách nhiệm đầy đủ trong scope | AC-030 | T076 | NOT RUN |
| 2D.4-03 | Railway Compute chỉ xử lý fixture lab được phép | AC-007 | T008 | NOT RUN |
| 2D.4-04 | Build image không chứa DB hoạt động hoặc secret | AC-007 | T008 | NOT RUN |
| 2D.4-05 | SQLite/WAL đúng Persistent Volume | AC-012 | T057 | NOT RUN |
| 2D.4-06 | Redeploy giữ dữ liệu hợp lệ | AC-012 | T057 | NOT RUN |
| 2D.4-07 | Không public DB; chỉ scoped API | AC-041 | T011 | NOT RUN |
| 2D.4-08 | DB/WAL/SHM không có plaintext nhạy cảm trái quy định | AC-040 | T016 | NOT RUN |
| 2D.4-09 | Variables không hardcode key/secret | AC-040 | T016 | NOT RUN |
| 2D.4-10 | Đánh giá Sealed Variables/quyền build/runtime theo Plan | AC-040 | T016 | NOT RUN |
| 2D.4-11 | Rotation và thu hồi credential cũ theo Q4/Plan | AC-039 | T015 | NOT RUN |
| 2D.4-12 | HTTPS/WSS TLS và pin đúng trên connection thực tế | AC-038 | T014 | NOT RUN |
| 2D.4-13 | Pin mismatch bị từ chối, cập nhật pin được xác thực theo Plan | AC-038 | T014 | NOT RUN |
| 2D.4-14 | Audit IP không tin header client giả mạo | AC-034 | T077 | NOT RUN |
| 2D.4-15 | OGK log/error và dữ liệu gửi qua URL/header không lộ secret/activity; không audit log nội bộ Railway | AC-007 | T008 | NOT RUN |
| 2D.4-16 | Lookup do OGK Backend thực hiện không phát tán lịch sử hoạt động trái mục đích; không kiểm tra DNS log nội bộ Railway | AC-007 | T008 | NOT RUN |
| 2D.4-17 | OUT OF SCOPE theo Owner E — không kiểm thử/cấu hình/đo retention log nội bộ Railway | — | — | OUT OF SCOPE — NOT PASS |
| 2D.4-18 | Không có Cloud Backup UI/API/job | AC-029 | T075 | NOT RUN |
| 2D.4-19 | Stale synthetic snapshot restore gate không hồi sinh dữ liệu đã xóa | AC-029 | T075 | NOT RUN |
| 2D.4-20 | Resolver được kiểm kê theo policy và luồng dữ liệu; chưa chọn provider | AC-030 | T076 | NOT RUN |
| 2D.4-21 | DNS không forward truy vấn bị chặn, không gửi định danh OGK | AC-023 | T045 | NOT RUN |
| 2D.4-22 | Resolver lỗi không fallback trái phạm vi; giữ NT6; kiểm thử an toàn bằng fixture, không gọi thật 111/dịch vụ khẩn cấp | AC-023, AC-006 | T045, T030 | NOT RUN |
| 2D.4-23 | Tên miền cấp chứng chỉ không có định danh trẻ/thiết bị | AC-038 | T014 | NOT RUN |
| 2D.4-24 | Private GitHub và quyền truy cập tối thiểu; review config | AC-007 | T008 | NOT RUN |
| 2D.4-25 | Git history không có secret/dữ liệu trẻ thật | AC-007 | T008 | NOT RUN |
| 2D.4-26 | CI artifact/cache/log chỉ build/test fixture hợp lệ | AC-007 | T008 | NOT RUN |
| 2D.4-27 | CI permission tối thiểu; không chạy ngoài authorization | AC-007 | T008 | NOT RUN |
| 2D.4-28 | Registry/dependency được kiểm soát, không telemetry trái phạm vi | AC-007 | T008 | NOT RUN |
| 2D.4-29 | Trách nhiệm người triển khai và thu hồi quyền được ghi rõ | AC-030 | T076 | NOT RUN |
| 2D.4-30 | Quality Gate reject provider/data flow mới chưa kiểm kê/duyệt | AC-030 | T076 | NOT RUN |

## II-2D-FINAL-DM — design minimization constraints
DM01–DM08 APPROVED BY OWNER (2026-12-07), design-level data minimization only. K = necessary semantic information/function at its permitted processing/storage location, not a separate physical column mandate; C = conditional, implement only with demonstrated need and approved design; M = merge/derive where safe, preserve required function, scope, evidence and transaction/retry invariants; X = exclude from default MVP, retain inventory decision history; K/C = composite entry with required core and optional metadata. Classification does not alter existing purposes/access/encryption/retention, approve a new physical field or payload schema, or waive mandatory requirements. 426 inventory rows classified by occurrence (80 Server, 88 Agent, 18 outside SQLite, 61 RAM/IPC/DNS/common protocol, 165 API, 14 browser/log); not unique physical columns. Server K69/C6/M5/X0; Agent K47/C28/M9/X4. Combined 168: K116/C34/M14/X4; 52 conditional/merge/exclusion candidates (30.95% design opportunity, not promised column reduction).

Exclude L01.enrolled_at, L06.allocation_id, L06.allocated_sec and L06.allocation_expires_at from default MVP. Keep rows as X for traceability, not required schema; reintroduction requires documented need and Owner review (allocation only if Q5 later justifies it; no shared-budget reservation required under SC02). Keep Server consent evidence and quota snapshot validity metadata. Keep exact 7 ActivityEvent fields and 9 types. K/C/M cannot expand collection/privilege or silently remove needed auth/revocation, dedup, ACK, time proof, quota, policy, F4 audit or NT6 safety. Preserve explicit child/device ownership, binding across re-enrollment, actual durable commit evidence and per-device deletion ACK. Deriving identity from authenticated credential does not omit scope checks. Derive server status only when actual durable outcome is provable. CSRF still required for applicable browser writes; login CSRF mechanism pending Plan. C for safe_subject/device association cannot remove required context of mistaken-block requests. Child/parent transparency unchanged.

DM06: Shared Report Engine computes required report fields from valid source in RAM when needed; no separate parent/child report histories or heartbeat history. Compute expiry/countdown from ts+90 days; report aggregations still use Q5 semantics, not DNS visit/time. L12 durable ReportCache conditional on justified offline restart need and expiry/generation validation; L09 request cache conditional on offline use, preserve pending requests and actual ACK. PolicyCache current valid policy only; local re-verification must not extend last authenticated sync/offline validity. Outbox references preferred over duplicate JSON only with stable refs, immutable retry content, transactional deletion and crash consistency. Keep current quota separate from activity history as a design concern, Q4/Q5 interaction unresolved. Cached remaining offline behavior unchanged: each device uses at most valid cached balance minus locally used unaccounted time, accept total multi-device offline overrun, no repeated allowance after restart or rollback. Warning/grace still satisfy F1/Q1; not frozen. Current time anchor only, no historical anchors. Keep F4 source IP, actor, time, old/new values; no activity/secret copy in operational logs.

**Historical review snapshot — superseded as to II.9/Principle II approval:** II.9 subreviews 2D.1–2D.4, C01–C06 and DM01–DM08 approved separately; FINAL II.9 remains DISCUSSION OPEN / NOT APPROVED. M01–M13 design directions approved at the subsequent M review; detailed Q1–Q5/Plan gates still open. Canonical PRIVACY.md CP01–CP08 completed; PQG01–PQG12 design approved at the subsequent PQG review; actual gate evaluation and overall II.9/Principle II approval remain pending. Q1–Q5 OPEN; no physical schema, JSON/OpenAPI/IPC, TTL, resolver, key/pin rotation or quota algorithm selected. II.4 instructor confirmation conditional; synthetic consented lab only. No Cloud Backup/Restore; 2D.4 E Railway Logs/provider retention OUT OF SCOPE, preserve OGK-generated log sanitation, F4 audit and 90 days from ts. No implementation, test, CI, deployment or official speckit-analyze.

Reference PRIVACY.md DM classifications; existing FR-030/AC-030 and functional acceptance criteria remain. Do not add physical fields or change the seven-field schema by inference.

## II-2D-FINAL-M — M01–M13 approved design directions (2026-12-07)

**Historical review snapshot — superseded as to II.9/Principle II approval:** M01–M13 APPROVED BY OWNER at design-direction level only; detailed resolution remains gated by Q1–Q5/Plan. II.9 remains DISCUSSION OPEN / NOT APPROVED, whole Principle II not ratified; Canonical PRIVACY.md CP01–CP08 completed; PQG01–PQG12 design approved at the subsequent PQG review; actual gate evaluation and overall II.9/Principle II approval remain pending. All Q1–Q5 rows unchanged. No physical schema, payload/endpoint freeze, quota algorithm, new retention, DNS provider, rotation format, IPC mechanism or migration framework selected. C01–C06 and DM01–DM08 unchanged, four X excluded from default MVP. Preserve 7 ActivityEvent fields/9 types, II.7 90 days from ts, II.8 Hybrid, historical shared quota/offline exception (superseded by SC02), NT6/I-01, least privilege and synthetic consented lab. II.4 instructor confirmation pending; no Cloud Backup/Restore; Railway provider Logs/retention OUT OF SCOPE, preserve OGK-owned log sanitation and F4 audit. No implementation, runtime test, CI/deploy or official speckit-analyze.

See PRIVACY.md for approved scope; existing acceptance criteria remain. | ID | Approved direction | Existing AC / tasks | Verification focus | State |
|---|---|---|---|---|
| M01 | Trạng thái xác thực và Rate Limit tối thiểu | AC-035/T012/T023 | Lần sai thứ năm, khóa 15 phút, restart, request đồng thời, rate-limit theo IP. | NOT RUN |
| M02 | Child-view qua Agent, Admin riêng | AC-031/T011/T022; AC-037/T013/T024; AC-041/T011/T022; AC-008/T009/T020; AC-042/T009/T020 | Truy cập chéo trẻ, giả vai trò, token sai chức năng, IPC sai phiên. | NOT RUN |
| M03 | Enrollment ràng buộc Parent–Child | AC-009/T010/T021 | Mã sai/hết hạn/đã dùng/sai trẻ, hai device dùng cùng mã, consent đúng scope. | NOT RUN |
| M04 | Trạng thái quota theo thiết bị, chưa chọn thuật toán Q5 | AC-010/T055/T063; AC-014/T031/T037; AC-018/T035/T041 | Quota độc lập khi đổi máy, đồng thời, restart, offline cap, reconnect/retry, clock rollback theo tiêu chí Q5 chưa chốt. | NOT RUN |
| M05 | Rotation nghiêm ngặt và phục hồi xác thực | AC-039/T015/T026 | Mất phản hồi rotation, từ chối token cũ, recovery đúng scope, revoke, không hồi sinh. | NOT RUN |
| M06 | Outbox dùng tham chiếu ổn định | AC-012/T057/T065; AC-026/T071/T078; AC-029/T075/T082 | Retry/crash, event giống nhau, xóa ref, migration/VACUUM, strict schema. | NOT RUN |
| M07 | Mốc thời gian tin cậy và loại bỏ bảo thủ | AC-018/T035/T041; AC-029/T075/T082 | Trước/tại/sau cutoff, vắt cutoff, rollback/reboot, mất anchor; không hồi sinh. | NOT RUN |
| M08 | Deletion ACK từng thiết bị | AC-029/T075/T082 | Nhiều thiết bị offline, mất ACK sau commit, nhiều lần xóa, revoke; không hoàn tất sai. | NOT RUN |
| M09 | Cấu trúc lồng nhau có kiểu và allowlist | AC-004/T043/T048; AC-006/T030/T036; AC-015/T032/T038; AC-021/T044/T049; AC-023/T045/T050; AC-024/T046/T051; AC-025/T047/T052; AC-033/T060/T068; AC-034/T077/T084; AC-030/T076/T083 | Reject nested field lạ; policy/integrity/NT6/audit/lý do và người đặt luật đúng. | NOT RUN |
| M10 | ChildRequest có cấu trúc | AC-003/T054/T062; AC-011/T056/T064 | Hai loại yêu cầu, phản hồi/trạng thái, sai scope, retry không ghi trùng/cấp giờ trùng. | NOT RUN |
| M11 | Tính expiry và countdown từ ts | AC-005/T072/T079; AC-029/T075/T082 | 89/90/91 ngày, parity/countdown, upload trễ, offline/startup/cache invalidation. | NOT RUN |
| M12 | API quản lý trẻ, thiết bị tối thiểu | AC-009/T010/T021; AC-029/T075/T082; AC-031/T011/T022; AC-039/T015/T026; AC-041/T011/T022 | Parent nhiều trẻ/máy, IDOR, revoke credential, không nhầm xóa với revoke, child-view không sửa/xóa. | NOT RUN |
| M13 | Encrypted Value và Migration Metadata | AC-040/T016/T027; AC-030/T076/T083; AC-029/T075/T082 | Crypto/thiếu khóa/tamper/nonce, migration giữ privacy, ref và deletion invariants. | NOT RUN |

## III-3A–3D — Owner approval of III.1–III.13 (2026-12-07)

**Historical approval snapshot:** III.1–III.13 individual approvals preserved; whole III subsequently ratified at III-FINAL-RATIFICATION. All technical dependencies remain open.

III.1–III.13 (Review 3A–3D) APPROVED BY OWNER — principle and design directions only; whole Principle III NOT RATIFIED, pending separate Final Ratification; IV–V and whole Constitution NOT RATIFIED.

III.1–III.13 approved design directions in Constitution and Decision Log; read together with existing FR/AC. Preserve all original requirements and mandatory KPIs (F1/F2/F4/F5); no hidden management; consent/scope, NT6, least privilege and safe lifecycle are non-negotiable. F2 termination wording in FR-022 needs detailed review: restrict eligible targets safely without weakening the lecturer's MUST; no change to original FR/AC text in this decision. No OS lock, IPC or policy expiry mechanism fixed; Q1–Q5 open. See clause mapping in traceability.md.

I–II prior approvals preserved; II.4 conditional on instructor confirmation; Q1–Q5 OPEN; no Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, IPC mechanism, DNS provider, lock implementation or quota algorithm selected. No activation, runtime PASS, implementation, CI/deploy/release or official speckit-analyze authorized. All safety and privacy gates remain applicable; dependent scope BLOCKED until resolved.

## III-FINAL-RATIFICATION — Principle III (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## IV-4A–4D — Owner approval of IV.1–IV.16 (2026-12-07)

**Historical approval snapshot:** individual IV approvals preserved; whole IV subsequently ratified by IV-FINAL-RATIFICATION. The QA01 mapping correction, QA02 formatting and QA08 status annotation supersede only the erroneous document details; all original requirements and execution statuses remain.

IV.1–IV.16 (Review 4A–4D) APPROVED BY OWNER — principle and design directions only; whole Principle IV NOT RATIFIED, pending separate Final Ratification; V and whole Constitution NOT RATIFIED.

IV.1–IV.16 approved individually as design directions. Preserve all 44 FR/44 AC lines, requirement priorities and lecturer thresholds; S04 remains open, AC-030 includes historical II.9 wording superseded by II-2D-FINAL-RATIFICATION and II-FINAL-RATIFICATION, not a new AC. Do not edit FR/AC in this decision. No new requirement or acceptance threshold. See Traceability and Evidence Ledger.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope; R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, lock/IPC mechanism, DNS provider, quota algorithm, new tool or framework selection. Safety Gate and PQG both mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned review mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole IV, V, Constitution, Specification and Plan not approved as a whole.

## IV-FINAL-RATIFICATION — Principle IV (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## V-5A–5D — Owner approval of V.1–V.16 (2026-12-07)

**Historical approval snapshot:** individual clause approvals preserved; whole V subsequently ratified at V-FINAL-RATIFICATION. V.8/V.16 source constraints unchanged. Later V mapping additions are design follow-ups, not execution results.

V.1–V.16 (Review 5A–5D) APPROVED BY OWNER — principle and design directions only; whole Principle V NOT RATIFIED, pending separate Final Ratification; whole Constitution NOT RATIFIED.

No FR/AC, scope or threshold changed. Preserve I-01, 7/9 ActivityEvent and mandatory safety/privacy requirements; S04/QA07 FR-022 remains OPEN, QA08 annotation preserved. Whole Specification not approved.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, lint tool or measurement protocol selected. Safety Gate and PQG mandatory; architecture review integrates with existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole V, Constitution, Specification and Plan not approved as a whole.

## V-FINAL-RATIFICATION — Principle V (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## FULL-CONSTITUTION-FINAL-RATIFICATION — Whole Constitution (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## II-4-INSTRUCTOR-CONFIRMATION (2026-12-07)

II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).

Baseline: `611e3cbab5a91605b725049854978d07037c28a6` (v0.1.25). v0.1.26 records satisfaction of the instructor-confirmation condition only. Railway PaaS/Persistent Volume may replace VPS Lab; external DNS Resolver may receive only permitted minimal DNS queries after local filtering, without attached child/device IDs, credentials or activity history. Existing synthetic consented lab scope, third-party data prohibition outside the approved boundary, encryption, retention and egress restrictions remain. No direct instructor correspondence was supplied; provenance is Owner attestation. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory.

## Q1-A — Owner decision (2026-12-07)

Owner selected option C: quota exhaustion starts a fixed 60-second grace period for saving work; safe restriction follows expiry. For a 180-second quota, grace begins at 180 seconds and restriction at 240 seconds. Grace does not increase granted quota; restart, reconnect or clock rollback must not renew it. NT6 always takes precedence. No configurable or 300-second grace approved. Instructor confirmation of the interpretation of 'lock on time' remains pending; schedule and immediate remote command grace semantics remain Q1-E/F review items. Q1-A design direction approved conditionally; Q1–Q5 remain OPEN, all R/S/QA/A blockers and quality gates unchanged. No OS lock mechanism, quota algorithm or technical schema selected; no implementation, CI/deploy or runtime PASS. Constitution v0.1.26 unchanged. Existing FR-006/014/017, AC-006/014/017 and T030/T036/T031/T037/T034/T040 remain unchanged and NOT RUN.

## Q1-B — Owner approval (2026-12-07)

All six review items approved at design/acceptance-criteria level only; no exclusions or additional Owner comments. Baseline 5ddf23dc7e82ccf2b4ca16dda37b638c08f2380f; Constitution v0.1.26 unchanged.

- Q1-B01 Active Session Accounting: managed Windows session, foreground application and elapsed time since last input; no separate background process time or duplicate device time; no keystroke content, screenshots or window titles.
- Q1-B02 Idle Threshold: count first 300 seconds since last input while otherwise eligible; stop at 300 seconds, no retrospective refund; resume on input only when policy permits.
- Q1-B03 Time Source: monotonic elapsed time plus trusted-time cross-check; calendar time for schedule/day classification; clock rollback must not increase quota, renew grace or improperly reset period. Trusted-time protocol, reboot persistence/checkpoint and per-device quota persistence remain Q4/Q5/Plan dependencies. Record minimal technical anomaly, no new ActivityEvent type or field.
- Q1-B04 Warning System: remaining quota thresholds 10/5/1 minutes; omit thresholds already passed at initial short quota, no repeated unchanged warnings; if sync crosses multiple thresholds show current relevant warning only; valid extra time re-arms applicable thresholds. Fixed 60-second grace per Q1-A; no third-party personal activity notifications.
- Q1-B05 Windows Lifecycle: no quota accrual while locked, sleeping, hibernating, shut down, idle at threshold or outside managed account scope; no separate background process accrual. Grace countdown separate, no extra quota deduction; restricted time not counted as locked usage. NT6 exempt resource accounting remains Q1-D; grace behavior during sleep/recovery remains Q1-G and must not renew grace.
- Q1-B06 Acceptance Criteria: 60-minute stopwatch comparison absolute error <=30 seconds including lock/idle; idle 10 minutes counts first five only if otherwise eligible; lock 10 minutes and sleep 30 minutes excluded; rollback three hours does not increase quota; restart preserves accrued usage; no duplicate process accounting on one device; 15-minute quota warns at 10/5/1, 3-minute quota at 1; grace 60 seconds. Existing FR-016/017/018, AC-016/017/018 and T033/T039, T034/T040, T035/T041 preserved; all tests NOT RUN. No new normative IDs.

Q1-A instructor confirmation of lock-on-time interpretation still pending. Q1-C through Q1-H remain OPEN; Q1–Q5 OPEN; all R/S/QA/A blockers and Privacy/Safety/Architecture Quality Gates preserved. No physical/wire schema, Windows API, trusted-time protocol, quota algorithm or implementation selected. No code, CI/deploy, release, official Spec Kit execution or runtime PASS authorized.


Q1-C / SS03: Owner-selected Safe Lock design; see Plan and Constitution v0.1.28. FR/AC unchanged; runtime NOT RUN.


Q1-D–H Owner approved without amendments; Q1-A–H design complete, acceptance OPEN. See Constitution v0.1.29 and Plan Q1-D–H. Existing FR/AC/task mappings, blockers and gates unchanged; runtime NOT RUN.


## Q2-A–G — Owner approved design (2026-12-07)
All groups approved without amendments. Cache expires 72h after authenticated policy confirmation; fail-open removes only OGK restrictions, stops new activity collection and notifies. Reboot/rollback never renews expiry; uncertain validity safe stop. Valid offline cache enforces quota/schedule/Safe Lock/NT6, buffers events and requests, shows cached/local reports. Urgent LOCK/UNLOCK/ADD15 pending commands expire after 5 minutes, ordered and deduplicated; no false applied status, reconcile lost ACK. Reconnect authenticates TLS/pin/token, checks consent/revocation/deletion before upload, validates latest policy, reevaluates restrictions and valid commands, syncs eligible batches, resumes WSS/60s heartbeat. SQLite outbox, durable commit before ACK, delete queue only after valid ACK, 90-day retention and 7 fields/9 types unchanged. Reject tampered policy and unsafe TLS fallback; offline token expiry subject to valid authorized cache; I-01/F5 and NT6 preserved. Existing AC-010/012/013 and linked gates cover expiry, restart, offline quota, duplicate batch, stale command, reconnect, revocation and NT6. All NOT RUN. Q2 design complete, acceptance OPEN; Q1–Q5 OPEN, all R/S/QA/A blockers retained; Q4/Q5 time/revocation/deletion details pending. No physical schema freeze, code/CI/deploy or Spec/Plan approval.


## Q3-A–H — Owner approved design (2026-12-07)
All eight groups approved without amendments. A: Python dnslib DNS proxy 127.0.0.1:53 UDP/TCP, Windows Defender Firewall, Core Service, SQLite/in-memory lookup, configured resolver only; no VPN/kernel driver/HTTPS interception. B: NT6 > parent deny > parent allow > category > default; normalize case/trailing dot/IDN, exact or label-boundary subdomain match, REFUSED locally with visible explanation, never forward blocked queries. C: >=200 unique entries across six categories; age 6–11 defaults allow education/entertainment/unclassified, deny social/games/age-inappropriate; parent configurable except NT6. D: Safe Lock managed-app termination, scoped OGK firewall, DNS exception allowlist, managed Microsoft Edge URLBlocklist/URLAllowlist; other browsers restricted unless equivalent; preserve server/NT6 and unrelated admin rules, restore ordinary policy on unlock. E: standard-user scope, managed browser Secure DNS disabled, restrict unauthorized DNS/DoT, refresh cache on policy change, address direct IP/IPv6/existing connections/VPN via scoped controls; no absolute bypass claim or admin resistance. Broad firewall deny must not override safety exceptions. F: Google/Bing supported SafeSearch DNS rewrite, no HTTPS decryption or search terms. G: transient full domain for filtering, registrable domain only for F3, no URL/content/keywords/upstream identifiers or inferred website duration; single managed child account lab, no attribution of unknown/system/admin/other-session DNS; no unauthorized whole-machine restriction. H: >=48/50 predefined safe blocked fixtures, 0/20 separate education fixtures, >=200 six categories; appendix 60 is source not denominator; Wireshark/nslookup/browser/firewall/WSS evidence, reuse AC-006/011/023–025 and existing mappings/gates. Edge dynamic policy latency, existing connections, per-account scope, DNS attribution and school dependencies require native verification; all NOT RUN. Q3 design complete, acceptance OPEN; Q1–Q5 OPEN, R/S/QA/A blockers retained, G1 conditional/blocked G2/G3 NOT RUN. No physical schema freeze, code/CI/deploy or Spec/Plan approval.


## Q4-A–J — Owner approved design (2026-12-07)
All ten groups approved without amendments. A: Argon2id (argon2-cffi), unique salt, password >=10, 5 failures/15min lock, IP/account rate limit, server session 12h, HttpOnly Secure SameSite=Lax, CSRF, logout revocation, PyOTP TOTP bonus. B: single-use 8-character pairing 10min, consent, UUID device ID, installation identity digest, random opaque tokens stored as digest server-side, access 15min, refresh 30 days from issue/rotation, old token invalidated, DPAPI/ACL, revocation. C: parent/child-view/admin scoped ownership at query layer; admin no default activity access or policy/delete rights; Windows admin distinct. D: HTTPS/WSS TLS1.2+ hostname and certificate pinning, heartbeat60, per-device independent HMAC-SHA256 key, canonical scoped/versioned policy, constant-time verification, reject tampering/rollback. E: cryptography AES-256-GCM unique nonce per key, server env keys, Agent DPAPI+ACL, authorized in-memory decrypt, key versions and safe migration, trusted current/backup TLS pins, no custom PKI/KMS. F: pywin32 Named Pipe with ACL, client identity/session and operation allowlist; status/report/request only, no direct unlock/quota/file/shell, no UI elevation. G: activity/requests/audit/sync metadata <=90 days, report cache no longer than source, consent active management+90 days, deletion receipt 90 days after completion, account/device/current policy lifecycle; token validity distinct from minimal revocation/replay metadata. H: generation plus deleted_through cutoff, server delete then per-device local/cache/outbox deletion ACK, offline pending not complete, preserve verifiable post-cutoff data, quarantine unverifiable data without silently deleting legitimate out-of-scope data, minimal tombstone while stale upload possible, deletion never regrants quota. I: revoke server credentials immediately, offline cache max72h per Q2, stop and remove OGK restrictions upon receipt, I-01 visibility, legitimate admin stop/uninstall, restore OGK changes only, new enrollment/consent after reinstall, uninstall not deletion ACK. J: existing PQG/Safety/AQ and FR/AC/tasks cover auth/session/token/IDOR/CSRF/HMAC/version/TLS/IPC/retention/deletion/revocation/uninstall; NOT RUN. Physical schema, IPC wire format, refresh lost ACK, Railway pin rotation, reboot time and concurrent deletion details pending Plan/implementation. Q4 design complete, acceptance OPEN; Q1–Q5 OPEN, all R/S/QA/A blockers retained, G1 conditional/blocked G2/G3 NOT RUN; no code/CI/deploy or Spec/Plan approval.


## Q5-A–I — Owner approval and clarification design completion (2026-12-07)
All nine groups approved without amendments. A: independent per-device quota, no distributed shared balance. B: weekday/weekend limits, reset once at midnight policy time, no carryover, policy changes preserve consumed time, zero quota restricts ordinary use with NT6. C: fixed Asia/Ho_Chi_Minh UTC+7 for schedule/report/reset, UTC timestamps, monotonic duration and authenticated server time; no reset when new day cannot be trusted after reboot, no separate time server. D: Q1-B accounting unchanged, foreground only, first 300s idle counted, lock/sleep/hibernate/Safe Lock/grace/out-of-scope excluded, SQLite operational counters separate from activity, checkpoint <=5s and at transitions; crash loss/no regrant must be tested. E: SHOULD group quota, one group per app, count once in total and corresponding group, group exhaustion restricts that group only, unlimited group still subject to total except NT6. F: ADD15 and approved requests/reward BONUS target selected device, deduplicate by command receipt, expire end of current day, no override of schedule/manual lock or automatic group grant. G: shared SQL reporting module, day UTC+7/week Monday–Sunday, top10 apps sum valid duration_sec, top10 domains count observed domain_query only, blocked_app/domain counts, requests and responses, child/device filter, ties by name, concurrent device minutes summed not person elapsed time. H: parent/child parity same synchronized scope/period/data, offline cache and last sync, pending separately, 90-day expiry and Q4 deletion, operational quota not reset or used to reconstruct deleted history. I: reuse AC-014/016/018–020/027–029 and existing tasks/gates for independent quota, reset, reboot, rollback, <=30s/hour, duplicate grants, groups, rankings, parity, deletion/retention. All NOT RUN. Q1–Q5 design decisions complete (42 groups); acceptance/dependencies remain OPEN, including instructor equivalence/grace and per-device interpretation, native Windows/network safety, trusted time/crash recovery, physical schema and security/deletion protocol details. All R/S/QA/A blockers retained, G1 conditional/blocked G2/G3 NOT RUN. Clarification design approval recorded; Specification and Plan separately pending Owner approval. No code/CI/deploy or CLI activation.


## Final Specification & Plan — Owner approval (2026-12-08)
SP01–SP07 approved without amendments against Constitution v0.1.33 and commit 3b459db: Specification (44 FR, 44 AC, five stories, 41 MUST/1 SHOULD/2 BONUS), Plan, logical Data Model, Interface Contracts, 90 Tasks and bidirectional Traceability, existing Privacy/Safety/Architecture gates, Railway and Local/LAN scope. All Q1–Q5 design decisions retained. Approval is design-level and supersedes earlier pending Owner approval labels only; no physical schema/wire freeze or runtime acceptance. All R/S/QA/A blockers and Q1–Q5 acceptance dependencies remain OPEN; G1 conditional/blocked, G2/G3 NOT RUN. No code/CI/deploy. Next P1 Official Spec Kit Activation; not yet executed.
