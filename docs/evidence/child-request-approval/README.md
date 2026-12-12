# Child Request & Parent Approval — scoped implementation receipt

## Xác nhận cộng giờ sau khi mất kết nối

T054/T062 và T056/T064 · FR/AC-003, 011 · NT3, Q2. Thử ngày 12-12-2026 UTC trên nhánh `codex/ogk-handover-19899db` từ [972b0e0](https://github.com/techeback-ctrl/OpenGuard/commit/972b0e0a281efcceff77026c55e3485508f74258). macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, Chrome 158.0.8127.109, pytest 9.2.0. Chỉ dữ liệu tổng hợp, TLS và WSS loopback, không thay đổi hạn chế hệ điều hành.

Khi Agent đã ghi ADD15 vào journal nhưng kết nối đóng trước ACK, hết cửa sổ gửi lệnh không chứng minh thiết bị chưa được cộng giờ. [Màn hình phản hồi](../../../server/request_views.py) đối chiếu loại lệnh, mã, thiết bị, thời điểm quyết định và giới hạn lưu trước khi trả trạng thái. Luồng mới vẫn dùng cấu trúc API và IPC hiện tại.

| Tình huống | Trạng thái trong phản hồi |
|---|---|
| Còn cửa sổ thực thi, chưa có ACK | `queued`, đang chờ Agent |
| Hết cửa sổ, chưa từng giao | `expired`, lệnh hết hạn |
| Hết cửa sổ, đã giao nhưng chưa có ACK | `unavailable`, chưa thể xác minh việc cộng giờ. Cảnh báo không gửi lại |
| Thiếu liên kết, không khớp thiết bị, loại lệnh hoặc thời điểm, hay thiếu bằng chứng giao cho lệnh báo đã xử lý | `unavailable`, không xác nhận nhầm |
| Sau đối chiếu biên nhận hợp lệ trong thời gian lưu | `applied` hoặc `rejected` theo biên nhận, giữ một lệnh và một quyết định |

[Web](../../../server/request_pages.py) và [giao diện trẻ](../../../agent/tray/requests.py) dùng chung [cảnh báo](../../../shared/requests.py). Không thay đổi quyết định chấp thuận, không tự cấp lại. [Kiểm thử](../../../tests/integration/test_requests.py) dùng thời gian điều khiển được để xét đúng ranh giới hết hạn và chuyển lệnh sang expired. Kết nối lại qua WSS thực để đối chiếu journal. Kiểm tra hai trang HTML, JSON phụ huynh, JSON trẻ, nguồn dữ liệu Agent và nội dung hiển thị Tk qua hàm định dạng. Không chờ năm phút thực hoặc chạy Tk trên Windows.

| Bước với `python -B -m pytest -p no:cacheprovider -q` | Kết quả |
|---|---|
| RED · `tests/integration/test_requests.py -k 'grant_offered or grant_expired or unrelated_command'` | 4 lỗi, 1 đạt, 9 không được chọn trong 2,63 giây. Trước khi sửa, lệnh mất ACK hiển thị hết hạn. Thay loại lệnh, thiết bị hoặc thời điểm vẫn trả trạng thái chờ. |
| GREEN · cùng nhóm | 5 đạt, 9 không được chọn trong 3,60 giây. Trước và sau lần kết nối lại, journal tăng đúng 900 giây. Không sinh lệnh mới khi duyệt lại cùng yêu cầu. |
| Bổ sung phép thử thiếu lần giao · `tests/integration/test_requests.py tests/integration/test_requests_browser.py tests/integration/test_requests_auth_browser.py tests/integration/test_commands.py tests/integration/test_server_command_retention.py tests/unit/test_request_ipc.py tests/integration/test_server_runtime.py::test_separate_server_same_family_two_devices_and_restart` | 47 đạt trong 20,63 giây, gồm cả hai bài Chrome, API, WSS, IPC, retention và Server hai thiết bị giả lập. |
| Cài thử và tĩnh | Wheel cài ngoại tuyến khớp 174 tệp, hai cảnh báo bỏ qua bytecode do -B, SHA-256 `b270df81292e80c08637d05e94392e6edb6377cd8c27c198d2cd99b188937eb4`. Tối đa 330 dòng/tệp và 32 dòng/hàm trong năm tệp Python. SHA-256 danh sách mã băm theo đường dẫn `96b0a87d08cb9bbd987087730ad1a22cfe21cf51b55b0931fbd2c75804660370`. |
| Hồi quy · `-ra --tb=short --show-capture=no` | 796 đạt, 28 bỏ qua trong 159,96 giây, mã thoát 0. Gồm 26 ca cần Windows và 2 ca DNS cần Linux cô lập trong số bỏ qua. [Gói giao diện r3](../windows-agent-package/README.md#bản-r3-dùng-cho-bước-kiểm-tra-tiếp-theo) đã chứa cảnh báo mới. |

**PARTIAL.** Chưa nghiệm thu Windows Client, kết nối liên máy hoặc tác động thực lên ứng dụng và mạng. [Video web](../final-product-acceptance.md#video-web-trong-lab) được ghi ở f6889ab với ACK thành công. Không dùng video để chứng minh ca mất ACK này.

## Hồ sơ giai đoạn trước

Baseline [c8ac357](https://github.com/techeback-ctrl/OpenGuard/commit/c8ac3570bbc2d0d2352c0dff518db81d84951975) 493 Linux / 292 Windows PASS, verified in [authentication receipt](../parent-authentication/README.md#verified-browser-readiness-closure--2026-12-12). Scope T054/T062 (FR-003/AC-003, NT3), T069, FR-027/028/043 and existing F4/F5 gates; no new FR/AC/task IDs.

## Increment history

- [fe21021](https://github.com/techeback-ctrl/OpenGuard/commit/fe210218cfde283c7faa807bf3fff502715657df): test-first + prior CI receipt. Linux [48935712986](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48935712986), job 150508412710: 5 failed, 493 passed, 20 skipped, 7 warnings in 142.99s. RED because new endpoints absent (404 without no-store), baseline intact.
- [5e05fd6](https://github.com/techeback-ctrl/OpenGuard/commit/5e05fd6470155f6837a087afa43c6fd9efb24d23): shared request validator, child/parent/device APIs, atomic effect integration, encrypted subject/response/audit, retention, existing command enqueue extracted without internal commit. Linux [48935780716](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48935780716), job 150508631657: **498 passed, 20 skipped, 7 warnings in 170.37s**, GREEN for all five original request cases.
- [72648f0](https://github.com/techeback-ctrl/OpenGuard/commit/72648f06fc72679a5c09ed05de65fdb4540524cf): responsive server-rendered forms, Dashboard/report links, pending/granted/denied history, explicit confirmation, effect status, no browser storage, same-origin CSRF, Chromium role-switch regression.
- [721b2de](https://github.com/techeback-ctrl/OpenGuard/commit/721b2de1bd776d153f472672b52d361ace69da25): core-side authenticated request source, opt-in named pipe dispatcher and native Tk child request panel. SID/session and trusted SCM/PID retained. No UI credential, direct policy write, unlock or arbitrary IPC. Default read-only pipe unchanged unless explicitly enabled.
- [31d9a99](https://github.com/techeback-ctrl/OpenGuard/commit/31d9a993a0ed55c6bc54cfe152cce90c6fbab00b): foreign-owner and revoked-device tests, broad-rule conflict, retention boundary, encrypted request audit verification, policy+audit rollback and real parent password login -> pairing -> device request -> browser approval -> pinned WSS synthetic ADD15 ACK test. Final CI pending.

## Contract and limits

Enabled only when existing event, policy and command Lab configuration is complete. Existing schema versions 6/7 and child_request/audit/command/policy tables reused; no migration. GET/POST /child/requests uses existing scoped child-view session and CSRF. GET/POST /device/requests uses paired device access token over pinned HTTPS; device/child scope derives from credential. GET /parent/requests and POST /parent/requests/{request_id}/decision require current parent session, owner query and CSRF. HTML pages /ui/child/requests and /ui/parent/requests use bounded same-origin native forms; no client-side authorization.

Creation accepts exact fields request_id (UUIDv4), device_id, kind (extra_time/mistaken_block), subject_type and subject. Extra time requests exactly 15 minutes. Mistaken-block accepts normalized .exe basename or existing approved synthetic registered .test domain; no paths, full URL, notes, attachments or free-text response. Child request cannot directly execute commands or edit policy. Max 20 pending per child, display up to 100 records pending first; truncation reported. Stable ID + identical payload retry returns same record; conflicting payload rejected. Native panel retains same request in memory only for explicit uncertain retry; no durable offline queue or automatic resubmission. Manual refresh shows current status. Child web login/session provisioning remains separate; browser child test uses an explicit fixture session, while genuine parent password flow and device-authenticated child transport covered in separate test.

Approval is one BEGIN IMMEDIATE transaction: authorization, pending check, optional effect, request decision and encrypted audit. Same decision/version retry returns existing record; contradictory decision rejected. ADD15 queues exactly one existing command (fresh UUID, original TTL, durable WSS ACK); granted differs from queued/applied/rejected/expired effect. Agent journal ensures idempotent application and NT6 remains independent. No auto-unlock, quota reset or bypass of schedule.

Mistaken-block approval requires expected current revision and active owned credential. Only an unambiguous existing exact app-name block rule with unique authoritative SHA-256 or a single exact-domain (include_subdomains=false) block rule can be switched to allow. Broader/conflicting rules, category-only blocks, NT6 safety domains and stale revisions require explicit manual policy review; no automatic broadening. Publish signed revision, preserve quota/schedule/other rules and nt6_required=true. Policy audit plus request audit atomic. Published/superseded is server publication, not effective Windows application.

Request subject and structured response sealed AES-GCM with domain-separated key derived from existing event MAC key; AAD binds request/child/device and purpose. Audit request:UUID contains actor/scope/time/encrypted peer IP/old-new structured decision. No new ActivityEvent fields or synthetic activity invented. Request and request-specific audit retention <=90 days from creation of each record, existing independent scheduler and read/decision bounds. Activity deletion remains scoped to ActivityEvent; request history and policy/audit separate Q4 business records. Existing command/policy audit lifecycle review remains final gate. No raw credential/body logging, browser storage or new dependency.

Native Lab: ServiceRuntime(..., requests_lab=True) and show_reports(..., requests_lab=True) explicitly opt into request panel; default report-only path unchanged. Actual Windows Runner pipe test is configured for synthetic scoped account and server; physical Windows 10/11, full installation/SCM product enablement, native tray panel interaction and independent review remain final acceptance. No deployment or main modification.

Tests: tests/integration/test_requests.py, test_requests_browser.py, test_requests_auth_browser.py, test_windows_requests.py, tests/unit/test_request_ipc.py. Linux full regression and selected Windows API/IPC/native regression configured; SCM triggered by optional runtime changes. Exact-source final CI not yet verified.


## Verified hosted closure — 2026-12-12

- [Linux 48936144742](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48936144742), job 150509818039, source 5183f51: 505 passed, 21 skipped, 9 warnings in 147.67s; both Chromium request/decision and actual password login -> device request -> WSS ACK tests passed.
- [Windows 48936078527](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48936078527), job 150509631331, source 31d9a99: 303 selected passed in 1890.77s, actual scoped request pipe included; DNS 50/50 each protocol and 0/20 education false positives, Safe Lock 19/19, max stopwatch upper error 1.013s <=2s, accelerated 1500/1500s.
- [SCM 48935967197](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48935967197), job 150509246355, source 721b2de: 5/5 passed, active DNS process recovery and unchanged DNS configuration; new request IPC is opt-in, not active in legacy SCM fixture.
- Linux 31d9a99 505 PASS; 721b2de 501 PASS; earlier 72648f0 499 PASS. No failed latest workflow. Windows Server 2022 hosted evidence, not actual Windows 10/11 acceptance. Continue T018/T020/T021 Agent product integration with final T086/T087 gates retained.
