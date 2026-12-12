# Remote command delivery and durable ACK — synthetic lab evidence

## Lệnh đang chờ khi khởi động lại

**P1/P3 bàn giao · PARTIAL.** T054/T062 và T056/T064, FR/AC-003 và 011, 2D.2-23 và 2D.3-22, liên quan T086. Từ [d8ebf27](https://github.com/techeback-ctrl/OpenGuard/commit/d8ebf276a4605faa77cf398538f7380e881b8a07) trên nhánh `codex/ogk-handover-19899db`, ngày 13-12-2026 giờ Việt Nam. macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#lệnh-đang-chờ-lúc-khởi-động-core).

### Tái hiện và kết quả

[Chín ca mới](../../../tests/integration/test_startup_commands.py) khởi động Core với lệnh đã xếp hàng, dùng HTTPS và WSS ghim chứng chỉ, Server và SQLite thật. Cả hai đầu cùng máy qua loopback, IP LAN mô phỏng, tài khoản và dữ liệu tổng hợp. Thay Named Pipe, ACL, DPAPI, người dùng, lịch gọi heartbeat và thời gian bằng fixture. Dùng tín hiệu từ luồng nhận lệnh để biết đã kiểm tra quyền, không suy ra từ thời gian ngủ.

- Trước sửa, Core mở WSS khi chưa có chính sách đã xác nhận hoặc chưa thấy phiên người dùng. Việc từ chối được ghi bền vững ngay cả khi các điều kiện chỉ thiếu tạm thời do đang khởi động.
- [Khi tạo Core](../../../agent/service/components.py), gắn kiểm tra phiên và chính sách vào [kênh WSS](../../../agent/sync/managed.py). Đợi trong luồng riêng, cho phép dừng. Vẫn đánh giá quyền trước tác động. Không mở kênh nhận lệnh mới khi chưa sẵn sàng và không có ACK cũ. Không kéo dài TTL hoặc dùng bản xem trước từ heartbeat để ra quyết định.
- Khi đã có [biên nhận chờ](../../../agent/sync/command_journal.py), kiểm tra sự tồn tại trước khi mở kênh, đối chiếu nội dung sau xác thực. Nếu chưa sẵn sàng, đóng kênh sau bước đối chiếu. Server có thể đã ghi nhận giao lệnh kế tiếp, trạng thái vẫn là queued và có thể có delivery_uncertain. Kiểm tra lại số giây, khóa và mốc lệnh trong sổ cùng việc chưa có ACK mới.
- Thử LOCK, UNLOCK, ADD15 và duyệt yêu cầu khi máy chưa sẵn sàng. Đúng giây 300, lệnh đã hết hạn không được giao. Mở lại kho qua một lần refresh, giữ thứ tự LOCK, ADD15, UNLOCK. Khi ngắt ACK sau commit, biên nhận được xác nhận lại trước mẫu đầu và tổng vẫn là 900 giây. Khi đổi token lúc mất hiển thị, đợi phiên mới trước khi nhận lệnh. [Hành trình bốn tình huống](../../../tests/integration/test_product_journey.py) đợi WSS sau mẫu đầu tiên và vẫn kiểm tra đúng một kết nối trong suốt hành trình.

| Lượt | Kết quả |
|---|---|
| RED | 7 lỗi trong 9,55 giây. Năm lần đã trả rejected và hai lần Server đã giao lệnh khi chưa đủ điều kiện. |
| GREEN | 7/7 đạt trong 12,26 giây. Bổ sung hai ca mất ACK và đổi token, cùng hành trình và kênh lệnh đạt 17/17 trong 34,90 giây. |
| Hồi quy nhóm | 180/180 đạt trong 75,70 giây. Sau lượt này bổ sung đối chiếu toàn bộ trạng thái journal và ACK trống của lệnh kế khi chỉ xác nhận lệnh cũ. |
| Hồi quy đầy đủ | 1.191 đạt, 0 lỗi, 28 bỏ qua trong 247,38 giây, mã 0. Có 26 ca cần Windows và hai ca DNS cần trình duyệt Linux cô lập. |
| Đối chiếu sau chỉnh hồ sơ | 41 liên kết nội bộ mới và 5/5 ca test_delivery_trace.py, test_spec_kit_checkout.py đạt trong 0,47 giây. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_startup_commands.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_startup_commands.py tests/integration/test_product_journey.py tests/integration/test_managed_commands.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_startup_commands.py tests/integration/test_product_journey.py tests/integration/test_product_lan.py tests/integration/test_managed_commands.py tests/integration/test_commands.py tests/integration/test_pin_rotation.py tests/integration/test_dashboard_commands.py tests/integration/test_requests.py tests/integration/test_request_activity.py tests/integration/test_device_revocation.py tests/integration/test_quota_recovery.py tests/integration/test_core_storage_restart.py tests/unit/test_inflight_decisions.py tests/unit/test_command_journal.py tests/unit/test_command_retention.py tests/contract/test_delivery_trace.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

SHA-256 danh sách băm năm tệp Python đã thay đổi theo thứ tự đường dẫn LC_ALL=C là `60bc9df60be6b09ab6bddab7724542ff1c2f3759df248b2a9170a6f91677873d`. Wheel Python kiểm tra 180 tệp, SHA-256 `185151ab3454799cbcd038df9663dff4075d8140070c6d9d48b79232764e42de`. [Gói r13](../windows-agent-package/README.md#bản-r13-giữ-lệnh-chờ-khi-khởi-động) đã kiểm tra ngoại tuyến.

**Còn mở.** Khi chỉ WSS bị ngắt trong cùng tiến trình và chính sách đã xác thực vẫn còn hạn, kiểm tra này chưa bảo đảm phiên bản mới nhất đã về trước lúc nối lại. Chưa đo độ trễ từ xa, thử quyền hạn chế thật, phục hồi hệ điều hành, thử Windows Client hoặc nghiệm thu độc lập.

## Historical hosted Lab receipt

Date: 2026-12-10 (UTC+7). Branch: `001-openguard-kids-mvp`.
Baseline [e0e297f](https://github.com/techeback-ctrl/OpenGuard/commit/e0e297f3c45e828aeee3d5254e5b566acf3fef49); existing T056/T064, FR-011/AC-011 and relevant FR-032/AC-032, M10, 2D.2-23, 2D.3-22 mappings. Scoped evidence only; task/AC closure and native acceptance are not claimed.

## Verified hosted regression

| Commit | GitHub Actions run | Actual outcome |
|---|---|---|
| b0034cb (inherited code) | [48502730890](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48502730890) | 237 passed |
| f9deb96 | [48504882138](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48504882138) | 237 passed in 29.76 s; new modules wired without breaking prior regression |
| 9a97366 | [48504998854](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48504998854) | 244 passed in 44.89 s; real WSS integration |
| 0dd2914 | [48505040949](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48505040949) | 257 passed in 33.96 s; concurrent replay, persistence and rollback |
| 5844eb2 | [48505208667](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48505208667) | RED: 1 failed, 257 passed in 44.22 s; ADD15 crossing local midnight |
| 376cef2 | [48505260324](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48505260324) | GREEN: 258 passed in 48.18 s |
| d2e26d7 | [48505420500](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48505420500) | FINAL: 260 passed in 38.33 s; job 149009936380 success, pip check clean |

Source tested: `d2e26d79850e7bfde2053fb81a1232ec4aab759a`.
Existing Foundation Regression, Ubuntu 24.04, CPython 3.13, real SQLite/Uvicorn/HTTPS/WSS with disposable TLS certificate and network namespace limited to loopback. No production deployment or native machine changes. Main verified unchanged at `47a6b41d8b26de4d8ec6c261bc47eda95212da49`. Initial integration and unit tests were added after implementation; the midnight defect has actual RED/GREEN evidence. No broader test-first claim.

## Implementation and verified behavior

- Parent HTTPS POST /commands (queued, not applied) and GET /commands/{command_id}; session, CSRF for write, parent ownership, exact target and strict allowlist of lock/unlock/add15. UUIDv4 supplied once by the parent caller as the stable idempotency key. Reusing same ID/scope/kind returns the original command; conflicting replay is rejected. Command issuance and encrypted audit are atomic.
- Persistent pinned WSS /commands only enabled with explicit lab command key. Credential checked at connection, each queue offer and receipt transaction; idle polling 250 ms; receipt timeout 5 s; retry/reconnect uses durable receipt reconciliation before new delivery. Default app retains its previous notification-only WSS channel. No arbitrary execution, remote shell or machine modification.
- Reuse remote_command/audit_entry; migration 5 adds only first-offer metadata and queue index. An offer is not evidence of execution. Expired means no accepted ACK before expiry, not proof of no prior effect; delivery_uncertain identifies unconfirmed offers. A matching previously committed receipt can be accepted late if its reported application time was within validity and the device is still authenticated/authorized.
- Agent journal explicitly synthetic; AES-GCM state and receipt in a single SQLite write transaction. Same command ID concurrent/replay/restart cannot repeat a committed effect in the same durable journal. The model changes only manual_locked and per-day bonus_sec; UNLOCK does not bypass other constraints, NT6 exempt in the model. ADD15 is 900 seconds, capped to the issuance day: expiry is min(issue+300 seconds, next 00:00 UTC+7). No actual quota grant or OS action.
- Tested real WSS commands, three online commands each satisfying a measured under-five-second assertion (no individual measurements exported), wrong scope/role/CSRF, exact expiry and late receipt, live revocation, concurrent 8-way replay, disconnect after Agent commit before ACK, disconnect after Server ACK commit before confirmation, explicit reconnect/restart, failed receipt insertion rolls back state, rejected synthetic effect reports rejected. No ActivityEvent history added.
- Source [integration tests](../../../tests/integration/test_commands.py) and [journal unit tests](../../../tests/unit/test_command_journal.py). Simple source indentation/line inspection on the ten changed Python files found max 225 lines/file (188 for product source), max 33 lines/function. This is a scoped inspection, not final A09 tooling acceptance.

## Decisions and remaining acceptance

Lab-only choices: explicit command storage key; client-provided UUIDv4; 250 ms queue poll; encrypted local single-state journal; 32 pending-receipt batch bound. Parent dashboard UI, full parent login, actual key lifecycle, rate limiting, server retention cleanup, local cleanup lifecycle without new commands, deployment proxy trust, physical DB snapshot rollback, durable key/DPAPI/ACL, hardware/Windows effect attestation, trusted clock across reboot, full quota and NT6 enforcement, real network latency, and Windows client acceptance are not complete. Reported receipt proves a synthetic journal transaction, not actual Windows restriction; client-reported application time is not native attestation. Reconnect paths tested by explicit re-open; continuous Windows service lifecycle not accepted. Retain existing Q/R/S/QA/A, quality and independent review gates. No release approval or full AC-011/T056/T064 completion claimed.

Next scoped work: authenticated offline ActivityEvent outbox/batch sync, with 7 fields/9 types, durable Server commit before ACK, idempotency and deletion generation/cutoff checks. Keep actual enforcement disabled until native safety prerequisites are met.
