# Interface contracts (design draft)

Đề bài quy định các nhóm endpoint `/auth`, `/enroll`, `/policy`, `/events`, `/commands`, `/reports`, `/audit` và heartbeat/WebSocket. Các đường dẫn chi tiết dưới đây là đề xuất để review, không phải API đang chạy. Tất cả thao tác truy cập dữ liệu phải kiểm tra scope; state-changing session requests phải có CSRF; thiết bị dùng credential riêng.

| Method / route | Actor | Input / output semantic | Errors / acceptance |
|---|---|---|---|
| POST /auth/login | parent | login -> server session | 401/429, khóa tạm, cookie flags |
| POST /auth/logout | parent/child-view | CSRF -> revoke session | phiên cũ không dùng lại |
| POST /enroll/code | parent | selected child -> short-lived code + consent context | invalid scope denied |
| POST /enroll | lab device | code + device fingerprint -> device_id and tokens | expired/used denied |
| POST /auth/device/refresh | device | refresh credential -> new access | revoked/wrong device denied |
| POST /heartbeat | device | state, used quota, policy_version -> latest version, waiting command summaries | auth, scope; offline pending |
| GET /policy | device | identity -> verified versioned policy | mismatch/replay rejected by agent |
| PUT /policy/{device_id} | parent | revision-bound policy -> new version | 403/409; audit transaction |
| WS /commands | device | scoped command messages + ACKs, version notifications | no arbitrary commands; authenticated; replay/expiry |
| POST /commands | parent | lock/unlock/add15 (fixed allowlist) -> command_id/status | Q1 safety gate; under 5s online measured |
| POST /events | device | strict 7-field activity events + batch idempotency envelope | 400/409/429; dedup, current generation and trusted cutoff |
| POST /requests | child-view/device | structured request type and safe subject -> request ID | scoped; no raw free-text collection by default |
| GET /requests | parent/child-view | page, own scope -> pending and decided items | 403 on cross-scope |
| POST /requests/{id}/decision | parent | granted/denied + response -> status | no duplicate grant |
| GET /reports | parent/child-view | own child and range -> same aggregates | authorization, pagination |
| GET /audit | parent/child-view | scoped policy revisions -> old/new, actor, IP, ts | no credentials; IDOR denied |
| POST /children/{id}/delete-data | parent | explicit confirmation -> receipt | server deletion + pending offline ack |
| GET /deletions/{id} | parent | status -> pending/confirmed | no false completion |

## Cross-cutting
- HTTPS TLS1.2+; lab certificate validation/pinning; no insecure fallback. Token/session expiration as F5. Error bodies omit secrets and activity outside scope.
- No general remote shell or arbitrary process command. Only enumerated policy functions in authorized lab.
- No endpoint to capture content, keystrokes, screenshots or messages. Events cannot contain full URLs or titles. Local IPC is scoped to approved UI/service messages; threat model/review before enabling active restriction.
- Stable idempotency envelope is transport metadata, not additional ActivityEvent fields. Exact JSON schema and OpenAPI generated/validated during implementation; not claimed complete here.

## Local IPC boundary — I-01
Status UI và Child Dashboard là hai client Standard User trong phiên người dùng; Core Service LocalSystem. IPC cục bộ có xác thực/phân quyền, chỉ cung cấp trạng thái, quota, lý do, báo cáo/nhật ký đúng scope và yêu cầu có cấu trúc; không lệnh tùy ý/nâng quyền. Khi không thể hiển thị, không tiếp tục thu thập hoặc hạn chế. Trạng thái vận hành dùng heartbeat hiện có; không bổ sung ActivityEvent fields/types ngoài F3. Chi tiết schema IPC chờ thiết kế/kiểm thử lab.

## Hybrid deletion contract (II.8 approved; detailed protocol Q4 OPEN)
Hybrid Deletion Generation: mỗi trẻ có generation hiện hành và deleted_through (mốc xóa UTC do Server xác định); không lưu nhiều phiên bản lịch sử, không thêm trường vào ActivityEvent. Server tăng generation và cập nhật mốc xóa không lùi trong giao dịch xóa. Agent nhận trạng thái mới trước upload, loại dữ liệu trước hoặc tại mốc xóa, chỉ chuyển sự kiện mới được xác minh đáng tin cậy sang lô thế hệ hiện hành. Server kiểm tra độc lập generation, cutoff, thời hạn 90 ngày, scope và idempotency. Dùng mốc giờ Server đã xác thực kết hợp monotonic clock và kiểm tra sai lệch; không chuyển sự kiện nếu không chứng minh được nằm hoàn toàn sau mốc xóa (kể cả khoảng thời lượng vắt qua mốc, reboot, mất anchor hoặc clock rollback). Không cam kết giữ mọi dữ liệu mới khi thời gian không đáng tin. Hiển thị ACK từng thiết bị; chỉ xác nhận hoàn tất khi Server và tất cả Agent liên quan đã xác nhận. Không cho backup/retry làm hồi sinh dữ liệu; chi tiết backup, TTL metadata, audit/consent, quota, phạm vi xóa và protocol/clock tolerance chờ Q4. Không lưu nội dung hoạt động trong metadata chống hồi sinh.
Reconciliation metadata thuộc envelope/state, không thêm trường ActivityEvent; không tin timestamp do client tự khai nếu thiếu căn cứ. ACK chỉ sau local commit; server kiểm tra độc lập và giao dịch nguyên tử với ingest; schema chi tiết, anchor trust/uncertainty và restore fence chờ Q4.

## ActivityEvent privacy contract (II-2A approved)
II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo quota hoạt động thiết bị riêng, không cộng thời lượng trùng. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.
II.3: không triển khai đọc nội dung tài liệu/tin nhắn/email, title, full URL, keystroke, screenshot, lịch sử trình duyệt, clipboard, microphone/webcam hoặc giải mã HTTPS để giám sát. Kiểm soát nhiều lớp từ source, privacy boundary, cache, transport, server đến audit; lỗi chỉ log mã lỗi, thời điểm, component và scope tối thiểu; không log nguyên payload, debug/crash dump hoặc backup chứa nội dung bị cấm. Test bằng fixture giả lập và review source/dependencies, DB/cache/log/traffic/backup, không thử trẻ thật.
Reject invalid body with sanitized errors; no raw input echo or payload in logs. Same event-specific validation before local persist, upload and server insert; exact API schema remains to implement.
