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
| DeletionReceipt.scope/generation/status/ack/timestamps | xác minh xóa, chống hồi sinh | Q4 | parent xem trạng thái; server/agent sync |
| Operational log: timestamp, component, error code, scope tối thiểu | lỗi, rollback clock, security review | Q4, thời hạn tối thiểu | admin được cấp quyền, không nội dung hoạt động |

Không lưu token thô, password thô, private keys trong log hoặc source. Mọi trường bổ sung phải cập nhật inventory, threat model và test. Xóa offline hiển thị pending, không nói xóa hoàn tất khi chưa ack. Phạm vi xóa audit/consent/tombstone cần Q4 được duyệt. Không liên hệ thật 111 hay dịch vụ khẩn cấp trong test.

## II.7 — approved retention transparency (2026-12-05)
Toàn bộ 7 trường ActivityEvent hết hạn tối đa sau 90 ngày kể từ `ts` phát sinh. Tính thời điểm hết hạn và thời gian còn lại để parent/child-view xem đúng scope, không thêm trường sự kiện. Sync trễ không gia hạn. Server và Agent tự dọn, Agent kiểm tra offline/startup; dữ liệu hết hạn không được báo cáo hoặc gửi lên server. Parent có quyền xóa chủ động dữ liệu hoạt động của trẻ đúng scope. Giao thức xóa đồng bộ, metadata chống hồi sinh, thời hạn lưu receipt/audit/consent và xử lý backup còn review II.8/Q4; generation trong inventory chỉ là đề xuất. II.10 MVP đã duyệt thống kê số truy vấn DNS, không suy diễn thời lượng website/lượt truy cập/số trang xem; tiêu chí Top 10 chờ Q5. Không mở rộng schema. Không phê duyệt thời hạn khác.
