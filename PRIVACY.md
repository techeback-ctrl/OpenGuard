# Privacy inventory — draft, not yet implemented

Chỉ dữ liệu giả lập trong môi trường lab có đồng ý. Không truyền dữ liệu hoạt động đến dịch vụ bên thứ ba, không thu nội dung, URL đầy đủ, tiêu đề cửa sổ, phím gõ hoặc ảnh màn hình. Mọi thời hạn ngoài 90 ngày của hoạt động phải được nhóm duyệt trước implementation. Bảng dưới đây là inventory logic, không phải cam kết tuân thủ pháp lý hoặc bằng chứng xóa đã chạy.

| Field | Purpose | Retention | Who can view |
|---|---|---|---|
| ActivityEvent.ts | thời điểm hoạt động/tổng hợp | 90 ngày | parent và child-view thuộc trẻ |
| ActivityEvent.device_id | phân biệt thiết bị | 90 ngày | cùng scope |
| ActivityEvent.child_id | liên kết báo cáo đúng trẻ | 90 ngày | cùng scope |
| ActivityEvent.type | phân loại sự kiện được phép | 90 ngày | cùng scope |
| ActivityEvent.subject | tên ứng dụng/miền cấp hai, không URL | 90 ngày | cùng scope |
| ActivityEvent.duration_sec | thời lượng sử dụng nếu có | 90 ngày | cùng scope |
| ActivityEvent.policy_id | giải thích luật áp dụng | 90 ngày | cùng scope |
| Parent.id/login identifier/role | xác thực và phân quyền | vòng đời tài khoản, đề xuất | chủ tài khoản; admin tối thiểu được cấp quyền |
| Parent.password_hash/lock-until | auth, chống đăng nhập sai | vòng đời tài khoản / 15 phút lock, đề xuất | hệ thống auth, không hiển thị hash |
| Child.id/parent_id/display alias/age band/timezone | scope, chính sách và báo cáo | vòng đời hồ sơ, Q4 | parent và child-view thuộc trẻ |
| Device.device_id/child_id/fingerprint digest/status/last_seen/policy_version | ghép, thu hồi, sync | vòng đời thiết bị, Q4 | parent, child-view xem trạng thái cần thiết; server |
| Enrollment.code digest/parent_id/expires_at/consumed_at/consent receipt | ghép, hết hạn, chứng minh đồng ý | code 10 phút, receipt Q4 | auth server; parent xem biên nhận |
| Session.session_id digest/identity/expires_at/revoked_at | session và logout | phiên 12h; revoked cleanup Q4 | auth server |
| DeviceCredential.device_id/refresh digest/expiry/revoked_at | xác thực thiết bị | access 15 phút; refresh TTL Q4 | auth server |
| PolicyVersion.policy_id/scope/version/quota/schedule/rules/safety/integrity marker | thi hành và giải thích luật | bản hiện hành + lịch sử Q4 | parent và child-view theo scope; agent đã ghép |
| EventBatchReceipt.device_id/key digest/deletion generation/status | chống trùng, xóa không hồi sinh | Q4 | server/agent sync |
| ChildRequest.id/child_id/device_id/kind/safe subject/status/response/timestamps | trẻ xin giờ/báo chặn nhầm và nhận phản hồi | đề xuất 90 ngày, Q4 | parent và child-view thuộc trẻ |
| RemoteCommand.command_id/device_id/kind/approved payload/issued/expiry/status/ack | lệnh hợp lệ và trạng thái | Q4 | parent/child-view có liên quan; server/agent |
| AuditEntry.audit_id/actor/target scope/timestamp/IP/old/new | giải thích thay đổi luật | Q4 | parent và child-view thuộc trẻ; admin chỉ nhiệm vụ hợp lệ |
| DeletionReceipt.scope/generation/deleted_through/status/ack/timestamps | xác minh xóa, chống hồi sinh | Q4 | parent xem trạng thái; server/agent sync |
| DeletionState.child scope/current generation/deleted_through | ranh giới xóa hiện hành, chống hồi sinh | lifecycle Q4 | server/agent sync; parent xem trạng thái |
| LocalTimeAnchor.server time/monotonic reference/validity context | xác minh thời điểm khi offline | tối thiểu, Q4 | Agent sync; không hiển thị nội dung hoạt động |
| Operational log: timestamp, component, error code, scope tối thiểu | lỗi, rollback clock, security review | Q4, thời hạn tối thiểu | admin được cấp quyền, không nội dung hoạt động |

Không lưu token thô, password thô, private keys trong log hoặc source. Mọi trường bổ sung phải cập nhật inventory, threat model và test. Xóa offline hiển thị pending, không nói xóa hoàn tất khi chưa ack. Phạm vi xóa audit/consent/tombstone cần Q4 được duyệt. Không liên hệ thật 111 hay dịch vụ khẩn cấp trong test.

## II.7 — approved retention transparency (2026-12-05)
Toàn bộ 7 trường ActivityEvent hết hạn tối đa sau 90 ngày kể từ `ts` phát sinh. Tính thời điểm hết hạn và thời gian còn lại để parent/child-view xem đúng scope, không thêm trường sự kiện. Sync trễ không gia hạn. Server và Agent tự dọn, Agent kiểm tra offline/startup; dữ liệu hết hạn không được báo cáo hoặc gửi lên server. Parent có quyền xóa chủ động dữ liệu hoạt động của trẻ đúng scope. II.8 đã duyệt Hybrid generation + cutoff; chi tiết giao thức/metadata, thời hạn lưu receipt/audit/consent và xử lý backup còn review Q4. II.10 MVP đã duyệt thống kê số truy vấn DNS, không suy diễn thời lượng website/lượt truy cập/số trang xem; tiêu chí Top 10 chờ Q5. Không mở rộng schema. Không phê duyệt thời hạn khác.

## II.8 — approved hybrid deletion
Hybrid Deletion Generation: mỗi trẻ có generation hiện hành và deleted_through (mốc xóa UTC do Server xác định); không lưu nhiều phiên bản lịch sử, không thêm trường vào ActivityEvent. Server tăng generation và cập nhật mốc xóa không lùi trong giao dịch xóa. Agent nhận trạng thái mới trước upload, loại dữ liệu trước hoặc tại mốc xóa, chỉ chuyển sự kiện mới được xác minh đáng tin cậy sang lô thế hệ hiện hành. Server kiểm tra độc lập generation, cutoff, thời hạn 90 ngày, scope và idempotency. Dùng mốc giờ Server đã xác thực kết hợp monotonic clock và kiểm tra sai lệch; không chuyển sự kiện nếu không chứng minh được nằm hoàn toàn sau mốc xóa (kể cả khoảng thời lượng vắt qua mốc, reboot, mất anchor hoặc clock rollback). Không cam kết giữ mọi dữ liệu mới khi thời gian không đáng tin. Hiển thị ACK từng thiết bị; chỉ xác nhận hoàn tất khi Server và tất cả Agent liên quan đã xác nhận. Không cho backup/retry làm hồi sinh dữ liệu; chi tiết backup, TTL metadata, audit/consent, quota, phạm vi xóa và protocol/clock tolerance chờ Q4. Không lưu nội dung hoạt động trong metadata chống hồi sinh.

## Review 2A — approved source minimization and schema
II.1: phân loại A (ActivityEvent, tối đa 90 ngày), B (xử lý tức thời: PID, đường dẫn executable chỉ để hash, SHA-256 ứng dụng kiểm tra, trạng thái lock/idle, DNS name đầy đủ chỉ để phân giải/đối chiếu F2; không lưu lịch sử các trường này), C (quản trị: tài khoản, thiết bị, fingerprint digest, policy gồm hash danh sách, audit IP thay đổi luật, metadata đồng bộ/xóa tối thiểu; inventory riêng, TTL chờ Q4). Thu thập tối thiểu ngay tại nguồn, kiểm tra trước lưu cục bộ, upload và ghi server; không dùng bảng phụ để mở rộng theo dõi.

II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo quota hoạt động thiết bị riêng, không cộng thời lượng trùng. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.

II.3: không triển khai đọc nội dung tài liệu/tin nhắn/email, title, full URL, keystroke, screenshot, lịch sử trình duyệt, clipboard, microphone/webcam hoặc giải mã HTTPS để giám sát. Kiểm soát nhiều lớp từ source, privacy boundary, cache, transport, server đến audit; lỗi chỉ log mã lỗi, thời điểm, component và scope tối thiểu; không log nguyên payload, debug/crash dump hoặc backup chứa nội dung bị cấm. Test bằng fixture giả lập và review source/dependencies, DB/cache/log/traffic/backup, không thử trẻ thật.

| Transient data (not ActivityEvent) | Purpose | Retention | Who can access |
|---|---|---|---|
| PID/foreground process identity | app recognition | transient memory only | authorized Agent component |
| executable path/hash under inspection | F2 compare | transient memory only; approved rule hash in PolicyVersion | Agent |
| lock/idle state | F1 measurement | transient state | Agent |
| DNS query name including subdomain | F2 resolution/filter | transient processing; only normalized domain in ActivityEvent | Agent DNS proxy |

II.4–II.6 and II.9 remain pending; no additional TTL or role approval.
