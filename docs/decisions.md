# OpenGuard Kids — Decision & approval log

## I-01 — Minh bạch và quyền tham gia
- Date: 2026-12-05 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — chỉ Nguyên tắc I và thiết kế nội bộ Agent.
- Quyết định nguyên văn: “Duyệt nguyên tắc 1, kiến trúc 3 tầng và đáp ứng đề bài giảng viên đưa ra”.
- Baseline: `c6f432ebf1353b6bbfd28221f86a43a49d3d7a56`.
- Giữ 5 thành phần cấp đề bài; Core Service (LocalSystem), Status UI, Child Dashboard (hai tiến trình Standard User thuộc Tray UI Subsystem). Không đổi stack, Server, Dashboard phụ huynh hoặc kho dữ liệu.
- F5 giữ nguyên: không chạy ẩn; mất hiển thị thì dừng thu thập và hạn chế; phục hồi UI công khai có giới hạn; nếu không thể hiển thị Agent tự dừng an toàn. Đóng/lỗi Dashboard không gián đoạn nếu Status UI còn hiển thị và gate an toàn đạt. Không chống gỡ kiểu mã độc, Administrator gỡ bình thường.
- Trace: NT1/NT3/NT4/NT5/F5, FR-001/008, AC-001/008, T007/T009/T018/T020. Không thay đổi ID. Chưa nghiệm thu Windows.
- Rà soát tài liệu: bổ sung câu AC-019/020/036 vào spec từ tiêu chí đã có trong T088–090; không mở rộng scope.
- Open: II–V, Q1–Q5, full Specification/Plan approval, Specify CLI và native acceptance. Không khẳng định giảng viên đã duyệt hoặc sản phẩm đã nghiệm thu. Không code, CI/deploy.

## Constitution approval status
| Principle | Status |
|---|---|
| I. Minh bạch và quyền tham gia | APPROVED (I-01) |
| II. Tối thiểu dữ liệu và quyền riêng tư | PARTIAL — II.7 APPROVED; II.10 MVP APPROVED (Q5 OPEN); II.8 HYBRID APPROVED (Q4 OPEN); II.1–II.3 APPROVED (II-2A); II.5–II.6 APPROVED (II-2C); II.4 APPROVED BY OWNER (II-2B, instructor confirmation pending; no Cloud Backup feature), II.9 PENDING |
| III. An toàn, đồng ý, quyền hạn tối thiểu | PENDING |
| IV. Kiểm thử trước và bằng chứng trung thực | PENDING |
| V. Kiến trúc đơn giản, module rõ ràng | PENDING |

## II-07 — II.7: Minh bạch thời hạn lưu trữ
- Date: 2026-12-05 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — chỉ II.7, không duyệt toàn bộ Nguyên tắc II.
- Quyết định nguyên văn: “Review Nguyên tắc II: II.7 — Duyệt; II.8 — Tiếp tục thảo luận; II.10 — Tiếp tục thảo luận. Ý kiến: sử dụng Deletion Genểnation để ngăn dữ liệu xuất hiện trở lại thì nó phát sinh nhiều phiên bản dữ liệu đúng ko, làm rõ ưu điểm và nhược điểm? Đề bài yêu cầu DNS chỗ nào mà dẫn đến phân tochs như vậy? Chỉ ghi nhận các nội dung được duyệt, chưa tự phê duyệt toàn bộ Nguyên tắc II.”
- Baseline: `27ab529c1b9a42515135af695e09c7f5cca63ace`.
- Phạm vi II.7: retention tối đa 90 ngày từ ts; hiển thị thời gian còn lại và ngày giờ hết hạn cho parent/child-view; parent được chủ động xóa dữ liệu hoạt động thuộc scope; tự dọn Server/Agent, kiểm tra offline/startup, không sử dụng hoặc gửi sự kiện hết hạn, không gia hạn do đồng bộ trễ. Tính expiry từ ts, giữ schema F3 đúng 7 trường. 
- Trace: F3, FR-029/AC-029/T075/T082; không thêm ID hoặc đánh dấu test PASS.
- II.8 — DISCUSSION: yêu cầu F3 xóa Server/Agent vẫn giữ; Deletion Generation hiện chỉ là ứng viên, không được coi là đã duyệt. Q4 còn mở về đồng bộ, ACK, mất dữ liệu mới offline, backup, quota, audit/consent/receipt.
- II.10 — DISCUSSION: F2 bắt buộc DNS proxy; F3 yêu cầu biểu đồ thời lượng ngày/tuần và top 10 miền, không chỉ định metric xếp hạng miền. Phương án đếm truy vấn DNS, không suy diễn duration từ DNS, là đề xuất kỹ thuật trong Q5, chưa duyệt.
- II.1–II.6, II.9 chưa có quyết định phê duyệt riêng. III–V, Q1–Q5, full Constitution/Specification/Plan, CLI và native acceptance vẫn mở. Không code, CI/deploy.

## II-10 — II.10: Thống kê DNS cho MVP
- Date: 2026-12-07 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — thống kê theo số truy vấn DNS cho MVP; xác nhận tiêu chí Top 10 tại Q5, chưa đóng Q5.
- Quyết định nguyên văn: “Review Nguyên tắc II: II.8 — Tiếp tục thảo luận; II.10 — Duyệt thống kê theo số truy vấn DNS cho MVP, xác nhận tiêu chí Top 10 tại Q5. Chỉ ghi nhận các nội dung được duyệt.”
- Baseline: `7e42c44467b7d37dbcbe44a755021cdf82a7bfe6`.
- Thống kê số truy vấn DNS quan sát được theo tên miền, phân biệt với thời lượng sử dụng ứng dụng; không suy diễn thời lượng website, lượt truy cập hoặc số trang xem. Giữ schema F3, không bổ sung Browser Extension hay thu thập dữ liệu ngoài phạm vi.
- F2 bắt buộc DNS proxy; F3 yêu cầu Top 10 tên miền nhưng không quy định metric. Xác nhận tiêu chí Top 10 tại Q5; không khẳng định giảng viên đã duyệt.
- Trace: FR-027/AC-027/T073/T080; không thêm ID hoặc test PASS.
- II.7 giữ nguyên; II.8/Deletion Generation chưa duyệt, Q4 mở; II.1–II.6, II.9 và III–V chờ duyệt. Không phê duyệt toàn bộ Constitution/Specification/Plan; không code, CI/deploy.

## II-08 — Hybrid Deletion Generation
- Date: 2026-12-07 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — phương án II.8; Q4 OPEN.
- Quyết định nguyên văn: “chốt. Hybrid Deletion Generation”.
- Baseline: `b0376b9dba0541e4901c0b51218efc67967e7792`.
- Hybrid Deletion Generation: mỗi trẻ có generation hiện hành và deleted_through (mốc xóa UTC do Server xác định); không lưu nhiều phiên bản lịch sử, không thêm trường vào ActivityEvent. Server tăng generation và cập nhật mốc xóa không lùi trong giao dịch xóa. Agent nhận trạng thái mới trước upload, loại dữ liệu trước hoặc tại mốc xóa, chỉ chuyển sự kiện mới được xác minh đáng tin cậy sang lô thế hệ hiện hành. Server kiểm tra độc lập generation, cutoff, thời hạn 90 ngày, scope và idempotency. Dùng mốc giờ Server đã xác thực kết hợp monotonic clock và kiểm tra sai lệch; không chuyển sự kiện nếu không chứng minh được nằm hoàn toàn sau mốc xóa (kể cả khoảng thời lượng vắt qua mốc, reboot, mất anchor hoặc clock rollback). Không cam kết giữ mọi dữ liệu mới khi thời gian không đáng tin. Hiển thị ACK từng thiết bị; chỉ xác nhận hoàn tất khi Server và tất cả Agent liên quan đã xác nhận. Không cho backup/retry làm hồi sinh dữ liệu; chi tiết backup, TTL metadata, audit/consent, quota, phạm vi xóa và protocol/clock tolerance chờ Q4. Không lưu nội dung hoạt động trong metadata chống hồi sinh.
- Trace: F3, FR-029/AC-029/T075/T082 và offline sync FR-012. II.7, II.10 giữ nguyên, Q5 mở. II.1–II.6, II.9 và III–V chưa duyệt; không phê duyệt toàn bộ Constitution. Chưa triển khai hoặc kiểm thử.

## II-2A — Phạm vi thu thập và cấu trúc dữ liệu
- Date: 2026-12-07 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — II.1, toàn bộ đề xuất II.2, II.3.
- Quyết định nguyên văn: “Review 2A — II.1: Duyệt; II.2: Duyệt toàn bộ phương án đề xuất; II.3: Duyệt. Chỉ ghi nhận các nội dung được duyệt, đồng bộ tài liệu GitHub, chưa phê duyệt toàn bộ Nguyên tắc II.”
- Baseline: `a225d4368f9fdafd3777bb0ffb2da4cd0d13caf3`.

II.1: phân loại A (ActivityEvent, tối đa 90 ngày), B (xử lý tức thời: PID, đường dẫn executable chỉ để hash, SHA-256 ứng dụng kiểm tra, trạng thái lock/idle, DNS name đầy đủ chỉ để phân giải/đối chiếu F2; không lưu lịch sử các trường này), C (quản trị: tài khoản, thiết bị, fingerprint digest, policy gồm hash danh sách, audit IP thay đổi luật, metadata đồng bộ/xóa tối thiểu; inventory riêng, TTL chờ Q4). Thu thập tối thiểu ngay tại nguồn, kiểm tra trước lưu cục bộ, upload và ghi server; không dùng bảng phụ để mở rộng theo dõi.

II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo quota hoạt động thiết bị riêng, không cộng thời lượng trùng. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.

II.3: không triển khai đọc nội dung tài liệu/tin nhắn/email, title, full URL, keystroke, screenshot, lịch sử trình duyệt, clipboard, microphone/webcam hoặc giải mã HTTPS để giám sát. Kiểm soát nhiều lớp từ source, privacy boundary, cache, transport, server đến audit; lỗi chỉ log mã lỗi, thời điểm, component và scope tối thiểu; không log nguyên payload, debug/crash dump hoặc backup chứa nội dung bị cấm. Test bằng fixture giả lập và review source/dependencies, DB/cache/log/traffic/backup, không thử trẻ thật.

- Trace: FR-002/007/016/021/026, AC tương ứng và T008/019/033/039/044/049/071/078. 22 case 2A là case thiết kế dưới AC hiện có, không thêm FR/task. Giữ II.7/8/10; II.4–II.6, II.9, III–V, Q1–Q5 chưa duyệt. Không khẳng định giảng viên đã duyệt các diễn giải kỹ thuật; không triển khai hoặc test.

## II-2C — Bảo mật và minh bạch
- Date: 2026-12-07 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — toàn bộ phương án II.5.1–II.5.9 và II.6.1–II.6.6.
- Quyết định nguyên văn: “Review 2C — II.5: Duyệt toàn bộ phương án; II.6: Duyệt toàn bộ phương án. Chỉ ghi nhận các nội dung được duyệt, đồng bộ tài liệu GitHub, chưa phê duyệt toàn bộ Nguyên tắc II.”
- Baseline: `70197994bf99ac3fd41ae57cf52bc14db3eafece`.

II.5.1–II.5.9: chọn Argon2id với salt riêng, mật khẩu tối thiểu 10 ký tự, khóa tài khoản 15 phút sau 5 lần sai và rate limit theo IP. Session 12h, cookie HttpOnly/Secure/SameSite=Lax, logout thu hồi phía server, CSRF cho thao tác ghi bằng session. Agent credential độc lập, access 15 phút gắn device_id, thu hồi thiết bị và Refresh Token Rotation: token cũ không dùng lại sau rotation; Server lưu digest/hash, Agent bảo vệ refresh credential bằng DPAPI. TLS 1.2+ với xác minh chứng chỉ và certificate pinning, không fallback không an toàn. AES-256-GCM cho trường nhạy cảm, nonce không lặp với cùng khóa, thư viện chuẩn; khóa Server từ môi trường và khóa Agent bảo vệ DPAPI theo danh tính Service kết hợp ACL, hai khóa độc lập, không hardcode. Không lưu password/token/key thô trong DB server hoặc log/source. Mã hóa subject ứng dụng/miền, định danh cá nhân nhạy cảm, yêu cầu/phản hồi, trường audit nhạy cảm gồm IP; các ID/thời điểm dùng truy vấn vẫn cần bảo vệ ACL/quyền truy cập và mã hóa ổ đĩa nếu có. Giải mã/tổng hợp trong bộ nhớ sau khi kiểm tra scope, không tạo lịch sử plaintext. RBAC parent/child-view/admin + ownership tại tầng truy vấn (IDOR), thiết bị chỉ scope đã ghép; parent quản lý con mình; child-view chỉ xem dữ liệu/chính sách/audit của mình và gửi yêu cầu; admin ứng dụng quản trị theo nhiệm vụ, mặc định không xem lịch sử hoạt động, sửa luật hay xóa dữ liệu. Windows Standard User không được ghi cấu hình/cache ProgramData, SYSTEM/Administrators được ghi, giữ quyền gỡ bình thường. TOTP vẫn BONUS. Không tuyên bố chống được OS Administrator hoặc Server đã bị xâm phạm. Chi tiết key lifecycle, pin rotation, refresh TTL/rotation recovery, xác thực child-view và danh mục field mã hóa chính xác chờ Q4/Plan và II.9.

II.6.1–II.6.6: Shared Report Engine/hợp đồng báo cáo chung cho parent và child-view đúng scope, cùng dữ liệu đã đồng bộ, kỳ báo cáo và múi giờ; khác cách trình bày và quyền thao tác. Child UI thân thiện, xem ngày/tuần, top 10 ứng dụng, top 10 miền theo số truy vấn DNS (II.10, tiêu chí Q5), số lần/lý do chặn, yêu cầu/phản hồi, chính sách và audit gồm actor, ts, IP nguồn thay đổi luật, giá trị cũ/mới. Không thu thập thêm dữ liệu. Khi offline hiển thị rõ last sync và tách dữ liệu cục bộ chưa đồng bộ khỏi snapshot đồng bộ gần nhất; không hứa bằng nhau tức thời; so sánh parity trên cùng dữ liệu hợp lệ đã đồng bộ, hội tụ sau sync thành công. Áp dụng retention II.7 và Hybrid Deletion II.8 trước khi hiển thị/đồng bộ; invalidate/recompute aggregate/cache để không hồi sinh dữ liệu; không giữ plaintext history phục vụ báo cáo. Chi tiết cache, offline scope/xác thực và timezone/multi-device/Top 10 chờ Q4/Q5/Plan.

- 30 case 2C mapped vào AC/task hiện có; không thêm FR/AC/task ID. II.4 và II.9 pending; I và các phần II đã duyệt trước giữ nguyên; III–V, Q1–Q5 vẫn mở. Chưa hiện thực, CI, deploy hoặc native acceptance; không thay thế xác nhận giảng viên.

## II-2B — Discussion update (2026-12-07)
- Status: DISCUSSION ONLY — II.4 chưa được Owner phê duyệt; không thay đổi Constitution v0.1.6 hoặc yêu cầu/AC/task.
- Ý kiến nguyên văn: “gửi dữ liệu đến bên thứ 3 ở đây là một tổ chức khác, còn các điểm cần thiết để triển khai thì bắt buôc phải có như deploy BE lên cloud, lưu database lên các service lưu trữ, phân giải DNS ....”
- Owner yêu cầu tiếp tục thảo luận, chỉ ghi nhận phê duyệt đã có; không ratify toàn bộ II. Baseline: `25e55b3b6344dbd3d6203621b501ad17e30bd12e`.
- Cách hiểu đang thảo luận: phân biệt nhà cung cấp hạ tầng xử lý theo mục đích vận hành OGK với bên nhận dữ liệu để sử dụng cho mục đích độc lập (quảng cáo, analytics hành vi, bán/chia sẻ, huấn luyện AI). Không mặc định cấm cloud hosting/database/storage hoặc phân giải DNS; cũng không mặc định cấp quyền cho mọi nhà cung cấp hay coi họ không phải bên thứ ba.
- Căn cứ đề bài: trang 2 danh mục cấm gửi dữ liệu tới dịch vụ bên thứ ba; trang 3 cho phép LAN hoặc VPS lab, yêu cầu SQLite/WAL + SQLAlchemy; F2 trang 6 yêu cầu DNS proxy. Không có ngoại lệ rõ ràng cho xử lý thuê ngoài, managed DB hoặc public DNS. Cần xác nhận cách hiểu với giảng viên trước khi chọn nhà cung cấp có xử lý dữ liệu và trước nghiệm thu Internet; không tự đổi stack DB.
- Phương án cần review tiếp (chưa duyệt): cloud BE và SQLite trên persistent storage do nhóm kiểm soát; managed DB/storage nếu tương thích stack và phạm vi được xác nhận; DNS upstream cấu hình rõ chỉ phục vụ phân giải, không đính kèm định danh hoặc event history, không fallback ngoài cấu hình; hạn chế telemetry, kiểm soát egress của OGK, mã hóa/phân quyền/retention/hybrid deletion và backup; không làm ảnh hưởng NT6. Lab cô lập dùng cho test, không mặc định là chế độ vận hành duy nhất. Nhà cung cấp, lưu log, retention và xóa bản sao cần review II.9/Q4/Plan; DNS nghiệm thu Q3.
- Giữ nguyên II.1–II.3, II.5–II.8, II.10 MVP đã duyệt (8/10); II.4 và II.9 chưa duyệt, Q1–Q5 mở. Không triển khai, CI hoặc deploy.

## II-2B — Railway deployment review (2026-12-07)
- Status: DISCUSSION ONLY — không phê duyệt II.4, không đổi Constitution v0.1.6.
- Ý kiến nguyên văn: “Cloud sẽ dùng triển khai Source BE và database SQLite và SQLAlchemy triển khai qua railway. đánh giá phương án này có gì mâu thuẫn với đề bài ko”.
- Baseline: `a450337fdedec8bf03109951f22e07bed7b3e41d`.
- Đối chiếu nguồn đề bài trang 1–3, 6–7: Python 3.11+, FastAPI/Uvicorn, SQLite/WAL, SQLAlchemy, LAN hoặc VPS lab; HTTPS/TLS 1.2+, certificate pinning, AES-GCM, retention 90 ngày và xóa cả Server/Agent. Railway PaaS tương thích stack và mô hình server từ xa về kỹ thuật, nhưng đề bài không nêu rõ PaaS/provider processing là ngoại lệ cho danh mục cấm gửi dữ liệu tới dịch vụ bên thứ ba. Xác nhận giảng viên về cách hiểu trước triển khai ngoài lab; chỉ dữ liệu giả lập và môi trường có đồng ý.
- Phương án đang review (chưa duyệt): một Railway service chạy FastAPI/Uvicorn, một persistent volume mount /data, SQLAlchemy URL sqlite:////data/openguard.db, SQLite WAL; DB/WAL/SHM trên cùng volume; migration/runtime init sau mount, không lưu DB trong git/build image/ephemeral filesystem, không public DB. Một replica và ban đầu một Uvicorn worker; kiểm thử contention, transaction, restart/redeploy và idempotency. Railway volumes không hỗ trợ replicas và có downtime khi redeploy; Agent dùng offline queue và hybrid sync. Không bật Serverless/app sleep để hỗ trợ heartbeat 60s và WS command <5s; cần đo latency thực, policy <=60s, không cam kết uptime. DNS proxy vẫn tại Windows, upstream chưa chốt.
- Bảo mật: Railway public edge kết thúc TLS, hỗ trợ TLS 1.2/1.3 và WebSocket; chứng chỉ được thay định kỳ. Cần thiết kế pinning và cập nhật pin xác thực, kiểm thử sai pin/rotation, không bỏ certificate validation/pinning; nếu yêu cầu TLS tới chính OGK process thì cần phương án khác hoặc xác nhận giảng viên về edge. Xác minh IP nguồn tin cậy cho audit/rate limit; AES-256-GCM cấp ứng dụng, khóa trong variables riêng, không log dữ liệu/credential, RBAC, tối thiểu quyền Railway project. Nhà cung cấp vẫn có thể xử lý dữ liệu và dùng subprocessors; DPA không chứng minh đã ký hay bảo mật tuyệt đối. Kiểm kê provider/log/region/access trong II.9/Q4/Plan.
- Backup: Railway volume snapshot có thể gồm SQLite cũ; tài liệu công bố lịch daily giữ 6 ngày, weekly 27 ngày, monthly 89 ngày; restore tạo volume mới và giữ volume cũ. TTL snapshot không tự bảo đảm F3 hoặc xóa ngay theo yêu cầu. Đề xuất không bật backup chứa activity trước khi chốt Q4; nếu dùng cần quản lý bản sao, xóa/expiry, restore fence với deletion watermark/generation không rollback cùng snapshot, kiểm tra WAL/SHM, tuyệt đối không hồi sinh dữ liệu. Không đổi yêu cầu II.7/II.8.
- Tiêu chí đề xuất cho Plan (NOT RUN): deploy/redeploy persistence, WAL/concurrency, TLS/pin rotation, WS latency và heartbeat, mất kết nối/recovery, review provider log và quyền truy cập, xóa 90 ngày/manual + restore không hồi sinh. Không tự đổi stack hay chọn plan/region/domain; chưa tạo Railway project, chưa deploy, chưa chạy CI/test.
- Nguồn kỹ thuật Railway kiểm tra ngày 2026-12-07: https://docs.railway.com/volumes ; https://docs.railway.com/volumes/reference ; https://docs.railway.com/volumes/backups ; https://docs.railway.com/networking/public-networking/specs-and-limits ; https://docs.railway.com/networking/edge-networking ; https://docs.railway.com/deployments/serverless ; https://railway.com/legal/dpa .
- II.4 DISCUSSION, II.9 PENDING; 8/10 nội dung II đã duyệt trước giữ nguyên, Q1–Q5 OPEN.

## II-2B — Certificate pinning clarification (2026-12-07)
- Status: DISCUSSION ONLY — II.4 chưa duyệt; giữ II.5/FR-038 đã duyệt, Constitution v0.1.6.
- Ý kiến nguyên văn: “Certificate Pinning đề bài yêu cầu ntn?”
- Baseline: `982f9b54bf3b46609aa57df5bce8a191defd5d3c`.
- Nguồn đề bài trang 7, F5, Kênh truyền (bản trích xuất dòng 280–282): “TLS 1.2+ (có thể dùng CA tự ký trong môi trường phòng lab); agent ghim chứng chỉ (certificate pinning) và từ chối kết nối khi không khớp.” Đây là yêu cầu bắt buộc đối với Agent; CA tự ký lab tùy chọn; không chỉ định thuật toán, loại pin, rotation, hoặc yêu cầu TLS termination trực tiếp tại tiến trình backend.
- FR-038/AC-038, 2C-08 hiện giữ nguyên: kiểm tra TLS >=1.2, pin đúng/sai, không downgrade hoặc bỏ pin khi lỗi. Không coi TLS/CA validation đơn thuần là pinning.
- Railway docs xác minh ngày 2026-12-07: Public HTTPS edge dùng Let's Encrypt ECDSA, chứng chỉ 90 ngày, tự renew khi còn 30 ngày, không hỗ trợ external SSL certificate ở Public HTTPS Networking; TLS kết thúc tại edge. Không có cam kết giữ nguyên public key qua renewal trong tài liệu đã kiểm tra. Pin leaf fingerprint dễ demo nhưng đổi khi cert đổi; pin SHA-256 SPKI của leaf bền hơn nếu key giữ nguyên, vẫn có thể đổi. Cả hai phải bổ sung vào kiểm tra CA/hostname/hạn chứng chỉ chuẩn, với pin provision qua kênh quản trị đáng tin; không tự học pin mới từ kết nối bị từ chối.
- Đề xuất thảo luận, chưa duyệt: Railway public HTTPS + leaf SHA-256 pin cho lab/MVP, cập nhật có xác thực qua quản trị/Agent release trước hoặc sau rotation; SPKI + backup pin nếu giảng viên chấp nhận và xác minh được key lifecycle. Pin áp dụng trên chính HTTPS/WSS connection trước gửi credential/event. Pin mismatch đóng kết nối, báo lỗi tối thiểu rõ ràng, offline queue và policy theo Q2 đã/chờ duyệt, không fallback HTTP hoặc TLS không pin. Nếu yêu cầu end-to-end TLS tới OGK process hoặc ổn định key do nhóm quản lý, đánh giá TCP Proxy + TLS termination tại ứng dụng/reverse proxy riêng; chưa xác minh khả năng triển khai thực tế, không chọn thêm kiến trúc.
- Kiểm thử đề xuất cho Plan: pin đúng + TLS chuẩn, cert hợp lệ cùng hostname nhưng sai pin (lab CA test), TLS cũ, cert hết hạn/hostname sai, cả REST và WSS, rotation được ủy quyền, offline sync/recovery, không gửi secrets hoặc event khi mismatch. NOT RUN.
- Nguồn ngoài: https://docs.railway.com/networking/public-networking/specs-and-limits ; https://docs.railway.com/networking/domains/working-with-domains ; https://docs.railway.com/networking/edge-networking ; https://docs.railway.com/networking/tcp-proxy ; https://cheatsheetseries.owasp.org/cheatsheets/Pinning_Cheat_Sheet.html .
- II.4 DISCUSSION, II.9 PENDING, 8/10 approved trước giữ nguyên; Q1–Q5 OPEN. Không tạo Railway project/deploy, không hiện thực hoặc kiểm thử.

## II-2B — Cloud Lab infrastructure selection (2026-12-07)
- Status: OWNER SELECTED RAILWAY CLOUD LAB ONLY — II.4 DISCUSSION, II.9 PENDING.
- Quyết định nguyên văn: “sử dụng Railway làm cloud lad” (Cloud Lab).
- Baseline: `9a5eaa81f3a2013ce42f4be88f8ddc3e0a8f1f59`.
- Owner chốt Railway làm Cloud Lab cho OGK-Server (FastAPI/Uvicorn, Python 3.11+, SQLite + WAL + SQLAlchemy, persistent volume). Giữ khả năng chạy Local/LAN bằng cùng source, chỉ khác cấu hình môi trường, để phát triển và nghiệm thu theo đề bài. Railway là PaaS, không phải VPS truyền thống; cần xác nhận giảng viên chấp nhận PaaS thay VPS lab và ranh giới xử lý dữ liệu bên ngoài. Chỉ dữ liệu giả lập trong lab có đồng ý; không deploy production. Phương án kỹ thuật dự kiến: 1 service/replica, volume /data cho SQLite/WAL/SHM, không public DB; xác minh persistence, concurrency, HTTPS/WSS, TLS >=1.2, pinning trên Agent và rotation, heartbeat 60s, policy <=60s, command <5s, reconnect, retention/Hybrid Deletion và backup/restore. Chi tiết cấu hình, chi phí/gói, vùng, domain, provider logs/access, DNS upstream, vòng đời pin và backup chưa được chốt; Q1–Q5 vẫn OPEN. Quyết định chỉ lựa chọn hạ tầng Cloud Lab, không phê duyệt II.4 hoặc II.9, không phê duyệt toàn bộ Constitution/Plan; không tạo project, deploy, CI hoặc chạy test.

## II-2B — Owner approval (2026-12-07)
- Status: APPROVED BY OWNER — II.4.1–II.4.10 theo phương án điều chỉnh, có điều kiện xác nhận giảng viên; Cloud Backup không thuộc MVP.
- Quyết định nguyên văn: “Review 2B — II.4: Duyệt toàn bộ phương án điều chỉnh II.4.1–II.4.10, xác nhận phạm vi hạ tầng với giảng viên. Ý kiến: notes: Cloud Backup khi triển khai sẽ không có chức năng này, người triển khai chịu trách nhiệm.. Chỉ ghi nhận các nội dung được duyệt, đồng bộ tài liệu GitHub, chưa phê duyệt toàn bộ Nguyên tắc II.”
- Baseline: `b82d30f1059400480d9c71dfaa78e6ba82fe2cfd`.

II.4.1–II.4.10: giữ nguyên Danh mục cấm của đề bài (không gửi dữ liệu tới dịch vụ bên thứ ba). Owner duyệt cách diễn giải có điều kiện: phân biệt hạ tầng kỹ thuật cần thiết cho OGK với tổ chức khai thác dữ liệu cho mục đích riêng. Railway Cloud Lab chạy OGK-Server (FastAPI/Uvicorn, Python 3.11+, SQLite WAL + SQLAlchemy trên Persistent Volume); giữ Local/LAN cùng source. DNS Resolver chỉ phục vụ phân giải tên miền được phép qua DNS proxy cục bộ; xử lý chặn trước khi forward, không đính kèm child_id, device_id, fingerprint, lịch sử hoặc credential; không fallback sang upstream ngoài cấu hình. Chỉ truyền dữ liệu tối thiểu cần thiết, dùng đúng mục đích đã xác nhận; không bán/chia sẻ dữ liệu, quảng cáo, analytics hành vi hoặc AI training bên ngoài. GitHub/CI/dependency tooling chỉ source, tài liệu, fixture giả lập và dữ liệu build cần thiết; không gửi lịch sử trẻ/secret. Tài nguyên tĩnh bên ngoài nếu cần phải được kiểm soát, không tracking; ưu tiên đóng gói cục bộ. Kiểm kê provider/luồng dữ liệu, mục đích, quyền, log, retention tại PRIVACY.md (II.9 chưa duyệt). AES-256-GCM, TLS 1.2+, certificate pinning, RBAC, 90 ngày và Hybrid Deletion giữ nguyên. Kiểm soát egress do OGK thực hiện theo allowlist, không mở rộng giám sát toàn máy hoặc ảnh hưởng NT6. Xác minh bằng test và review source, dependency, provider config và lưu lượng lab.

Điều chỉnh Owner về Cloud Backup: KHÔNG tích hợp tính năng Cloud Backup/Restore vào MVP, không có UI/API/lịch tự động sao lưu cloud hoặc tác vụ OGK gọi backup provider. Người triển khai chịu trách nhiệm cấu hình hạ tầng, kiểm tra backup/snapshot tự động của Railway hoặc bản sao do mình tạo, chính sách lưu/xóa, kiểm soát truy cập và phục hồi an toàn. Persistent Volume là lưu trữ chính, không phải tính năng backup. Không tự bật hoặc cấu hình backup chứa activity trong phạm vi OGK. Không miễn trừ II.7/II.8: nếu bản sao/snapshot tồn tại ngoài ứng dụng, không đưa database phục hồi vào hoạt động khi chưa xác minh retention, cutoff/generation hiện hành từ nguồn đáng tin không bị rollback cùng snapshot và không hồi sinh dữ liệu; khi không chứng minh được thì không phục hồi dữ liệu hoạt động cũ. Dùng fixture stale snapshot trong lab để kiểm chứng quy trình/gate, không xây Cloud Backup/Restore. Chi tiết trách nhiệm triển khai, snapshot mặc định/provider, TTL và restore fence vẫn OPEN tại Q4/II.9/Plan; chưa xác minh cấu hình Railway thực tế.

Owner duyệt II.4 có điều kiện xác nhận phạm vi hạ tầng với giảng viên (PaaS thay VPS lab và dữ liệu tối thiểu qua provider/DNS). Không coi Railway/DNS không phải bên thứ ba theo nghĩa tổ chức; không tuyên bố đã được giảng viên chấp nhận. Trước xác nhận, dùng Local/LAN/fixture an toàn cho phần nghiệm thu cần thiết; không tự mở rộng phạm vi xử lý ngoài lab. Chỉ dữ liệu giả lập và môi trường có đồng ý. Provider DNS, pin rotation/TLS termination, gói/vùng/domain, provider log và cấu hình triển khai chưa chốt. Q1–Q5 OPEN. II.9, III–V và toàn bộ Constitution/Plan chưa duyệt; không triển khai/CI/deploy.

- 12 case 2B theo review cuối cùng thay cho danh sách đề xuất 20 case trước đó; điều chỉnh 2B-10 theo phạm vi backup ngoài sản phẩm. Map vào AC/task hiện có; 44 FR, 44 AC, 90 task không đổi. Không phê duyệt toàn bộ II. Không có runtime PASS.
