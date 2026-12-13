# Network Safety & DNS Integration Closure — scoped service Lab

## Đối chiếu DNS trong phiên cài và gỡ

**P2 và P3 bàn giao · PARTIAL.** T009/T020, T045/T050, T086. FR/AC-008, 042 và 023. Q3, Q4-I, 2D.2-29. Ngày 13-12-2026, khoảng 14 giờ 04–14 giờ 11 (UTC+7), nhánh `codex/ogk-handover-19899db`, từ [2d061b2](https://github.com/techeback-ctrl/OpenGuard/commit/2d061b2a21df064cd52c8f070e6e37f94e095dc9). macOS 26.6 arm64, CPython 3.14.5, pytest 9.2.0. Dùng địa chỉ mẫu, lệnh Windows giả lập và DNS loopback. Không chạy PowerShell, thay đổi máy, khởi động Service, đăng ký CI hoặc dùng dữ liệu trẻ.

[Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#đối-chiếu-dns-trong-một-phiên-windows) và [quy trình Client](../../lab-safety.md#đối-chiếu-dns-trong-phiên-cài-và-gỡ). Bài SCM cũ trả thẳng JSON. Khi so sánh sai, pytest có thể in cả hai danh sách. [Bộ đối chiếu](../../../tools/windows_lab_dns.py) đọc ba thuộc tính từ [Get-DnsClientServerAddress](https://learn.microsoft.com/en-us/powershell/module/dnsclient/get-dnsclientserveraddress?view=windowsserver2025-ps) và dùng [ConvertTo-Json](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/convertto-json?view=powershell-5.1) với một mảng đầu vào. Giới hạn 30 giây mỗi lần. So theo chỉ số giao diện, họ IP và thứ tự máy chủ. [Giới hạn dữ liệu](../../../PRIVACY.md#kiểm-tra-dns-của-máy-thử) áp dụng cả khi PowerShell lỗi hoặc hết thời gian.

[Ca Client](../../../tests/lab/test_runtime.py) lấy mốc sau khi đối chiếu bộ cài, trước khi thử ngắt sao chép. Đọc lại sau từng bước. Khi đã cài thành công, luôn thử gỡ bằng biên nhận đã xác minh trước khi đo lần cuối. [Hai ca SCM](../../../tests/integration/test_scm_dns.py) giữ điều kiện riêng, kiểm tra sau dừng hoặc phục hồi, rồi sau dọn. Nếu bài thử đã lỗi và DNS cuối phiên cũng lỗi, giữ lỗi ban đầu và thêm kết quả DNS. Mốc cuối khớp không xóa sai lệch ở mốc giữa.

| Lượt | Dữ liệu và kết quả |
|---|---|
| RED | 10 lỗi trong 0,52 giây trên hàm cũ. Chín bộ sai vẫn làm được mốc. Địa chỉ mẫu xuất hiện trong biểu diễn mốc. |
| GREEN | 10/10 đạt trong 0,05 giây sau khi đổi bộ đọc và tách đối chiếu. |
| RED bổ sung | 57 đạt, 2 lỗi trong 0,09 giây. Còn tham chiếu khóa khi thoát và có thể lộ nội dung lỗi ngoài dự kiến. |
| GREEN và kiểm tra mốc | 59/59 đạt trong 0,06 giây. Thêm kiểm tra quyền và điều phối cài gỡ. Sửa một cảnh báo của pytest về tham số dạng iterator. [70/70 đạt](../../../tests/integration/test_windows_dns_snapshot.py) trong 0,68 giây với cảnh báo tính là lỗi. |
| Hồi quy liên quan | 336 đạt, 0 lỗi, 9 bỏ qua trong 46,38 giây. Bảy ca cần Windows, hai ca cần Linux cô lập. Không cộng dồn các lượt. |
| Kiểm tra sau khi sửa hồ sơ | 42/42 đạt trong 3,45 giây. Spec Kit đọc đúng thư mục tính năng. 90 task, 44 cặp FR/AC, 41 MUST có 307 liên kết đến 113 tệp, 15 thực thể và 80 trường. Chỉ T005 và T006 đã đánh dấu. Thu thập 1.733 bài trong 146 tệp, chưa chạy lại toàn bộ ở lượt này. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_windows_dns_snapshot.py -W error --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_windows_dns_snapshot.py tests/integration/test_dns_*.py tests/integration/test_windows_service_dns.py tests/integration/test_scm_dns.py tests/unit/test_setup_*.py tests/unit/test_{lab_setup,windows_agent_lock,agent_bundle}.py tests/lab/test_runtime.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py -ra --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py tests/contract/test_privacy_inventory.py tests/contract/test_agent_inventory.py --tb=short --show-capture=no
```

SHA-256 của danh sách `shasum -a 256` cho bốn tệp Python thay đổi theo thứ tự đường dẫn LC_ALL=C là `b6893e3d9d9dc859f2b2149dbc108a125fc3ff1d31aa68e30a85fd21327126b1`. Mã đo nằm ngoài [gói r28](../windows-agent-package/README.md#trình-cài-giao-diện-lab). Không đổi nội dung bộ cài.

**NOT RUN trên Windows.** Chưa có VM được phép hoặc đánh giá độc lập. Cần kiểm tra đầu ra PowerShell thực, việc cấp DNS động hoặc tĩnh, thay đổi của quản trị viên, quyền theo tài khoản, khả năng truy cập, firewall, Edge và phục hồi sau reboot trên từng bản Windows 10/11 x64. Không dùng hai mốc từ hai tiến trình độc lập để xác nhận cấu hình đã khôi phục. Kết quả này không xác nhận nghiệm thu ứng dụng, mạng hoặc G3.

## Xung đột cổng tạm giữa TCP và UDP

**P2 và P3 bàn giao · T045/T050, T086, FR/AC-023 · PARTIAL.** Ngày 13-12-2026 giờ Việt Nam, nhánh `codex/ogk-handover-19899db`, từ [a21deda](https://github.com/techeback-ctrl/OpenGuard/commit/a21dedacefa90cf1a119bffce06a5ea541ca6d04). macOS 26.6 arm64 25G72, CPython 3.14.5 và pytest 9.2.0. [Lượt hồi quy trước](../windows-agent-integration/README.md#mở-lại-kho-khi-thiếu-dữ-liệu) ghi nhận errno 48 trong test_loopback_ptr_diagnostic_local_only. TCP được cấp một số cổng đã có socket UDP sử dụng.

[Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#cổng-tạm-của-dns-lab--t045t050) giới hạn xử lý ở cổng tự chọn. [Listener](../../../agent/dns/listener.py) đóng TCP chưa công bố khi UDP báo EADDRINUSE hoặc WinError 10048, xin lại cổng tối đa ba lần. Không đổi cổng 53, không thử lại lỗi quyền hay thao tác của bên gọi. Hai worker chỉ khởi động khi có đủ cả hai socket.

[Kiểm thử](../../../tests/integration/test_dns_service.py) chủ động giữ cổng UDP bằng socket của bài thử trước khi DNS mở UDP, với 127.0.0.1 và ::1. Xác minh socket giữ chỗ còn nguyên, cổng TCP đầu có thể mở lại, truy vấn school.test nhận NOERROR qua cả hai giao thức ở cổng mới và các socket đều đóng sau thử. Giả lập hai mã lỗi Windows và hai socket cho ca cổng 53. Không mở cổng 53, đổi DNS hệ thống, dùng dữ liệu trẻ hay liên hệ resolver ngoài.

| Lượt | Kết quả |
|---|---|
| RED | 3 lỗi, 3 đạt, 5 không chọn trong 0,19 giây. Hai lần va chạm thật làm khởi động thất bại và kiểm tra giới hạn thấy chỉ thử một lần. |
| GREEN | 6/6 đạt trong 0,26 giây. Bổ sung hai ca WinError 10048 và 10013, mô phỏng cả hai giao thức ở cổng cố định. |
| Hồi quy nhóm | 67/67 đạt trong 26,76 giây, gồm tám ca mới, DNS, quota, tích hợp Core và truy vết. |
| Hồi quy đầy đủ | 1.160 đạt, 0 lỗi, 28 bỏ qua trong 288,54 giây, mã 0. Cần môi trường Windows cho 26 ca và trình duyệt Linux cô lập cho hai ca. |
| Kiểm tra sau cập nhật hồ sơ | 5/5 đạt trong 0,48 giây với test_delivery_trace.py và test_spec_kit_checkout.py. Đã kiểm tra 25 liên kết nội bộ mới. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_dns_service.py -k 'ephemeral_bind or bounded_dns_bind or no_retry_of_fixed' --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_dns_service.py tests/integration/test_dns_network.py tests/integration/test_dns_existing_session.py tests/integration/test_dns_proxy.py tests/integration/test_dns_safesearch.py tests/integration/test_quota_recovery.py tests/integration/test_product_journey.py tests/integration/test_activity_sources.py tests/unit/test_categories.py tests/contract/test_delivery_trace.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

SHA-256 danh sách kết quả `shasum -a 256` cho hai tệp Python theo thứ tự đường dẫn ở trên là `e37fae262837e30ddd1619f6ee9e4a1d1df2e11b9375b4d026f3568fbc733bd2`. Đã kiểm tra [gói r12](../windows-agent-package/README.md#bản-r12-xử-lý-xung-đột-cổng-tạm-dns). Chưa nghiệm thu trên Windows Client, chưa chứng minh kiểm soát Internet và phục hồi cấu hình mạng trên máy đích. Chưa có đánh giá độc lập.

## Original Lab receipt

Date: 2026-12-11 UTC+7. Branch `001-openguard-kids-mvp`. Source [f55bf93](https://github.com/techeback-ctrl/OpenGuard/commit/f55bf9377111f1368ba6fa06f01b4eb07e11ea9d).
Related existing FR-006/023–025, AC-006/023–025 and T045–T052; no new normative requirement IDs or formal release approval. Baseline [DNS filtering](../dns-filtering/README.md) source 2e38112: 453 Linux, 257 selected Windows, 3 SCM PASS.

## Implementation

- `agent/dns/listener.py`: exclusive IPv4 and IPv6 loopback listeners; bounded TCP framing and worker health, shared minimal error flag without query/source-address logging. Ephemeral port default, previous hosted Windows port-53 diagnostics retained. Partial startup rolls back both sockets; no public bind, host DNS edit or service takeover. IPv6 listeners use IPV6_V6ONLY; forwarding remains to the approved synthetic IPv4 upstream.
- `agent/dns/service.py`: caller-owned service worker, explicit synthetic scope, readiness only after both sockets bind and workers start. Periodic cache refresh expires idle entries and invalidates policy/safe-stop state, cache cleared on shutdown and restart; supervised failure raised to owning runtime. Stop refuses new requests during teardown. No autostart/installer or arbitrary resolver.
- `agent/service/runtime.py`: DNS worker optional and tied to the same bound NativeQuota domain-state method. Readiness includes report/quota IPC and DNS listener. Unexpected worker failure stops this Lab runtime. No changes to real host firewall, DNS client, routing or browser policy.
- `tools/scm_lab/live_runtime.py` and host: opt-in DNS upstream port only with quota Lab, LocalSystem DNS worker publishes a minimal ephemeral endpoint receipt to ACL-protected fixture directory. Receipt removed on stop. Private DPAPI/SQLite quota remains protected. Existing SCM test enables demand-start local service twice; second start requires existing encrypted state. Distinct Standard User probe checks active-policy DNS, school exception, safe stop, and denied state/keys access. Read-only before/after Windows DNS configuration comparison; no actual host config mutation. Actual crash recovery of DNS worker under SCM recovery policy not exercised by this restart test.
- `test_dns_service.py`: real UDP/TCP startup/shutdown/restart, idle invalidation, actual ::1 DNS UDP/TCP/AAAA, simulated handler fault and partial second-socket bind rollback, non-loopback and unscoped construction rejection.
- `tools/dns_lab/session.py`: fixed two-resource owned HTTPS session. Cooperative reconciliation closes the ordinary fixture's own existing keep-alive socket when blocked; preserves school, reopens after unlock. Separate raw fixture connection is a negative control; DNS refusal/owned control cannot interrupt unrelated connections. No arbitrary connection termination or real firewall. Reconciliation is explicit, not a universal active-session monitor.
- `test_windows_service_dns.py`: actual ServiceRuntime with real Windows quota IPC, synthetic visible idle/active observation, pinned HTTPS/WSS commands and DNS worker. LOCK denies ordinary; NT6 school and OGK Server DNS stay available; pinned policy HTTPS and WSS UNLOCK remain functional. Loss of visible scope releases Lab restrictions. Not a production effective-action ACK.
- `test_dns_browser.py` and `dns_browser_fixture.py`: real Chromium in a loopback-only Linux network namespace, disposable profile and fixed synthetic HTTP proxy routes. Proxy resolves exact Google/Bing SafeSearch aliases using the DNS worker and displays synthetic status, tests LOCK and safe stop. No actual provider request, browser-wide DNS policy, HTTPS interception, real searches or assertion of actual provider content filtering. External proxy routes and CONNECT denied.

## CI receipts at capture

- [Run 48751639378](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48751639378), job 149868590610: in_progress; Install pinned DNS Lab candidate=success; Isolated regression=in_progress
- [Run 48751639342](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48751639342), job 149868590322: in_progress; Install pinned DNS Lab candidate=success; Focused DNS service lifecycle, IPv6 and owned TLS sessions=success; Focused DNS UDP TCP, SafeSearch and network acceptance=success; Focused Safe Lock and owned application acceptance=in_progress; Fast native quota command and stopwatch repro=pending; Focused WSS lifecycle regression (three repetitions)=pending; Focused synthetic quota regression=pending; Focused native session and quota UI acceptance=pending; Windows loopback regression=pending
- [Run 48751639335](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48751639335), job 149868590163: in_progress; Install pinned DNS Lab candidate=success; Disposable manual LocalSystem SCM lifecycle=success; Live LocalSystem and Standard User recovery acceptance=success; LocalSystem quota and separate Standard User idle signal=in_progress; LocalSystem DNS worker restart and unchanged network configuration=pending

Expected 460 Linux passes +18 platform/opt-in skips; 264 selected Windows passes; 7 new Windows focused cases, 4 SCM tests. Nine new cases total across scopes (6 portable, 1 Linux browser, 1 Windows runtime, 1 SCM); focused repetitions not added to regression counts. Actual counts require completed job logs. Scoped source indentation review: 18 changed Python files, max 205 lines/file and 32 lines/function. No new dependencies. Main verified unchanged at 47a6b41d8b26de4d8ec6c261bc47eda95212da49. No deploy or OpenAI API key.

## Limits

Keep final gate OPEN until actual final source regression receipts. Physical Windows 10/11, production browser resolver and actual Google/Bing SafeSearch, full per-account DNS attribution, production DNS configuration transaction/rollback, firewall/DoH/DoT/direct-IP/IPv6 and established connection enforcement outside owned Lab, protected sensor and NT6 real-world dependency review, crash recovery under real SCM DNS load, effective-state ACK, release/independent review remain OPEN. Host DNS configuration equality establishes no modification, not rollback of a modified OS setting. Synthetic scope release is not general Internet fail-open. No real child monitoring or real emergency calls.

## Verified exact-revision hosted Lab evidence — 2026-12-11

Source [a6b7543](https://github.com/techeback-ctrl/OpenGuard/commit/a6b7543f58ee49b3b316f79360f253f3a238a5cf). Linux [48754456783](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48754456783), job 149878210357: 465 passed, 18 skipped, 2 warnings in 121.69s. Windows Server 2022 [48754457243](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48754457243), job 149878211762: 268 selected regression tests passed in 1144.52s; DNS lifecycle/IPv6/owned TLS 7/7, DNS/category/nslookup/network 34/34, WSS focused 6/6 (3 repetitions). UDP and TCP each 50/50 blocked, 0/20 educational false positives. Chromium SafeSearch synthetic browser regression passed. NT6 school and server paths preserved in owned Lab; independent TLS negative control remains unaffected. SCM [48754456914](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48754456914), job 149878210600: 4/4, including actual demand-start LocalSystem DNS restart, Standard User probe, fresh resolution, listener release and unchanged host DNS configuration. These are test results, not independent product acceptance.

Native quota stopwatch repeated three times plus grouped regression: 20.018s, 20.021s, 20.021s, 20.012s elapsed; each 20s measured, upper errors .018/.021/.021/.012s <=2s. Accelerated 3600s trace measured 1500/1500 active seconds. Max observed sampler gap .223s, sampler duration .068s; IPC gap .233s, IPC duration .081s. No physical input or physical one-hour acceptance. Baseline has all three CI workflows green.

## Final runtime increment — pending execution

Added actual owned port-53 collision/partial listener rollback and rebind test in `tests/integration/test_dns_nslookup.py`; added process-failure test while the DNS worker is active in `tests/integration/test_scm_dns.py`. Uses only the existing disposable demand-start SCM service identity, one bounded recovery action, synthetic upstream and separate Standard User probes before/after automatic restart. Requires new PID, new readiness receipt, persisted encrypted state, fresh upstream query and listener cleanup. A worker exception is covered separately by `test_dns_worker_fault_closes_both_listeners`; automatic recovery specifically from an isolated worker exception (rather than abrupt service process failure) is still OPEN. No production service recovery changes. New tests have no PASS until exact-revision jobs complete.

Host DNS adapter configuration rollback remains BLOCKED: no verified isolated Windows 10/11 client VM/snapshot or exclusively owned adapter. Hosted Windows Server Runner authorization covers loopback and test-created resources only. No Set-DnsClientServerAddress, firewall, registry, default route, adapter or public DNS edits. Real OS rollback requires a separately authorized disposable client VM with baseline DNS mode/addresses, independent admin recovery, synthetic resolver, explicit owned configuration changes and verification of full restoration; see [Lab safety](../../lab-safety.md). Do not equate unchanged host configuration or socket rollback with restoration of a modified adapter. Product AC-006/023/024/025 and independent review remain OPEN.

## Hosted network regression closure — verified 2026-12-11

Source [03d6cd0](https://github.com/techeback-ctrl/OpenGuard/commit/03d6cd025b7123509dcc2a3c92ac47bb48efc94c).
- [Linux 48759931636](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48759931636), job 149896924590: 465 passed, 20 skipped, 2 warnings, 100.99s.
- [Windows 48759931744](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48759931744), job 149896925809: Windows Server 2022 Datacenter build 20348; 269 selected regression tests passed in 1166.50s; 7 DNS lifecycle/IPv6/owned TLS, 35 DNS focused. UDP/TCP each 50/50 blocked and 0/20 education false positives; both nslookup CNAME checks passed. Owned port 53 collision rolled back partial TCP bind, recovered UDP/TCP, and released listeners. LOCK denied ordinary routes; NT6 preserved; UNLOCK restored ordinary policy.
- [SCM 48759931631](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48759931631), job 149896925387: 5/5 passed; DNS restart and active DNS service-process crash 2/2 in 72.92s; automatic new PID, Standard User DNS re-probe, fresh upstream resolution, listener release and unchanged host DNS configuration.
- Quota upper stopwatch errors .017/.018/.984/.013s, all <=2s; accelerated trace 1500/1500s.

Hosted increment PASS, final client acceptance OPEN. Move remaining conditions to the final product acceptance checklist (T086/T087), not a waiver or additional approval loop. No production deployment or actual DNS adapter modification.
