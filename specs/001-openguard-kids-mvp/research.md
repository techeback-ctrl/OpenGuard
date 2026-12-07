# Research / design decisions (draft)

Nguồn: đề bài tr.3–7; chưa thực nghiệm SDK hoặc benchmark. Đây là lựa chọn thiết kế cần spike/kiểm chứng, không phải kết luận research thực nghiệm.

| Decision | Proposed rationale | Alternatives / verification |
|---|---|---|
| Windows Service + Tray UI Subsystem (I-01 approved) | Giữ kiến trúc đề bài; Core Service, Status UI và Child Dashboard độc lập, tách quyền LocalSystem/Standard User | IPC authenticated/authorized; kiểm tra phiên, SCM recovery và tự dừng theo F5 nếu không thể hiển thị; chưa kiểm chứng native |
| FastAPI, SQLite WAL | Phù hợp đồ án 3 người; theo đề | Không thêm DB phân tán; kiểm tra concurrent writes, migration và backup lab |
| Jinja2 + HTMX | Ít công cụ build, đề bài cho phép | React nhẹ nếu có lý do; kiểm thử điện thoại |
| Monotonic elapsed + wall date | Tách thời gian thực dùng và ngày lịch | Kiểm thử rollback, sleep, restart, timezone và quota nhiều thiết bị; Q5 |
| Chính sách version + integrity | Đề bài yêu cầu HMAC hoặc chữ ký | Chốt thuật toán/key lifecycle sau review; reject altered/replay fixtures |
| Heartbeat + WS online update | Giảm độ trễ cập nhật, không đợi đủ 60s | Đo end-to-end, ghi online/offline; không bỏ heartbeat |
| Offline outbox idempotent | Tránh ghi hai lần; ACK sau commit | Retry, dedup, deletion receipt; Q2/Q4 |
| DNS proxy + danh mục neutral | Theo đề bài; ưu tiên safety | Đo bằng safe fixtures; không claim bao phủ toàn bộ DoH/bypass; ghi giới hạn lab |
| Safety-first restriction | NT6 cao hơn hạn chế | Không bật khóa OS thật cho đến khi có phương án an toàn được duyệt Q1 |

Open issues: [clarifications.md](clarifications.md). Không thực hiện kỹ thuật ẩn, chống gỡ, hoặc thu nội dung.

## II.8 — decision
Hybrid generation + server cutoff được Owner chọn thay cho generation thuần, nhằm giữ dữ liệu mới đáng tin khi offline. Tradeoff: độ phức tạp clock/transaction/backup tăng; dữ liệu không xác minh phải loại, không cam kết bảo toàn tuyệt đối. Q4 chi tiết mở, chưa benchmark.

## Review 2A — decisions
Owner approved source minimization, strict schema, foreground+lock/idle (user session, authenticated IPC), local Public Suffix List, nullable subject/duration semantics, no raw payload logs. These are design decisions, not benchmarks or proof of instructor approval; domain interpretation and timing edges remain subject to lab/clarification.

## Review 2C — decisions
Argon2id, AES-256-GCM (Server env key, Agent DPAPI/ACL), refresh rotation, scoped RBAC and Shared Report Engine approved by Owner. Tradeoffs: encrypted fields require scoped in-memory aggregation, key lifecycle/recovery and certificate rotation need design, refresh lost-response needs recovery, offline freshness differs. No benchmark or native verification; Q4/Q5/Plan details open.

## Railway Cloud Lab selection (2026-12-07)
Railway selected by Owner as Cloud Lab infrastructure, not approval of all II.4. Retain LAN deployment compatibility and mandated stack. PaaS interpretation, certificate pin rotation and provider access/backup/deletion semantics remain open; see decisions and clarifications.

## II-2B — current decision
Railway Cloud Lab and limited infrastructure/DNS data handling approved by Owner, subject to instructor confirmation. No Cloud Backup/Restore feature; primary persistent storage only, operator responsibility for infrastructure copies. Existing retention/deletion requirements remain, including conditional restore verification against current deletion state; no claim about actual provider snapshot settings. Implementation, provider choice details and benchmarks pending.

## Q5 — shared quota selection, design to research
Q5 — Owner chọn phương án B: quota chung theo trẻ (một hạn mức ngày thường/cuối tuần cho một Child, chia sẻ giữa tất cả Device đã ghép của Child), thay thế đề xuất quota riêng mỗi thiết bị cho MVP. Đề bài F4 yêu cầu 1 phụ huynh:n trẻ:m thiết bị, F1 hạn mức theo ngày; không quy định phương thức gộp quota, nên đây là quyết định sản phẩm của Owner, không phải yêu cầu nguyên văn giảng viên. Không cấp lại toàn bộ quota chỉ vì đổi máy; không để mỗi thiết bị mặc định có một quota độc lập. Server quản lý phạm vi quota theo child, Agent báo trạng thái sử dụng đúng device; không lưu lịch sử heartbeat hoặc thêm trường ActivityEvent. Chưa chọn cách tính khi dùng đồng thời (tổng device-seconds hay hợp khoảng thời gian), phân bổ/lease/reservation, chống tranh chấp và double debit, quota còn lại khi offline hoặc reconnect, clock rollback/restart, thay đổi policy/cộng giờ, reset theo múi giờ, tương tác xóa hoạt động với quota đang dùng, phạm vi lệnh khóa và ngoại lệ NT6. Q5 vẫn OPEN cho thiết kế kỹ thuật/tiêu chí nghiệm thu và cách tính report nhiều máy/Top 10; Q1/Q2/Q4 liên quan vẫn OPEN. Không cam kết quota chính xác trong offline nhiều thiết bị cho tới khi chốt và kiểm thử giao thức. Không thay đổi 7 trường hoạt động.

Evaluate summed device-time vs union of concurrent intervals, reservation/lease or online allocation alternatives, limits during offline, idempotent reconciliation, reset and deletion semantics. These are review candidates, not approved algorithms. Compare SQLite transaction and state minimization, latency and NT6 implications.

## Q5 — offline cached remaining selected, protocol research remains
Q5 B — OFFLINE CACHED REMAINING QUOTA (Owner selected 2026-12-07, 2D.2): online vẫn quota chung theo Child, không cấp một hạn mức ngày độc lập cho mỗi Device. Khi device offline, cho phép dùng tối đa thời gian quota còn lại hợp lệ đã lưu từ lần xác nhận Server gần nhất cho kỳ quota tương ứng; trừ phần đã dùng cục bộ chưa được tính trong snapshot, không cộng lại cùng phần ngân sách do restart/reconnect lỗi/chuyển offline nhiều lần hoặc clock rollback. Đây là giới hạn sử dụng cục bộ dựa trên snapshot, không phải phần quota được Server giữ chỗ độc quyền. Owner CHẤP NHẬN tổng thời gian nhiều máy offline có thể vượt quota chung do cùng snapshot hoặc snapshot khác thời điểm; không yêu cầu reservation/lease chỉ để ngăn overrun trong trạng thái offline. Ví dụ minh họa: 90 phút/ngày, Server đã xác nhận dùng 70, hai máy cùng lưu còn 20; mỗi máy có thể dùng tối đa 20 offline, nếu sử dụng lần lượt thì tổng 110 phút, vượt 20. Phải hiển thị offline/last sync và không coi snapshot là số dư chung live. Khi kết nối lại phải xác thực Server, đối soát quota và dữ liệu hợp lệ, phản ánh thời gian thực đã dùng theo semantics Q5, không ghi trùng hoặc tự cấp lại quota; không âm thầm bỏ thời gian vượt để làm đẹp số liệu. Không tự chốt xử lý phần vượt, khấu trừ sang ngày sau, cách khóa/cảnh báo khi hết quota, reset qua ngày, trường hợp không có snapshot hợp lệ, đồng thời device-seconds vs union, đồng bộ/đối soát/atomicity, thay đổi luật/cộng giờ hay tương tác xóa lịch sử. Các mục này Q5/Q1/Q2/Q4 OPEN. Ngoại lệ offline không nới lỏng policy expiry Q2, NT6, I-01, TTL 90 ngày, Hybrid Deletion hoặc quyền scope. Không thêm trường ActivityEvent. Đây là lựa chọn sản phẩm của Owner, không phải yêu cầu nguyên văn đề bài; xác nhận với giảng viên nếu ảnh hưởng nghiệm thu.

Prior allocation/reservation research is optional, not a requirement to prevent aggregate offline overrun. Research durable local debit against last confirmed snapshot, reconnection without double credit/debit, current period/clock validation, freshness, overlapping use and Q2 policy expiry. Do not select an algorithm or penalty by inference.

## II-2D.3 research/Plan gates
Phê duyệt inventory/ngữ nghĩa, KHÔNG đóng băng JSON/OpenAPI/IPC message schema, tên trường vật lý, loại token, endpoint mới, HTTP error cụ thể, Named Pipe vs localhost, fingerprint, policy signing key/rotation, WSS re-auth protocol, DNS attribution/upstream, batch ACK semantics, clock proof, retry window, cache/log TTL, quota checkpoint/reconcile/đồng thời/reset hoặc cách xử lý phần vượt. Mọi ứng viên metadata chỉ triển khai nếu cần thiết và kiểm kê purpose/location/recipient/access/protection/retention/deletion; không thêm trường/type ActivityEvent. 2D.2 cached remaining quota giữ nguyên: mỗi thiết bị offline chỉ dùng số dư hợp lệ đã lưu trừ usage local chưa tính, chấp nhận tổng vượt do nhiều máy offline, không tái cấp số dư do restart/lùi đồng hồ; Q1/Q2/NT6/visibility/retention/Hybrid không bị nới lỏng. Không cam kết RAM không bao giờ xuất hiện trong pagefile/crash dump hoặc xóa tuyệt đối dữ liệu do trình duyệt/OS/người dùng tự lưu. Phạm vi hạ tầng và xác nhận giảng viên tại II.4 vẫn là điều kiện; provider thực tế review 2D.4. Không mở rộng phạm vi thu thập, theo dõi ẩn hoặc thực thi lệnh tùy ý.
Evaluate Named Pipe vs authenticated localhost, Windows session attribution for DNS without inspecting content, secure pin update and actual WSS expiry/revocation, refresh lost-response handling, event batch ACK/clock proof and quota checkpoint semantics. These remain research/implementation design questions; no automatic selection or new retention.
