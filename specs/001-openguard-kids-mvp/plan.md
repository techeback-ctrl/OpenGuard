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
| NT2/minimization | II.7 retention/hiển thị expiry đã duyệt; II.1–II.3 approved (strict schema, minimization, source privacy); PRIVACY.md II.9 partial: 2D.1–2D.2 A–J approved; 2D.3–2D.4 pending; II.10 thống kê DNS cho MVP đã duyệt, tiêu chí Top 10 chờ Q5; II.8 Hybrid đã duyệt, chi tiết Q4 còn mở; II.5/II.6 approved (security, shared reporting); II.4 Owner approved có điều kiện xác nhận giảng viên; II.9 chưa duyệt |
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

II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo usage cục bộ theo thiết bị để phục vụ quota chung theo trẻ (Q5 B), không đếm trùng sự kiện; cách gộp đồng thời Q5 OPEN. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.

II.3: không triển khai đọc nội dung tài liệu/tin nhắn/email, title, full URL, keystroke, screenshot, lịch sử trình duyệt, clipboard, microphone/webcam hoặc giải mã HTTPS để giám sát. Kiểm soát nhiều lớp từ source, privacy boundary, cache, transport, server đến audit; lỗi chỉ log mã lỗi, thời điểm, component và scope tối thiểu; không log nguyên payload, debug/crash dump hoặc backup chứa nội dung bị cấm. Test bằng fixture giả lập và review source/dependencies, DB/cache/log/traffic/backup, không thử trẻ thật.

Windows Session 0 service must not infer interactive foreground/idle from its own session; use approved user-session component and authenticated scoped IPC, without adding new process or privilege. Native lab validation pending. Specific session timing edge cases and timezone/multi-device semantics remain in Q5.

## Review 2C — approved design
II.5.1–II.5.9: chọn Argon2id với salt riêng, mật khẩu tối thiểu 10 ký tự, khóa tài khoản 15 phút sau 5 lần sai và rate limit theo IP. Session 12h, cookie HttpOnly/Secure/SameSite=Lax, logout thu hồi phía server, CSRF cho thao tác ghi bằng session. Agent credential độc lập, access 15 phút gắn device_id, thu hồi thiết bị và Refresh Token Rotation: token cũ không dùng lại sau rotation; Server lưu digest/hash, Agent bảo vệ refresh credential bằng DPAPI. TLS 1.2+ với xác minh chứng chỉ và certificate pinning, không fallback không an toàn. AES-256-GCM cho trường nhạy cảm, nonce không lặp với cùng khóa, thư viện chuẩn; khóa Server từ môi trường và khóa Agent bảo vệ DPAPI theo danh tính Service kết hợp ACL, hai khóa độc lập, không hardcode. Không lưu password/token/key thô trong DB server hoặc log/source. Mã hóa subject ứng dụng/miền, định danh cá nhân nhạy cảm, yêu cầu/phản hồi, trường audit nhạy cảm gồm IP; các ID/thời điểm dùng truy vấn vẫn cần bảo vệ ACL/quyền truy cập và mã hóa ổ đĩa nếu có. Giải mã/tổng hợp trong bộ nhớ sau khi kiểm tra scope, không tạo lịch sử plaintext. RBAC parent/child-view/admin + ownership tại tầng truy vấn (IDOR), thiết bị chỉ scope đã ghép; parent quản lý con mình; child-view chỉ xem dữ liệu/chính sách/audit của mình và gửi yêu cầu; admin ứng dụng quản trị theo nhiệm vụ, mặc định không xem lịch sử hoạt động, sửa luật hay xóa dữ liệu. Windows Standard User không được ghi cấu hình/cache ProgramData, SYSTEM/Administrators được ghi, giữ quyền gỡ bình thường. TOTP vẫn BONUS. Không tuyên bố chống được OS Administrator hoặc Server đã bị xâm phạm. Chi tiết key lifecycle, pin rotation, refresh TTL/rotation recovery, xác thực child-view và danh mục field mã hóa chính xác chờ Q4/Plan và II.9.

II.6.1–II.6.6: Shared Report Engine/hợp đồng báo cáo chung cho parent và child-view đúng scope, cùng dữ liệu đã đồng bộ, kỳ báo cáo và múi giờ; khác cách trình bày và quyền thao tác. Child UI thân thiện, xem ngày/tuần, top 10 ứng dụng, top 10 miền theo số truy vấn DNS (II.10, tiêu chí Q5), số lần/lý do chặn, yêu cầu/phản hồi, chính sách và audit gồm actor, ts, IP nguồn thay đổi luật, giá trị cũ/mới. Không thu thập thêm dữ liệu. Khi offline hiển thị rõ last sync và tách dữ liệu cục bộ chưa đồng bộ khỏi snapshot đồng bộ gần nhất; không hứa bằng nhau tức thời; so sánh parity trên cùng dữ liệu hợp lệ đã đồng bộ, hội tụ sau sync thành công. Áp dụng retention II.7 và Hybrid Deletion II.8 trước khi hiển thị/đồng bộ; invalidate/recompute aggregate/cache để không hồi sinh dữ liệu; không giữ plaintext history phục vụ báo cáo. Chi tiết cache, offline scope/xác thực và timezone/multi-device/Top 10 chờ Q4/Q5/Plan.

Test-first: 30 cases 2C in spec/traceability. No new process or technology platform; shared/reporting.py is proposed shared module. Benchmarks, key/credential lifecycle and offline cache reconciliation remain to validate. Preserve existing consent, visibility, safety and Q1–Q5 gates.

## Deployment environment — Owner selection (2026-12-07)
Owner chốt Railway làm Cloud Lab cho OGK-Server (FastAPI/Uvicorn, Python 3.11+, SQLite + WAL + SQLAlchemy, persistent volume). Giữ khả năng chạy Local/LAN bằng cùng source, chỉ khác cấu hình môi trường, để phát triển và nghiệm thu theo đề bài. Railway là PaaS, không phải VPS truyền thống; cần xác nhận giảng viên chấp nhận PaaS thay VPS lab và ranh giới xử lý dữ liệu bên ngoài. Chỉ dữ liệu giả lập trong lab có đồng ý; không deploy production. Phương án kỹ thuật dự kiến: 1 service/replica, volume /data cho SQLite/WAL/SHM, không public DB; xác minh persistence, concurrency, HTTPS/WSS, TLS >=1.2, pinning trên Agent và rotation, heartbeat 60s, policy <=60s, command <5s, reconnect, retention/Hybrid Deletion và backup/restore. Chi tiết cấu hình, chi phí/gói, vùng, domain, provider logs/access, DNS upstream, vòng đời pin và backup chưa được chốt; Q1–Q5 vẫn OPEN. Quyết định chỉ lựa chọn hạ tầng Cloud Lab, không phê duyệt II.4 hoặc II.9, không phê duyệt toàn bộ Constitution/Plan; không tạo project, deploy, CI hoặc chạy test.

## II-2B — deployment and third-party data (current decision, supersedes earlier discussion)
II.4.1–II.4.10: giữ nguyên Danh mục cấm của đề bài (không gửi dữ liệu tới dịch vụ bên thứ ba). Owner duyệt cách diễn giải có điều kiện: phân biệt hạ tầng kỹ thuật cần thiết cho OGK với tổ chức khai thác dữ liệu cho mục đích riêng. Railway Cloud Lab chạy OGK-Server (FastAPI/Uvicorn, Python 3.11+, SQLite WAL + SQLAlchemy trên Persistent Volume); giữ Local/LAN cùng source. DNS Resolver chỉ phục vụ phân giải tên miền được phép qua DNS proxy cục bộ; xử lý chặn trước khi forward, không đính kèm child_id, device_id, fingerprint, lịch sử hoặc credential; không fallback sang upstream ngoài cấu hình. Chỉ truyền dữ liệu tối thiểu cần thiết, dùng đúng mục đích đã xác nhận; không bán/chia sẻ dữ liệu, quảng cáo, analytics hành vi hoặc AI training bên ngoài. GitHub/CI/dependency tooling chỉ source, tài liệu, fixture giả lập và dữ liệu build cần thiết; không gửi lịch sử trẻ/secret. Tài nguyên tĩnh bên ngoài nếu cần phải được kiểm soát, không tracking; ưu tiên đóng gói cục bộ. Kiểm kê provider/luồng dữ liệu, mục đích, quyền, log, retention tại PRIVACY.md (II.9 chưa duyệt). AES-256-GCM, TLS 1.2+, certificate pinning, RBAC, 90 ngày và Hybrid Deletion giữ nguyên. Kiểm soát egress do OGK thực hiện theo allowlist, không mở rộng giám sát toàn máy hoặc ảnh hưởng NT6. Xác minh bằng test và review source, dependency, provider config và lưu lượng lab.

Điều chỉnh Owner về Cloud Backup: KHÔNG tích hợp tính năng Cloud Backup/Restore vào MVP, không có UI/API/lịch tự động sao lưu cloud hoặc tác vụ OGK gọi backup provider. Người triển khai chịu trách nhiệm cấu hình hạ tầng, kiểm tra backup/snapshot tự động của Railway hoặc bản sao do mình tạo, chính sách lưu/xóa, kiểm soát truy cập và phục hồi an toàn. Persistent Volume là lưu trữ chính, không phải tính năng backup. Không tự bật hoặc cấu hình backup chứa activity trong phạm vi OGK. Không miễn trừ II.7/II.8: nếu bản sao/snapshot tồn tại ngoài ứng dụng, không đưa database phục hồi vào hoạt động khi chưa xác minh retention, cutoff/generation hiện hành từ nguồn đáng tin không bị rollback cùng snapshot và không hồi sinh dữ liệu; khi không chứng minh được thì không phục hồi dữ liệu hoạt động cũ. Dùng fixture stale snapshot trong lab để kiểm chứng quy trình/gate, không xây Cloud Backup/Restore. Chi tiết trách nhiệm triển khai, snapshot mặc định/provider, TTL và restore fence vẫn OPEN tại Q4/II.9/Plan; chưa xác minh cấu hình Railway thực tế.

Owner duyệt II.4 có điều kiện xác nhận phạm vi hạ tầng với giảng viên (PaaS thay VPS lab và dữ liệu tối thiểu qua provider/DNS). Không coi Railway/DNS không phải bên thứ ba theo nghĩa tổ chức; không tuyên bố đã được giảng viên chấp nhận. Trước xác nhận, dùng Local/LAN/fixture an toàn cho phần nghiệm thu cần thiết; không tự mở rộng phạm vi xử lý ngoài lab. Chỉ dữ liệu giả lập và môi trường có đồng ý. Provider DNS, pin rotation/TLS termination, gói/vùng/domain, provider log và cấu hình triển khai chưa chốt. Q1–Q5 OPEN. II.9, III–V và toàn bộ Constitution/Plan chưa duyệt; không triển khai/CI/deploy.

Cloud Lab selected: single service + persistent /data SQLite/WAL/SHM; validate actual provider config and latency; no backup service, UI/API or scheduled cloud backup task. Earlier references to backup/restore are conditional operator controls or synthetic test fixtures only.

## II-2D.1 — Server inventory review and shared child quota
Review 2D.1 A–J được Owner duyệt về thiết kế inventory Server: (A) giữ 14 thực thể logic Railway/Local-LAN, chưa chốt số bảng vật lý; (B) giữ đúng 7 field/9 type ActivityEvent; (C) đặc tả metadata kỹ thuật tối thiểu có mục đích; (D) kiểm kê từng thuộc tính lồng nhau (policy/consent/receipt); (E) AES-256-GCM cho field nhạy cảm, Argon2id/digest đúng mục đích, RBAC/ownership, không plaintext secret; (F) không tạo lịch sử heartbeat hoặc báo cáo trùng lặp; (G) kiểm soát xóa SQLite, WAL/SHM và dữ liệu phục hồi; (H) Privacy Inventory Quality Gate đối chiếu model, migration, schema, API và PRIVACY.md, fail khi thiếu mục đích/retention/quyền hoặc field chưa duyệt; (I) không phát triển Cloud Backup/Restore, người triển khai chịu trách nhiệm bản sao; (J) không chốt retention mới, Q4 OPEN. Inventory theo vị trí lưu/xử lý, luồng dữ liệu, quyền, bảo vệ và cơ chế xóa. Các tên field vật lý, candidate metadata, lựa chọn SQLAlchemy Core/rowid, pragma secure_delete/checkpoint/VACUUM, TTL và cấu trúc lồng nhau chi tiết vẫn cần Plan/Q4 review, không tự coi đã duyệt triển khai. Không cam kết xóa vật lý tuyệt đối khỏi hạ tầng/snapshot.

Q5 — Owner chọn phương án B: quota chung theo trẻ (một hạn mức ngày thường/cuối tuần cho một Child, chia sẻ giữa tất cả Device đã ghép của Child), thay thế đề xuất quota riêng mỗi thiết bị cho MVP. Đề bài F4 yêu cầu 1 phụ huynh:n trẻ:m thiết bị, F1 hạn mức theo ngày; không quy định phương thức gộp quota, nên đây là quyết định sản phẩm của Owner, không phải yêu cầu nguyên văn giảng viên. Không cấp lại toàn bộ quota chỉ vì đổi máy; không để mỗi thiết bị mặc định có một quota độc lập. Server quản lý phạm vi quota theo child, Agent báo trạng thái sử dụng đúng device; không lưu lịch sử heartbeat hoặc thêm trường ActivityEvent. Chưa chọn cách tính khi dùng đồng thời (tổng device-seconds hay hợp khoảng thời gian), phân bổ/lease/reservation, chống tranh chấp và double debit, quota còn lại khi offline hoặc reconnect, clock rollback/restart, thay đổi policy/cộng giờ, reset theo múi giờ, tương tác xóa hoạt động với quota đang dùng, phạm vi lệnh khóa và ngoại lệ NT6. Q5 vẫn OPEN cho thiết kế kỹ thuật/tiêu chí nghiệm thu và cách tính report nhiều máy/Top 10; Q1/Q2/Q4 liên quan vẫn OPEN. Không cam kết quota chính xác trong offline nhiều thiết bị cho tới khi chốt và kiểm thử giao thức. Không thay đổi 7 trường hoạt động.

II.9 vẫn PARTIAL REVIEW — chỉ 2D.1 A–J được duyệt; 2D.2 Windows Agent, 2D.3 Transient/Transport, 2D.4 Infrastructure Provider chưa review/duyệt. Không phê duyệt toàn bộ II.9, Nguyên tắc II, III–V, Constitution/Spec/Plan. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab được phép. Không chạy implementation, CI, deploy, test hoặc speckit-analyze.

Quota is an aggregate budget scoped to child, not an additional ActivityEvent field. Evaluate server authoritative current state, concurrent reservations/settlement or alternatives, safe offline limits and expiry, idempotency and policy versioning in Q5; no selection yet. Current quota state vs activity deletion requires Q4. No new TTL, tables or API contract frozen.

## II-2D.2 — Agent inventory and offline cached remaining quota
Review 2D.2 A–J được Owner duyệt ở mức thiết kế inventory Agent: (A) Core Service LocalSystem quản lý SQLite trong ProgramData, Status UI/Child Dashboard Standard User nhận dữ liệu qua IPC xác thực và đúng scope, ACL hạn chế đọc/ghi DB/WAL/SHM/secret; giữ I-01, gỡ bình thường; (B) 12 nhóm logic L01–L12, chỉ lưu field/bảng thực sự cần, không chốt số bảng vật lý; (C) device binding tối thiểu, chỉ phiên Windows được phép, cache chính sách hợp lệ gần nhất, xác minh scope/version/integrity, không sao chép toàn bộ history Server; (D) đúng 7 field/9 type ActivityEvent, outbox metadata riêng, tham chiếu ổn định, tránh sao chép payload, retry idempotent; (E) AES-256-GCM cho field nhạy cảm, khóa Agent độc lập với Server, DPAPI theo danh tính Service kết hợp ACL, access token RAM, refresh credential được bảo vệ, IPC đúng phạm vi; (F) quota chung theo trẻ với ngoại lệ offline được chọn bên dưới, thuật toán Q5 OPEN; (G) 90 ngày từ ts, Hybrid Deletion local, đối soát trước upload, transaction xóa/outbox/cache, ACK sau commit, kiểm tra SQLite/WAL/SHM, không cam kết xóa vật lý tuyệt đối; (H) báo cáo offline tối thiểu, phân biệt snapshot đồng bộ và local pending, ưu tiên RAM, report_cache chỉ nếu cần qua restart; (I) không thu/lưu nội dung cấm, không lịch sử heartbeat/quota chi tiết, không Cloud Backup/Restore hoặc replica đầy đủ database Railway; (J) Privacy Inventory Quality Gate kiểm kê field/tệp/config/secret/metadata/schema, 30 case 2D.2, retention mới Q4 OPEN. Tên bảng, đường dẫn, trường ứng viên, Windows user binding cụ thể, IPC, stable event_ref, local journal mode/secure_delete/checkpoint/VACUUM, cấu trúc lồng nhau, khóa/credential lifecycle và TTL còn phải đặc tả và nghiệm thu, không mặc nhiên phê duyệt schema vật lý. Không tuyên bố ngăn OS Administrator hoặc xóa mọi dấu vết SSD/pagefile/snapshot.

Q5 B — OFFLINE CACHED REMAINING QUOTA (Owner selected 2026-12-07, 2D.2): online vẫn quota chung theo Child, không cấp một hạn mức ngày độc lập cho mỗi Device. Khi device offline, cho phép dùng tối đa thời gian quota còn lại hợp lệ đã lưu từ lần xác nhận Server gần nhất cho kỳ quota tương ứng; trừ phần đã dùng cục bộ chưa được tính trong snapshot, không cộng lại cùng phần ngân sách do restart/reconnect lỗi/chuyển offline nhiều lần hoặc clock rollback. Đây là giới hạn sử dụng cục bộ dựa trên snapshot, không phải phần quota được Server giữ chỗ độc quyền. Owner CHẤP NHẬN tổng thời gian nhiều máy offline có thể vượt quota chung do cùng snapshot hoặc snapshot khác thời điểm; không yêu cầu reservation/lease chỉ để ngăn overrun trong trạng thái offline. Ví dụ minh họa: 90 phút/ngày, Server đã xác nhận dùng 70, hai máy cùng lưu còn 20; mỗi máy có thể dùng tối đa 20 offline, nếu sử dụng lần lượt thì tổng 110 phút, vượt 20. Phải hiển thị offline/last sync và không coi snapshot là số dư chung live. Khi kết nối lại phải xác thực Server, đối soát quota và dữ liệu hợp lệ, phản ánh thời gian thực đã dùng theo semantics Q5, không ghi trùng hoặc tự cấp lại quota; không âm thầm bỏ thời gian vượt để làm đẹp số liệu. Không tự chốt xử lý phần vượt, khấu trừ sang ngày sau, cách khóa/cảnh báo khi hết quota, reset qua ngày, trường hợp không có snapshot hợp lệ, đồng thời device-seconds vs union, đồng bộ/đối soát/atomicity, thay đổi luật/cộng giờ hay tương tác xóa lịch sử. Các mục này Q5/Q1/Q2/Q4 OPEN. Ngoại lệ offline không nới lỏng policy expiry Q2, NT6, I-01, TTL 90 ngày, Hybrid Deletion hoặc quyền scope. Không thêm trường ActivityEvent. Đây là lựa chọn sản phẩm của Owner, không phải yêu cầu nguyên văn đề bài; xác nhận với giảng viên nếu ảnh hưởng nghiệm thu.

CURRENT STATUS: II.9 PARTIAL — 2D.1 và 2D.2 A–J đã được Owner duyệt; 2D.3 Transient/Transport và 2D.4 Infrastructure Provider còn pending. Không phê duyệt toàn bộ II.9, Nguyên tắc II, III–V, Constitution/Spec/Plan. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab được phép. Không thực hiện implementation, CI, deploy, test hoặc speckit-analyze.

Design direction: core-owned SQLite/DPAPI/config, current policy + minimal activity/outbox/state; no full server replica. Review local stable event reference with 7-field constraint, crash-consistent outbox and ACK, data inventory, Windows binding and ACL. Offline reservation is not required solely to cap aggregate overrun; no quota algorithm frozen. See PRIVACY.md L01–L12.
