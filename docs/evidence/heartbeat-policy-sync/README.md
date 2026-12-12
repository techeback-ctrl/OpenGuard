# Authenticated heartbeat and policy synchronization — scoped lab evidence

## Tóm tắt lệnh chờ

Ngày 13-12-2026 giờ Việt Nam, từ [c294b6b](https://github.com/techeback-ctrl/OpenGuard/commit/c294b6b0eaaf0bfaa6dfd37ed98fce8d467dd465), nhánh `codex/ogk-handover-19899db`. T055/T063 và T056/T064, FR/AC-010 và 011. macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0, tài khoản tổng hợp, hai thiết bị cùng hồ sơ, HTTPS/WSS loopback. [Đề bài mục 2.3](../../source/MoTa_Doan_QLyViecSuDungPCCuaTre.extracted.md) và [hợp đồng Lab](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#heartbeat-trong-lab--fr-010).

Trước thay đổi, heartbeat chỉ trả giờ và phiên bản policy. [Server](../../../server/devices.py) giờ đọc cùng giao dịch xác thực thiết bị, [kiểm tra quyền của người phát](../../../server/audit_store.py) và trả danh sách tóm tắt tối đa 32 lệnh đầu. Đây là giới hạn kỹ thuật cho bản Lab. Kênh WSS vẫn xử lý toàn bộ hàng đợi. [Agent](../../../agent/sync/heartbeat.py) kiểm tra cấu trúc và hạn trước khi nhận mốc giờ. Cần cập nhật Agent và Server đồng bộ vì phản hồi cũ thiếu pending_commands, Agent cũ cũng từ chối trường lạ.

| Kiểm tra với `python -B -m pytest -p no:cacheprovider -q` | Kết quả |
|---|---|
| RED · `tests/unit/test_heartbeat_clock.py tests/integration/test_commands.py -k 'summary or summaries or heartbeat'` | 4 lỗi, 28 đạt, 11 không được chọn trong 1,11 giây. Thiếu danh sách, Agent từ chối mẫu hợp lệ, chấp nhận mẫu thiếu trường và chưa truyền ngữ cảnh kiểm tra bên phát. |
| GREEN · `tests/unit/test_heartbeat_clock.py tests/integration/test_heartbeat.py tests/integration/test_commands.py tests/integration/test_propagation.py tests/unit/test_quota_refresh_outage.py tests/unit/test_quota_engine.py tests/unit/test_native_quota.py tests/integration/test_server_runtime.py` | 139 đạt trong 29,51 giây. Đọc hai lần vẫn còn đủ lệnh, không tạo offer, không lộ sang thiết bị khác. Sau ACK qua WSS chỉ còn lệnh chưa xác nhận. Hết hạn, chưa đến giờ hoặc sai bằng chứng người phát đều bị loại. |
| Bổ sung · `tests/integration/test_commands.py -k 'preview or heartbeat'` | 3 đạt, 11 không được chọn trong 2,49 giây. Với 33 lệnh chờ, thấy 32 đúng thứ tự, DB còn 33 và không có offer. Sau đổi chủ, không trả lệnh của chủ cũ. |
| Hồi quy · `-ra --tb=short --show-capture=no` | 659 đạt, 0 lỗi, 28 bỏ qua trong 117,33 giây. 26 ca Windows, 2 ca DNS trình duyệt Linux cô lập. |
| Cài thử và tĩnh | Cài wheel ngoại tuyến khớp 171 tệp, hai cảnh báo bỏ qua bytecode khi dùng -B. SHA-256 wheel `21e08f6f82db08aeb659da9d2a691bf0e646ff23be0ac3fd6d76281312b8f22f`. `git diff --check` đạt, 10 tệp Python tối đa 333 dòng/tệp và 38 dòng/hàm theo AST. SHA-256 danh sách `shasum -a 256` theo đường dẫn `5f3d835bc8f499839a377c700250bf8fd4ab71ef3714139e4b2f63744877a980`. |

**PARTIAL.** Không tự chạy CI, kích hoạt hạn chế hay triển khai. Chưa đo tác động thực trên mạng liên máy hoặc OS Windows. Còn mở vòng đời khóa, danh mục dữ liệu đầy đủ, phê duyệt độc lập và các AC liên quan.

## Lịch sử triển khai trước thay đổi

Date: 2026-12-10 (UTC+7). Branch: `001-openguard-kids-mvp`.
Baseline [c5feed2](https://github.com/techeback-ctrl/OpenGuard/commit/c5feed2a836cc1e38923654347710f8004d5310a).
Existing tasks T055/T063/T067/T068; FR-010/AC-010, FR-032/AC-032, FR-033/AC-033.
This receipt covers synthetic Linux lab transport and cache behavior, not complete AC closure or Windows enforcement.

## Verified GitHub Actions results

| Commit | Run | Actual outcome |
|---|---|---|
| c5feed2 | [48500417025](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48500417025) | 187 passed in 17.64 s |
| 0af4d2e | [48501791247](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48501791247) | RED: 16 failed, 187 passed; missing heartbeat endpoint (404) |
| 28cc8f1 | [48501869682](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48501869682) | 203 passed in 24.56 s |
| 41cbba8 | [48502007679](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48502007679) | 219 passed in 35.38 s |
| 0bc6331 | [48502144833](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48502144833) | Collection error: policy module absent; not behavioral RED evidence |
| 303658b | [48502262472](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48502262472) | 229 passed in 28.65 s |
| 23c4594 | [48502555921](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48502555921) | 232 passed in 36.72 s; actual end-to-end policy propagation |
| 836d471 | [48502700774](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48502700774) | RED: 5 failed, 232 passed in 35.13 s |
| b0034cb | [48502730890](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48502730890) | GREEN: 237 passed in 29.31 s; no broken requirements |

Tested source HEAD: `b0034cbf084b506d0f3400a6e6229c07b276346a`.
Ubuntu 24.04 hosted runner, locked CPython 3.13 dependencies, loopback-only network namespace; real disposable TLS CA/Uvicorn/SQLite. Existing Foundation Regression workflow, `python -m pytest -q`. No deploy or main modification. Main independently checked at 47a6b41d8b26de4d8ec6c261bc47eda95212da49.

## Scope and implementation

- Heartbeat: authenticated HTTPS, credential scope/expiry/revocation checked inside the SQLite write transaction, one current last_seen value, no heartbeat history. Server UTC time is epoch microseconds. Agent uses a monotonic 60-second schedule and an in-memory time anchor; invalid credentials, failed transport, malformed reply or regressed clock clear stale state. Lab online threshold is three periods (180 s); not a policy cache lifetime or production SLA. Quota period and usage are input-validated, not reconciled or used to grant quota. No queued commands delivered in this increment.
- Transport: fixed HTTPS origin/allowlisted endpoints, CA/hostname/TLS 1.2+ and exact certificate pin on the same socket before request. No insecure fallback, no proxy or redirects. Existing WSS notification remains separate.
- Policy: authenticated GET /policy derives device/child scope from access credential; explicit caller-provided per-device 256-bit HMAC key and independent storage key. Canonical JSON/HMAC-SHA256, strict typed v1 lab subset (quota, 336-slot schedule, app/domain rules and NT6-required marker). Transactional publication of immutable revision and device pointer by internal lab fixture; not a public parent write endpoint. Stored rules/safety encrypted with AES-GCM; corrupted storage fails closed.
- Agent cache: one current encrypted SQLite row; verifies signature, device and child, revision and same-version integrity before acceptance. Rejects stale or conflicting policy; persists across normal process restart. SyncCycle connects heartbeat advertisement to retrieval and cache acceptance without activating restrictions. Real HTTPS request/response tested with deterministic fake monotonic clock; no 60-second wall-clock performance acceptance claimed.
- Tests: [heartbeat integration](../../../tests/integration/test_heartbeat.py), [clock and presence](../../../tests/unit/test_heartbeat_clock.py), [policy integrity](../../../tests/contract/test_policy_integrity.py), [policy propagation](../../../tests/integration/test_propagation.py). Cross-child scope, invalid/revoked/expired credentials, wrong pin, tamper, old/same-version conflict, restart and next-tick propagation exercised. Final five negative tests demonstrate actual RED before hardening and GREEN afterwards.

## Remaining gates

No full product AC/task completion claimed. Full policy schema/category/SafeSearch/NT6 enforcement and parent publication audit/authorization remain unimplemented in this increment. Key provisioning/rotation, Windows DPAPI/ACL and trusted monotonic time across reboot, physical rollback of the whole cache database, 72-hour offline validity, consent/deletion generation reconciliation, remote commands, quota accounting, actual Windows service lifecycle and measured online propagation SLA remain open. Lab cache is not authorization to enforce restrictions. Preserve all affected Q/R/S/QA/A and independent reviewer/release gates. Next: authenticated remote-command delivery and durable ACK/idempotency in synthetic lab, subject to the existing safety gates.
