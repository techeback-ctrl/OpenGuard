# Parent Dashboard integration — implementation receipt

Baseline 03d6cd0 (465 Linux / 269 Windows / 5 SCM PASS). Hosted network closure committed [1d7156c](https://github.com/techeback-ctrl/OpenGuard/commit/1d7156c16b237356686b8c97105309dc11915768); Windows client acceptance moved to [T086/T087](../final-product-acceptance.md), not waived.

## Làm mới nền và thông báo yêu cầu

**20/12/2026 · Lab cục bộ.** T054/T062 và T061/T069, FR/AC-003 và 043. Baseline `2a0ebea`. Chạy HTTPS loopback, SQLite và Chromium 159 trên macOS 26.6 arm64 với dữ liệu tổng hợp.

- Dashboard tự làm mới sau mỗi 15 giây, đối chiếu mã phiên hiện có. Ca trình duyệt cập nhật trạng thái của thiết bị và bộ đếm khi bảng ghép nối đang mở. Focus và dấu xác nhận đồng ý được giữ.
- Chuông mở danh sách có phạm vi phụ huynh. Lượt mở chỉ đánh dấu các yêu cầu được hiển thị. Ca kiểm tra đi qua tải lại, mất mạng, phiên trẻ, khác chủ và số chưa đọc vượt số mục được hiển thị. Dấu đọc được giữ trong RAM của Server đến khi yêu cầu hết hạn hoặc Server khởi động lại. [Kiểm kê](../../../PRIVACY.md#runtime-supplement--childrequest-2026-12-12-lab-candidate)
- RED có hai lỗi ở phần liên kết cập nhật và nút thông báo. Lượt Chromium cuối đạt 30/30, gồm cả hồi quy phiên, ghép nối, báo cáo và phân quyền yêu cầu. [Kiểm thử](../../../tests/integration/test_dashboard_live.py)
- Hồi quy API và dữ liệu đạt 40, một ca được bỏ qua khi chạy nhóm thiếu Chromium và đã đạt trong nhóm trình duyệt. Ca `test_profile_and_audit_commit_together` lỗi trên baseline `835bc2c` do fixture đổi vai trò sang admin và gặp ràng buộc bất biến. Ca này được loại khỏi lượt hồi quy API sau khi đối chiếu baseline. Nghiệm thu Windows Client và triển khai Railway của thay đổi này còn mở.

**Nhãn Trực tuyến · T061/T069, FR/AC-043.** Từ baseline `5b11a4b`, đổi nhãn ô tổng quan thành **Trực tuyến**. Trên Chromium 159 với HTTPS loopback, RED xác nhận nhãn cũ. GREEN và hồi quy đạt 5/5, gồm kiểm tra tự cập nhật sau 15 giây khi biểu mẫu ghép nối đang mở. [Kiểm thử](../../../tests/integration/test_dashboard_live.py)

## Implemented increments (new regression results require exact-source CI)

- [077b163](https://github.com/techeback-ctrl/OpenGuard/commit/077b163c0a523f39feb7d880c5acb7074391c7e9): HTTPS parent dashboard, ownership at query, current heartbeat presence, per-device published version, consented one-time pairing from the browser. No device token, fingerprint or password exposure; preexisting valid parent session required. No inferred quota balance or device-applied policy revision.
- [18b1f91](https://github.com/techeback-ctrl/OpenGuard/commit/18b1f91be5507f752ed391e318988a7fe4b93b02): GET/POST /parent/devices/{id}/policy; strict bounded JSON, HTTPS, CSRF, owner and active credential verification inside write transaction, exact expected_version (409 if stale), HMAC-signed immutable revision, enforced NT6 marker, encrypted audit actor/time/IP/old/new and atomic rollback. Existing Agent GET /policy unchanged. No extra DB schema/dependency.
- [11f65a5](https://github.com/techeback-ctrl/OpenGuard/commit/11f65a54c0ea49a4de63976a79440a3e377d2e00): mobile-responsive per-device quota, 336 slots (UTC+7), app name/hash and domain/subdomain allow/block editing with explicit publish confirmation; no unsafe auto-save; revision conflict and uncertain response require reload.
- [76490fa](https://github.com/techeback-ctrl/OpenGuard/commit/76490fa71e1e03499361851790885a273681f387): existing HTTPS /commands and pinned WSS queue/ACK integration, 20 recent owned commands, status refresh, confirmation and stable same-ID retry for uncertain POST. Synthetic journal effect clearly labelled, not real OS effect. No automatic duplicate ADD15.
- Unified dashboard links actual existing day/week reports and deletion receipts; report pages link back to dashboard. No duplicate aggregation engine.

Tests authored with implementation: test_dashboard.py, test_dashboard_policy.py, test_dashboard_editor.py, test_dashboard_commands.py, test_dashboard_reports.py and test_dashboard_browser.py. Real HTTPS/SQLite fixture, owner/child/admin negatives, stale/concurrent revision, atomic audit rollback, Agent signature/cache acceptance, pinned WSS synthetic command ACK, responsive Chromium, one-time pairing and existing report/deletion parity. Full Linux and selected Windows regression configured; browser tests run in Linux namespace. A separate observed RED-before-GREEN run has not been obtained in this increment; do not claim it. Intermediate Windows CI may be cancelled by existing branch concurrency; final code must pass.

Scope: FR-009/010/011/014/015/021/023/027/031/032/033/034/041/043, corresponding existing AC and tasks. Primary acceptance remains OPEN. Parent login/session creation/logout, child/profile CRUD, request/approval, child audit read view, applied revision and actual remaining quota telemetry, physical Windows enforcement, installer and final independent review are not provided by this increment. Report links only enabled when event storage configured. Lab signing keys provided by caller; production key provisioning remains open. No deploy, no main changes, no API key.

## Verified integration — 2026-12-12 UTC+7

Exact source [8e8dc9e](https://github.com/techeback-ctrl/OpenGuard/commit/8e8dc9e76bb7b8b44aa8ef7e38d72b9236382c65).
- [Linux 48914873532](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48914873532), job 150439220711: 479 passed, 20 skipped, 5 warnings in 127.19s. Actual Chromium mobile editor, remote command receipt and pairing tests passed.
- [Windows 48914873453](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48914873453), job 150439245033: 280 selected tests passed in 1384.51s (Windows Server 2022). All focused DNS, Safe Lock, WSS, quota and native checks PASS; worst stopwatch upper error .019s <=2s; 1500/1500 simulated active seconds.
- Linux increments 077b163: 468 PASS; 18b1f91: 472 PASS; 11f65a5: 474 PASS; 76490fa: 477 PASS. Intermediate Windows cancelled by concurrency, not failed. SCM last actual 5/5 on 03d6cd0, not re-executed here.
- Dashboard integration hosted Lab PASS; formal acceptance remains PARTIAL. Parent sessions still fixture-created at this source. Real login/logout/revoke, actual client enforcement, independent review and remaining T086/T087 gates OPEN.
