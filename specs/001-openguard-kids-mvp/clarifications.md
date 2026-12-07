# Clarifications — open decisions

**Status**: OPEN. Đây là các phương án đề xuất để nhóm/giảng viên xác nhận trước hiện thực. Không tự phê duyệt.

| ID | Điểm cần chốt | Đề xuất ban đầu | Gate |
|---|---|---|---|
| Q1 | Quota 3 phút, ân hạn 60 giây và khóa máy vs NT6 | Tách thời điểm hết quota và hết ân hạn; lịch ngoài giờ theo tiêu chí 5 giây. Thử UI hạn chế có đường an toàn trong VM. Chỉ dùng khóa OS nếu chứng minh được tiếp cận khẩn cấp, nếu không xin giảng viên duyệt cách demo tương đương. | US2/US4 lock blocked |
| Q2 | Policy cache hết hạn sau N ngày | N=3 ngày (72h), fail-open có thông báo, không tiếp tục thu sự kiện hoạt động mới trong trạng thái hết hạn; quyền truy cập khẩn cấp luôn có ưu tiên. Đồng bộ lại sau xác thực. | Offline expiry blocked |
| Q3 | Mẫu DNS 50 miền + 20 giáo dục vs phụ lục | 50 miền thử chặn an toàn có đáp án trước, 20 miền giáo dục riêng để đo FP; phụ lục 60 mục là bộ gợi ý, không đánh đồng mẫu. Toàn bộ nhóm nội dung không phù hợp dùng miền trung tính giả lập. | Chốt denominator và fixture |
| Q4 | Xóa toàn bộ dữ liệu và retention audit/consent | Xóa hoạt động, báo cáo, hàng đợi và yêu cầu thuộc trẻ; giữ tombstone tối thiểu không chứa hoạt động để chống hồi sinh trong hạn đã duyệt. Chốt thời hạn audit, consent, receipt và dữ liệu khi thiết bị offline; không nói xóa hoàn tất trước ack. | Data lifecycle blocked |
| Q5 | Nhiều thiết bị, múi giờ và cách tính báo cáo | Múi giờ theo cấu hình của trẻ (mặc định Asia/Ho_Chi_Minh); quota riêng mỗi thiết bị cho MVP, không cộng DNS query thành thời lượng web; top miền theo số truy vấn, ngày/tuần từ thời gian sử dụng ứng dụng. Chốt với giảng viên nếu yêu cầu quota tổng. | Reporting/time semantics |

**Các quyết định triển khai có thể review trong Plan**: Jinja2 + HTMX; IPC được xác thực; đơn điệu cho đo elapsed; SQLAlchemy migration; HMAC/chữ ký theo thiết kế duyệt; cơ chế thông báo policy online để đáp ứng <=60s.

## Partial review II-07 (2026-12-05)
- II.7 approved: retention 90 ngày từ ts, minh bạch countdown/expiry cho parent và child-view, parent xóa chủ động, kiểm tra tự dọn Server/Agent. Không tự đóng Q4.
- II.8 discussion: generation là số thế hệ hiện hành, không phải bản sao dữ liệu; cần cân nhắc ACK, race, backup và mất hoạt động mới khi Agent offline. Chưa chọn phương án.
- II.10 discussion: F2 yêu cầu DNS proxy; F3 top 10 tên miền nhưng không định nghĩa metric. Đề xuất xếp hạng theo số truy vấn và không suy diễn duration từ DNS đang chờ Owner/giảng viên làm rõ Q5. Không đóng Q5.

## Partial review II-10 (2026-12-07)
- II.10 APPROVED cho MVP: thống kê số truy vấn DNS quan sát được, không suy diễn thời lượng website/lượt truy cập/số trang xem. Xác nhận tiêu chí Top 10 tại Q5; Q5 vẫn OPEN, các nội dung khác của Q5 chưa duyệt.
- II.8 vẫn DISCUSSION, Q4 OPEN. II.7 giữ nguyên.

## Partial review II-08 (2026-12-07)
- APPROVED: Hybrid Deletion Generation: mỗi trẻ có generation hiện hành và deleted_through (mốc xóa UTC do Server xác định); không lưu nhiều phiên bản lịch sử, không thêm trường vào ActivityEvent. Server tăng generation và cập nhật mốc xóa không lùi trong giao dịch xóa. Agent nhận trạng thái mới trước upload, loại dữ liệu trước hoặc tại mốc xóa, chỉ chuyển sự kiện mới được xác minh đáng tin cậy sang lô thế hệ hiện hành. Server kiểm tra độc lập generation, cutoff, thời hạn 90 ngày, scope và idempotency. Dùng mốc giờ Server đã xác thực kết hợp monotonic clock và kiểm tra sai lệch; không chuyển sự kiện nếu không chứng minh được nằm hoàn toàn sau mốc xóa (kể cả khoảng thời lượng vắt qua mốc, reboot, mất anchor hoặc clock rollback). Không cam kết giữ mọi dữ liệu mới khi thời gian không đáng tin. Hiển thị ACK từng thiết bị; chỉ xác nhận hoàn tất khi Server và tất cả Agent liên quan đã xác nhận. Không cho backup/retry làm hồi sinh dữ liệu; chi tiết backup, TTL metadata, audit/consent, quota, phạm vi xóa và protocol/clock tolerance chờ Q4. Không lưu nội dung hoạt động trong metadata chống hồi sinh.
- Q4 vẫn OPEN; không đóng Q5 hoặc phê duyệt các nội dung II khác.

## Partial review II-2A (2026-12-07)
II.1–II.3 approved. Foreground/lock/idle, local PSL registrable domain and nullable fields approved by Owner; confirm terminology with instructor if different, Q5 timing/multi-device/Top 10 still open. Q4 TTL and hybrid protocol still open; II.4–II.6/II.9 not approved.

## Partial review II-2C (2026-12-07)
II.5 and II.6 approved. Q4 remains OPEN for refresh lifetime/rotation recovery, key lifecycle, precise encrypted-field inventory, child-view auth, offline/cache and hybrid retention details; technical pin rotation in Plan. Q5 remains OPEN for timezone/multi-device/Top 10. II.4 and II.9 not approved. No new TTL or external DNS decision.

## II-2B — discussion only (2026-12-07)
Owner phân biệt hạ tầng cần thiết (cloud BE, DB/storage, DNS) với tổ chức nhận dữ liệu cho mục đích riêng. Chưa phê duyệt II.4. Xem docs/decisions.md, II-2B. Cần xác nhận với giảng viên ranh giới xử lý dữ liệu thuê ngoài, VPS/managed DB và DNS upstream; giữ SQLite/SQLAlchemy khi chưa duyệt đổi stack. Q3 nghiệm thu DNS và Q4/II.9 provider data inventory, retention/backup còn mở; lựa chọn provider/egress/secret management trong Plan. Không chốt chế độ DNS, nhà cung cấp hoặc phê duyệt thêm yêu cầu; không đóng Q1–Q5.

## II-2B — Railway candidate (2026-12-07; discussion only)
Railway deploy BE + SQLite/SQLAlchemy on persistent volume is a technically compatible candidate, not approved. See docs/decisions.md, Railway deployment review. Confirm PaaS/provider processing interpretation with instructor; retain required pinning despite edge TLS/cert renewal; Q4/II.9 retention, backup restore fence, provider access/logs, key/secret inventory; Q3 upstream DNS scope remains open. Plan must validate persistence, SQLite concurrency, downtime/reconnect and latency; no provider deployment or approval, Q1–Q5 OPEN.

## II-2B — Certificate pinning (2026-12-07; discussion only)
F5 page 7 mandates TLS 1.2+, Agent certificate pinning and reject mismatch; self-signed lab CA optional. Railway public edge auto-renews cert; leaf/SPKI pin rotation via authenticated channel and TLS termination interpretation need Plan/instructor confirmation. No insecure fallback or automatic acceptance of new pin; preserve FR-038/AC-038 and II.5 approval, Q2 offline semantics still open. See docs/decisions.md. II.4 remains DISCUSSION, II.9 PENDING; no new approval or Q closure.

## II-2B — Railway Cloud Lab selected (2026-12-07)
Owner chốt Railway làm Cloud Lab cho OGK-Server (FastAPI/Uvicorn, Python 3.11+, SQLite + WAL + SQLAlchemy, persistent volume). Giữ khả năng chạy Local/LAN bằng cùng source, chỉ khác cấu hình môi trường, để phát triển và nghiệm thu theo đề bài. Railway là PaaS, không phải VPS truyền thống; cần xác nhận giảng viên chấp nhận PaaS thay VPS lab và ranh giới xử lý dữ liệu bên ngoài. Chỉ dữ liệu giả lập trong lab có đồng ý; không deploy production. Phương án kỹ thuật dự kiến: 1 service/replica, volume /data cho SQLite/WAL/SHM, không public DB; xác minh persistence, concurrency, HTTPS/WSS, TLS >=1.2, pinning trên Agent và rotation, heartbeat 60s, policy <=60s, command <5s, reconnect, retention/Hybrid Deletion và backup/restore. Chi tiết cấu hình, chi phí/gói, vùng, domain, provider logs/access, DNS upstream, vòng đời pin và backup chưa được chốt; Q1–Q5 vẫn OPEN. Quyết định chỉ lựa chọn hạ tầng Cloud Lab, không phê duyệt II.4 hoặc II.9, không phê duyệt toàn bộ Constitution/Plan; không tạo project, deploy, CI hoặc chạy test.

## II-2B — conditional approval (2026-12-07)
II.4.1–II.4.10 approved by Owner subject to instructor confirmation of infrastructure and DNS scope. No Cloud Backup/Restore feature; operator responsible for copies, snapshots and safe restore; Q4 remains OPEN for provider retention/deletion/restore fence, not for adding a backup feature. Q3 DNS fixture/upstream, Q5 reporting, Q1/Q2 and II.9 still open. Railway selected Cloud Lab, no deployment authorized or verified. See latest decision in docs/decisions.md.

## II-2D — storage location and retention (2026-12-07; discussion only)
Review 2D covers the entire OGK system, not only Railway. Owner asks to clarify storage/processing location for each field and explicitly leaves new retention periods to Q4. Proposed inventory refinement (not approved): split server canonical SQLite on Railway persistent volume (or Local/LAN), Windows Agent local SQLite cache/outbox/current policy/quota and DPAPI-protected credentials, RAM-only data, browser session/view state, and external provider processing (Railway edge/variables/logs and configured DNS resolver). Distinguish authoritative record, replicated/cache subset, transient processing, and recipient; do not copy whole server tables to Agent. Parent auth/hash, enrollment, server session and refresh digest are server-side; Agent holds only own scoped credentials and minimal state; ActivityEvent may be both server and local, subject to II.7/II.8; LocalTimeAnchor is agent-local; provider metadata and actual physical persistence remain to verify in Plan/implementation. Exact per-field location/access, deletion propagation, cache TTL, provider logs and all proposed new retention periods remain review items. No new schema, provider choice, retention, or II.9 approval. No Cloud Backup feature; retain existing II.4 conditional approval and II.7/II.8. Q1–Q5 OPEN; Constitution v0.1.7 unchanged, 9/10 II items Owner-approved, no full ratification or deploy/CI/test.
See latest II-2D discussion in docs/decisions.md. No Q closure.
