# Data Model (logical draft)

Các tên trường dưới đây là đề xuất logic trừ schema ActivityEvent được đề bài quy định. Quyền và thời hạn cuối cùng theo PRIVACY.md và Q4. Không lưu dữ liệu ngoài mục đích được duyệt.

| Entity | Logical attributes | Constraints |
|---|---|---|
| Parent | id, login identifier, password hash, role, lock-until | unique login, no raw passwords |
| Child | id, parent_id, display alias, age band, timezone | thuộc parent; chỉ dùng danh tính giả trong lab |
| Device | device_id, child_id, fingerprint digest, status, last_seen, policy_version | child 1:n; revoked devices rejected |
| Enrollment | pairing code digest, parent_id, expires_at, consumed_at, consent receipt | 8 ký tự, 10 phút, single-use đề xuất |
| Session | session_id digest, parent/child-view identity, expires_at, revoked_at | 12h session, server-side revocation |
| DeviceCredential | device_id, refresh digest, expiry, revoked_at | access 15 phút; refresh rotation, server digest, agent DPAPI; không lưu token thô trên server |
| PolicyVersion | policy_id, device/child scope, version, quota, schedule 7x48, rules, safety constraints, integrity marker | version monotonic, scope checked, immutable revision; Q5 B quota scoped to Child, shared by its devices; physical quota state/protocol pending Q5 |
| ActivityEvent | ts, device_id, child_id, type, subject, duration_sec, policy_id | đúng 7 trường; subject không URL; xem allowlist |
| EventBatchReceipt | device_id, idempotency key/digest, deletion generation, receipt status | transport metadata tách khỏi ActivityEvent; unique per device/key |
| ChildRequest | id, child_id, device_id, request kind, safe subject, status, response, timestamps | structured reason, không tự thu nội dung; scope checked |
| RemoteCommand | command_id, device_id, kind, approved payload, issued/expiry, status/ack | authorization, replay safe, expiration; no arbitrary execution |
| AuditEntry | audit_id, actor, target scope, timestamp, IP, old/new policy values | audit riêng; child-view chỉ thuộc trẻ; không lưu secrets |
| DeletionReceipt | scope identifier, generation, deleted_through, server status, agent ack, timestamps | tối thiểu, không activity; TTL pending Q4 |
| DeletionState | child scope, current generation, deleted_through | một trạng thái hiện hành mỗi trẻ; không lịch sử activity; giữ mốc không lùi, lifecycle Q4 |
| LocalTimeAnchor | authenticated server time, monotonic reference, validity context | metadata cục bộ tối thiểu, không activity; TTL/độ tin cậy Q4 |

## ActivityEvent types (exact list from F3)
`app_start`, `app_stop`, `domain_query`, `blocked_app`, `blocked_domain`, `quota_warning`, `locked`, `unlock_request`, `override_granted`.

Không thêm event type clock rollback vào danh sách này: ghi nhật ký kỹ thuật tối thiểu tách riêng, không nội dung nhạy cảm; review retention Q4. DNS query không tự suy ra duration. Audit/operational metadata không được dùng để mở rộng thu thập hoạt động.

## Lifecycle & integrity
- Enrollment: issued -> consumed / expired; device active -> revoked. Parent ownership xác minh tại query, không tin child_id do client tự gửi.
- Policy: draft -> approved/issued -> acknowledged; từ chối bản không toàn vẹn hoặc không hợp lệ. Bản cache hợp lệ cuối có TTL theo Q2.
- Request: pending -> granted / denied; trẻ xem phản hồi. Command: queued -> applied / rejected / expired; không tự báo thành công khi chưa có ack.
- Batch: pending -> accepted -> acked; gửi lại không tạo hoạt động trùng. Deletion: requested -> server_deleted -> agent_pending -> confirmed; reject direct upload old generation; reconcile locally using trusted cutoff and current generation before upload.
- Retention activity (II.7 approved): tối đa 90 ngày từ ts, tính expiry/countdown để hai vai trò xem, không thêm trường; không gia hạn sync trễ; server/agent tự dọn, kiểm tra offline/startup, loại khỏi báo cáo/upload; parent có quyền yêu cầu xóa đúng scope. Hybrid Deletion Generation đã duyệt tại II.8; chi tiết giao thức/receipt/anchor còn review Q4; audit/consent/tombstone TTL còn chờ duyệt. II.10 MVP đã duyệt thống kê số truy vấn DNS, không suy diễn duration/lượt truy cập/số trang xem; tiêu chí Top 10 chờ Q5. Không thêm trường dữ liệu.

## Hybrid deletion invariants
Hybrid Deletion Generation: mỗi trẻ có generation hiện hành và deleted_through (mốc xóa UTC do Server xác định); không lưu nhiều phiên bản lịch sử, không thêm trường vào ActivityEvent. Server tăng generation và cập nhật mốc xóa không lùi trong giao dịch xóa. Agent nhận trạng thái mới trước upload, loại dữ liệu trước hoặc tại mốc xóa, chỉ chuyển sự kiện mới được xác minh đáng tin cậy sang lô thế hệ hiện hành. Server kiểm tra độc lập generation, cutoff, thời hạn 90 ngày, scope và idempotency. Dùng mốc giờ Server đã xác thực kết hợp monotonic clock và kiểm tra sai lệch; không chuyển sự kiện nếu không chứng minh được nằm hoàn toàn sau mốc xóa (kể cả khoảng thời lượng vắt qua mốc, reboot, mất anchor hoặc clock rollback). Không cam kết giữ mọi dữ liệu mới khi thời gian không đáng tin. Hiển thị ACK từng thiết bị; chỉ xác nhận hoàn tất khi Server và tất cả Agent liên quan đã xác nhận. Không cho backup/retry làm hồi sinh dữ liệu; chi tiết backup, TTL metadata, audit/consent, quota, phạm vi xóa và protocol/clock tolerance chờ Q4. Không lưu nội dung hoạt động trong metadata chống hồi sinh.

## Review 2A — approved ActivityEvent schema
II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo quota hoạt động thiết bị riêng, không cộng thời lượng trùng. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.

| Key | Logical type |
|---|---|
| ts | UTC datetime |
| device_id | string/UUID |
| child_id | string/UUID |
| type | enum 9 F3 values |
| subject | string or null (event-specific) |
| duration_sec | nonnegative integer or null (only actual app_stop usage) |
| policy_id | string/UUID |

All seven keys required even if nullable. app_start/app_stop/blocked_app require app name; domain_query/blocked_domain require normalized domain; quota_warning/locked/unlock_request subject null; override_granted app/domain/null. All duration null except app_stop. Validate scope; no paths/URLs; exact wire/DB constraints implemented and tested later.

## Review 2C — security and report semantics
II.5.1–II.5.9: chọn Argon2id với salt riêng, mật khẩu tối thiểu 10 ký tự, khóa tài khoản 15 phút sau 5 lần sai và rate limit theo IP. Session 12h, cookie HttpOnly/Secure/SameSite=Lax, logout thu hồi phía server, CSRF cho thao tác ghi bằng session. Agent credential độc lập, access 15 phút gắn device_id, thu hồi thiết bị và Refresh Token Rotation: token cũ không dùng lại sau rotation; Server lưu digest/hash, Agent bảo vệ refresh credential bằng DPAPI. TLS 1.2+ với xác minh chứng chỉ và certificate pinning, không fallback không an toàn. AES-256-GCM cho trường nhạy cảm, nonce không lặp với cùng khóa, thư viện chuẩn; khóa Server từ môi trường và khóa Agent bảo vệ DPAPI theo danh tính Service kết hợp ACL, hai khóa độc lập, không hardcode. Không lưu password/token/key thô trong DB server hoặc log/source. Mã hóa subject ứng dụng/miền, định danh cá nhân nhạy cảm, yêu cầu/phản hồi, trường audit nhạy cảm gồm IP; các ID/thời điểm dùng truy vấn vẫn cần bảo vệ ACL/quyền truy cập và mã hóa ổ đĩa nếu có. Giải mã/tổng hợp trong bộ nhớ sau khi kiểm tra scope, không tạo lịch sử plaintext. RBAC parent/child-view/admin + ownership tại tầng truy vấn (IDOR), thiết bị chỉ scope đã ghép; parent quản lý con mình; child-view chỉ xem dữ liệu/chính sách/audit của mình và gửi yêu cầu; admin ứng dụng quản trị theo nhiệm vụ, mặc định không xem lịch sử hoạt động, sửa luật hay xóa dữ liệu. Windows Standard User không được ghi cấu hình/cache ProgramData, SYSTEM/Administrators được ghi, giữ quyền gỡ bình thường. TOTP vẫn BONUS. Không tuyên bố chống được OS Administrator hoặc Server đã bị xâm phạm. Chi tiết key lifecycle, pin rotation, refresh TTL/rotation recovery, xác thực child-view và danh mục field mã hóa chính xác chờ Q4/Plan và II.9.

II.6.1–II.6.6: Shared Report Engine/hợp đồng báo cáo chung cho parent và child-view đúng scope, cùng dữ liệu đã đồng bộ, kỳ báo cáo và múi giờ; khác cách trình bày và quyền thao tác. Child UI thân thiện, xem ngày/tuần, top 10 ứng dụng, top 10 miền theo số truy vấn DNS (II.10, tiêu chí Q5), số lần/lý do chặn, yêu cầu/phản hồi, chính sách và audit gồm actor, ts, IP nguồn thay đổi luật, giá trị cũ/mới. Không thu thập thêm dữ liệu. Khi offline hiển thị rõ last sync và tách dữ liệu cục bộ chưa đồng bộ khỏi snapshot đồng bộ gần nhất; không hứa bằng nhau tức thời; so sánh parity trên cùng dữ liệu hợp lệ đã đồng bộ, hội tụ sau sync thành công. Áp dụng retention II.7 và Hybrid Deletion II.8 trước khi hiển thị/đồng bộ; invalidate/recompute aggregate/cache để không hồi sinh dữ liệu; không giữ plaintext history phục vụ báo cáo. Chi tiết cache, offline scope/xác thực và timezone/multi-device/Top 10 chờ Q4/Q5/Plan.

Logical ActivityEvent keeps exactly seven fields; ciphertext/nonce/tag/key reference are storage representation, not new activity fields. Reports are derived views, not a second activity history. Physical layout, rotation/recovery metadata and retention require inventory II.9/Q4 review; no new retention period approved.

## II-2B — storage scope
SQLite persistent volume is primary storage. No Cloud Backup/Restore model/entity/endpoint or scheduled backup in MVP. Operator-controlled copies, if any, must respect approved retention/deletion and independent current deletion state; Q4/II.9/Plan details remain open. No extra ActivityEvent fields or provider telemetry history.

## II-2D.1 — approved logical Server scope
Review 2D.1 A–J được Owner duyệt về thiết kế inventory Server: (A) giữ 14 thực thể logic Railway/Local-LAN, chưa chốt số bảng vật lý; (B) giữ đúng 7 field/9 type ActivityEvent; (C) đặc tả metadata kỹ thuật tối thiểu có mục đích; (D) kiểm kê từng thuộc tính lồng nhau (policy/consent/receipt); (E) AES-256-GCM cho field nhạy cảm, Argon2id/digest đúng mục đích, RBAC/ownership, không plaintext secret; (F) không tạo lịch sử heartbeat hoặc báo cáo trùng lặp; (G) kiểm soát xóa SQLite, WAL/SHM và dữ liệu phục hồi; (H) Privacy Inventory Quality Gate đối chiếu model, migration, schema, API và PRIVACY.md, fail khi thiếu mục đích/retention/quyền hoặc field chưa duyệt; (I) không phát triển Cloud Backup/Restore, người triển khai chịu trách nhiệm bản sao; (J) không chốt retention mới, Q4 OPEN. Inventory theo vị trí lưu/xử lý, luồng dữ liệu, quyền, bảo vệ và cơ chế xóa. Các tên field vật lý, candidate metadata, lựa chọn SQLAlchemy Core/rowid, pragma secure_delete/checkpoint/VACUUM, TTL và cấu trúc lồng nhau chi tiết vẫn cần Plan/Q4 review, không tự coi đã duyệt triển khai. Không cam kết xóa vật lý tuyệt đối khỏi hạ tầng/snapshot.

Q5 — Owner chọn phương án B: quota chung theo trẻ (một hạn mức ngày thường/cuối tuần cho một Child, chia sẻ giữa tất cả Device đã ghép của Child), thay thế đề xuất quota riêng mỗi thiết bị cho MVP. Đề bài F4 yêu cầu 1 phụ huynh:n trẻ:m thiết bị, F1 hạn mức theo ngày; không quy định phương thức gộp quota, nên đây là quyết định sản phẩm của Owner, không phải yêu cầu nguyên văn giảng viên. Không cấp lại toàn bộ quota chỉ vì đổi máy; không để mỗi thiết bị mặc định có một quota độc lập. Server quản lý phạm vi quota theo child, Agent báo trạng thái sử dụng đúng device; không lưu lịch sử heartbeat hoặc thêm trường ActivityEvent. Chưa chọn cách tính khi dùng đồng thời (tổng device-seconds hay hợp khoảng thời gian), phân bổ/lease/reservation, chống tranh chấp và double debit, quota còn lại khi offline hoặc reconnect, clock rollback/restart, thay đổi policy/cộng giờ, reset theo múi giờ, tương tác xóa hoạt động với quota đang dùng, phạm vi lệnh khóa và ngoại lệ NT6. Q5 vẫn OPEN cho thiết kế kỹ thuật/tiêu chí nghiệm thu và cách tính report nhiều máy/Top 10; Q1/Q2/Q4 liên quan vẫn OPEN. Không cam kết quota chính xác trong offline nhiều thiết bị cho tới khi chốt và kiểm thử giao thức. Không thay đổi 7 trường hoạt động.

II.9 vẫn PARTIAL REVIEW — chỉ 2D.1 A–J được duyệt; 2D.2 Windows Agent, 2D.3 Transient/Transport, 2D.4 Infrastructure Provider chưa review/duyệt. Không phê duyệt toàn bộ II.9, Nguyên tắc II, III–V, Constitution/Spec/Plan. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab được phép. Không chạy implementation, CI, deploy, test hoặc speckit-analyze.

14 existing logical Server entities retained; LocalTimeAnchor remains Agent-only. Field-by-field reviewed inventory and candidate metadata in PRIVACY.md, II-2D.1. No new physical column is authorized by inventory alone.
