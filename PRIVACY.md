# Privacy inventory — draft, not yet implemented

Chỉ dữ liệu giả lập trong môi trường lab có đồng ý. Không thu nội dung, URL đầy đủ, tiêu đề cửa sổ, phím gõ hoặc ảnh màn hình. Giữ nguyên Danh mục cấm của đề bài về gửi dữ liệu tới bên thứ ba. II.4/II-2B chỉ ghi nhận cách diễn giải của Owner cho hạ tầng cần thiết, giới hạn mục đích và dữ liệu theo inventory INF-01–11; Railway Cloud Lab/PaaS và DNS Resolver vẫn phải được giảng viên xác nhận phạm vi trước triển khai. Không phát tán dữ liệu ngoài phạm vi được phép; không quảng cáo, analytics, AI API hoặc telemetry khai thác dữ liệu trẻ. GitHub/Actions/package registry chỉ phục vụ source/build/test giả lập, CA chỉ metadata chứng chỉ; không gửi ActivityEvent đến các dịch vụ đó. Không thay đổi yêu cầu gốc hoặc tự coi hạ tầng đã được giảng viên duyệt. Retention ActivityEvent tối đa 90 ngày tính từ `ts` phát sinh đã được Owner duyệt tại II.7, không gia hạn khi đồng bộ. Q4 chỉ còn mở về retention/vòng đời các dữ liệu khác và chi tiết cơ chế xóa/metadata; thời hạn hiệu lực credential/session/code/lock đã quy định không đồng nghĩa TTL lưu bản ghi. Không chốt thêm TTL. Bảng dưới đây là inventory logic, không phải cam kết tuân thủ pháp lý hoặc bằng chứng xóa đã chạy. Trạng thái hiện hành theo [docs/decisions.md](docs/decisions.md): II.9 tổng thể chưa phê duyệt; C01–C06 đã duyệt, các đề xuất tối giản và M01–M13 còn mở. Railway Logs/retention nội bộ ngoài phạm vi; bảo vệ log do OGK tạo và AuditEntry giữ nguyên.

| Field | Purpose | Retention | Who can view |
|---|---|---|---|
| ActivityEvent.ts | thời điểm hoạt động/tổng hợp | 90 ngày | parent và child-view thuộc trẻ |
| ActivityEvent.device_id | phân biệt thiết bị | 90 ngày | cùng scope |
| ActivityEvent.child_id | liên kết báo cáo đúng trẻ | 90 ngày | cùng scope |
| ActivityEvent.type | phân loại sự kiện được phép | 90 ngày | cùng scope |
| ActivityEvent.subject | tên ứng dụng/miền cấp hai, không URL | 90 ngày | cùng scope |
| ActivityEvent.duration_sec | thời lượng sử dụng nếu có | 90 ngày | cùng scope |
| ActivityEvent.policy_id | giải thích luật áp dụng | 90 ngày | cùng scope |
| Parent.id/login identifier/role | xác thực và phân quyền | vòng đời tài khoản, đề xuất | chủ tài khoản; admin chỉ quyền tối thiểu theo nhiệm vụ được cấp (không mặc định truy cập dữ liệu trẻ) |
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
| AuditEntry.audit_id/actor/target scope/timestamp/IP/old/new | giải thích thay đổi luật | Q4 | parent và child-view đúng scope; admin không mặc định xem, chỉ theo nhiệm vụ hợp lệ được cấp quyền |
| DeletionReceipt.scope/generation/deleted_through/status/ack/timestamps | xác minh xóa, chống hồi sinh | Q4 | parent xem trạng thái; server/agent sync |
| DeletionState.child scope/current generation/deleted_through | ranh giới xóa hiện hành, chống hồi sinh | lifecycle Q4 | server/agent sync; parent xem trạng thái |
| LocalTimeAnchor.server time/monotonic reference/validity context | xác minh thời điểm khi offline | tối thiểu, Q4 | Agent sync; không hiển thị nội dung hoạt động |
| Operational log: timestamp, component, error code, scope tối thiểu | lỗi, rollback clock, security review | Q4, thời hạn tối thiểu | admin được cấp quyền, không nội dung hoạt động |

Không lưu token thô, password thô, private keys trong log hoặc source. Mọi trường bổ sung phải cập nhật inventory, threat model và test. Xóa offline hiển thị pending, không nói xóa hoàn tất khi chưa ack. Phạm vi xóa audit/consent/tombstone cần Q4 được duyệt. Không liên hệ thật 111 hay dịch vụ khẩn cấp trong test.

## Ranh giới quyền truy cập — C05 (II.5/FR-041)

RBAC theo II.5/FR-041: parent chỉ đúng scope được sở hữu; child-view chỉ xem dữ liệu, báo cáo, luật/audit của mình và gửi yêu cầu, không sửa policy hoặc xóa activity. Admin ứng dụng chỉ được cấp quyền tối thiểu theo nhiệm vụ hợp lệ; mặc định không xem lịch sử hoạt động/báo cáo/audit của trẻ, không sửa policy hoặc xóa activity; không tự có thêm quyền do tên vai trò. Không giao diện nào trả password hash, mật khẩu thô, token thô hoặc khóa bí mật cho các vai trò nghiệp vụ. Quyền Windows Administrator/Railway Owner là đặc quyền hạ tầng riêng, không đồng nghĩa vai trò admin ứng dụng và không cam kết ngăn tuyệt đối người có toàn quyền hạ tầng. Cơ chế xác thực admin/child-view, quyền chi tiết và schema vẫn chờ Q4/Plan; không cấp quyền mới.

| Nhóm thao tác | Parent | Child-view | Admin ứng dụng |
|---|---|---|---|
| Xem activity/report/audit | Đúng scope | Của mình | Không mặc định |
| Sửa policy hoặc xóa activity | Đúng scope | Không | Không mặc định |
| Gửi yêu cầu của trẻ | Không | Đúng scope | Không |
| Xác thực/quản trị kỹ thuật, log do OGK tạo | Không có quyền quản trị mặc định | Không | Chỉ nhiệm vụ được cấp |
| Xem bí mật xác thực/khóa thô | Không | Không | Không |

## II.7 — approved retention transparency (2026-12-05)
Toàn bộ 7 trường ActivityEvent hết hạn tối đa sau 90 ngày kể từ `ts` phát sinh. Tính thời điểm hết hạn và thời gian còn lại để parent/child-view xem đúng scope, không thêm trường sự kiện. Sync trễ không gia hạn. Server và Agent tự dọn, Agent kiểm tra offline/startup; dữ liệu hết hạn không được báo cáo hoặc gửi lên server. Parent có quyền xóa chủ động dữ liệu hoạt động của trẻ đúng scope. II.8 đã duyệt Hybrid generation + cutoff; chi tiết giao thức/metadata, thời hạn lưu receipt/audit/consent và xử lý backup còn review Q4. II.10 MVP đã duyệt thống kê số truy vấn DNS, không suy diễn thời lượng website/lượt truy cập/số trang xem; tiêu chí Top 10 chờ Q5. Không mở rộng schema. Không phê duyệt thời hạn khác.

## II.8 — approved hybrid deletion
Hybrid Deletion Generation: mỗi trẻ có generation hiện hành và deleted_through (mốc xóa UTC do Server xác định); không lưu nhiều phiên bản lịch sử, không thêm trường vào ActivityEvent. Server tăng generation và cập nhật mốc xóa không lùi trong giao dịch xóa. Agent nhận trạng thái mới trước upload, loại dữ liệu trước hoặc tại mốc xóa, chỉ chuyển sự kiện mới được xác minh đáng tin cậy sang lô thế hệ hiện hành. Server kiểm tra độc lập generation, cutoff, thời hạn 90 ngày, scope và idempotency. Dùng mốc giờ Server đã xác thực kết hợp monotonic clock và kiểm tra sai lệch; không chuyển sự kiện nếu không chứng minh được nằm hoàn toàn sau mốc xóa (kể cả khoảng thời lượng vắt qua mốc, reboot, mất anchor hoặc clock rollback). Không cam kết giữ mọi dữ liệu mới khi thời gian không đáng tin. Hiển thị ACK từng thiết bị; chỉ xác nhận hoàn tất khi Server và tất cả Agent liên quan đã xác nhận. Không cho backup/retry làm hồi sinh dữ liệu; chi tiết backup, TTL metadata, audit/consent, quota, phạm vi xóa và protocol/clock tolerance chờ Q4. Không lưu nội dung hoạt động trong metadata chống hồi sinh.

## Review 2A — approved source minimization and schema
II.1: phân loại A (ActivityEvent, tối đa 90 ngày), B (xử lý tức thời: PID, đường dẫn executable chỉ để hash, SHA-256 ứng dụng kiểm tra, trạng thái lock/idle, DNS name đầy đủ chỉ để phân giải/đối chiếu F2; không lưu lịch sử các trường này), C (quản trị: tài khoản, thiết bị, fingerprint digest, policy gồm hash danh sách, audit IP thay đổi luật, metadata đồng bộ/xóa tối thiểu; inventory riêng, TTL chờ Q4). Thu thập tối thiểu ngay tại nguồn, kiểm tra trước lưu cục bộ, upload và ghi server; không dùng bảng phụ để mở rộng theo dõi.

II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo usage cục bộ theo thiết bị để phục vụ quota chung theo trẻ (Q5 B), không đếm trùng sự kiện; cách gộp đồng thời Q5 OPEN. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.

II.3: không triển khai đọc nội dung tài liệu/tin nhắn/email, title, full URL, keystroke, screenshot, lịch sử trình duyệt, clipboard, microphone/webcam hoặc giải mã HTTPS để giám sát. Kiểm soát nhiều lớp từ source, privacy boundary, cache, transport, server đến audit; lỗi chỉ log mã lỗi, thời điểm, component và scope tối thiểu; không log nguyên payload, debug/crash dump hoặc backup chứa nội dung bị cấm. Test bằng fixture giả lập và review source/dependencies, DB/cache/log/traffic/backup, không thử trẻ thật.

| Transient data (not ActivityEvent) | Purpose | Retention | Who can access |
|---|---|---|---|
| PID/foreground process identity | app recognition | transient memory only | authorized Agent component |
| executable path/hash under inspection | F2 compare | transient memory only; approved rule hash in PolicyVersion | Agent |
| lock/idle state | F1 measurement | transient state | Agent |
| DNS query name including subdomain | F2 resolution/filter | transient processing; only normalized domain in ActivityEvent | Agent DNS proxy |

II.4 approved conditionally as recorded below; II.9 remains pending; II.5–II.6 approved below; no additional TTL approved.

## Review 2C — security and transparent reporting
II.5.1–II.5.9: chọn Argon2id với salt riêng, mật khẩu tối thiểu 10 ký tự, khóa tài khoản 15 phút sau 5 lần sai và rate limit theo IP. Session 12h, cookie HttpOnly/Secure/SameSite=Lax, logout thu hồi phía server, CSRF cho thao tác ghi bằng session. Agent credential độc lập, access 15 phút gắn device_id, thu hồi thiết bị và Refresh Token Rotation: token cũ không dùng lại sau rotation; Server lưu digest/hash, Agent bảo vệ refresh credential bằng DPAPI. TLS 1.2+ với xác minh chứng chỉ và certificate pinning, không fallback không an toàn. AES-256-GCM cho trường nhạy cảm, nonce không lặp với cùng khóa, thư viện chuẩn; khóa Server từ môi trường và khóa Agent bảo vệ DPAPI theo danh tính Service kết hợp ACL, hai khóa độc lập, không hardcode. Không lưu password/token/key thô trong DB server hoặc log/source. Mã hóa subject ứng dụng/miền, định danh cá nhân nhạy cảm, yêu cầu/phản hồi, trường audit nhạy cảm gồm IP; các ID/thời điểm dùng truy vấn vẫn cần bảo vệ ACL/quyền truy cập và mã hóa ổ đĩa nếu có. Giải mã/tổng hợp trong bộ nhớ sau khi kiểm tra scope, không tạo lịch sử plaintext. RBAC parent/child-view/admin + ownership tại tầng truy vấn (IDOR), thiết bị chỉ scope đã ghép; parent quản lý con mình; child-view chỉ xem dữ liệu/chính sách/audit của mình và gửi yêu cầu; admin ứng dụng quản trị theo nhiệm vụ, mặc định không xem lịch sử hoạt động, sửa luật hay xóa dữ liệu. Windows Standard User không được ghi cấu hình/cache ProgramData, SYSTEM/Administrators được ghi, giữ quyền gỡ bình thường. TOTP vẫn BONUS. Không tuyên bố chống được OS Administrator hoặc Server đã bị xâm phạm. Chi tiết key lifecycle, pin rotation, refresh TTL/rotation recovery, xác thực child-view và danh mục field mã hóa chính xác chờ Q4/Plan và II.9.

II.6.1–II.6.6: Shared Report Engine/hợp đồng báo cáo chung cho parent và child-view đúng scope, cùng dữ liệu đã đồng bộ, kỳ báo cáo và múi giờ; khác cách trình bày và quyền thao tác. Child UI thân thiện, xem ngày/tuần, top 10 ứng dụng, top 10 miền theo số truy vấn DNS (II.10, tiêu chí Q5), số lần/lý do chặn, yêu cầu/phản hồi, chính sách và audit gồm actor, ts, IP nguồn thay đổi luật, giá trị cũ/mới. Không thu thập thêm dữ liệu. Khi offline hiển thị rõ last sync và tách dữ liệu cục bộ chưa đồng bộ khỏi snapshot đồng bộ gần nhất; không hứa bằng nhau tức thời; so sánh parity trên cùng dữ liệu hợp lệ đã đồng bộ, hội tụ sau sync thành công. Áp dụng retention II.7 và Hybrid Deletion II.8 trước khi hiển thị/đồng bộ; invalidate/recompute aggregate/cache để không hồi sinh dữ liệu; không giữ plaintext history phục vụ báo cáo. Chi tiết cache, offline scope/xác thực và timezone/multi-device/Top 10 chờ Q4/Q5/Plan.

Logical storage representation may contain cryptographic nonce/tag/key reference necessary for AES-GCM; exact fields, purpose, lifetime and access to be inventoried at II.9/Q4. Do not claim entire privacy inventory approved. No additional collection, TTL, or plaintext report history.

## II-2B — provider data boundary (Owner approved, instructor confirmation pending)
II.4.1–II.4.10: giữ nguyên Danh mục cấm của đề bài (không gửi dữ liệu tới dịch vụ bên thứ ba). Owner duyệt cách diễn giải có điều kiện: phân biệt hạ tầng kỹ thuật cần thiết cho OGK với tổ chức khai thác dữ liệu cho mục đích riêng. Railway Cloud Lab chạy OGK-Server (FastAPI/Uvicorn, Python 3.11+, SQLite WAL + SQLAlchemy trên Persistent Volume); giữ Local/LAN cùng source. DNS Resolver chỉ phục vụ phân giải tên miền được phép qua DNS proxy cục bộ; xử lý chặn trước khi forward, không đính kèm child_id, device_id, fingerprint, lịch sử hoặc credential; không fallback sang upstream ngoài cấu hình. Chỉ truyền dữ liệu tối thiểu cần thiết, dùng đúng mục đích đã xác nhận; không bán/chia sẻ dữ liệu, quảng cáo, analytics hành vi hoặc AI training bên ngoài. GitHub/CI/dependency tooling chỉ source, tài liệu, fixture giả lập và dữ liệu build cần thiết; không gửi lịch sử trẻ/secret. Tài nguyên tĩnh bên ngoài nếu cần phải được kiểm soát, không tracking; ưu tiên đóng gói cục bộ. Kiểm kê provider/luồng dữ liệu, mục đích, quyền, log, retention tại PRIVACY.md (II.9 chưa duyệt). AES-256-GCM, TLS 1.2+, certificate pinning, RBAC, 90 ngày và Hybrid Deletion giữ nguyên. Kiểm soát egress do OGK thực hiện theo allowlist, không mở rộng giám sát toàn máy hoặc ảnh hưởng NT6. Xác minh bằng test và review source, dependency, provider config và lưu lượng lab.

Điều chỉnh Owner về Cloud Backup: KHÔNG tích hợp tính năng Cloud Backup/Restore vào MVP, không có UI/API/lịch tự động sao lưu cloud hoặc tác vụ OGK gọi backup provider. Người triển khai chịu trách nhiệm cấu hình hạ tầng, kiểm tra backup/snapshot tự động của Railway hoặc bản sao do mình tạo, chính sách lưu/xóa, kiểm soát truy cập và phục hồi an toàn. Persistent Volume là lưu trữ chính, không phải tính năng backup. Không tự bật hoặc cấu hình backup chứa activity trong phạm vi OGK. Không miễn trừ II.7/II.8: nếu bản sao/snapshot tồn tại ngoài ứng dụng, không đưa database phục hồi vào hoạt động khi chưa xác minh retention, cutoff/generation hiện hành từ nguồn đáng tin không bị rollback cùng snapshot và không hồi sinh dữ liệu; khi không chứng minh được thì không phục hồi dữ liệu hoạt động cũ. Dùng fixture stale snapshot trong lab để kiểm chứng quy trình/gate, không xây Cloud Backup/Restore. Chi tiết trách nhiệm triển khai, snapshot mặc định/provider, TTL và restore fence vẫn OPEN tại Q4/II.9/Plan; chưa xác minh cấu hình Railway thực tế.

Owner duyệt II.4 có điều kiện xác nhận phạm vi hạ tầng với giảng viên (PaaS thay VPS lab và dữ liệu tối thiểu qua provider/DNS). Không coi Railway/DNS không phải bên thứ ba theo nghĩa tổ chức; không tuyên bố đã được giảng viên chấp nhận. Trước xác nhận, dùng Local/LAN/fixture an toàn cho phần nghiệm thu cần thiết; không tự mở rộng phạm vi xử lý ngoài lab. Chỉ dữ liệu giả lập và môi trường có đồng ý. Provider DNS, pin rotation/TLS termination, gói/vùng/domain, provider log và cấu hình triển khai chưa chốt. Q1–Q5 OPEN. II.9, III–V và toàn bộ Constitution/Plan chưa duyệt; không triển khai/CI/deploy.

Provider inventory still to review in II.9: Railway hosting/volume/edge logs and provider access; DNS query name/source IP/timing exposed to configured resolver (no OGK identity or history appended), provider log/retention policy not yet verified. GitHub/CI only source and synthetic test artifacts, no real child activity or secrets. No Cloud Backup/Restore feature or backup dataset in MVP inventory; if operator/infrastructure creates copies, document responsibility, access/retention/deletion/restore gates before use. Do not claim provider has no copies or logs without verification.

## II-2D.1 — Server inventory (reviewed logical fields; current scope)
Review 2D.1 A–J được Owner duyệt về thiết kế inventory Server: (A) giữ 14 thực thể logic Railway/Local-LAN, chưa chốt số bảng vật lý; (B) giữ đúng 7 field/9 type ActivityEvent; (C) đặc tả metadata kỹ thuật tối thiểu có mục đích; (D) kiểm kê từng thuộc tính lồng nhau (policy/consent/receipt); (E) AES-256-GCM cho field nhạy cảm, Argon2id/digest đúng mục đích, RBAC/ownership, không plaintext secret; (F) không tạo lịch sử heartbeat hoặc báo cáo trùng lặp; (G) kiểm soát xóa SQLite, WAL/SHM và dữ liệu phục hồi; (H) Privacy Inventory Quality Gate đối chiếu model, migration, schema, API và PRIVACY.md, fail khi thiếu mục đích/retention/quyền hoặc field chưa duyệt; (I) không phát triển Cloud Backup/Restore, người triển khai chịu trách nhiệm bản sao; (J) không chốt retention mới, Q4 OPEN. Inventory theo vị trí lưu/xử lý, luồng dữ liệu, quyền, bảo vệ và cơ chế xóa. Các tên field vật lý, candidate metadata, lựa chọn SQLAlchemy Core/rowid, pragma secure_delete/checkpoint/VACUUM, TTL và cấu trúc lồng nhau chi tiết vẫn cần Plan/Q4 review, không tự coi đã duyệt triển khai. Không cam kết xóa vật lý tuyệt đối khỏi hạ tầng/snapshot.

Q5 — Owner chọn phương án B: quota chung theo trẻ (một hạn mức ngày thường/cuối tuần cho một Child, chia sẻ giữa tất cả Device đã ghép của Child), thay thế đề xuất quota riêng mỗi thiết bị cho MVP. Đề bài F4 yêu cầu 1 phụ huynh:n trẻ:m thiết bị, F1 hạn mức theo ngày; không quy định phương thức gộp quota, nên đây là quyết định sản phẩm của Owner, không phải yêu cầu nguyên văn giảng viên. Không cấp lại toàn bộ quota chỉ vì đổi máy; không để mỗi thiết bị mặc định có một quota độc lập. Server quản lý phạm vi quota theo child, Agent báo trạng thái sử dụng đúng device; không lưu lịch sử heartbeat hoặc thêm trường ActivityEvent. Chưa chọn cách tính khi dùng đồng thời (tổng device-seconds hay hợp khoảng thời gian), phân bổ/lease/reservation, chống tranh chấp và double debit, quota còn lại khi offline hoặc reconnect, clock rollback/restart, thay đổi policy/cộng giờ, reset theo múi giờ, tương tác xóa hoạt động với quota đang dùng, phạm vi lệnh khóa và ngoại lệ NT6. Q5 vẫn OPEN cho thiết kế kỹ thuật/tiêu chí nghiệm thu và cách tính report nhiều máy/Top 10; Q1/Q2/Q4 liên quan vẫn OPEN. Không cam kết quota chính xác trong offline nhiều thiết bị cho tới khi chốt và kiểm thử giao thức. Không thay đổi 7 trường hoạt động.

Storage location for all fields below: Backend SQLite on Railway persistent volume or equivalent LAN lab; processing by authorized Backend component. P/C access only through API in own scope; A only scoped protocol fields, never database access. Flow and deletion/retention rules are specified per entity below. ACL includes application ownership/RBAC and infrastructure access restriction; not a guarantee against infrastructure administrators. No new TTL approved. Each row is a logical field, nested children require additional inventory before implementation. The following refines earlier grouped table without approving physical schema. S=authorized Server; P=parent; C=child-view; A=paired Agent.

### Parent — F4/F5
Flow: Dashboard auth → S; no Agent copy. Retention/deletion: Account lifecycle/Q4; revoke sessions before account cleanup.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `id` | internal account ID | ACL | S,P | Entity lifecycle above; Q4 |
| `login_identifier` | lookup/authenticate | ACL; ENC if personal, lookup design pending | S,P | Entity lifecycle above; Q4 |
| `password_hash` | verify password | Argon2id | S only | Entity lifecycle above; Q4 |
| `role` | RBAC | ACL | S,P | Entity lifecycle above; Q4 |
| `lock_until` | temporary account lock | ACL | S only | 15 min lock; cleanup Q4 |

### Child — NT2/F2/F4
Flow: Parent → S; A only minimum scoped policy/profile. Retention/deletion: Profile lifecycle and deletion Q4; activity deletion is separate.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `id` | child scope | ACL | S,P,C | Entity lifecycle above; Q4 |
| `parent_id` | ownership | ACL | S | Entity lifecycle above; Q4 |
| `display_alias` | dashboard label | ENC | S,P,C | Entity lifecycle above; Q4 |
| `age_band` | age-based policy | ENC | S,P,C | Entity lifecycle above; Q4 |
| `timezone` | quota/report calendar | ACL | S,P,C,A as needed | Entity lifecycle above; Q4 |

### Device — 2.3/F4/F5
Flow: A enrollment/heartbeat → S; P/C current status. Retention/deletion: Revoke before cleanup; lifecycle/Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `device_id` | device identity | ACL | S,P,C,A own | Entity lifecycle above; Q4 |
| `child_id` | owning child | ACL | S,P,A own | Entity lifecycle above; Q4 |
| `fingerprint_digest` | pairing identity comparison | keyed digest candidate; no raw hardware history | S | Entity lifecycle above; Q4 |
| `status` | current device state | ACL | S,P,C,A own | Entity lifecycle above; Q4 |
| `last_seen` | latest connection only | ACL | S,P,C | Entity lifecycle above; Q4 |
| `policy_version` | current applied revision | ACL | S,P,C,A own | Entity lifecycle above; Q4 |

### Enrollment — 2.3
Flow: P creates code; A submits; S verifies. Retention/deletion: Code validity 10 min; cleanup/consent TTL Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `code_digest` | verify pairing code | keyed digest candidate; rate limit | S | 10 min code validity; cleanup Q4 |
| `parent_id` | issuer ownership | ACL | S | 10 min code validity; cleanup Q4 |
| `expires_at` | expiration check | ACL | S | 10 min code validity; cleanup Q4 |
| `consumed_at` | one-time use | ACL | S | 10 min code validity; cleanup Q4 |
| `consent_receipt` | consent evidence | ENC | S,P scoped | Entity lifecycle above; Q4 |

### Session — F5
Flow: Browser cookie ↔ S; no digest exposure. Retention/deletion: Validity 12 h; logout revoke; cleanup Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `session_id_digest` | verify session | digest | S | 12h session validity; cleanup Q4 |
| `identity` | session scope | ACL | S | 12h session validity; cleanup Q4 |
| `expires_at` | expiration | ACL | S | 12h session validity; cleanup Q4 |
| `revoked_at` | revocation | ACL | S | 12h session validity; cleanup Q4 |

### DeviceCredential — F5
Flow: A refresh credential over pinned TLS; S digest. Retention/deletion: Access validity 15 min; refresh TTL/revocation cleanup Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `device_id` | bind credential | ACL | S | Entity lifecycle above; Q4 |
| `refresh_digest` | verify refresh credential | digest | S | Entity lifecycle above; Q4 |
| `expiry` | refresh validity | ACL | S | Entity lifecycle above; Q4 |
| `revoked_at` | reject revoked | ACL | S | Entity lifecycle above; Q4 |

### PolicyVersion — F1/F2/F4
Flow: P edits → S; scoped A receives verified revision. Retention/deletion: Keep active policy; old revision references/TTL Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `policy_id` | policy identity | ACL | S,P,C,A own | Entity lifecycle above; Q4 |
| `scope` | target ownership | ACL | S,P,C,A own | Entity lifecycle above; Q4 |
| `version` | revision ordering | ACL | S,P,C,A own | Entity lifecycle above; Q4 |
| `quota` | child-wide shared weekday/weekend limit | ACL | S,P,C,A own | Entity lifecycle above; Q4 |
| `schedule` | weekly 7×48 schedule | ACL | S,P,C,A own | Entity lifecycle above; Q4 |
| `rules` | app/domain rules | ENC | S,P,C,A own | Entity lifecycle above; Q4 |
| `safety_constraints` | NT6 exceptions | ACL/ENC if sensitive | S,P,C,A own | Entity lifecycle above; Q4 |
| `integrity_marker` | verify policy authenticity | ACL; signing secret outside DB | S,A own | Entity lifecycle above; Q4 |

### ActivityEvent — F3
Flow: A → S; P/C derived scoped reports. Retention/deletion: 90 days from ts; manual Hybrid Deletion; filter report/sync.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `ts` | event UTC time | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete |
| `device_id` | source device | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete |
| `child_id` | child scope | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete |
| `type` | nine allowed types | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete |
| `subject` | app or normalized domain | ENC | S,P,C,A own scope | 90 days from ts; Hybrid delete |
| `duration_sec` | measured usage if app_stop | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete |
| `policy_id` | applied policy explanation | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete |

### EventBatchReceipt — 2.3/II.8
Flow: A batch envelope → S transactional ingest/ACK. Retention/deletion: Until retry impossible; Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `device_id` | device scope | ACL | S | Entity lifecycle above; Q4 |
| `idempotency_key_digest` | deduplicate batch | digest | S | Entity lifecycle above; Q4 |
| `deletion_generation` | reject stale batch | ACL | S | Entity lifecycle above; Q4 |
| `receipt_status` | ingest result | ACL | S | Entity lifecycle above; Q4 |

### ChildRequest — NT3/F3
Flow: C/A structured request → S; P response. Retention/deletion: Q4 scope and TTL including pending.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `id` | request ID | ACL | S,P,C | Entity lifecycle above; Q4 |
| `child_id` | request scope | ACL | S,P,C | Entity lifecycle above; Q4 |
| `device_id` | related device | ACL | S,P,C | Entity lifecycle above; Q4 |
| `kind` | request type | ACL | S,P,C | Entity lifecycle above; Q4 |
| `safe_subject` | safe app/domain if applicable | ENC | S,P,C | Entity lifecycle above; Q4 |
| `status` | pending/decision | ACL | S,P,C | Entity lifecycle above; Q4 |
| `response` | parent response | ENC | S,P,C | Entity lifecycle above; Q4 |
| `timestamps` | request/decision time; nested fields pending | ACL | S,P,C | Entity lifecycle above; Q4 |

### RemoteCommand — 2.3/F4
Flow: P → S → A scoped command and ACK. Retention/deletion: Expiry/anti-replay cleanup Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `command_id` | dedup command | ACL | S,A own | Entity lifecycle above; Q4 |
| `device_id` | target | ACL | S,P,C,A own | Entity lifecycle above; Q4 |
| `kind` | fixed allowed action | ACL | S,P,C,A own | Entity lifecycle above; Q4 |
| `approved_payload` | allowlisted parameters | ACL/ENC if sensitive | S,A own | Entity lifecycle above; Q4 |
| `issued_at` | issue time | ACL | S,P,C,A own | Entity lifecycle above; Q4 |
| `expires_at` | reject stale command | ACL | S,A own | Entity lifecycle above; Q4 |
| `status` | execution state | ACL | S,P,C,A own | Entity lifecycle above; Q4 |
| `ack` | actual execution result | ACL | S,A own | Entity lifecycle above; Q4 |

### AuditEntry — F4/NT5
Flow: S records changes; P/C scope. Retention/deletion: Audit TTL/deletion Q4; no copies of activity or secrets.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `audit_id` | record ID | ACL | S | Entity lifecycle above; Q4 |
| `actor` | who changed policy | ENC | S,P,C | Entity lifecycle above; Q4 |
| `target_scope` | affected child/device | ACL | S,P,C | Entity lifecycle above; Q4 |
| `timestamp` | change time | ACL | S,P,C | Entity lifecycle above; Q4 |
| `source_ip` | trusted proxy source IP for change | ENC | S,P,C | Entity lifecycle above; Q4 |
| `old_values` | prior policy values | ENC | S,P,C | Entity lifecycle above; Q4 |
| `new_values` | new policy values | ENC | S,P,C | Entity lifecycle above; Q4 |

### DeletionState — II.8
Flow: S authoritative → A scoped sync. Retention/deletion: Keep while needed to prevent resurrection; Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `child_id` | delete scope | ACL | S,A own | Entity lifecycle above; Q4 |
| `current_generation` | current sync generation | ACL | S,A own | Entity lifecycle above; Q4 |
| `deleted_through` | UTC deletion cutoff | ACL | S,A own | Entity lifecycle above; Q4 |

### DeletionReceipt — II.8
Flow: P request → S → A ACK; P status. Retention/deletion: Pending until all relevant ACK; completed cleanup Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `scope` | deletion scope | ACL | S,P | Entity lifecycle above; Q4 |
| `generation` | receipt generation | ACL | S | Entity lifecycle above; Q4 |
| `deleted_through` | cutoff | ACL | S,P | Entity lifecycle above; Q4 |
| `server_status` | server deletion result | ACL | S,P | Entity lifecycle above; Q4 |
| `agent_ack` | per-device ACK; structure pending | ACL | S,P,A own ACK only | Entity lifecycle above; Q4 |
| `timestamps` | request/confirmation times; nested fields pending | ACL | S,P | Entity lifecycle above; Q4 |

### Candidate technical metadata and nested fields — not physical-schema approval
- Auth: failed_attempts and bounded rate-limit state (IP/digest, counter/window), identity for child-view/admin, CSRF verifier; necessity, actual storage/TTL pending Q4/Plan.
- Enrollment.child_id binding; consent actor, target, timestamp, notice version and consent scope (proposed exact structure, Q4).
- Policy nested quota weekday/weekend, 7×48 schedule cells, app name/hash/action, domain/subdomain/action, category, SafeSearch and mandatory safety exceptions; strict allowlisted structure and per-field inventory; signing key outside DB.
- Shared quota B: evaluate minimal current child budget and per-device usage/reservation state (candidate quota_used_sec/quota_period and protocol metadata), not historical heartbeats. No field/algorithm approved yet; Q5/Q4.
- Rotation/revocation metadata, batch payload identity digest if needed, timestamps, per-device deletion ACKs/receipt identifiers, migration version, encryption nonce/tag/ciphertext/key reference (physical representation, not extra ActivityEvent fields); only after purpose/retention/access review. LocalTimeAnchor stays Agent-local; proof metadata if needed in transport reviewed later.
- No raw passwords/tokens/keys, full URLs, PID/path history, full DNS query history, duplicate report history, or Cloud Backup feature. Operator copies subject to restore gate. Evaluate secure_delete, foreign keys, WAL/checkpoint, cleanup/VACUUM and encrypted storage; no absolute physical erasure claim. See AC-030/T076/T083 and 2D.1-01–22.

Trạng thái lịch sử tại thời điểm duyệt 2D.1 — II.9 PARTIAL REVIEW: chỉ 2D.1 A–J được duyệt; 2D.2 Windows Agent, 2D.3 Transient/Transport, 2D.4 Infrastructure Provider chưa review/duyệt. Không phê duyệt toàn bộ II.9, Nguyên tắc II, III–V, Constitution/Spec/Plan. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab được phép. Không chạy implementation, CI, deploy, test hoặc speckit-analyze.

## II-2D.2 — Windows Agent inventory (reviewed logical groups; current scope)
Review 2D.2 A–J được Owner duyệt ở mức thiết kế inventory Agent: (A) Core Service LocalSystem quản lý SQLite trong ProgramData, Status UI/Child Dashboard Standard User nhận dữ liệu qua IPC xác thực và đúng scope, ACL hạn chế đọc/ghi DB/WAL/SHM/secret; giữ I-01, gỡ bình thường; (B) 12 nhóm logic L01–L12, chỉ lưu field/bảng thực sự cần, không chốt số bảng vật lý; (C) device binding tối thiểu, chỉ phiên Windows được phép, cache chính sách hợp lệ gần nhất, xác minh scope/version/integrity, không sao chép toàn bộ history Server; (D) đúng 7 field/9 type ActivityEvent, outbox metadata riêng, tham chiếu ổn định, tránh sao chép payload, retry idempotent; (E) AES-256-GCM cho field nhạy cảm, khóa Agent độc lập với Server, DPAPI theo danh tính Service kết hợp ACL, access token RAM, refresh credential được bảo vệ, IPC đúng phạm vi; (F) quota chung theo trẻ với ngoại lệ offline được chọn bên dưới, thuật toán Q5 OPEN; (G) 90 ngày từ ts, Hybrid Deletion local, đối soát trước upload, transaction xóa/outbox/cache, ACK sau commit, kiểm tra SQLite/WAL/SHM, không cam kết xóa vật lý tuyệt đối; (H) báo cáo offline tối thiểu, phân biệt snapshot đồng bộ và local pending, ưu tiên RAM, report_cache chỉ nếu cần qua restart; (I) không thu/lưu nội dung cấm, không lịch sử heartbeat/quota chi tiết, không Cloud Backup/Restore hoặc replica đầy đủ database Railway; (J) Privacy Inventory Quality Gate kiểm kê field/tệp/config/secret/metadata/schema, 30 case 2D.2, retention mới Q4 OPEN. Tên bảng, đường dẫn, trường ứng viên, Windows user binding cụ thể, IPC, stable event_ref, local journal mode/secure_delete/checkpoint/VACUUM, cấu trúc lồng nhau, khóa/credential lifecycle và TTL còn phải đặc tả và nghiệm thu, không mặc nhiên phê duyệt schema vật lý. Không tuyên bố ngăn OS Administrator hoặc xóa mọi dấu vết SSD/pagefile/snapshot.

Q5 B — OFFLINE CACHED REMAINING QUOTA (Owner selected 2026-12-07, 2D.2): online vẫn quota chung theo Child, không cấp một hạn mức ngày độc lập cho mỗi Device. Khi device offline, cho phép dùng tối đa thời gian quota còn lại hợp lệ đã lưu từ lần xác nhận Server gần nhất cho kỳ quota tương ứng; trừ phần đã dùng cục bộ chưa được tính trong snapshot, không cộng lại cùng phần ngân sách do restart/reconnect lỗi/chuyển offline nhiều lần hoặc clock rollback. Đây là giới hạn sử dụng cục bộ dựa trên snapshot, không phải phần quota được Server giữ chỗ độc quyền. Owner CHẤP NHẬN tổng thời gian nhiều máy offline có thể vượt quota chung do cùng snapshot hoặc snapshot khác thời điểm; không yêu cầu reservation/lease chỉ để ngăn overrun trong trạng thái offline. Ví dụ minh họa: 90 phút/ngày, Server đã xác nhận dùng 70, hai máy cùng lưu còn 20; mỗi máy có thể dùng tối đa 20 offline, nếu sử dụng lần lượt thì tổng 110 phút, vượt 20. Phải hiển thị offline/last sync và không coi snapshot là số dư chung live. Khi kết nối lại phải xác thực Server, đối soát quota và dữ liệu hợp lệ, phản ánh thời gian thực đã dùng theo semantics Q5, không ghi trùng hoặc tự cấp lại quota; không âm thầm bỏ thời gian vượt để làm đẹp số liệu. Không tự chốt xử lý phần vượt, khấu trừ sang ngày sau, cách khóa/cảnh báo khi hết quota, reset qua ngày, trường hợp không có snapshot hợp lệ, đồng thời device-seconds vs union, đồng bộ/đối soát/atomicity, thay đổi luật/cộng giờ hay tương tác xóa lịch sử. Các mục này Q5/Q1/Q2/Q4 OPEN. Ngoại lệ offline không nới lỏng policy expiry Q2, NT6, I-01, TTL 90 ngày, Hybrid Deletion hoặc quyền scope. Không thêm trường ActivityEvent. Đây là lựa chọn sản phẩm của Owner, không phải yêu cầu nguyên văn đề bài; xác nhận với giảng viên nếu ảnh hưởng nghiệm thu.

All fields below are reviewed candidates for authorized Core Service processing, not a frozen physical schema. Storage location as specified per group, under ACL-protected ProgramData if persistent. Standard User cannot directly read/write private DB/secret; Child-view receives only authorized business data via scoped IPC; no secret or raw DB exposure. ENC=AES-256-GCM; ACL=Windows and business scope. No new TTL approved; retention/deletion and flow given per group and inherited by each field. Optional fields need justification and may be omitted. L03 retention is max 90 days from ts, not necessarily keep local after ACK.

### L01 DeviceBinding
Storage: SQLite. Flow: Enrollment/authorized binding -> local; send only scoped identity as required. Retention/deletion: Revoke/re-pair: invalidate old scope/credentials; cleanup Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `device_id` | paired device identity | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `child_id` | authorized child scope | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `binding_status` | current enrollment/revocation status | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `enrolled_at` | binding completion if needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `display_alias` | minimal child label if needed | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `windows_user_binding` | limit collection to authorized Windows identity/session; local only; exact identifier pending | ENC/ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |

### L02 PolicyCache
Storage: SQLite. Flow: Authenticated Server policy -> Agent; UI scoped explanation via IPC. Retention/deletion: Replace with verified current policy; expiry Q2; cleanup Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `policy_id` | policy identity | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `version` | verify revision | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `scope` | verify child/device | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `quota` | shared child weekday/weekend budget | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `schedule` | weekly 7×48 cells | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `app_rules` | allow/block app rules | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `domain_rules` | domain/subdomain rules | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `safety_constraints` | education/emergency exceptions | ACL/ENC if sensitive | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `integrity_marker` | verify integrity/signature | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `last_verified_at` | latest successful verification | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `last_authenticated_sync_at` | latest authenticated sync for offline expiry | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |

### L03 ActivityEvent
Storage: SQLite. Flow: Authorized local collection -> strict schema -> encrypted persist -> outbox -> pinned Server; own scoped views. Retention/deletion: 90 days from ts maximum; Hybrid cutoff/expiry and cache invalidation; post-ACK local retention Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `ts` | UTC event time | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache |
| `device_id` | source device | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache |
| `child_id` | child scope | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache |
| `type` | nine approved types | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache |
| `subject` | app or normalized domain; no URL/path | ENC | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache |
| `duration_sec` | actual app usage only where applicable | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache |
| `policy_id` | applied policy | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache |

### L04 OutboxBatch
Storage: SQLite. Flow: Local batch envelope -> Server ACK; no duplicate payload. Retention/deletion: Dedupe/retry lifecycle; invalidate old generation and safely rebuild; Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `batch_id` | local batch identity | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `idempotency_key` | stable retry identity | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `deletion_generation` | reject stale generation | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `status` | pending/send/ACK state | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `created_at` | batch lifecycle | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `retry_count` | bounded retry if needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `next_retry_at` | retry scheduling if needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `payload_digest` | optional payload consistency check | digest with appropriate protection | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |

### L05 OutboxEventRefs
Storage: SQLite. Flow: Local refs reconstruct approved immutable batch; no content duplication. Retention/deletion: Remove refs with batch/event deletion transaction; Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `batch_id` | batch reference | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `event_ref` | stable technical local row reference; mechanism pending; not eighth logical ActivityEvent field | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `sequence` | optional stable ordering | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |

### L06 QuotaState
Storage: SQLite. Flow: Local usage -> authenticated Server reconcile/heartbeat; latest Server balance -> local UI. Retention/deletion: Current period only; no heartbeat history; reset/deletion/TTL Q4/Q5.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `child_id` | shared quota scope | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `device_id` | measurement source | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `quota_period` | quota period binding | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `local_used_sec` | local measurement; track usage not accounted by snapshot, exact algorithm pending | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `last_confirmed_remaining_sec` | last valid cached remaining balance, offline cap | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `last_quota_sync_at` | snapshot freshness | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `policy_version` | associated policy | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `warning_state` | avoid duplicate warnings | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `grace_state` | grace state per Q1 | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `allocation_id` | conditional only if later algorithm needs it; no mandatory reservation | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `allocated_sec` | conditional allocation size; not required by offline rule | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `allocation_expires_at` | conditional allocation expiry; not required by offline rule | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |

### L07 LocalTimeAnchor
Storage: SQLite or protected local state. Flow: Authenticated Server time -> Agent; minimum proof in transport if necessary. Retention/deletion: Replace invalid anchors; no history; Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `server_time_utc` | authenticated UTC reference | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `monotonic_reference` | elapsed time reference | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `boot_context` | invalidate across reboot as needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `validity_context` | trust context | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `clock_uncertainty` | optional uncertainty proof | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |

### L08 CommandReceipts
Storage: SQLite. Flow: Scoped authenticated WS command -> local apply/ACK. Retention/deletion: Keep until replay/ACK risk resolved; Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `command_id` | command identity and dedupe | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `kind` | lock/unlock/add15 allowlist | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `status` | actual processing result | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `expires_at` | reject stale commands | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `applied_at` | confirmed apply time | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `ack_status` | ACK pending/sent | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |

### L09 RequestCache
Storage: SQLite if needed. Flow: Child structured request -> Server; scoped parent response -> UI. Retention/deletion: Pending/decided cache scope and deletion Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `local_request_id` | offline request identity | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `server_request_id` | match server request | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `child_id` | request scope | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `device_id` | source device | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `kind` | allowed request type | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `safe_subject` | app/domain if needed | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `reason_code` | structured reason if needed | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `status` | pending/decision | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `response` | parent response | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `created_at` | request time | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `decided_at` | decision time | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `sync_state` | actual sync status | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |

### L10 DeletionState
Storage: SQLite. Flow: Server authoritative generation/cutoff -> local reconciliation before upload. Retention/deletion: Keep while needed to prevent resurrection; Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `child_id` | deletion scope | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `current_generation` | current accepted generation | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `deleted_through` | cutoff | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `last_reconciled_at` | latest completed reconcile if needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |

### L11 DeletionACK
Storage: SQLite or combined L10. Flow: Local transaction commit -> retry ACK to Server. Retention/deletion: Keep pending ACK; completed cleanup Q4.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `receipt_ref` | receipt linkage if needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `generation` | applied generation | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `deleted_through` | applied cutoff | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `local_commit_status` | actual local commit | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `ack_status` | pending/sent | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `completed_at` | local completion time | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |

### L12 ReportCache
Storage: RAM preferred; optional encrypted SQLite if needed. Flow: Scoped Server snapshot/local pending -> child UI; no full history. Retention/deletion: Invalidate on expiry/deletion/scope change; cache TTL Q4; Q5 aggregation.

| Field | Purpose | Protection | Access | Retention/deletion |
|---|---|---|---|---|
| `child_id` | report scope | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `report_kind` | allowed view type | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `period_start` | report period start | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `period_end` | report period end | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `snapshot_payload` | minimum report data if needed; nested inventory before use | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `last_sync_at` | freshness | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `deletion_generation` | invalidate stale generation | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |
| `earliest_source_expiry` | invalidate aggregates with expired sources | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 |

### Outside SQLite — reviewed storage/security/config
| Data | Storage | Purpose | Protection/access | Retention/deletion |
|---|---|---|---|---|
| Refresh Token | DPAPI-protected credential blob | renew device auth | Service identity DPAPI + ACL; Core only | Q4 rotation/expiry/revoke |
| Access Token | RAM | pinned HTTPS/WSS auth | Core only, no plaintext disk/log | 15 min validity; discard on revoke/expiry |
| Agent AES key | DPAPI-protected key blob | local field encryption | separate from Server; Core only | key lifecycle Q4/Plan |
| Key ID if needed | security metadata | choose key | ACL; Core only | Q4/Plan |
| Policy verification key | protected config | verify policy | ACL if public; protect secret if HMAC; exact integrity design pending | Q4/Plan rotation |
| Pairing code | RAM | enrollment | scoped transient processing | 10 min validity; no durable history |
| IPC credential if needed | RAM or protected storage | authenticate IPC | scoped component, ACL/DPAPI if secret | Q4/Plan |
| server_base_url | config | allowed endpoint | ACL; Core | replace authorized config |
| trusted_pin_set | config | authenticate server | ACL; Core | authorized rotation/Plan |
| pinset_version (optional) | config | pin update version | ACL | rotation/Plan |
| trusted_ca_reference (if lab) | config | certificate trust | ACL | replace authorized config |
| dns_upstream | config | configured resolver | ACL | Q3/Plan |
| schema_version | migration/config metadata | schema compatibility | ACL | current version; Q4 |
| log timestamp | protected local log | technical error time | ACL; authorized operator | Q4 |
| log component | protected local log | error origin | ACL; authorized operator | Q4 |
| log error_code | protected local log | classify errors | ACL; authorized operator | Q4 |
| log severity (optional) | protected local log | prioritize error | ACL; authorized operator | Q4 |
| log scope (minimum if needed) | protected local log | locate technical issue | ACL; authorized operator | Q4 |

Suggested layout: ProgramData/OpenGuardKids/{data/agent.db and related WAL/SHM if used, security/credentials.dpapi and keys.dpapi, config/agent.json and trusted-pins.json, logs/agent.log}. Names are not frozen; ACL includes parent directory and all temp/sidecar files. No raw credentials or activity in logs. Transient PID/executable path/hash/idle/lock/full DNS qname, decrypted report data and access token not deliberately persisted; 2D.3 pending, no guarantees about OS pagefile/crash dumps. SQLite physical identifiers, encryption metadata and nested cache payloads need review before adding. No Cloud Backup/Restore feature. Operator copies obey existing restore gate.

Trạng thái lịch sử tại thời điểm duyệt 2D.2 — II.9 PARTIAL: 2D.1 và 2D.2 A–J đã được Owner duyệt; 2D.3 Transient/Transport và 2D.4 Infrastructure Provider còn pending. Không phê duyệt toàn bộ II.9, Nguyên tắc II, III–V, Constitution/Spec/Plan. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab được phép. Không thực hiện implementation, CI, deploy, test hoặc speckit-analyze.

## II-2D.3 — Transient & Transport inventory (reviewed semantic scope)
Review 2D.3 A–J được Owner duyệt ở mức nguyên tắc và inventory giao tiếp: (A) dữ liệu RAM tối thiểu theo mục đích, không tạo lịch sử từ PID/path/hash/idle/session/full DNS qname hoặc debug dump; (B) IPC xác thực theo danh tính/phiên Windows, đúng binding, allowlist thao tác, không tiết lộ bí mật, không tin scope tự khai; ưu tiên đánh giá Named Pipe có ACL nhưng chưa chọn giao thức; giữ visibility gate I-01; (C) DNS proxy cục bộ, lọc trước khi forward, resolver đã cấu hình, không đính kèm định danh OGK hoặc metadata không cần thiết, không fallback trái phạm vi, chỉ ghi nhận ActivityEvent DNS khi có căn cứ phạm vi trẻ; quy kết DNS theo phiên và upstream còn cần nghiệm thu Q3/Plan/2D.4; không đọc nội dung tìm kiếm hay giải mã HTTPS để giám sát; (D) TLS >=1.2, CA/hostname/hạn chứng chỉ và pinning trên chính HTTPS/WSS connection trước khi gửi credential/payload, reject mismatch, không downgrade/tự học pin mới; (E) auth/enrollment/refresh theo yêu cầu F5 và II.5, code 8 ký tự/10 phút, consent, fingerprint tối thiểu, token riêng Agent, rotation, no raw secrets in logs/Server DB; (F) heartbeat 60 giây và quota chung theo trẻ, giữ ngoại lệ offline cached remaining đã duyệt, chỉ trạng thái hiện hành, không lưu lịch sử heartbeat; (G) policy version/scope/integrity, remote command allowlist lock/unlock/add15, ACK thực tế, chống replay/expiry, kiểm tra hết hạn/thu hồi credential trên WSS, không cộng giờ trùng; (H) ActivityEvent đúng 7 field/9 type, batch envelope riêng, retry idempotent, Hybrid Deletion đối soát trước upload và ACK sau local commit; (I) request/report/audit đúng scope, structured request, minh bạch hai chiều, browser session/CSRF, không lưu secret/activity trong Web Storage/IndexedDB/service worker cache, no-store phản hồi nhạy cảm, dọn UI khi logout, log/error sanitize; (J) Privacy Quality Gate cho RAM/IPC/API/transport/browser/logs và field lồng nhau, 30 case 2D.3 theo review, Q4/Q5 OPEN.

Phê duyệt inventory/ngữ nghĩa, KHÔNG đóng băng JSON/OpenAPI/IPC message schema, tên trường vật lý, loại token, endpoint mới, HTTP error cụ thể, Named Pipe vs localhost, fingerprint, policy signing key/rotation, WSS re-auth protocol, DNS attribution/upstream, batch ACK semantics, clock proof, retry window, cache/log TTL, quota checkpoint/reconcile/đồng thời/reset hoặc cách xử lý phần vượt. Mọi ứng viên metadata chỉ triển khai nếu cần thiết và kiểm kê purpose/location/recipient/access/protection/retention/deletion; không thêm trường/type ActivityEvent. 2D.2 cached remaining quota giữ nguyên: mỗi thiết bị offline chỉ dùng số dư hợp lệ đã lưu trừ usage local chưa tính, chấp nhận tổng vượt do nhiều máy offline, không tái cấp số dư do restart/lùi đồng hồ; Q1/Q2/NT6/visibility/retention/Hybrid không bị nới lỏng. Không cam kết RAM không bao giờ xuất hiện trong pagefile/crash dump hoặc xóa tuyệt đối dữ liệu do trình duyệt/OS/người dùng tự lưu. Phạm vi hạ tầng và xác nhận giảng viên tại II.4 vẫn là điều kiện; provider thực tế review 2D.4. Không mở rộng phạm vi thu thập, theo dõi ẩn hoặc thực thi lệnh tùy ý.

Trạng thái lịch sử tại thời điểm duyệt 2D.3 (đã được cập nhật bởi các review sau): II.9 PARTIAL — 2D.1–2D.3 A–J approved; 2D.4 pending at that time. II.9 và toàn bộ Nguyên tắc II chưa được phê duyệt; III–V/Constitution/Spec/Plan chưa ratify toàn bộ. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab có đồng ý. Không implementation, CI, deploy, test hoặc speckit-analyze.

The field names below are candidates, not frozen wire schema. For each field the group specifies processing location, authorized recipient, lifecycle and protection; exact optionality/types and nested field inventory to be validated in Plan. No deliberate durable storage of RAM-only data. Persistent fields refer to already reviewed Server/Agent inventory; new persistence/TTL requires Q4 and field review. Logs never store raw payloads. Provider-side retention remains 2D.4.

### RAM — Windows measurement
Authorized Status UI/Core Service; RAM during measurement only; raw values not sent to Railway.

| Field/data | Purpose | Protection / storage boundary |
|---|---|---|
| `foreground_pid` | identify current foreground app | RAM; scoped IPC |
| `process_name` | recognize app; only allowed normalized subject may enter events | RAM |
| `executable_path` | locate executable for F2 check | RAM; never transmit history |
| `executable_sha256` | match rule hash | RAM; approved rule hash is separate policy data |
| `Windows session_id` | identify authorized session | OS context; RAM |
| `Windows User SID` | verify binding | OS context; no Railway upload by default |
| `idle_duration` | exclude idle time | RAM |
| `is_locked` | exclude lock time | RAM; heartbeat may expose minimum status |
| `monotonic_time` | measure elapsed time; minimal proof only if Q4/Q5 needs it | RAM; no history |

### RAM — DNS and secrets
Only authorized processing components; no raw log/dump; deliberate persistence limited to earlier approved inventory.

| Field/data | Purpose | Protection / storage boundary |
|---|---|---|
| `DNS QNAME` | filter and resolve | transient DNS processing |
| `DNS response` | return resolution | transient or DNS TTL cache if needed |
| `Access Token` | authenticate Agent API/WSS | Core RAM; 15 min validity; pinned channel only |
| `decrypted Refresh Token` | refresh session | Core RAM during refresh; DPAPI blob separately |
| `decrypted AES Key` | field encryption/decryption | authorized Core RAM; never transmit |
| `decrypted report data` | scoped compute/display | RAM; optional approved cache separate |
| `password` | authenticate parent | browser/server temporary; Argon2id hash only persisted |
| `Pairing Code` | enrollment | temporary; validity 10 min; digest on Server |

### IPC Status UI → Core
Authenticated local Windows session, purpose-bound messages; RAM; no independent history.

| Field/data | Purpose | Protection / storage boundary |
|---|---|---|
| `message_type` | allowlisted operation | IPC validation |
| `request_id` | correlate request/response | IPC; optional |
| `protocol_version` | compatibility | IPC |
| `foreground_pid` | foreground measurement | RAM only |
| `idle_duration_sec` | idle measurement | RAM only |
| `ui_state` | visibility gate input, not proof alone | RAM |
| `ipc_sequence` | optional stale/replay detection | minimal state; Q4/Plan |

### IPC Core → Status UI
Authenticated scoped UI only; view state in RAM.

| Field/data | Purpose | Protection / storage boundary |
|---|---|---|
| `agent_status` | transparent Agent state | scoped IPC |
| `connection_status` | online/offline | scoped IPC |
| `policy_version` | current policy | scoped IPC |
| `remaining_sec` | remaining permitted time | scoped IPC |
| `quota_source` | distinguish confirmed/cache offline | scoped IPC |
| `last_sync_at` | freshness | scoped IPC |
| `warning_code` | quota warning | scoped IPC |
| `grace_remaining_sec` | grace state Q1 | scoped IPC |
| `restriction_reason` | explain action | scoped IPC |
| `policy_actor_label` | identify policy setter | scoped IPC |

### IPC Child Dashboard ↔ Core
Authenticated child-view/binding; scope derived by Core, not arbitrary client child_id; RAM view or approved L09/L12 cache.

| Field/data | Purpose | Protection / storage boundary |
|---|---|---|
| `get_status` | current state; no caller scope override | allowlisted IPC |
| `get_report: period` | scoped report request/response | allowlisted IPC |
| `get_policy` | own policy view | allowlisted IPC |
| `get_audit: period/page` | own audit view | allowlisted IPC |
| `get_requests: status/page` | own requests | allowlisted IPC |
| `submit_request: kind/safe_subject/reason_code` | structured child request | allowlisted IPC; exact fields pending |

### DNS protocol
Local DNS Proxy and configured resolver only for allowed queries; transient/cache TTL; provider processing reviewed 2D.4.

| Field/data | Purpose | Protection / storage boundary |
|---|---|---|
| `Transaction ID` | match DNS response | transient |
| `DNS flags` | protocol operation | transient |
| `QNAME` | resolve/filter domain/subdomain | no raw activity history; only normalized domain in permitted ActivityEvent |
| `QTYPE` | record type | transient |
| `QCLASS` | query class | transient |
| `source IP` | network transport | transient; external resolver can observe source |
| `source port` | network transport | transient |
| `response code` | resolution result | transient |
| `answer records` | return resolution/SafeSearch mapping | transient or TTL cache |
| `TTL` | bound resolution cache | DNS TTL, not activity retention |
| `EDNS options` | necessary protocol options only | minimize optional identifying metadata |

### HTTPS/WSS common metadata
Authorized Agent/Server or browser/Server; TLS, scoped access; no raw secrets in log; provider edge exposure 2D.4.

| Field/data | Purpose | Protection / storage boundary |
|---|---|---|
| `HTTP method` | route operation | TLS |
| `request path` | routing | TLS; no secrets/activity contents in URL |
| `Content-Type` | validate format | allowlist |
| `Authorization` | Agent authentication | pinned TLS, no log |
| `Cookie` | browser session | Secure/HttpOnly/SameSite=Lax |
| `CSRF token` | protect session writes | validate; no log |
| `Request ID` | correlate error/operation if needed | random non-identifying ID; log TTL Q4 |
| `Idempotency key` | dedup operation | scoped; Q4 retry lifetime |
| `TLS certificate` | validate Server | CA/hostname/expiry + Agent pin |
| `HTTP status code` | sanitized outcome | no secret echo |

### Reviewed API and transport field candidates
All routes below refine existing interface design, not new/frozen APIs. Server derives authentication and authorization from credentials/ownership, not client claims. Sensitive payloads transient except approved scoped persistence in 2D.1/2D.2; field TTL and nested structures subject to Q4/Plan. No token/password/body echo in URL/log/error. Browser writes CSRF protected, Agent HTTPS/WSS pinned. Optional fields must be justified or removed.

#### POST /auth/login
Parent browser → Server; temporary password/TOTP; Argon2id; server session digest; response cookie; 12h validity, cleanup Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `login_identifier` | account lookup |
| request | `password` | authenticate; RAM only |
| request | `CSRF token` | protect login via appropriate pre-auth/session flow |
| request | `TOTP code (optional BONUS)` | 2FA |
| response | `Session ID cookie` | authenticate subsequent browser requests |
| response | `expires_at (if needed)` | show expiry |

#### POST /auth/logout
Parent/child-view → Server; CSRF; revoke session then clear UI/cookie; cleanup Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `Session cookie` | identify current session |
| request | `CSRF token` | protect write |
| response | `status` | revocation result |
| response | `expired cookie` | clear session |

#### POST /enroll/code
Authorized parent → Server; code 8 characters/10 min; consent retention Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `child_id` | selected owned child |
| request | `consent_confirmation` | record consent |
| request | `notice_version (if needed)` | consent context |
| request | `CSRF token` | protect write |
| response | `pairing_code` | temporary enrollment code |
| response | `expires_at` | code validity |

#### POST /enroll
Agent → pinned Server; fingerprint minimum; no raw code persistence; token storage per 2D.1/2D.2.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `pairing_code` | verify one-time code |
| request | `device_fingerprint` | pair device; exact components pending |
| response | `device_id` | binding |
| response | `child_id (if needed)` | child scope |
| response | `access_token` | authenticate; RAM |
| response | `refresh_token` | renew; Agent DPAPI |
| response | `expires_in` | 15 min access validity |

#### POST /auth/device/refresh
Agent ↔ pinned Server; server digest only; rotate refresh token, reject old; lost-response recovery Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `refresh_token` | renew session |
| request | `device_id (if needed)` | check token binding |
| response | `access_token` | new access |
| response | `refresh_token` | rotated refresh |
| response | `expires_in` | access lifetime |

#### POST /heartbeat
Agent ↔ Server each 60s online; only current state; quota scope Child; Q5 exact checkpoints pending, no history.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `device_id (if needed)` | check identity against credential |
| request | `status` | current Agent state |
| request | `policy_version` | applied revision |
| request | `quota_period` | current period |
| request | `quota_used_sec` | usage to reconcile |
| request | `usage_checkpoint (if needed)` | unaccounted usage boundary |
| request | `heartbeat_id (if needed)` | detect duplicate/stale state |
| response | `server_time_utc` | authenticated time anchor |
| response | `latest_policy_version` | policy update notification |
| response | `pending_commands` | scoped command summaries |
| response | `quota_period` | confirmed period |
| response | `remaining_sec` | confirmed shared balance |
| response | `acknowledged_usage_checkpoint (if needed)` | identify accounted usage |
| response | `current_generation` | deletion generation |
| response | `deleted_through` | deletion cutoff |

#### GET /policy
Authenticated Agent ↔ Server; verified version/scope/integrity; cache only authorized policy; expiry Q2/cleanup Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `device credential / version (if needed)` | derive scope and retrieve policy |
| response | `policy_id` | policy identity |
| response | `version` | revision |
| response | `scope` | child/device binding |
| response | `quota.weekday_sec` | weekday shared limit |
| response | `quota.weekend_sec` | weekend shared limit |
| response | `schedule` | 7x48 schedule |
| response | `app_rules[].name` | app identity |
| response | `app_rules[].sha256` | rule executable hash |
| response | `app_rules[].action` | allow/block |
| response | `domain_rules[].domain` | domain rule |
| response | `domain_rules[].include_subdomains` | subdomain scope |
| response | `domain_rules[].action` | allow/block |
| response | `category_rules` | categories; nested inventory pending |
| response | `safesearch` | SafeSearch; nested inventory pending |
| response | `safety_constraints` | NT6; nested inventory pending |
| response | `integrity_marker` | HMAC/signature |
| response | `key_id (if needed)` | verification key reference |

#### PUT /policy/{device_id}
Parent browser → Server; CSRF and ownership; revision-bound change; audit transaction; Q5 quota Child scope.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `device_id (route)` | authorized policy target; cannot create independent quota |
| request | `expected_version` | optimistic revision check |
| request | `allowed policy configuration` | same scoped policy fields; only editable properties |
| request | `CSRF token` | protect write |
| response | `new version/result` | confirm accepted revision |

#### POST /commands
Parent browser → Server; CSRF, authorization, fixed commands; actual ACK separate; Q1/Q5 semantics.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `device_id or approved scope` | authorized command target |
| request | `kind` | lock/unlock/add15 only |
| request | `allowed parameters (if needed)` | bounded command inputs |
| request | `CSRF token` | protect write |
| response | `command_id` | track command |
| response | `status` | acceptance, not execution |

#### WS /commands
Pinned TLS; authenticated Agent; revoke/expire access on long-lived connection; replay/expiry checks; ACK scoped, not arbitrary commands.

| Direction | Field/candidate | Purpose |
|---|---|---|
| Server→Agent | `message_type` | command/notification kind |
| Server→Agent | `command_id` | dedup |
| Server→Agent | `device_id (if needed)` | verify scope |
| Server→Agent | `kind` | allowlisted command |
| Server→Agent | `issued_at` | issuance |
| Server→Agent | `expires_at` | reject stale |
| Server→Agent | `approved_payload` | bounded inputs |
| Server→Agent | `policy_version (if needed)` | revision context |
| Agent→Server | `command_id` | match ACK |
| Agent→Server | `status` | applied/rejected/expired |
| Agent→Server | `applied_at` | actual execution time |
| Agent→Server | `error_code (if needed)` | sanitized error |

#### POST /events
Agent → pinned Server; strict 7-field/9-type ActivityEvent; scope derived from credential; retention 90d; Hybrid; batch metadata Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| envelope | `idempotency_key` | stable batch retry identity |
| envelope | `deletion_generation` | current generation check |
| envelope | `reconciliation_context (if needed)` | minimal trusted-time proof Q4; nested inventory pending |
| event | `ts` | UTC event time |
| event | `device_id` | match authenticated device |
| event | `child_id` | match bound child |
| event | `type` | nine approved event types |
| event | `subject` | allowed normalized app/domain or null |
| event | `duration_sec` | measured nonnegative seconds or null |
| event | `policy_id` | applied policy |
| response | `receipt_status` | ingest result |
| response | `idempotency_key or receipt reference` | batch correspondence |
| response | `accepted_count (if needed)` | accepted count; ACK semantics pending |
| response | `error_code (if any)` | sanitized rejection |
| response | `current_generation (if needed)` | reconcile stale state |

#### POST /children/{id}/delete-data
Parent browser → Server; CSRF/ownership; explicit confirmation; no false completion.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `child_id (route)` | deletion scope |
| request | `confirmation` | explicit delete action |
| request | `CSRF token` | protect write |
| request | `idempotency key (if needed)` | avoid duplicate request |
| response | `receipt/status` | server deletion and pending Agent ACK |

#### Hybrid deletion synchronization (route pending)
Server ↔ pinned Agent; get authenticated generation/cutoff before upload; ACK after commit; Q4 exact protocol.

| Direction | Field/candidate | Purpose |
|---|---|---|
| Server→Agent | `child_id` | scope |
| Server→Agent | `current_generation` | current generation |
| Server→Agent | `deleted_through` | UTC cutoff |
| Server→Agent | `receipt_ref (if needed)` | receipt linkage |
| Agent→Server | `generation` | applied generation |
| Agent→Server | `deleted_through` | applied cutoff |
| Agent→Server | `device_id (if needed)` | ACK device |
| Agent→Server | `local_commit_status` | actual deletion commit result |
| Agent→Server | `receipt_ref (if needed)` | match receipt |
| Agent→Server | `completed_at` | completion time |

#### GET /deletions/{id}
Parent browser → Server; scoped status, no deleted activity.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `id (route)` | authorized receipt |
| response | `scope` | deletion target |
| response | `generation` | deletion generation |
| response | `deleted_through` | cutoff |
| response | `server_status` | server result |
| response | `per-device ACK` | confirmed/pending devices; nested fields pending |

#### POST /requests
Authorized child-view/device → Server; structured inputs; CSRF for browser writes; Q4 retention.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `request_kind` | extra time/mistaken block |
| request | `safe_subject (if needed)` | related app/domain |
| request | `reason_code (if needed)` | structured reason |
| request | `requested_minutes (if needed)` | requested time |
| request | `client_request_id (if needed)` | offline retry dedup |
| response | `request ID/status` | actual server acceptance |

#### GET /requests
Scoped parent/child-view; pagination/status filter; no unneeded free-text collection; Q4 retention.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `own scope/page/status filter` | bounded query |
| response | `request_id` | request identity |
| response | `kind` | type |
| response | `safe_subject` | related app/domain |
| response | `reason_code (if any)` | structured reason |
| response | `status` | pending/granted/denied |
| response | `response` | parent reply |
| response | `created_at` | submission time |
| response | `decided_at` | decision time |

#### POST /requests/{id}/decision
Parent only; CSRF and ownership; prevent repeated grant; shared quota Q5.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `id (route)` | authorized request |
| request | `decision` | grant/deny |
| request | `structured response` | explain decision |
| request | `approved_minutes (if applicable)` | bounded extra time |
| response | `status` | actual decision |

#### GET /reports
Parent/child-view own scope; filter expiry/deletion before compute; no plaintext durable history; browser no-store; Q5 aggregation.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `child scope/range/page if needed` | authorized period query |
| response | `period_start` | start |
| response | `period_end` | end |
| response | `timezone` | calendar context |
| response | `daily_usage[].date` | day |
| response | `daily_usage[].duration_sec` | valid measured time |
| response | `weekly_usage` | weekly totals; nested schema pending |
| response | `top_apps[].subject` | app |
| response | `top_apps[].duration_sec` | app usage |
| response | `top_domains[].subject` | normalized domain |
| response | `top_domains[].query_count` | DNS queries, not time/visits |
| response | `blocked_app_count` | block count |
| response | `blocked_domain_count` | block count |
| response | `requests` | scoped request summaries |
| response | `last_sync_at` | freshness |
| response | `deletion_generation (if needed)` | cache invalidation |
| response | `earliest_source_expiry (if needed)` | aggregate expiry gate |

#### GET /audit
Parent/child-view own scope; audit from Server, no credentials; retention Q4; no-store.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `authorized scope/range/page` | bounded query |
| response | `audit_id (if needed)` | audit reference |
| response | `actor` | who changed policy |
| response | `timestamp` | when |
| response | `source_ip` | trusted source IP of change |
| response | `target_scope` | affected child/device |
| response | `old_values` | previous policy; no secret/activity copies |
| response | `new_values` | new policy; no secret/activity copies |

### Browser and log inventory
| Data | Processing/storage | Purpose and lifecycle | Protection/authorized access |
|---|---|---|---|
| Session ID | browser cookie; server digest | 12h validity, revoke logout; cleanup Q4 | HttpOnly, Secure, SameSite=Lax, scoped session |
| CSRF token | form/header/session mechanism | protect writes; session lifecycle | no log, server validation |
| password | login DOM/RAM | authenticate temporarily | TLS, no OGK durable plaintext |
| child profile view | DOM/RAM | scoped view | no-store, clear on logout |
| policy edit state | DOM/RAM | edit authorized policy | no default durable drafts |
| report / audit | DOM/RAM | authorized view | no-store; no duplicate durable history |
| pairing code | DOM/RAM | short-lived enrollment | 10 min validity, no history |
| UI filters | RAM | view filtering | minimum non-sensitive state |
| timestamp | protected app log | technical issue time; Q4 TTL | scoped operator |
| component | protected app log | origin; Q4 TTL | scoped operator |
| error_code | protected app log | classify error; Q4 TTL | sanitized |
| HTTP status | protected app log if necessary | technical outcome; Q4 TTL | sanitized |
| random request ID | protected app log if necessary | correlation; Q4 TTL | non-identifying |
| latency | protected app log if necessary | measure service performance; Q4 TTL | no activity content |

No credential/activity in localStorage/sessionStorage/IndexedDB or Service Worker cache; sensitive responses no-store. Revoke Server session, clear view on logout and test Back/tab restore. No guarantees for user-controlled screenshots/prints/OS caches. No reading other websites' cookies/history/storage. No raw request body, Authorization/Cookie, password/token, full DNS qname, ActivityEvent/report/audit in operational logs. AuditEntry remains separate F4 authorized history. Provider-generated metadata review 2D.4. RAM-only excludes deliberate persistence, not an absolute OS guarantee.

Trạng thái lịch sử tại thời điểm duyệt 2D.3 (đã được cập nhật bởi các review sau): II.9 PARTIAL — 2D.1–2D.3 A–J approved; 2D.4 pending at that time. II.9 và toàn bộ Nguyên tắc II chưa được phê duyệt; III–V/Constitution/Spec/Plan chưa ratify toàn bộ. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab có đồng ý. Không implementation, CI, deploy, test hoặc speckit-analyze.

## II-2D.4 — Infrastructure Provider Inventory (approved subreview with E exclusion)
Owner duyệt Review 2D.4 A–J với điều chỉnh phạm vi E theo ý kiến nguyên văn. (A) Railway Cloud Lab (FastAPI/Uvicorn, cùng source Local/LAN, dữ liệu giả lập, không public DB); (B) SQLite + SQLAlchemy trên Persistent Volume, bảo vệ DB/WAL/SHM, kiểm tra persistence/redeploy và retention/Hybrid Deletion; (C) biến môi trường cho khóa Server, ưu tiên đánh giá Sealed Variables, không hardcode/ghi log/đưa khóa vào SQLite, Git hoặc build image, kiểm soát quyền runtime/deploy và rotation; (D) Railway Edge kết thúc TLS tại endpoint public, Agent xác minh TLS>=1.2/CA/hostname/expiry/pin trên HTTPS/WSS thực tế, không coi Edge TLS là bằng chứng mã hóa end-to-end tới FastAPI, audit IP từ proxy tin cậy, rotation chờ Plan; (E) điều chỉnh ngoài phạm vi như bên dưới; (F) không Cloud Backup/Restore UI/API/job, người triển khai chịu trách nhiệm bản sao/snapshot và restore gate; (G) DNS Resolver chỉ nhận truy vấn được phép cần phân giải, không đính kèm định danh OGK hoặc dữ liệu dư thừa, không fallback trái phạm vi, chưa chọn resolver/upstream, kiểm tra NT6/SafeSearch/Q3; (H) CA nhận metadata cấp chứng chỉ, dùng tên miền chung không chứa định danh trẻ, CT logs và thời hạn CA là đặc tính hạ tầng, pin rotation chưa chốt; (I) GitHub private, Actions và registry chỉ source/tài liệu/build/fixture giả lập, quyền tối thiểu, không secret hoặc dữ liệu hoạt động thật trong Git/log/cache/artifact, dependency có version/hash phù hợp, không telemetry trái phép; (J) inventory provider và luồng dữ liệu, phân định trách nhiệm, Quality Gate, Q4/Q5 OPEN. Không tự chọn gói/vùng/domain Railway, DNS provider, TTL, khóa/token/pin rotation, cơ chế quota, hoặc thêm dịch vụ ngoài phạm vi.

Điều chỉnh E — Railway Logs và retention của provider: Owner ghi rõ “Không cần quan tâm đến \"E — Railway Logs và retention của provider\"”. Ghi nhận E là OUT OF SCOPE theo ý kiến Owner: không đưa quản trị, giám sát, cấu hình, đo thời hạn lưu, hoặc yêu cầu kiểm thử retention nội bộ Railway Logs thành chức năng hay gate nghiệm thu riêng của OGK; không chọn gói dựa trên retention log, không yêu cầu chứng minh xóa log do provider tự sinh. Chỉ giữ ghi chú minh bạch rằng provider có thể xử lý metadata/log theo chính sách riêng, không tuyên bố không có log hoặc đã xóa vật lý. Điều chỉnh này KHÔNG bãi bỏ II.1–II.8, NT2/F3/F4/F5, 2D.1–2D.3, hoặc nghĩa vụ không phát tán dữ liệu cấm: OGK vẫn sanitize stdout/stderr/build log/error, không ghi raw request/response, credential/key, activity/report/audit vào log vận hành; AuditEntry nghiệp vụ F4 giữ nguyên; giảm dữ liệu nhạy cảm trong URL/header và kiểm soát lookup do Backend tạo. Không triển khai log forwarding bên thứ ba. Các biện pháp kiểm soát dữ liệu do OGK phát sinh thuộc scope sản phẩm, không phải quản lý log của Railway. Case 2D.4-15 và -16 chỉ kiểm tra phần dữ liệu/log/lưu lượng do OGK kiểm soát; case 2D.4-17 loại khỏi nghiệm thu (OUT OF SCOPE, không PASS). Case 2B-08 và các yêu cầu log trước đây được hiểu theo phạm vi OGK kiểm soát, không yêu cầu kiểm chứng TTL hoặc truy xuất log nội bộ Railway. Retention dữ liệu nghiệp vụ 90 ngày và các TTL Q4 khác không đổi.

Cloud Backup vẫn không thuộc MVP. Persistent Volume là lưu trữ chính. Không tự bật backup chứa activity hoặc tạo backup service. Người triển khai chịu trách nhiệm bản sao hạ tầng, quyền, retention/xóa và restore gate; chỉ đưa database phục hồi vào hoạt động khi xác minh generation/cutoff hiện hành từ nguồn tin cậy không rollback cùng snapshot, áp dụng retention và chống hồi sinh; không chứng minh được thì không phục hồi activity cũ. Test bằng stale synthetic fixture, không xây tính năng restore. Không cam kết xóa vật lý tuyệt đối khỏi provider/SSD/bản sao.

Trạng thái lịch sử tại thời điểm duyệt 2D.4 — II.9 PARTIAL: 2D.1–2D.4 đã hoàn tất review từng nhóm và Owner duyệt phạm vi A–J (2D.4 E ngoài phạm vi theo Owner); chờ vòng tổng kết/phê duyệt II.9 riêng. KHÔNG tự phê duyệt toàn bộ II.9, Nguyên tắc II, III–V hoặc Constitution/Spec/Plan. Q1–Q5 OPEN, II.4 vẫn có điều kiện xác nhận giảng viên (PaaS/DNS và phạm vi hạ tầng). Chỉ dữ liệu giả lập trong lab có đồng ý. Chưa xác minh Railway Project/gói/vùng/domain/backup/permissions hoặc DNS provider thực tế; GitHub private đã xác minh, Actions permissions/cache chưa xác minh. Không implementation, CI, deploy, test hoặc speckit-analyze.

### Provider inventory
All data in Cloud Lab must be synthetic/consented. Each provider's own terms, technical processing and retention are not OGK application retention. No live provider settings were verified except GitHub repository visibility. Provider policy links below are references from the review, not evidence of account configuration or new TTL approvals. No provider receives data for independent advertising/behavioral analytics/AI training through OGK.

| ID | Component / provider | Data received or processed | Purpose / authorized access | Protection | Lifecycle / deletion / responsibility |
|---|---|---|---|---|---|
| INF-01 | Railway Compute | source, commit SHA, dependency/build config, API request/response including auth/session and authorized business data, decrypted report data in RAM, deployment/metrics metadata | build and run Backend; authorized Server, operator and infrastructure provider under its terms | field encryption, RBAC/ownership, scoped runtime and network | authorized persistent fields follow Server inventory; transient business processing; deployment lifecycle per provider; operator controls source/deploy; no runtime/build copy of activity |
| INF-02 | Railway Persistent Volume | SQLite DB, WAL, SHM; approved Server fields | primary durable storage; authorized Server and infrastructure access | AES-GCM sensitive fields, ACL, no public DB | activity max 90 days from ts and Hybrid; Q4 other fields; operator manages detached volumes/copies; no physical erasure claim |
| INF-03 | Railway Variables | candidate data-encryption/session/device-token/enrollment-HMAC/policy-signing keys if needed; DATABASE_URL, APP_ENV, PUBLIC_BASE_URL, LOG_LEVEL | supply scoped runtime configuration; authorized deploy/runtime and provider operations | environment variable management; assess Sealed Variables; no source/DB/log/image secrets | Q4/Plan key lifecycle; review old deployments on rotation; operator manages secrets; sealed values still available to runtime/build |
| INF-04 | Railway Edge | IP/port, Host/SNI, method/path, request/response headers/body, request ID, user-agent, time/region/size/status/latency | TLS termination, routing, protocol delivery; provider can process plaintext at termination | TLS >=1.2 + CA/hostname/expiry and Agent pinning; minimize URL/header data; trusted proxy IP | transient/network processing; provider metadata governed by provider; do not claim E2E TLS to FastAPI or provider erasure; no provider-log-retention requirement |
| INF-05 | Railway Logs — E EXCLUDED | provider may generate build/runtime/HTTP/DNS/metrics/admin metadata; exact retention/config not evaluated as OGK requirement | provider operations; authorized operator/provider under terms | OGK-generated output/error/build log sanitized, no prohibited data; provider-owned logs not an OGK feature | OUT OF SCOPE: no separate provider retention review/configuration/verification gate; do not claim absence or erasure; Q4 OGK-owned logs and F4 AuditEntry remain |
| INF-06 | Railway infrastructure backup/snapshot if any | volume/database copies incl metadata | operator-managed infrastructure only | operator controls access, verify restore gate | no OGK Cloud Backup/Restore; retention/deletion of any copies is operator responsibility; no restore of activity without trusted current deletion state; no new TTL |
| INF-07 | configured DNS Resolver — not selected | QNAME, QTYPE, QCLASS, network IP/port, time, flags, necessary EDNS, response code/answer | resolve allowed domains only; DNS proxy and selected resolver | local filtering first, minimize EDNS, no OGK identifiers, DoH/DoT candidate; no unauthorized fallback; NT6 | DNS processing/cache TTL; provider policy reviewed on selection Q3/Plan, no verified per-child erasure API; no raw DNS history in OGK; candidate Quad9/Cloudflare/Google only |
| INF-08 | TLS CA / CT logs — Railway expected Let's Encrypt | server domain, public key, challenge/validation data, connection metadata, serial, validity, issuer, CT certificate metadata | issue and verify public cert; CA/CT ecosystem | HTTPS/ACME trust; use generic server domain with no child/device ID | validity/renewal/revocation and CT public history distinct from deletion; exact pin rotation Plan; no activity/credentials/DB sent |
| INF-09 | GitHub repository | code, docs, commit SHA, author/committer/time, issue/PR/comment, developer account metadata, synthetic fixtures | source control; authorized repository roles and provider | private repo, minimal access, no sensitive DB/secret or real activity in Git | repository/history/provider lifecycle; deletion may require history remediation, revoke leaked secrets first; operator manages clones |
| INF-10 | GitHub Actions | workflow, code, scoped GITHUB_TOKEN, dependencies/cache, build/test logs/results, artifact/checksum/run metadata | build/test only under separate authorization | least privilege, fixture/test keys, no real DB/runtime key, pinned deps, sanitized logs | provider/configurable artifact/log/cache lifecycle; no selected TTL; delete artifacts/runs/cache as authorized, operator handles downloads |
| INF-11 | Package registry (PyPI candidate; other registry only if reviewed) | package/version, request URL, IP, user-agent, TLS/ download metadata | obtain dependencies during build | trusted registry, version/hash verification, dependency telemetry review, no runtime arbitrary downloads | provider policy; exact field TTL not verified, no OGK deletion API; no child/usage data transferred |

### Scope and sources
- Railway: https://docs.railway.com/volumes ; https://docs.railway.com/volumes/reference ; https://docs.railway.com/volumes/backups ; https://docs.railway.com/variables ; https://docs.railway.com/networking/edge-networking ; https://docs.railway.com/networking/public-networking/specs-and-limits ; https://railway.com/legal/dpa .
- DNS candidates (not selected): https://quad9.net/privacy/policy/ ; https://developers.cloudflare.com/1.1.1.1/privacy/public-dns-resolver/ ; https://developers.google.com/speed/public-dns/privacy .
- CA: https://letsencrypt.org/privacy/ ; https://certificate.transparency.dev/ .
- GitHub: https://docs.github.com/en/actions/administering-github-actions/usage-limits-billing-and-administration ; https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository ; https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions .
- Package registry: https://pypi.org/policy/privacy/ ; https://pip.pypa.io/en/stable/topics/secure-installs/ .
No commitment to provider-specific retention numbers, exact account configuration, DNS provider, new service, or physical payload schema. Verify selected provider scope when needed for implementation; no standalone review of Railway Logs/retention per E.

