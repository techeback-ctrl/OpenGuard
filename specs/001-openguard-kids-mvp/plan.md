# Implementation Plan: OpenGuard Kids MVP

**Branch**: `001-openguard-kids-mvp` (đã tạo) | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

**Status**: Design draft, chưa chạy `speckit-plan`; các Q1–Q5 chưa chốt. Không phải kết quả build.

## Summary
Xây hệ thống hỗ trợ quản lý thiết bị Windows minh bạch, gồm service, Tray UI, server và dashboard. Thực hiện tuần tự các increment độc lập; an toàn/riêng tư là gate không được miễn trừ. Agent chỉ được kích hoạt trong lab đã đồng ý.

## Technical Context
- Language: Python 3.11+, Windows 10/11 x64; FastAPI/Uvicorn; SQLAlchemy/SQLite WAL; pywin32/psutil (đề bài).
- UI: Jinja2 + HTMX (đề xuất chọn phương án nhẹ trong đề); Tray UI Subsystem gồm Status UI và Child Dashboard là hai tiến trình Standard User độc lập trong phiên người dùng (I-01 đã duyệt). Chọn toolkit tray sau spike lab.
- Network: HTTPS TLS 1.2+, WS lệnh khẩn, heartbeat 60s, IPC nội bộ có xác thực và phân quyền; không gửi dữ liệu hoạt động đến bên thứ ba.
- Storage: SQLite server và cache trong ProgramData, ACL; secret ngoài source, bảo vệ trường nhạy cảm. Migration có thể dùng Alembic (đề xuất).
- Testing: pytest, HTTP contract, test clock, integration server/agent giả, Windows lab thực tế x64; kiểm thử responsive với trình duyệt; không coi mock là PASS native.
- Goals: F1 sai số <=30s/giờ; lịch <=5s; policy online <=60s, lệnh khẩn <5s; DNS >=95% và 0 FP/20 giáo dục; giữ 90 ngày (Q4).
- Scope: 3 người, 7 tuần, 5 nhóm chức năng; không mở rộng nền tảng, không deploy production, không thử trẻ thật.

## Constitution Check
| Gate | Design assessment |
|---|---|
| NT1/NT3/NT4/NT5 | I-01 đã duyệt thiết kế, chưa có bằng chứng thực thi |
| NT2/minimization | II.7 retention/hiển thị expiry đã duyệt; II.1–II.3 approved (strict schema, minimization, source privacy); PRIVACY.md inventory review II.9 pending; II.10 thống kê DNS cho MVP đã duyệt, tiêu chí Top 10 chờ Q5; II.8 Hybrid đã duyệt, chi tiết Q4 và phần còn lại của II chưa duyệt |
| NT6/emergency | BLOCKED Q1: chưa chứng minh an toàn khóa OS; không kích hoạt |
| Security/lab | Đã có test plan; môi trường Windows chưa xác minh |
| TDD/traceability | Ma trận FR-AC-task có sẵn; mọi test chưa chạy |

Gate trước nghiên cứu và sau thiết kế: **CONDITIONAL / NEEDS REVIEW**. Không đánh dấu đạt khi câu hỏi chưa chốt.

## Project Structure
```text
.specify/memory/constitution.md
specs/001-openguard-kids-mvp/
  spec.md  clarifications.md  plan.md  research.md  data-model.md
  contracts/  checklists/  tasks.md  quickstart.md  traceability.md
agent/
  service/  tray/  time/  policy/  dns/  sync/  storage/
  tray/status/  tray/dashboard/
server/
  templates/  (auth, sessions, ownership, policy, events, reports, audit)
shared/
fixtures/
tests/
  unit/  contract/  integration/  lab/
docs/
PRIVACY.md
```
**Structure Decision**: một monorepo Python cho nhóm nhỏ, shared domain contracts, adapter OS tách khỏi logic; không tạo các thư mục code rỗng để giả là đã hiện thực.

## Agent decomposition (I-01 — approved design)
| Process dự kiến | Quyền | Trách nhiệm |
|---|---|---|
| OGKService.exe | LocalSystem | Service theo đề: policy, screen-time, app control, DNS, cache/offline; pywin32 (win32serviceutil), psutil; SCM Recovery Options. |
| OGKTray.exe | Standard User | Status UI phiên người dùng: biểu tượng, trạng thái, cảnh báo, giải thích lý do, mở Child Dashboard. |
| OGKChildDashboard.exe | Standard User | Thời gian, báo cáo, lịch sử, xin thêm giờ, phản hồi; tiến trình độc lập Status UI. |

Giữ 5 thành phần cấp đề bài, không thay stack. IPC named pipe hoặc HTTP 127.0.0.1 có token cục bộ, xác thực và phân quyền; SQLite ProgramData chỉ SYSTEM/Administrators được ghi. OGK-Server FastAPI/Uvicorn/TLS, SQLite WAL, phân trang và rate limit; Dashboard phụ huynh responsive giữ nguyên. Đóng/lỗi Dashboard không làm gián đoạn nếu Status UI còn hiển thị và gate an toàn đạt. Mất hiển thị: dừng thu thập và hạn chế ngay khi phát hiện; phục hồi công khai có giới hạn; nếu không thể hiển thị thì Agent tự dừng theo F5. SCM recovery không được biến tự dừng an toàn thành chạy ẩn. Không vô hiệu hóa công cụ quản trị hay chống gỡ kiểu mã độc. Kiểm chứng Windows 10/11 x64 trong lab có đồng ý; chưa có build.

## Design sequence
1. Foundation: schema, auth, quyền sở hữu, transport, consent, lab isolation. Mock interfaces trước, Windows visibility gate trước active enforcement.
2. US1 enrollment + tray visible; US2 quota/idle/schedule/clock; US3 domain/app rules and reason; US4 policy/commands/offline/requests; US5 reports/privacy/audit.
3. Online policy notification đề xuất dùng WS với fetch ngay; heartbeat 60s là fallback, không cam kết 60s nếu chỉ polling và có độ trễ; ghi nhận offline/pending.
4. Domain reports phân biệt số truy vấn và duration; source schema giữ nguyên. Audit và receipt vận hành tách khỏi ActivityEvent. Không log payload nhạy cảm.
5. Đo tiêu chí bằng lab, lưu receipt từng AC; regression, review privacy và nghiệm thu theo vai trò. Không thêm quyền hoặc cơ chế cưỡng chế ngoài phạm vi tài liệu.

## Complexity Tracking
Chưa có ngoại lệ constitution được phê duyệt. Q1–Q5 mở; nếu có thay đổi phải cập nhật spec, plan, tasks, tests và evidence.

## 7-week delivery (proposal)
| Week | A — Windows agent | B — Server/security | C — Web/tray/QA | Exit gate |
|---|---|---|---|---|
| 1 | VM, OS interfaces | Schema/auth spike | SDD, UX, test design | Q1–Q5 duyệt; lab có đồng ý |
| 2 | Service/tray visibility, IPC | Enrollment, session, RBAC | Enrollment UI, test US1 | US1 demo và safety gate |
| 3 | F1 timing, warnings | Quota/schedule policy | Lịch tuần, test quota | US2 demo native |
| 4 | F2 app/domain rules | Policy integrity, catalog | Giải thích, DNS fixtures | US3 demo, 48/50 và 0/20 |
| 5 | Sync, offline, commands | WS, idempotency, requests | Yêu cầu, điều khiển từ xa | US4 demo |
| 6 | Child report/cache deletion | Reports/audit/retention | Dashboard responsive, privacy | US5 demo |
| 7 | Windows 10/11 regression | Security/regression | Báo cáo, vấn đáp, demo | MUST evidence + converge |

Cả nhóm review chéo. SHOULD/BONUS chỉ khi MUST và an toàn đạt đủ.

## Retention transparency (II.7 approved)
Tính expiry từ ts + 90 ngày; cùng countdown/ngày giờ hết hạn cho parent và child-view; parent chủ động xóa đúng scope. Auto-clean ở server và Agent; Agent offline/startup loại dữ liệu hết hạn, sync không gia hạn. Không đổi schema 7 trường. II.8 chọn Hybrid Deletion Generation; protocol chi tiết và TTL khác chờ Q4. II.10 MVP đã duyệt thống kê số truy vấn DNS; tiêu chí Top 10 chờ Q5.

## DNS reporting (II.10 MVP approved)
Thống kê theo số truy vấn DNS quan sát được, tách khỏi thời lượng sử dụng ứng dụng; không suy diễn thời lượng website, lượt truy cập hoặc số trang xem; giữ schema F3. Tiêu chí Top 10 xác nhận tại Q5.

## Hybrid deletion (II.8 approved)
Hybrid Deletion Generation: mỗi trẻ có generation hiện hành và deleted_through (mốc xóa UTC do Server xác định); không lưu nhiều phiên bản lịch sử, không thêm trường vào ActivityEvent. Server tăng generation và cập nhật mốc xóa không lùi trong giao dịch xóa. Agent nhận trạng thái mới trước upload, loại dữ liệu trước hoặc tại mốc xóa, chỉ chuyển sự kiện mới được xác minh đáng tin cậy sang lô thế hệ hiện hành. Server kiểm tra độc lập generation, cutoff, thời hạn 90 ngày, scope và idempotency. Dùng mốc giờ Server đã xác thực kết hợp monotonic clock và kiểm tra sai lệch; không chuyển sự kiện nếu không chứng minh được nằm hoàn toàn sau mốc xóa (kể cả khoảng thời lượng vắt qua mốc, reboot, mất anchor hoặc clock rollback). Không cam kết giữ mọi dữ liệu mới khi thời gian không đáng tin. Hiển thị ACK từng thiết bị; chỉ xác nhận hoàn tất khi Server và tất cả Agent liên quan đã xác nhận. Không cho backup/retry làm hồi sinh dữ liệu; chi tiết backup, TTL metadata, audit/consent, quota, phạm vi xóa và protocol/clock tolerance chờ Q4. Không lưu nội dung hoạt động trong metadata chống hồi sinh.
Test-first: cutoff inclusive, new reliable events, ambiguous time, concurrent ingest/delete, repeated deletion, idempotency, offline/startup, backup restore gate, per-device ACK. Các trường kỹ thuật phải tối thiểu và được đối chiếu PRIVACY.md.

## Review 2A — approved technical design
II.1: phân loại A (ActivityEvent, tối đa 90 ngày), B (xử lý tức thời: PID, đường dẫn executable chỉ để hash, SHA-256 ứng dụng kiểm tra, trạng thái lock/idle, DNS name đầy đủ chỉ để phân giải/đối chiếu F2; không lưu lịch sử các trường này), C (quản trị: tài khoản, thiết bị, fingerprint digest, policy gồm hash danh sách, audit IP thay đổi luật, metadata đồng bộ/xóa tối thiểu; inventory riêng, TTL chờ Q4). Thu thập tối thiểu ngay tại nguồn, kiểm tra trước lưu cục bộ, upload và ghi server; không dùng bảng phụ để mở rộng theo dõi.

II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo quota hoạt động thiết bị riêng, không cộng thời lượng trùng. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.

II.3: không triển khai đọc nội dung tài liệu/tin nhắn/email, title, full URL, keystroke, screenshot, lịch sử trình duyệt, clipboard, microphone/webcam hoặc giải mã HTTPS để giám sát. Kiểm soát nhiều lớp từ source, privacy boundary, cache, transport, server đến audit; lỗi chỉ log mã lỗi, thời điểm, component và scope tối thiểu; không log nguyên payload, debug/crash dump hoặc backup chứa nội dung bị cấm. Test bằng fixture giả lập và review source/dependencies, DB/cache/log/traffic/backup, không thử trẻ thật.

Windows Session 0 service must not infer interactive foreground/idle from its own session; use approved user-session component and authenticated scoped IPC, without adding new process or privilege. Native lab validation pending. Specific session timing edge cases and timezone/multi-device semantics remain in Q5.
