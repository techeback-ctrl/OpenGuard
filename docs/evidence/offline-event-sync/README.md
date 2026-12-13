# Offline event synchronization and durable outbox — scoped Lab evidence

## Đối chiếu khóa trước khi ghi hoạt động

**P1 và P4 bàn giao · PARTIAL.** T057/T065, T016/T027, T054/T062, T071/T078 và T075/T082, FR/AC-012, 040, 003, 002, 026 và 029. Kiểm tra liên quan T010/T021, T060/T068, T077/T084 và T012/T023, FR/AC-009, 033, 034 và 035. Q2, Q4-C/E/G/H, M06, M13, 2C-11/12/17, 2D.1-14/21 và 2D.3-24. [Đầu vào c0a00d0](https://github.com/techeback-ctrl/OpenGuard/commit/c0a00d05bcd4b71a178da8afc6b34cdddba9ef95) trên `codex/ogk-handover-19899db`. Ngày 13-12-2026 giờ Việt Nam. macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. Tài khoản, hoạt động, khóa và chứng chỉ tổng hợp. SQLite WAL và HTTPS ghim chứng chỉ trên loopback. Không dùng dữ liệu trẻ thật.

### Lỗi quan sát được và cách khắc phục

Mất ACK sau khi Server đã ghi một truy vấn. Đổi duy nhất khóa lưu hoạt động thành một giá trị đúng định dạng. [Server](../../../server/events.py) dẫn xuất cả khóa mã hóa và khóa nhận dạng lô từ khóa này. Trước sửa, cùng một lô nhận ACK lần nữa với hai hàng hoạt động, hai biên nhận lô và hai biên nhận sự kiện. Agent dọn hàng chờ. Lỗi xảy ra với cả bảy loại Agent được gửi.

Theo [hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#đối-chiếu-khóa-trước-khi-ghi-hoạt-động), trong giao dịch ghi đã xác thực, chọn đúng một sự kiện của máy và trẻ, sau mốc xóa, chưa đủ 90 ngày và không vượt giờ Server. Nếu có subject, xác thực AES-GCM với dữ liệu liên kết rồi bỏ kết quả trong RAM. Khi subject rỗng, kiểm tra HMAC có sẵn trên biên nhận cùng máy và cùng hạn. Không cần thêm dữ liệu vào [inventory](../../../PRIVACY.md#đối-chiếu-khóa-trước-khi-ghi-hoạt-động). Không tìm thấy sự kiện hợp lệ nhưng còn biên nhận sự kiện chưa hết hạn thì từ chối ghi.

Kiểm tra ba truy vấn bằng `EXPLAIN QUERY PLAN` trên schema SQLite thử in-memory, không tạo tệp. SQLite chọn chỉ mục `activity_device_time` cho khoảng thời gian của máy, `event_key_expiry` cho biên nhận cùng hạn và khóa chính của biên nhận cho trường hợp không có hoạt động. Đây là quan sát về kế hoạch truy vấn, chưa đo KPI khi có tải.

Khi không khớp, trả 503 không kèm dữ liệu. [Yêu cầu và quyết định cấp giờ](../../../server/request_activity.py) tạo hoạt động trong cùng giao dịch nên cũng hoàn tác, kể cả ADD15 đã đưa vào hàng chờ. [Bộ đồng bộ](../../../agent/sync/managed.py) nhận `rejected`, đặt cờ dừng và giữ lô. Sau khi khôi phục khóa và mở lại hàng đợi, đúng biên nhận cũ mới cho phép dọn lô. Xem [hướng dẫn khi Agent đã dừng](../server-runtime/README.md#khi-mở-lại-cơ-sở-dữ-liệu-lab). Không giả định tự nối lại.

### Mỗi lần đổi một khóa

[Khởi chạy CLI](../../../tests/integration/test_server_runtime.py) với `--init`, cấp phụ huynh, `--serve`, đăng nhập, tạo hồ sơ, ghép, phát chính sách. Dùng ba tiến trình Server liên tiếp cho mỗi trường hợp, với cùng DB và chứng chỉ. Lần thứ hai chỉ thay một khóa. Cả bảy lần Server vẫn trả thành công ở `/health`. Chỉ kiểm tra thao tác nêu trong bảng, không suy rộng sang mọi API.

| Khóa thay sai | Quan sát ở lần thứ hai | Dùng lại bộ khóa ban đầu |
|---|---|---|
| ENROLLMENT | Đọc audit của thiết bị trả 503 khi không xác thực được trường người thực hiện. | Đăng nhập được, chính sách và ba mục audit giữ nguyên. |
| CONSENT | Đọc chính sách thiết bị trả 401. | Như trên. |
| PARENT_AUTH | Đăng nhập hợp lệ của dữ liệu thử trả 401, không cấp cookie phiên. | Như trên. |
| POLICY_STORAGE | Đọc chính sách trả 503. | Như trên. |
| POLICY_SIGNING | Đọc chính sách trả 503. | Như trên. |
| COMMAND_STORAGE | Đọc audit có lệnh đã ghi trả 503. | Như trên. |
| EVENT_STORAGE | [Gửi lại lô](../../../tests/integration/test_event_key_continuity.py) trả 503. | Nhận đúng ACK cũ. Báo cáo tuần của phụ huynh và thiết bị đều ghi đúng một truy vấn. |

### Kết quả thực thi

Dùng `python -B -m pytest -p no:cacheprovider -q` với các đường dẫn dưới đây, `-ra --tb=short --show-capture=no` cho các nhóm và `-ra --tb=no --show-capture=no` cho hồi quy toàn bộ. Không cộng các lượt trùng nhau.

| Lượt | Kết quả |
|---|---|
| RED · `tests/integration/test_event_key_continuity.py` | 11 lỗi, 1 đạt trong 2,42 giây. Ghi trùng, ACK sai, không từ chối dữ liệu đã đổi và quyết định duyệt vẫn được lưu. |
| GREEN ban đầu | 12 đạt trong 5,12 giây. Thêm kiểm tra quyền, thời gian, hàng đã sửa, tình huống nhiều sự kiện trùng thời điểm và biên nhận của máy khác. |
| Nhóm lưu trữ và nghiệp vụ | 151 đạt trong 39,23 giây. Gồm `tests/integration/test_{event_key_continuity,offline_sync,request_activity,requests,deletion,report_parity,server_runtime}.py`, `tests/unit/test_{event_outbox,crypto}.py` và `tests/contract/test_field_migration.py`. |
| CLI và luồng Core | 44 đạt trong 43,07 giây với `tests/integration/test_{event_key_continuity,server_runtime,product_journey,server_lan_flow}.py`. Kiểm tra thêm dừng luồng đồng bộ và mở lại hàng đợi. |
| Hồi quy lần đầu | 1.454 đạt, 1 lỗi, 33 bỏ qua trong 308,98 giây. Chạy trước khi bổ sung bảy ca CLI. [Ca lọc hết hạn](../../../tests/integration/test_report_ui.py) trả 503 thay vì 200 khi đồng hồ thử lùi hai giây. Tái hiện riêng. |
| RED bổ sung và sửa | Ca mới `test_key_proof_does_not_open_a_future_row` cũng lỗi 503. Chuyển biên trên vào truy vấn để chọn bản ghi hợp lệ gần nhất. Giữ nguyên kiểm thử cũ. Cả hai ca và ba biến thể dữ liệu không nhất quán đạt 5/5 trong 1,19 giây. |
| Hồi quy cuối | 1.463 đạt, 0 lỗi, 33 bỏ qua trong 578,13 giây. Có 31 ca cần Windows và hai ca cần trình duyệt Linux cô lập. Bộ hiện tại thu thập được 1.496 ca. Chỉ mục 41 MUST dẫn tới 104 tệp, gồm 1.255 ca. |
| Wheel ngoại tuyến | [Dựng, cài tách biệt và kiểm tra](../../../tests/lab/check_installed_wheel.py) đủ 181 tệp. SHA-256 `1d7a4b53e9b4f41cc9a58e5e6dcdbdddcfb16ec52d773e8f95f48afa8911c9b7`. Hai cảnh báo bỏ qua biên dịch bytecode do dùng `-B`. Gói giao diện và Agent r22 không chứa mã Server đã sửa. |

Bốn tệp Python thay đổi dài nhất 283 dòng, hàm dài nhất 32 dòng. SHA-256 của danh sách `shasum -a 256` theo đường dẫn sắp với `LC_ALL=C` là `5950b27cf829b95d298d306cb76ee8af0ab322baa42adea16067421d9a70707b`.

**Giới hạn.** Dữ liệu trống, đã hết hạn hoặc đã xóa không cho biết khóa gốc. Một bản ghi không chứng minh toàn kho đồng nhất, không sửa dữ liệu đã ghi bằng nhiều khóa, không phát hiện mọi hỏng hóc hoặc xác minh mọi đường ghi khác như từ chối yêu cầu không phát sinh hoạt động. Chưa có xác minh bộ khóa khi khởi động, cấp phát, luân chuyển an toàn hoặc thử DPAPI/ACL trên Client. Không thay schema, thời hạn, thông tin xác thực, giao thức hoặc quyền. Không chạy CI, mở LAN, can thiệp Windows hay tự duyệt PQG, AC hoặc nghiệm thu độc lập.

Date: 2026-12-10 (UTC+7). Branch: `001-openguard-kids-mvp`.
Baseline [ec1499a](https://github.com/techeback-ctrl/OpenGuard/commit/ec1499ae20ff9237fdaa9c0f11f5c47e83d4b3a2).
Existing T057/T065, FR-012/AC-012; related FR-002, FR-007, FR-029 and M06/M07. This is a synthetic Server/Agent network and persistence increment, not full product or Windows acceptance.

## Actual hosted evidence

| Commit | GitHub Actions run | Outcome |
|---|---|---|
| d2e26d7 | [48505420500](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48505420500) | 260 passed in 38.33 s |
| 37ebaaf | [48506502067](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48506502067) | RED: 1 failed, 260 passed in 46.25 s; event-state endpoint returned 404 |
| 5cbaaf6 | [48507034445](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48507034445) | 278 passed in 52.66 s; real pinned HTTPS and transactional event retry |
| 64dc016 | [48507202894](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48507202894) | 300 passed in 64.20 s; strict 7 fields/9 types, local journal tests |
| 059fcce | [48507323660](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48507323660) | RED: 1 failed, 301 passed in 67.12 s; state-only sync failed to purge expired rows |
| 6c81fde | [48507347405](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48507347405) | GREEN: 302 passed in 61.06 s |
| 324c95d | [48507556526](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48507556526) | FINAL: 304 passed in 70.11 s; job 149017203212 success; pip check clean |

Tested code `324c95db9bf3f289173899ca8015bd56e7bb22c6`. Existing Foundation Regression; CPython 3.13.18 on hosted Ubuntu 24.04, real SQLite and disposable loopback HTTPS, network namespace with loopback only; no new dependencies. Main independently checked at `47a6b41d8b26de4d8ec6c261bc47eda95212da49`. 44 additional passing cases compared to baseline.

## Implementation

- Strict Pydantic ActivityEvent has exactly ts, device_id, child_id, type, subject, duration_sec and policy_id and the approved nine event types. Wire timestamps use existing epoch microseconds convention. Domain subjects must be in explicit synthetic normalized allowlist; application subjects restricted to normalized .exe names. No full URL, path, title, raw DNS subdomain, extra field or domain duration. No collector or new ActivityEvent field/type.
- SQLite Agent Outbox: AES-GCM encrypted event content and batch metadata, explicit Lab key and scope; WAL, FULL synchronous and secure_delete. Stable caller-created UUID per captured event, at most 4096 queued records, immutable pending batch up to 64 events and 64 KiB wire limit. Pending batch stores identity/order only, not a second copy of content. Capacity failure explicit; actual capture producer/backpressure integration remains open.
- Authenticated pinned HTTPS GET /events/state and POST /events, explicitly enabled for Lab. Server checks token expiry/revocation, scope and existing policy, strict event schema, time/90-day retention and current generation/cutoff inside the ingest transaction. Subject ciphertext and receipt-only metadata; commit before ACK. Migration 6 adds batch payload digest/count/expiry and event-key receipt digest/expiry; technical metadata outside ActivityEvent. These are Lab candidate metadata, not a new normative inventory approval.
- Batch idempotency uses keyed digests and rejects changed payload under the same ID; stable event keys deduplicate across new batches without conflating two legitimately identical events with different keys. ACK accepted_count means number of events covered by durable receipt, not number of new inserts. Local deletion only after exact receipt matches pending batch. Explicit restart/lost-ACK and concurrent replay tested.
- GET state returns scoped generation/cutoff and authenticated server UTC anchor. Reconciliation removes expired or pre/at-cutoff intervals, invalidates old batch, reuses stable event keys for retained events; stale generation rejected even for a previously accepted batch. app_stop uses separate interval_start metadata, not ts-duration_sec (idle time excluded from duration). The synthetic producer supplies trusted interval boundaries; Agent requires current in-memory monotonic anchor (max 72h Lab validity), rejects clock regression and cannot collect/prepare new events without authenticated state. Server independently checks supplied scope, generation, timestamps, interval and cutoff; this is not attestation against a compromised Agent. Existing pending events can be reconciled after restart using fresh state and authenticated stored metadata.
- Internal synthetic advance_deletion helper advances generation and cutoff at current Server time and deletes child events and receipt metadata atomically; not a public parent delete route or per-device deletion ACK. Purge at 90 days from event ts during authenticated state or ingest, plus explicit Server cleanup method; local prune on reconciliation/preparation/enqueue/cleanup with trusted time. Physical erasure of WAL, snapshots and backups is not claimed. Scheduled cleanup without any connection, trusted time after reboot, and complete Hybrid Deletion acceptance remain open.
- Caller-owned retry loop: 5-second wait for network loss/empty/reconciliation, 100 ms after accepted batch, stops on untrusted/unauthorized/rejected/storage failure. No automatic Windows Service activation.

## Tests and source inspection

[Integration](../../../tests/integration/test_offline_sync.py) and [unit](../../../tests/unit/test_event_outbox.py) cover lost ACK after real Server commit, restart, 65-event split, eight concurrent retries, event/batch conflict, rollback of failed second insertion, invalid schema, wrong policy, revocation/pin, deletion between state fetch and upload, preservation only of proven post-cutoff events, app_stop crossing cutoff, 89/90/91-day retention, partial expiry rebatch with stable survivor key, state-only retention regression, exact 7/9 schema, invalid ACK, anchor/cutoff rollback, corruption, reconnect loop. Simple source indentation/line inspection across 11 changed Python files: maximum 297 lines/file (215 product source), 40 lines/function. Not final A09 tooling approval.

## Remaining gates and decisions

No full task/AC, production deployment or release approval. Lab choices: fixture-only domain allowlist instead of production PSL, 64 events/64 KiB batch, 4096-record queue, explicit 72-hour in-memory anchor bound, stable UUID event keys and interval metadata with keyed receipt digests, bounded polling. Preserve existing privacy/safety/architecture and independent review gates. Remaining: production source minimization and PSL normalization, actual foreground/DNS event capture, local key protection (DPAPI/ACL), scheduled retention independent of sync, parent deletion authorization/CSRF/audit, per-device deletion receipt/ACK, cache/report invalidation, trusted time tolerance/boot lifecycle, server rate limiting, queue capacity handling, full snapshot rollback/recovery and Windows native acceptance. No real child data, OS changes, deploy or main modification. Next scoped increment: Hybrid Deletion Synchronization & Per-device Durable ACK.
