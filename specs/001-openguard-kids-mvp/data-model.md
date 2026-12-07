# Data Model (logical draft)

Các tên trường dưới đây là đề xuất logic trừ schema ActivityEvent được đề bài quy định. Quyền và thời hạn cuối cùng theo PRIVACY.md và Q4. Không lưu dữ liệu ngoài mục đích được duyệt.

| Entity | Logical attributes | Constraints |
|---|---|---|
| Parent | id, login identifier, password hash, role, lock-until | unique login, no raw passwords |
| Child | id, parent_id, display alias, age band, timezone | thuộc parent; chỉ dùng danh tính giả trong lab |
| Device | device_id, child_id, fingerprint digest, status, last_seen, policy_version | child 1:n; revoked devices rejected |
| Enrollment | pairing code digest, parent_id, expires_at, consumed_at, consent receipt | 8 ký tự, 10 phút, single-use đề xuất |
| Session | session_id digest, parent/child-view identity, expires_at, revoked_at | 12h session, server-side revocation |
| DeviceCredential | device_id, refresh digest, expiry, revoked_at | access 15 phút; không lưu token thô |
| PolicyVersion | policy_id, device/child scope, version, quota, schedule 7x48, rules, safety constraints, integrity marker | version monotonic, scope checked, immutable revision |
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
