# AGENTS.md — OpenGuard Kids: bàn giao và hướng dẫn thực thi

> Owner chốt thiết kế và yêu cầu bàn giao cho Agent khác ngày 2026-12-08. Đây là điểm vào bắt buộc khi tiếp nhận dự án. Không thay thế Constitution/Specification/Plan, không phải biên nhận nghiệm thu và không tự cấp quyền triển khai.

## 1. Baseline và trạng thái chính thức

- Repository: `techeback-ctrl/OpenGuard`; branch: `001-openguard-kids-mvp`. Không nhầm với AI App Factory hoặc repository khác.
- Baseline thiết kế: [3a8a3f00db535ac1f1323942fb690995e078f279](https://github.com/techeback-ctrl/OpenGuard/commit/3a8a3f00db535ac1f1323942fb690995e078f279), Constitution v0.1.34. Main tại thời điểm bàn giao: `47a6b41d8b26de4d8ec6c261bc47eda95212da49`.
- P0 hoàn thành cấp phê duyệt thiết kế: I–V/I-01, SC01–SC16, Q1–Q5 (42/42 nhóm), SP01–SP07. Không mở lại review toàn bộ nếu không phát hiện mâu thuẫn thực chất.
- 5 User Stories, 44 FR, 44 AC, 41 MUST/1 SHOULD/2 BONUS, 90 task T001–T090; 0/90 task hoàn thành; T002 đang thực hiện (bootstrap 01, environment validation 02, lock validator 03A và advisory screening 03B đã kiểm thử local; historical Server candidates quarantined; runner-verified Linux/Windows Server candidate locks, registry hash, OSV and clean install evidence obtained; publisher claims and release workflows reviewed; FastAPI 0.166.0 native telemetry default-on finding; 19/30 current target entries covered by verified publisher evidence (17 inherited + one shared WebSocket wheel for two targets); 11/30 lack attestations (10 distinct wheels; public PyPI SHA-256 corroborated and package decisions prepared, independent disposition pending); native telemetry disablement and synthetic ASGI canaries PASS, full privacy acceptance, Windows client VM and independent review pending). Chưa có tính năng nghiệp vụ hay runtime AC PASS.
- P1 Official Spec Kit Activation BLOCKED; Specify CLI chưa cài/chạy thành công. Hồ sơ là các đầu ra được xây dựng theo phương pháp Spec Kit, không phải bằng chứng đã chạy các lệnh chính thức.
- Pre-Development Readiness 2026-12-08: [execution receipt](docs/evidence/pre-development-2026-12-08/README.md). Exact GitHub BA HTML tested with real Chromium, 101 targeted assertions PASS; local V2 files hash-verified, remote binary upload unverified. Official pinned v1.4.8 install attempted, DNS failed; T001/QA06 OPEN; P2 NOT STARTED tại thời điểm biên bản readiness (historical); Owner đã phê duyệt bắt đầu Dev Code cho phần không bị chặn, xem mục 6 và receipt T002 bên dưới. This is not product or native acceptance.
- Q1–Q5 đã chốt quyết định thiết kế nhưng OPEN về nghiệm thu và phụ thuộc. G1 CONDITIONAL/BLOCKED cho phạm vi phụ thuộc; G2/G3 NOT RUN. Giữ mọi blocker R/S/QA/A.
- Bàn giao chỉ chốt thiết kế. Khi Owner giao lập trình, Agent phải xác định phạm vi được phép; không tự chạy CI/deploy/release, sửa main hoặc thử trên máy chưa được đồng ý. Không dùng OpenAI API key; dùng phiên ChatGPT/Codex hợp lệ nếu được cấp, không giả định quota/kết nối.

## 2. Thứ tự đọc và nguồn chuẩn

Đọc file thực tế từ Git tại HEAD đã xác minh, không dựa riêng trên bản tóm tắt chat hoặc file này.

| Thứ tự | Tài liệu | Vai trò |
|---|---|---|
| 1 | [Đề bài trích xuất](docs/source/MoTa_Doan_QLyViecSuDungPCCuaTre.extracted.md), [provenance](docs/source/README.md) | Nguồn yêu cầu MUST/SHOULD/BONUS, NT1–NT6. DOCX gốc chưa có trong repo |
| 2 | [Constitution](.specify/memory/constitution.md) | Nguyên tắc bắt buộc |
| 3 | [Decision Log](docs/decisions.md) | Owner approval, thứ tự hiệu lực, blocker |
| 4 | [Specification](specs/001-openguard-kids-mvp/spec.md), [Clarifications](specs/001-openguard-kids-mvp/clarifications.md) | FR/AC, US, Q1–Q5 |
| 5 | [Plan](specs/001-openguard-kids-mvp/plan.md), [Research](specs/001-openguard-kids-mvp/research.md) | Kiến trúc, phụ thuộc; research không tự động thành quyết định |
| 6 | [Data Model](specs/001-openguard-kids-mvp/data-model.md), [Contracts](specs/001-openguard-kids-mvp/contracts/interfaces.md), [PRIVACY.md](PRIVACY.md) | Schema logic, giao tiếp, inventory và ranh giới dữ liệu |
| 7 | [Tasks](specs/001-openguard-kids-mvp/tasks.md), [Traceability](specs/001-openguard-kids-mvp/traceability.md) | Thứ tự thực thi và mapping hai chiều |
| 8 | [Requirements checklist](specs/001-openguard-kids-mvp/checklists/requirements.md), [Evidence ledger](docs/evidence/README.md), [Draft validation](docs/draft-validation.md) | Gate, bằng chứng, kiểm tra tài liệu |
| 9 | [Quickstart](specs/001-openguard-kids-mvp/quickstart.md), [prompts](prompts.md), [README](README.md) | Hướng dẫn khởi động/công cụ, xác minh trước khi chạy |

Đề bài và Constitution là ràng buộc; Decision Log ghi các diễn giải và thay đổi được Owner phê duyệt, không được hạ MUST/NT hoặc bỏ gate. Áp dụng quyết định mới nhất có phê duyệt rõ ràng cho đúng phần bị thay thế. Các snapshot cũ là lịch sử. Nếu còn mâu thuẫn, ghi file/dòng, ID, commit, đề xuất sửa tối thiểu và xin Owner duyệt nếu đổi thiết kế/scope; không tự chọn điều kiện dễ hơn. Không sinh bộ spec khác, đổi ID, xóa mapping hoặc đóng băng schema vật lý/wire protocol chỉ vì mô hình logic đã được duyệt.

### Chuỗi quyết định điều khiển

| Commit | Quyết định |
|---|---|
| [9707cdc](https://github.com/techeback-ctrl/OpenGuard/commit/9707cdc), [611e3cb](https://github.com/techeback-ctrl/OpenGuard/commit/611e3cb) | Ratification I–V/I-01 |
| [0caa5d2](https://github.com/techeback-ctrl/OpenGuard/commit/0caa5d2) | II.4: Owner xác nhận giảng viên đồng ý Railway PaaS và DNS Resolver tối thiểu; không phải xác minh trực tiếp với giảng viên |
| [5ddf23d](https://github.com/techeback-ctrl/OpenGuard/commit/5ddf23d), [0837c78](https://github.com/techeback-ctrl/OpenGuard/commit/0837c78) | Q1-A/B, ân hạn 60s, time accounting |
| [5ca272c](https://github.com/techeback-ctrl/OpenGuard/commit/5ca272c), [eaffb5b](https://github.com/techeback-ctrl/OpenGuard/commit/eaffb5b), [049cc83](https://github.com/techeback-ctrl/OpenGuard/commit/049cc83) | SC01–SC16: đơn giản hóa, quota từng thiết bị |
| [338d25f](https://github.com/techeback-ctrl/OpenGuard/commit/338d25f), [99d26da](https://github.com/techeback-ctrl/OpenGuard/commit/99d26da) | Q1-C–H, SS03 Safe Lock |
| [660b7da](https://github.com/techeback-ctrl/OpenGuard/commit/660b7da) | Q2-A–G |
| [b584eae](https://github.com/techeback-ctrl/OpenGuard/commit/b584eae) | Q3-A–H |
| [46e7bee](https://github.com/techeback-ctrl/OpenGuard/commit/46e7bee) | Q4-A–J |
| [3b459db](https://github.com/techeback-ctrl/OpenGuard/commit/3b459db) | Q5-A–I; Clarification Approval hoàn tất cấp thiết kế |
| [3a8a3f0](https://github.com/techeback-ctrl/OpenGuard/commit/3a8a3f0) | SP01–SP07 Owner approved, v0.1.34 |

**Cảnh báo khi đọc:** current baseline ở đầu các hồ sơ chính; snapshot cũ ghi NOT APPROVED, SS03 unresolved, II.4 conditional, quota chung, IPC chưa chọn hoặc TTL đề xuất là lịch sử trong phần đã bị thay thế. Đối chiếu chuỗi quyết định trên; chỉ thay thế phần trạng thái/lựa chọn đã được duyệt. Không xóa blocker còn lại. Chưa có đối chiếu ngữ nghĩa toàn bộ từng dòng sau mọi quyết định. Owner approval không phải G1 PASS.

## Single Integrator handover

Use [Integration execution order](specs/001-openguard-kids-mvp/plan.md#integration-execution-order) for the existing 90 tasks. One Integrator owns shared-file sequencing, dependency review, evidence and authorized merges; independent agents may prepare synthetic fixtures or review contracts in isolation. Owner decides substantive changes, safety/gates and integration authorization. Do not self-authorize implementation, native activation, CI or deploy. Preserve product 500/40 rule, IDs and blockers.

## 3. Phạm vi và kiến trúc không được tự thay đổi

- Trọng tâm đồ án: lập trình hệ thống và mạng máy tính. Agent chỉ Windows 10/11 x64, tài khoản trẻ Standard User; không phát triển Agent Linux/macOS. Có thể dùng môi trường khác cho logic/backend/tooling nhưng không thay bằng chứng Windows native. SC01 bỏ ràng buộc thiết kế 7 tuần/3 sinh viên.
- Ba tầng, modular monolith: Parent Dashboard web responsive ↔ OGK-Server FastAPI/Uvicorn, SQLite WAL/SQLAlchemy ↔ OGK-Agent. Python 3.11+; Core Service LocalSystem (pywin32/psutil, SCM recovery), Status UI và Child Dashboard Standard User tách tiến trình; Windows Named Pipe xác thực identity/session/operation.
- Railway PaaS/Persistent Volume cho cloud lab, cùng source Server hỗ trợ Local/LAN. HTTPS/WSS TLS 1.2+, certificate pinning, heartbeat 60s, policy online <=60s, urgent command <5s. Không Cloud Backup/Restore; không đưa DB/secret lên Git; không tự deploy.
- Quy chuẩn cứng: <=500 dòng/file mã nguồn, <=40 dòng/function hoặc method; UI component nhỏ, rõ, tái sử dụng; contract-first, module boundary, không phụ thuộc vòng hoặc truy cập dữ liệu module khác tùy tiện. Shared logic là thư viện, không phải service mới. A09 còn mở về công cụ đo/đếm.
- Không tự đổi stack, thêm microservice/driver/VPN/PKI/KMS. DNS provider, UI toolkit, migration framework và chi tiết chưa chốt phải được xử lý theo Plan/gate; xin Owner duyệt nếu thay đổi thiết kế.

## 4. Bất biến nghiệp vụ và an toàn

### Q1 — Safe Lock, quota, NT6

- Safe Lock là hạn chế app thông thường và Internet, không phải khóa/bypass đăng nhập Windows; không shutdown/logoff. Nhận diện app tên + SHA-256, kết thúc process bị chặn hợp lệ và giải thích; không cam kết pre-execution blocking. Không giết process hệ thống quan trọng, công cụ quản trị hoặc session ngoài phạm vi. FR-022/AC-022 còn S04/QA07; không làm yếu F2 MUST.
- NT6 cao nhất: cổng trường, 111, cứu hộ, đường truy cập khẩn cấp OS; giữ Status UI, Child Dashboard, kết nối điều khiển OGK. Không vô hiệu network adapter; không gọi thật dịch vụ khẩn cấp trong test. Nếu không đảm bảo an toàn, không thực thi phần hạn chế nguy hiểm/không ACK thành công giả.
- Foreground/monotonic, tính 300s idle đầu tiên; dừng từ 300s, không tính background riêng, lock/sleep/hibernate/out-of-scope; cảnh báo 10/5/1 phút (không phát ngưỡng đã qua), ân hạn quota 60s một lần, không regrant khi restart/rollback.
- Lịch 7×48 khung 30 phút, kiểm tra cục bộ mỗi giây, ngoài lịch khóa <=5s, không ân hạn lịch. LOCK thủ công tức thời khi nhận hợp lệ; UNLOCK chỉ gỡ manual lock, vẫn chịu quota/lịch; ADD15 chỉ thiết bị đích. ACK trạng thái thực, không đồng nhất lệnh đã nhận với mở khóa thành công.
- Đóng Dashboard không dừng Service nếu icon Status UI thực sự còn hiển thị và gate đạt. Mất hiển thị: dừng thu thập/hạn chế, phục hồi công khai có giới hạn rồi safe stop. Tôn trọng Administrator dừng/gỡ; SCM không được tái kích hoạt safe stop trái quyền; không ẩn, rootkit, tự cài lại. Chỉ gỡ quy tắc do OGK tạo, không ghi đè cấu hình hợp lệ của admin. Process termination có rủi ro mất dữ liệu chưa lưu.

### Q2 — Offline và đồng bộ

- Cache policy hợp lệ tối đa 72h từ xác nhận policy đã xác thực; offline tiếp tục quản lý và queue SQLite. Đến hạn fail-open: ngừng hạn chế OGK và thu thập mới, thông báo; không gia hạn qua reboot/rollback, không xác định được hiệu lực thì safe stop.
- Lệnh khẩn pending tối đa 5 phút, theo thứ tự, command ID/idempotency, không báo applied khi offline, không replay lệnh hết hạn; lost ACK phải đối chiếu receipt trước khi cấp lại. Reconnect xác thực TLS/pin/token, kiểm tra consent/revocation/generation trước upload, validate policy, đánh giá lại trạng thái, sync batch hợp lệ, WSS/heartbeat. Server durable commit trước ACK; Agent xóa queue sau ACK hợp lệ.

### Q3 — DNS và mạng

- DNS Proxy `127.0.0.1:53` UDP/TCP (dnslib), normalize case/trailing dot/IDN, so khớp domain/subdomain theo ranh giới nhãn. NT6 > deny riêng > allow riêng > category > default; REFUSED và thông báo khi chặn, không forward miền bị chặn.
- 6 nhóm, >=200 mục duy nhất; mặc định tuổi 6–11 cho giáo dục/giải trí/chưa phân loại, chặn social/game/không phù hợp; parent chỉnh được trừ NT6. Nhóm không phù hợp dùng fixture trung tính.
- Safe Lock phối hợp process, OGK-owned firewall, DNS allowlist, Edge URLBlocklist/URLAllowlist, Secure DNS policy; trình duyệt khác chỉ được miễn khi có kiểm soát tương đương. Xử lý cache, DoH/DoT, IPv6, IP trực tiếp, kết nối đang tồn tại, VPN trong phạm vi F2. Không cam kết chống bypass tuyệt đối hoặc admin resistance; rule block rộng có thể ghi đè allow NT6.
- SafeSearch DNS rewrite Google/Bing được hỗ trợ, không giải mã HTTPS. Resolver ngoài chỉ nhận truy vấn hợp lệ tối thiểu, không ID/credential/history, không fallback trái cấu hình.
- DNS loopback không chứng minh account/session. Không gán truy vấn không rõ nguồn cho trẻ, không hạn chế trái phép tài khoản khác. Native feasibility, Edge latency, phạm vi Firewall/NT6, school dependencies cần kiểm thử. >=48/50 miền cần chặn và 0/20 miền giáo dục riêng; phụ lục 60 mục không tự đổi mẫu số.

### Q4 — Bảo mật và dữ liệu

- Argon2id, password >=10 ký tự, 5 lần sai khóa 15 phút, rate limit IP/account; session Server 12h, cookie HttpOnly/Secure/SameSite=Lax, CSRF và logout revoke. Pairing 8 ký tự dùng một lần/10 phút, consent, device UUID, installation digest; opaque access 15 phút, refresh 30 ngày, rotation/revoke, digest Server, DPAPI/ACL Agent.
- RBAC parent/child-view/admin, ownership check ở query, admin ứng dụng không mặc định xem activity/sửa policy/xóa. TLS 1.2+ CA/hostname/pin đúng, reject mismatch, không downgrade; HMAC-SHA256 key riêng từng device, canonical policy/version/scope, reject tamper/rollback. AES-256-GCM nonce không lặp/key, Server env key, Agent DPAPI+ACL, giải mã sau kiểm tra quyền trong RAM. Key rotation và TLS pin dự phòng phải có trust, không tự tin pin mới.
- Named Pipe ACL/identity/session/operation allowlist; UI chỉ xem trạng thái/báo cáo/yêu cầu theo scope, không arbitrary file/OS command/direct unlock. ProgramData SYSTEM/Admin write. Không log token.
- ActivityEvent chính xác 7 trường: ts, device_id, child_id, type, subject, duration_sec, policy_id; 9 loại: app_start, app_stop, domain_query, blocked_app, blocked_domain, quota_warning, locked, unlock_request, override_granted. Không thêm trường/type để tiện lập trình; metadata vận hành chỉ theo inventory đã duyệt.
- Không đọc/lưu message/email/document, full URL, title, keystroke, screenshot, clipboard, microphone/camera, HTTPS content, từ khóa; không suy diễn thời lượng website từ DNS. DNS subject theo domain đăng ký, full domain chỉ xử lý tạm. Log tối thiểu đã sanitize. Không dữ liệu trẻ thật; external processing chỉ theo II.4.
- Retention activity/request/audit/sync metadata <=90 ngày; activity tính từ ts không phải upload; consent active +90 ngày, receipt xóa 90 ngày sau hoàn tất, cache không vượt nguồn; tài khoản/device/policy theo vòng đời, token TTL khác record retention. Kiểm tra inventory, không tự thêm TTL.
- Hybrid Deletion generation + deleted_through UTC; server xóa giao dịch và tăng generation/cutoff không lùi; Agent xóa thuộc scope trước ACK, check trước upload; offline pending đến mọi ACK thật, không hồi sinh qua retry/restore. Chỉ giữ post-cutoff xác minh được; không tự nhập dữ liệu chưa xác minh, không âm thầm xóa ngoài scope. Tombstone tối thiểu giữ khi stale upload còn khả năng. Không dùng quota state tái tạo history; không regrant quota khi xóa. Uninstall không phải deletion ACK. Revoke Server ngay, Agent offline tối đa cache 72h rồi fail-open; consent mới khi reinstall.
- Railway internal Logs/provider retention ngoài scope; OGK-controlled sanitation/F4 audit bắt buộc; không cloud backup. TLS pin rotation, physical schema, refresh lost ACK, concurrency/deletion race còn phải cụ thể hóa/kiểm chứng.

### Q5 — Quota và báo cáo

- Quota riêng từng thiết bị, không distributed shared budget. Weekday/weekend, reset đúng một lần 00:00 Asia/Ho_Chi_Minh (UTC+7); không carryover, edit policy không reset used time. Timestamp UTC, monotonic + authenticated time, không reset nếu ngày mới không đáng tin sau reboot. SQLite operational counters, checkpoint <=5s và khi chuyển trạng thái; crash/rollback không regrant, kiểm thử sai số.
- SHOULD quota nhóm, mỗi app một nhóm, tính vào tổng một lần và nhóm tương ứng; hết nhóm chỉ chặn nhóm; nhóm unlimited vẫn chịu tổng trừ NT6. ADD15/yêu cầu đã duyệt/thưởng BONUS đích device, idempotent, hết ngày; không tự override lịch/manual lock/group.
- Shared SQL/report logic; day UTC+7, week thứ hai–chủ nhật; top 10 app theo duration_sec hợp lệ, top 10 domain theo domain_query count, blocked count, requests/audit; tie theo tên. Tổng nhiều máy là device minutes, không phải thời gian thực của trẻ. Parent/child parity cùng dataset/period/scope; offline last sync và pending riêng; loại hết hạn/xóa đúng scope. Không lấy quota operational để tái tạo lịch sử.
- Định lượng: quota demo 3 phút và ân hạn 60s theo quyết định Q1; sai số active time <=30s/giờ; schedule <=5s; urgent command <5s online; còn các điều kiện giảng viên và native test.

## 5. Lộ trình công việc còn lại — P0–P8

Giữ đúng lộ trình quản lý do Owner yêu cầu. Mapping dưới đây chỉ điều phối 90 task hiện có, không đổi ID, không tạo task mới hoặc thay thế dependency trong tasks.md.

| Giai đoạn | Trạng thái bàn giao | Công việc | Task/phạm vi liên quan |
|---|---|---|---|
| P0 — Specification & Design | Hoàn thành phê duyệt | Constitution, Clarifications, Specification, Plan, Data Model, Contracts, Tasks | Hồ sơ baseline, không phải runtime PASS |
| P1 — Official Spec Kit Activation | BLOCKED | Cài Specify CLI, tích hợp và nghiệm thu công cụ | T001, QA06; T087 convergence cuối kỳ |
| P2 — Project Setup & Foundation | IN PROGRESS — T002 partial | Cấu trúc code, dependencies, database, authentication, Windows Service | T002–T006, US1 T007–T029 |
| P3 — Core Features | Chưa thực hiện | Quota, lịch tuần, Safe Lock, App Controller, DNS Proxy, Firewall | US2 T030–T042, US3 T043–T053 |
| P4 — Remote Management | Chưa thực hiện | HTTPS, WSS, Parent Dashboard, điều khiển từ xa, offline sync | US4 T054–T070; nền auth/transport US1 |
| P5 — Reporting & Privacy | Chưa thực hiện | Child Dashboard, báo cáo, retention, Hybrid Deletion | US5 T071–T085; phối hợp UI/consent US1 |
| P6 — SHOULD & BONUS | Chưa thực hiện | Quota nhóm ứng dụng, thưởng thời gian, TOTP | T088–T090, chỉ sau mọi MUST đạt |
| P7 — Windows Testing & Acceptance | NOT RUN | Windows 10/11 x64, bảo mật, mạng, hiệu năng, regression và nghiệm thu đề bài | T086 và mọi AC/native test liên quan |
| P8 — Final Delivery | Chưa thực hiện | Convergence, đóng blocker đã đạt, đóng gói và bàn giao | T087, exit gates, reviewer/Owner; release riêng khi được phép |

### Điều kiện chuyển giai đoạn

- P1 là công cụ phát triển, không phải runtime của Windows Agent. Kiểm tra Python/Git/uv/PowerShell và quyền truy cập mạng; dùng bản chính thức github/spec-kit đã xác minh (tham chiếu v1.4.8 trong README), init trong thư mục tạm, đọc diff trước tích hợp, bảo toàn hồ sơ, kiểm chứng CLI/scripts/feature path/agent integration. Không chạy lệnh sinh lại spec/plan/tasks ghi đè hồ sơ. Lưu output/version/commit thực; không tự chạy CI để gỡ blocker. Nếu vẫn BLOCKED, báo Owner; chỉ làm song song/chuyển P2 phần không bị chặn khi Owner cho phép rõ ràng, T001/QA06 vẫn OPEN.
- P2: TDD, interfaces OS/clock/transport, threat model, lab consent, mock fixtures, schema/contract tối thiểu, auth/ownership/visibility trước enforcement. Không bật hạn chế Windows khi gate an toàn chưa đạt.
- P3–P5: theo dependency của tasks.md, không đánh dấu PASS cho phần native chưa chạy. US4 phụ thuộc shared contract/server; US5 có thể làm với fixture sau foundation nếu không vượt gate. P4/P5 có thể dùng module đã xây ở P2, không làm trùng.
- P6 chỉ bắt đầu sau mọi MUST thực sự PASS. Dù P7 được liệt kê sau P6, các kiểm thử native/gate bắt buộc của MUST phải tiến hành trước và trong P2–P5/P7 phần MUST; chỉ sau khi đủ bằng chứng MUST mới làm T088–T090; regression và nghiệm thu cuối P7 chạy lại sau phần optional. Không dùng thứ tự số P để vượt dependency.
- P7 phải có môi trường Windows 10/11 x64 lab được đồng ý, adult role-play, dữ liệu synthetic, snapshot và rollback, test mock/unit/contract/integration/native/E2E phân biệt; không giả bằng chứng Windows từ Linux. G3 cần reviewer độc lập và quyết định Owner.
- P8 chỉ đóng blocker có chứng cứ, convergence chính thức nếu thực thi được, đóng gói/bàn giao theo Plan và đề bài; không tự phát hành/deploy. Không tuyên bố hoàn thành toàn dự án nếu MUST chưa đạt.

## 6. Quy trình làm từng task (bắt buộc)

**Owner direction — 2026-12-09:** Start T003 and prioritize a good product/architecture over process overhead. Scope blockers to affected work; reuse existing evidence and decisions, no new task IDs, duplicate review loops or gate waivers. T003 initial synthetic fixtures and lab safety guide: [receipt](docs/evidence/t003-fixtures/README.md). Keep T001/T002 unresolved conditions and all applicable mandatory safety, privacy, architecture, native and independent acceptance requirements. Do not treat fixture integrity as product acceptance. No new CI/deploy/main changes or real-machine restrictions.

**Owner directive — 2026-12-08:** “tôi phê duyệt dev code, nhưng cần kiểm thử từng chức năng nhỏ và commit lên và có báo cáo đầy đủ trước khi dev chức năng mới”. Scope hiện hành: chỉ phần P2.1 độc lập, không bị blocker/gate chặn. Mỗi increment nhỏ phải thực hiện RED → GREEN → refactor nếu cần → regression → lưu evidence → commit/push → xác minh HEAD/blob → báo cáo đầy đủ cho Owner trước khi bắt đầu increment kế tiếp. Không tự chuyển sang chức năng mới trước báo cáo; không tự duyệt reviewer, không dùng quyền Dev Code để vượt Quality Gates. T001/QA06 OPEN. T002 receipts: [bootstrap 01](docs/evidence/t002-bootstrap-01/README.md), [dependency/environment validation 02](docs/evidence/t002-dependencies-02/README.md), [lock validator 03A](docs/evidence/t002-dependencies-03a/README.md), [advisory screening 03B](docs/evidence/t002-dependencies-03b/README.md), [bounded hosted runner execution](docs/evidence/t002-runner/run-48273938657/README.md), [final dependency review](docs/evidence/t002-final-review/README.md), [privacy and provenance execution](docs/evidence/t002-privacy-provenance/README.md), [residual supply-chain review and lab handover](docs/evidence/t002-residual-handover/README.md), [network transport closure](docs/evidence/t002-network-transport/README.md), [final T002 readiness / reviewer handover](docs/evidence/t002-readiness-consolidation/README.md). Use the consolidated review decision sheet and single current Windows runbook, not historical lock commands. Read-only reconciliation: 30/30 lock/registry/OSV entries consistent, 19 with verified publisher evidence, 11 risk decisions pending; fresh local regression 96/96, BA 123/123, 22/22 baseline blobs. No new functionality, no CI; technical handover ready, T002 NOT closed. Qualified independent human reviewer and Owner decisions plus authorized client lab evidence still required. Proposed task scope boundary (setup vs later full product gates) requires reviewer/Owner confirmation; does not waive or transfer any requirement. Earlier base candidate lacked WebSocket backend; current transport candidates add only websockets 17.4 universal wheel to both targets, no other runtime pin changed. Bounded run 48289130328 SUCCESS: registry hash/OSV and clean install, new wheel cryptographic provenance, actual Linux synthetic HTTPS TLS 1.2 / WSS TLS 1.3, wrong CA/hostname/pin and unauthorized upgrade rejected, isolated loopback/no monitored external egress. Use explicit --transport mode and new candidate locks for subsequent lab review. Product runtime transport/privacy, residual risk, Windows client and independent acceptance remain OPEN. No general CI/deploy or release approval. Actual bounded run 48286259022 SUCCESS, privacy factory integrated without an application/listener; no general CI permission. Candidate lock not release-approved. Missing-attestation disposition, product-wide privacy controls and independent/Windows client acceptance still open. Do not approve the current runtime lock by import/audit alone: native FastAPI telemetry defaults require explicit disablement and actual negative HTTP/WSS/privacy/egress tests before runtime use. Publisher claim consistency is not cryptographic verification. Windows client lab and independent reviewer still pending. Owner explicitly authorized only this T002 runner scope on lab/t002-dependency-runner; no general CI/deploy permission. Candidate locks are evidence, not release approval. Do not promote the old observed pins: 10 selected publisher advisory matches across FastAPI/Starlette/Pydantic; re-resolve using reviewed remediation floors and verify actual wheels/audit before install. Chưa tick T002 khi dependency lock/provenance và Windows lab còn thiếu; kết quả local import/metadata không phải native acceptance.

1. Xác minh quyền truy cập, branch, HEAD, git status, diff từ baseline; bảo toàn công việc người khác. Đọc task, FR/AC, Constitution, Q/SC, PRIVACY.md và mapping liên quan. Xác định blocker tác động, quyền và gate trước khi code.
2. Chọn phạm vi nhỏ có thể nghiệm thu, ghi T-ID, FR/AC-ID, file dự kiến, test, dependency, điều kiện chưa đạt. Không tự sửa yêu cầu để test dễ pass.
3. RED: viết/chạy test trước code, phải fail đúng hành vi cần xây; lỗi thiếu môi trường không phải RED hợp lệ.
4. GREEN: code tối thiểu đúng contract, dùng thư viện chuẩn, tách module, 500/40 và UI modularity; chạy lại test. REFACTOR: không đổi behavior, chạy regression, kiểm tra privacy/security/safety/architecture và boundary.
5. Ghi bằng chứng thực tế trong evidence ledger, cập nhật tasks/traceability/decisions/checklist đúng quyền reviewer và phạm vi; test skip/xfail/error/blocked không phải PASS. Không làm giả log/test/commit/reviewer. Nếu chỉ hoàn thành code mà native acceptance pending, nói rõ.
6. Commit nhỏ, rõ T/FR/AC, tránh secret/dữ liệu lab nhạy cảm; không force push, không merge main, không tạo/kích hoạt workflow/deploy khi chưa được phép. Kiểm tra workflow trước push; không dựa riêng vào [skip ci] nếu không chắc. Xác minh commit/HEAD/diff thực trên GitHub. Nếu không có quyền hoặc runtime, báo đúng BLOCKED.

Không chạy các task song song nếu chia sẻ file/dependency chưa phân quyền. Không tạo vòng review tài liệu độc lập không cần thiết; đối chiếu tài liệu đúng phạm vi task trước hiện thực, ghi thay đổi được duyệt vào tài liệu hiện có. Việc sửa nhỏ kỹ thuật không đổi thiết kế phải được ghi nhận; mọi đổi scope, security/privacy boundary, gate, threshold, stack hoặc quyết định Owner phải xin phê duyệt.

## 7. Blocker, Quality Gates, bằng chứng

- Giữ R01–R10/R12, S01–S12, QA03–QA07, A01–A10 OPEN cho phạm vi ảnh hưởng; R11, QA01/QA02/QA08 là DOC ONLY. Xem bảng ID đầy đủ tại [Decision Log](docs/decisions.md). Một số mô tả blocker còn dùng lựa chọn cũ; cập nhật theo quyết định được duyệt nhưng không tự đóng.
- II.4 đã có Owner attestation cho hai phương án; không nhầm với các xác nhận còn thiếu về tương đương Safe Lock, cách tính quota/ân hạn, diễn giải per-device. Không tự tuyên bố giảng viên xác nhận các nội dung này.
- Các vấn đề trọng yếu: native NT6/visibility/SCM/stop-uninstall, DNS session/attribution, Edge policy latency và kết nối đang mở, trusted time/reboot/crash, TLS pin rotation, IPC, auth/revoke/deletion race, đo KPI, reviewer độc lập, official Spec Kit, schema/packaging. Chỉ làm phần không bị blocker chặn hoặc xử lý chính blocker trong phạm vi Owner cho phép; không bật restriction trên máy thật khi gate chưa đạt.
- PQG (Privacy), Safety Gate, AQ01–AQ10 (Architecture) tích hợp G1/G2/G3, không hạ hoặc thay thế. 111 applicable 2D cases và mapping nguyên tắc giữ nguyên; 2D.4-17 OUT OF SCOPE, không PASS. AC-030/T076/T083 cần inventory thực tế và evidence. Không dùng document PASS hoặc mock PASS làm runtime/native PASS.
- Receipt theo [Evidence ledger](docs/evidence/README.md): T/FR/AC/case, test path/layer, RED/GREEN/regression/acceptance, commit/build/artifact SHA, timestamp, OS/build/VM, fixture/consent, command/steps, expected/actual/measurements, raw status, sanitized log link, reviewer và quyết định thật. Không ghi token hoặc dữ liệu cấm. PASS/FAIL/BLOCKED/NOT RUN/OUT OF SCOPE/PASS—DOC ONLY phải phân biệt.
- Chỉ nghiệm thu sau kết quả đo thực và independent review. Giữ toàn bộ FR/AC/Task IDs và mapping hai chiều; không tự phê duyệt thay Owner hoặc reviewer. Mọi MUST phải đạt trước optional/release.

## 8. Mẫu báo cáo cuối mỗi phiên Agent

Ghi rõ: phase/task IDs và phạm vi Owner giao; baseline/branch/HEAD trước-sau; file thay đổi và lý do; FR/AC/mapping; test command, layer, kết quả RED/GREEN/regression/native (bao gồm lỗi/skip); gate và blocker còn mở; evidence link; commit SHA đã xác minh; điều gì chưa làm, quyết định cần Owner; bước tiếp theo. Tách tỷ lệ phê duyệt thiết kế, số task hoàn thành và runtime acceptance. Không dùng tỷ lệ theo đầu mục để nói sản phẩm đã hoàn thành.

## 9. Prompt bàn giao cho Agent tiếp nhận

> Hãy tiếp nhận OpenGuard Kids tại https://github.com/techeback-ctrl/OpenGuard, branch 001-openguard-kids-mvp. Đọc AGENTS.md trước, xác minh HEAD và baseline thiết kế 3a8a3f0 / Constitution v0.1.34, đọc đầy đủ các tài liệu theo thứ tự ở mục 2. P0 đã được Owner phê duyệt; không tái tạo hồ sơ hoặc tự mở lại thiết kế. Tuân thủ lộ trình P0–P8, tasks.md (90 task), FR/AC, traceability, Constitution, PRIVACY.md và các quyết định mới nhất Q1–Q5. Báo trạng thái P1 thực tế và đề xuất công việc tiếp theo theo gate, không bỏ qua blocker hoặc tự coi CLI/native test đã PASS. Khi tôi giao phạm vi thực thi cụ thể, thực hiện theo TDD, lưu bằng chứng thật, xác minh từng commit trên nhánh dự án. Windows 10/11 x64 là nền tảng Agent; không OpenAI API key, không tự CI/deploy/release/sửa main, không dữ liệu trẻ thật, không đổi thiết kế khi chưa duyệt. Báo cáo rõ kết quả, hạn chế và bước tiếp theo.


## 10. UI/UX handoff (UX v0.1 proposal)
Designer and QA: read [DESIGN.md](DESIGN.md), [screen catalog](docs/design/SCREENS.md), [Use Cases](docs/design/USE-CASES.md) and [QA matrix](docs/design/QA-MATRIX.md) after the controlling product baseline. Proposed visual style Calm Family Workspace (Basecamp-inspired), static SVG mockups and supplemental screen/UC/CMP IDs; not Owner-ratified UX, new FR/AC/T, implementation permission, or runtime evidence. Owner review required for visual choices; preserve 44 FR/44 AC/90 tasks, all gates/blockers and safety/privacy. Any conflict with baseline follows §2; no product code/CI/deploy. Designer creates editable variants and QA records actual evidence using existing ledger.
