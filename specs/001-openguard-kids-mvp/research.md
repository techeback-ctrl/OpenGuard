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
