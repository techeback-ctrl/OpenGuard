# Parent and child report UI — scoped Lab evidence

## Chuyển tab trong báo cáo tổng hợp của phụ huynh

**20/12/2026 · Lab cục bộ.** T054/T062, T074/T081, T075/T082, T077/T084 và FR/AC-003, 028, 029, 034. Baseline `9bcb85f`. Chromium 159 trên macOS 26.6 arm64, HTTPS loopback và SQLite với dữ liệu tổng hợp.

- RED tái hiện ba lỗi ở trang **Báo cáo của trẻ** và ba ca đạt ở trang **Báo cáo thiết bị**. GREEN và hồi quy đạt 27/27. Cả hai trang giữ cùng tài liệu khi đổi kỳ, xem yêu cầu, phân trang lịch sử và quay lại bằng nút trình duyệt. [Kiểm thử](../../../tests/integration/test_device_report_tabs.py)
- Kiểm thử xóa giữ nguyên thao tác xác nhận, mã yêu cầu và biên nhận. Sau lượt thử mất phản hồi, gửi lại thủ công bằng cùng mã trả biên nhận còn chờ xác nhận thiết bị. Ca biểu mẫu HTML và kiểm tra quyền cũng đạt. [Kiểm thử xóa](../../../tests/integration/test_report_browser.py)

## Chuyển tab báo cáo thiết bị trong cùng trang

**20/12/2026 · Lab cục bộ.** T054/T062, T074/T081, T077/T084 và FR/AC-003, 028, 034. Baseline `835bc2c`. Chạy HTTPS loopback với dữ liệu tổng hợp trên macOS 26.6 arm64, CPython 3.15.2 và Chromium 159.

- Bốn tab giữ nguyên tài liệu trình duyệt. Hai tab bổ sung dùng biểu mẫu yêu cầu theo tài khoản và lịch sử theo hồ sơ từ các trang hiện có. Nút Quay lại khôi phục đúng tab, còn liên kết tổng giữ đúng kỳ đã chọn.
- RED có ba lỗi vì tài liệu bị thay khi bấm tab hoặc gửi phản hồi. GREEN và hồi quy giao diện cho kết quả 22/22 đạt, gồm các chiều rộng 320, 390 và 1280 pixel, duyệt yêu cầu, phân trang audit, mất mạng và các trang độc lập. [Kiểm thử Chromium](../../../tests/integration/test_device_report_tabs.py)
- Kết quả xác nhận luồng web trên dữ liệu Lab. Nghiệm thu Windows Client, reviewer độc lập và triển khai Cloud của thay đổi này còn mở.

## Phản hồi đến muộn sau khi xóa hoặc mất quyền

**P4 bàn giao · PARTIAL.** T072/T079, T074/T081, T075/T082, T077/T084, T011/T022 và T015/T026. FR/AC-005, 028, 029, 034, 039 và 041. Q4, M02, M11, M12, 2C-26/29, 2D.2-25/27 và 2D.3-16/26. Từ [4fb1a9a](https://github.com/techeback-ctrl/OpenGuard/commit/4fb1a9a85046971680998565d73455721e059d49) trên `codex/ogk-handover-19899db`, ngày 13-12-2026 giờ Việt Nam. macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#phản-hồi-đến-muộn-sau-khi-xóa-hoặc-mất-quyền) và [kiểm thử](../../../tests/integration/test_child_view_freshness.py).

### Dữ liệu và thứ tự xử lý

1. Tạo thiết bị, chính sách và hoạt động tổng hợp qua HTTPS ghim chứng chỉ trên loopback. Dùng SQLite và AES-GCM thật, kho thông tin xác thực thử trong RAM. Giữ lại phản hồi báo cáo của thiết bị, gồm 180 giây dùng ứng dụng mẫu. Phụ huynh gửi biểu mẫu xóa hợp lệ. Agent xử lý thay đổi, xóa sự kiện chờ và xác nhận. Chỉ sau khi trang phụ huynh hiển thị đã xác nhận mới cho phản hồi cũ đến [bộ đọc](../../../agent/sync/report_source.py). Trước sửa, Core trả `online`. Sau sửa, giao diện không nhận tên ứng dụng hoặc số chờ cũ. Lần đọc mới trả thế hệ 1, không có sự kiện.
2. Mở lại [kho Agent](../../../agent/sync/outbox.py) và gửi lại cả hai phản hồi cũ nhất quán với nhau. Kiểm tra mốc xóa đã commit khiến Core từ chối cặp này, dù chưa có mốc giờ mới trong RAM. Báo cáo lỗi hoặc bản ghi đồng bộ sai mã xác thực không được tự sửa hoặc ghi đè. Khi đã nhận mốc xóa mới nhưng chưa đối soát, số chờ của thế hệ trước bị ẩn. Chỉ đọc báo cáo không xóa sự kiện, tạo ACK hay gia hạn đồng hồ.
3. Cắt kết nối giữa hai GET. Core giữ trong RAM thế hệ, mốc xóa và giờ đã thấy để không dùng lại kết quả cũ. Mốc đọc báo cáo thành công vẫn giữ nguyên. Với kết nối gián đoạn thông thường và quyền còn hiệu lực, chỉ hiện mốc đọc gần nhất và số sự kiện đang chờ. Nếu đồng bộ cùng thế hệ chen giữa hai GET, báo cáo mới vẫn đọc được.
4. Thử [thay phiên thiết bị](../../../agent/sync/credentials.py) trong lúc chờ trạng thái, báo cáo, [nhật ký](../../../agent/sync/audit_source.py) và [mã đăng nhập web](../../../agent/sync/child_web_source.py). Chặn dữ liệu cũ khi token thay đổi, bị từ chối hoặc mất hiệu lực. Mô phỏng 401, 403 và 503 cho từng đường dẫn. Chỉ 401 và 403 báo mất quyền đối với token đã dùng. Lỗi đến muộn không làm mất phiên thay thế. Thử thêm thu hồi thật trong DB Server của bài thử. Không hiện số chờ, thời gian đọc hay báo cáo khi bị từ chối. Không phát lại yêu cầu hay trả mã web đã cấp cho phiên cũ. Mã đã phát hành trên Server vẫn theo quy tắc hết hạn và kiểm tra khi đổi mã.

### Kết quả và cách chạy

| Lượt | Kết quả |
|---|---|
| RED | 29 lỗi và 2 đạt trong 13,00 giây. Chạy lại riêng ba trường hợp xóa xong, mở lại kho và thu hồi, cả ba đều lỗi trong 4,37 giây, 28 không chọn. |
| GREEN | 31/31 đạt trong 14,14 giây. |
| RED bổ sung | Mất mạng giữa hai GET còn hiện một sự kiện thuộc thế hệ trước. 1 lỗi, 1 đạt, 31 không chọn trong 1,55 giây. |
| GREEN sau khi kiểm tra cả mốc đã nhận | 33/33 đạt trong 13,77 giây. |
| Hồi quy nhóm | 250 đạt và 5 bỏ qua trong 80,15 giây. Còn bài Windows và SCM. |
| Hồi quy đầy đủ | Hai lượt trả mã 0, mỗi lượt 1.434 đạt, 0 lỗi và 33 bỏ qua trong 503,49 và 506,79 giây. Có 31 ca Windows và hai ca cần trình duyệt Linux cô lập. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_child_view_freshness.py --tb=no --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_child_view_freshness.py -k 'completed_local or reopen_history or real_server_revocation' --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_child_view_freshness.py -k 'lost_second or same_generation' --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_child_view_freshness.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_{child_view_freshness,report_ui,report_parity,child_consent,child_web_session,deletion,deletion_receipt_lifecycle,offline_sync,agent_credentials,audit,request_recovery,service_binding,product_lan,product_journey,windows_product,scm_product}.py tests/unit/test_{audit_ipc,child_web_ipc,event_outbox,reporting}.py tests/contract/test_agent_inventory.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py -ra --tb=no --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=no --show-capture=no
```

**[Gói r22](../windows-agent-package/README.md#bản-r22-kiểm-tra-quyền-trước-khi-trả-báo-cáo).** Dựng lại hai lần và đối chiếu từng byte. Dùng mã trình cài nhúng, pip ngoại tuyến với 13 wheel, trình chạy và thuộc tính chỉ đọc mô phỏng. Sau khi thử hết dung lượng và cài lại, chạy Python `-I -B` với các thư viện macOS. Nạp mã Agent và shared đã chép, dùng checkout cho Server và các bài `test_service_binding.py`, `test_child_view_freshness.py`, `test_report_ui.py`. Đạt 60/60 trong 21,67 giây. Đối chiếu đường dẫn của cả 86 mô-đun Agent và shared trong phiên đều thuộc cây cài. Giữ nguyên 1.779 tệp, 197 thư mục sau khi chạy và khi từ chối gỡ vì biên nhận chỉ đọc. Gỡ sạch sau khi bỏ mô phỏng. Không chạy nhị phân Windows.

SHA-256 danh sách băm sáu tệp Python thay đổi theo thứ tự LC_ALL=C là `28689b2d1327b9d32ba1e7c0c5fa9536d9d9373f1cc57eeec0b7ab8c7ac5e8c4`. Tối đa 361 dòng/tệp và 29 dòng/hàm. Wheel dự án khớp 181 tệp, SHA-256 `f624f23ceffe65cdbb0fb62ea9b63ae20030da97a4af7fac9e2db87bcd07b19a`. Hai cảnh báo bỏ biên dịch bytecode khi dựng với `-B`.

**Giới hạn.** Bằng chứng cho thời điểm Core quyết định trả dữ liệu với phiên được quản lý. Chưa đo độ trễ xóa nội dung đã hiển thị trước đó, hoặc thay đổi quyền sau lần kiểm tra cuối. Chưa chứng minh chống khôi phục đồng thời cả hai kho về cùng bản cũ. Không ghi thêm mốc vào đĩa, không thay giao thức, kho hay TTL. Các fixture với token tĩnh không chứng minh xoay khóa. [Kịch bản Windows Client](../../windows-agent-handover.md#check-report-deletion-and-session-changes) cần hai máy, phiên Standard User, ACL, DPAPI và Service thật. Không chạy CI, triển khai, sửa main hay tự đóng PQG, T086/T087 hoặc nghiệm thu độc lập.

## Báo cáo riêng từng thiết bị

**P1 và P4 bàn giao · PARTIAL.** T072/T079, T073/T080, T074/T081, T011/T022, T061/T069 và T086. FR/AC-005, 027, 028, 041, 043. Q5-G/H, 2C-13, 2C-19–23 và phần báo cáo của 2D.3-26. Đầu vào [9e67ee7](https://github.com/techeback-ctrl/OpenGuard/commit/9e67ee74a03acc43e79cbf867a7662a27bb6d4b9), nhánh `codex/ogk-handover-19899db`, ngày 13-12-2026 giờ Việt Nam. macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0 và Chrome 158.0.8127.109. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#báo-cáo-riêng-từng-thiết-bị-trên-dashboard) và [video bổ sung](../final-product-acceptance.md#video-đối-chiếu-báo-cáo-hai-máy).

### Từ thẻ máy đến báo cáo

[Thẻ thiết bị](../../../server/dashboard_views.py) có liên kết **Báo cáo máy này** khi Server bật báo cáo. [Trang HTTPS chỉ đọc](../../../server/report_ui.py) giữ đúng máy khi chọn Hôm nay hoặc Tuần này. Chọn **Xem tất cả thiết bị** để giữ nguyên kỳ và xem tổng của hồ sơ. [Nhãn phạm vi](../../../server/report_views.py) nằm cạnh tiêu đề. [Giao diện](../../../server/templates/reports.html) hiển thị thời lượng gọn, ghi rõ tổng được cộng theo máy và tách số truy vấn DNS khỏi thời gian dùng ứng dụng.

[Truy vấn](../../../server/report_details.py) dùng cùng giao dịch để xác minh phiên phụ huynh, quyền với hồ sơ và máy. Chỉ giải mã sự kiện sau khi lọc đúng phạm vi và mốc thời gian. Trang HTML của một máy không đọc biên nhận xóa, không sinh CSRF và không có thao tác xóa. Chỉ báo cáo toàn hồ sơ của phụ huynh mới hiện các thành phần này. Không đổi hợp đồng JSON, thời hạn lưu, cấu trúc DB, quyền truy cập, sự kiện hoặc Agent. Giữ nguyên lựa chọn hồ sơ của phiên web trẻ.

### Cách đối chiếu

[Kiểm thử T072](../../../tests/integration/test_report_parity.py) gửi chín sự kiện qua HTTPS ghim chứng chỉ cho hai thiết bị tổng hợp cùng hồ sơ. Hai khoảng sử dụng kết thúc cùng lúc theo đồng hồ thử. Mỗi máy có một sự kiện chặn ứng dụng và một sự kiện chặn miền. Tên miền của máy B trong bộ thử là `museum.test`. Video chạy Server CLI riêng với miền được cấu hình là `game.test`.

| Phạm vi | Ứng dụng | Giây | Truy vấn DNS | Lần chặn ứng dụng / tên miền |
|---|---|---:|---:|---:|
| Máy A và Agent A | paint.exe | 90 | 2 | 1 / 1 |
| Máy B và Agent B | notes.exe | 45 | 1 | 1 / 1 |
| Hồ sơ phụ huynh và phiên web trẻ | Cả hai ứng dụng | 135 | 3 | 2 / 2 |

- Đối chiếu cả ngày và tuần ở Asia/Ho_Chi_Minh. Các trường báo cáo từ [ChildReportSource](../../../agent/sync/report_source.py) khớp API phụ huynh cùng máy. Kiểm tra bốn chỉ số, bảng xếp hạng và loại dữ liệu máy kia khỏi trang. Mẫu cũ 89 ngày trên B làm kỳ hạn tiếp theo của B và hồ sơ còn một ngày, trong khi A vẫn còn 90 ngày. Làm hỏng bản mã trên B không làm hỏng báo cáo A. Trang B và trang tổng trả 503.
- Từ chối phiên khác chủ, trẻ, admin, phiên lạ hoặc bị thu hồi, thiết bị sai hồ sơ kể cả hai hồ sơ cùng chủ, ID hoặc kỳ sai và chuỗi truy vấn. Không có tuyến xóa trên trang máy. Sau xóa có xác nhận ở trang toàn hồ sơ, báo cáo máy trống và không đọc danh sách chờ ACK của các máy. Không hiển thị liên kết khi Server không bật báo cáo.
- [Kiểm thử T073 bằng Chrome](../../../tests/integration/test_reports.py) đi từ hai thẻ máy đến ngày, tuần và về tổng ở độ rộng 320, 390 và 1.280 pixel. Kiểm tra lựa chọn kỳ, không tràn ngang, hiển thị thao tác xóa đúng phạm vi và không có mục trong localStorage hoặc sessionStorage. Duyệt ảnh chụp 390 và 1.280 pixel sau khi sửa nhãn. [CSS](../../../server/static/reports.css) cho các liên kết xuống dòng ở màn hình nhỏ.

### TDD và hồi quy

| Lượt | Kết quả |
|---|---|
| RED đầu | 9 lỗi trong 4,12 giây. Một lỗi do cố định đồng hồ đọc báo cáo trước mốc xóa, không tính làm bằng chứng lỗi sản phẩm. |
| RED sau sửa fixture | 12 lỗi trong 7,30 giây. Trang máy trả 404 và Dashboard chưa có đường dẫn. |
| GREEN | 12/12 đạt trong 10,09 giây. |
| RED bổ sung | 1 lỗi, 1 đạt và 9 không chọn trong 1,27 giây. Còn hiện số giờ bằng 0 khi thời lượng chỉ có phút và giây. |
| GREEN bổ sung | 14/14 đạt trong 8,45 giây. |
| Hồi quy nhóm | 118/118 đạt trong 68,31 giây. |
| Hồi quy đầy đủ | 1.292 đạt, 0 lỗi và 30 bỏ qua trong 464,07 giây, mã 0. Có 28 ca cần Windows và 2 ca cần trình duyệt Linux trong Lab cô lập. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_report_parity.py --tb=line --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_report_parity.py tests/integration/test_reports.py --tb=no --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_report_parity.py tests/integration/test_reports.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_report_parity.py -k 'readable_labels or without_reporting_configuration' --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_report_parity.py tests/integration/test_reports.py tests/integration/test_report_ui.py tests/integration/test_report_browser.py tests/integration/test_dashboard_reports.py tests/integration/test_dashboard.py tests/integration/test_dashboard_browser.py tests/integration/test_child_consent.py tests/integration/test_device_revocation.py tests/integration/test_deletion.py tests/integration/test_product_journey.py tests/integration/test_ownership.py tests/unit/test_reporting.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py -ra --tb=no --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=no --show-capture=no
```

SHA-256 danh sách băm 8 tệp nguồn và kiểm thử thay đổi theo thứ tự LC_ALL=C là `fd4a8d73b5560f4104a1c024f993ae4aa698183423e1e19c16579c4285e2ecaa`. Tối đa 191 dòng/tệp và 35 dòng/hàm Python. Wheel thử nghiệm khớp 180 tệp, SHA-256 `a42085da80fd6bb5e47baf9efb349eef978b5b02b42dbfdb5e0119f09406312f`. Nội dung gói giao diện Windows r17 giữ nguyên.

**Còn mở.** Các ca dùng hai danh tính thiết bị trên cùng máy. Chưa có phép thử liên máy, cài đặt và hiển thị trên Windows 10/11, mất mạng thực, kiểm tra trên điện thoại thật hoặc xác nhận của người đánh giá độc lập. Không suy ra số phút người dùng thực sự ngồi trước màn hình từ tổng nhiều máy.

## Historical report UI baseline

Date: 2026-12-10 UTC+7. Branch: `001-openguard-kids-mvp`.
Baseline: [308555e](https://github.com/techeback-ctrl/OpenGuard/commit/308555e69d785d8dc292873ca4663ee32ba6401b), 343 passing tests. Existing T075/T079/T080/T081/T082, FR-005/027/028/029 and corresponding ACs; no new IDs or full AC closure.

## Browser driver lifecycle — T086, 2026-12-12 UTC

The [Foundation run at 78b0463](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48966462645/job/150607244483) passed 540 tests with 26 skips and 11 deprecation warnings from the shared Chromium driver. This fixture supports the FR/AC-027 and 028 report tests and other browser flows. Product code, TLS checks and CI configuration are unchanged.

- Local synthetic Lab on macOS 26.6 arm64 (25G72), Python 3.14.5, pytest 9.2.0 and websockets 17.4. The new [lifecycle cases](../../../tests/integration/test_browser_lifecycle.py) use a real loopback WebSocket with a simulated browser process and discovery endpoint. They check command exchange, connection closure and process cleanup on success and a rejected setup command.
- RED at 78b0463 with the new test only, `python -m pytest -q -p no:cacheprovider --tb=short tests/integration/test_browser_lifecycle.py` failed both cases at the first send with the reported context-manager warning promoted to an error. GREEN after entering the connection through an ExitStack, the same test with `-W error::DeprecationWarning` passed 2/2 in 0.11s. Driver and test Git blobs are `26c719a364116981a105885d1b1bc5e3f63b137a` and `8b6b162db2ad693ff8da3f288493c3d2d5614fb0`.
- Local full-suite attempts exposed a separate T006 fixture issue. OpenSSL 4.1.0 omitted the leaf authority key identifier and strict certificate validation failed (80 failures, 80 errors, 374 passes, 34 skips). With the installed OpenSSL 3.6.2, 529 passed, 38 skipped and one DNS/WSS case failed on close code 1008. That test passed alone in 2.28s. Its last synthetic command had a pending receipt. No retry policy or receipt validation was relaxed.
- Full rerun with OpenSSL 3.6.2, `python -m pytest -q --tb=short -p no:cacheprovider`, passed 530 with 38 skips in 88.07s. The earlier 1008 close did not recur. Its cause remains unconfirmed. Local browser rendering and Windows acceptance are outside these lifecycle checks. The hosted Linux workflow runs Chromium in its isolated network namespace. Client and independent acceptance remain open.

## Actual hosted CI

| Commit | Run | Result |
|---|---|---|
| f0afdf3 | [48512124612](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48512124612) | 343 passed in 90.42s |
| 540fa32 | [48516260752](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48516260752) | RED: report page 404; 1 failed, 343 passed in 90.73s |
| 6ed5eed | [48516734742](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48516734742) | GREEN: 344 passed in 87.64s |
| d983849 | [48517046729](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48517046729) | 350 passed in 91.82s; live API, ownership, deletion and tray source |
| b9774df | [48517266970](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48517266970) | 356 passed, 1 warning in 80.03s; actual headless Chromium and calendar/ranking |
| aa08ece | [48517649191](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48517649191) | 358 passed, 1 warning in 103.71s |

Latest verified passing code for this report-UI increment: aa08ece (358 passed, 1 warning in 103.71s). Ubuntu hosted runner, Python locked dependencies, disposable SQLite and TLS fixtures, loopback-only network namespace. Existing dependency check clean on verified runs. Chromium on the runner, no new Python dependency. The test driver uses a disposable profile, exact fixture SPKI exception and no-sandbox only in the isolated synthetic lab; this is not an app/production browser configuration. Browser-driver WebSocket context-manager deprecation warning and existing Actions Node deprecation warnings are non-blocking; tooling maintenance remains open.

## Implementation and access

- Parent entry `GET /ui/parent/reports`, child-scoped parent `GET /ui/parent/{child_id}/reports/{day|week}`, read-only child `GET /ui/child/reports/{day|week}`. Requires a valid preexisting parent or child session respectively; no login bypass. Parent selects only owned child profiles using IDs (encrypted display alias integration remains open). Child browser uses the child session, not an arbitrary child ID. Detailed API endpoints: `/children/{child_id}/reports/{period}`, same with a device suffix for same-device parity, `/child/reports/{period}`, `/events/report/{period}` (pinned paired-device credential; own device only).
- Shared report engine uses current generation, cutoff, strict 90-day retention filter, child calendar timezone, today or current calendar week starting Monday, and SQL scope inside the read transaction before decrypting subjects. Top 10 by app-stop measured seconds or DNS-query counts, deterministic lexical tie break, separate blocked-app/domain counts. App-stop duration assigned to event date; not splitting cross-midnight intervals. No website time or browsing-content inference. Fresh aggregation, no persisted activity report copy; report row cap 100000 returns failure, not partial/misleading report.
- Server-rendered Vietnamese responsive dashboard from live service/SQLite; exact same report engine exposed via real JSON API. Local CSS/JS only, CSP, no-store, no external analytics/assets, no browser storage. Browser displays earliest next event expiry (across retained scope), date/time and remaining countdown from actual server timestamps; refresh every 15s, clear at expiry/offline/pagehide or while issuing deletion. A remote deletion or revocation in another session converges on next successful refresh, not instantaneous push invalidation. No separate per-record expiry list.
- Parent confirmation checkbox, same-origin POST /children/{id}/delete-data with CSRF and stable per-form UUID retry; fallback HTML form invokes the same authorized Deletions service and redirects. Latest generation receipt with per-device pending/confirmed, revoked devices still pending until actual ACK. Reports recompute after deletion; no client hardcoded values. Child cannot delete.
- Agent ChildReportSource calls pinned HTTPS state then device report and checks scope/generation/cutoff/freshness, passes read-only model to Tray ReportPanel (Tkinter), last successful report-fetch time and separate pending queue count, clears content on failure. No device token passed to the UI; expiry-aware refresh. The callback is a Lab boundary; authenticated Windows IPC, Service startup/Standard User session, native widget rendering and DPAPI/ACL acceptance still required. The reported last_success is report fetch, not last completed event upload. Browser child page shows synchronized server report; full offline snapshot parity and local pending details are not yet implemented, stale report hidden rather than retained.
- Tests: [real HTTPS integration](../../../tests/integration/test_report_ui.py), [browser](../../../tests/integration/test_report_browser.py), [calendar and ranking](../../../tests/unit/test_reporting.py). Synthetic events are sent through existing real API and stored encrypted in SQLite; production views contain no mock/fallback dataset. Chromium test exercises 390px mobile layout, native HTML meters, CSS grid, countdown change, unchecked confirmation preventing deletion, JavaScript submit and real ACK status transitions. Tests also verify child/parent/device parity for same scope, no child delete, revoked/foreign roles, no caching, corrupted ciphertext failure, offline tray source, and deletion zeroing. Final added tests cover ownership index and retention filter before scheduler; final run result above governs PASS. Scoped indentation-based source inspection: longest changed file 206 lines, Python function 33 lines. Not full A09 tooling proof.

## Remaining gates and decisions

No production deployment, new DB migration, main modification, OpenAI API key or real child data. Main verified unchanged at 47a6b41d8b26de4d8ec6c261bc47eda95212da49. Still open: actual Windows native UI/IPC and service integration, parent/child real login/session issuance, timezone packaging on Windows, request/response and policy/audit history sections under separate tasks, independent reviewer, per-event expiry view if required, offline/clock/physical deletion/restore gates and full privacy acceptance. Do not mark T075/T079-T082 or ACs fully accepted solely on Lab test count. Next: Windows Native Foundation & Network Acceptance.
