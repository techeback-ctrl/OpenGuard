# Parent Dashboard integration — implementation receipt

<a id="family-trends"></a>

## 21/12/2026 · Báo cáo gia đình theo ngày và tích hợp các nhánh sản phẩm

P4/P5 · T061/T069 (FR/AC-043), T073/T080 (FR/AC-027), Q4/Q5. Chủ dự án chọn phương án 1 và cho phép gộp các commit sản phẩm mới vào `main`, triển khai máy chủ và web lên Railway. Nhánh `codex/family-report-trends` xuất phát từ `b6581c9390d9b871db458167a562a697b15e39db`. Đợt kiểm tra từ 19 giờ 20 UTC+7 trên macOS 26.6 (25G72), Chrome 159, Python 3.15.2, dữ liệu tổng hợp qua HTTPS cục bộ.

- [Mã báo cáo d8d7d83](https://github.com/techeback-ctrl/OpenGuard/commit/d8d7d8306a8154276ffed49fc2adbc1cacb1e2b9). Ban đầu API trả 404 và Chrome thiếu vùng `#family-reports`. Sau sửa, kiểm tra ngày và tuần, bốn thống kê, phân bổ theo trẻ và máy, xếp hạng toàn bộ trước khi lấy 10 mục, quyền sở hữu, CSRF, mốc xóa và đổi ngày theo giờ Việt Nam. Kiểm tra chuyển giữa gia đình, trẻ và máy, cập nhật tại chỗ, dọn dữ liệu khi hết phiên.
- Gộp lịch sử bộ cài `149cd50` tại `52e3057`. Giữ cơ chế cập nhật và gỡ cài đặt đã có trên main. Gộp Góc của em `6c762d4` tại `41fc5f5` và chính sách gia đình `34f408f` tại `aed2da9`. Giữ cả điều hướng báo cáo và chính sách chung. Gộp tiếp `d22d6ea` tại `bc3b400` cho các lần thử lại DNS và tên miền điều khiển, chỉ xung đột ở biên bản. Các nhánh thử nghiệm T002 và video cũ không thuộc đợt này.
- Ca đổi tên máy trong `test_named_devices.py` phát hiện trang chính sách trả 200 nhưng thiếu tên mới trước khi JavaScript chạy. [Bản sửa 1ac827a](https://github.com/techeback-ctrl/OpenGuard/commit/1ac827a1a2add16d04c914f6d7f30613d3a911f9) hiển thị lựa chọn ban đầu từ danh sách máy đã xác minh, có escape. Không sửa quyền hoặc logic xuất bản. Cây `server` là `aa588edd1ab54aa0d6df887b73f5b475be1caeac`, cây `shared` là `1282b9120fa22aeb399be22eb0a32a63e1692803`.
- Lần đầu Chrome có một lần quá hạn khởi động. Lần sau, ca đổi tên hồ sơ hết hạn khi mở chi tiết, chạy riêng nhóm ghép nối đạt 5/5. [Kiểm thử 1203515](https://github.com/techeback-ctrl/OpenGuard/commit/1203515c978acf653c636f5d2bb15bbd36aa3422) mở menu và kiểm tra nút hiển thị, đợi thẻ đã đổi tên trên trang mới rồi kiểm tra đúng hồ sơ. Bảo toàn các điều kiện cũ.
- Tạo SQLite giả bằng mã máy chủ từ gói Railway `c3d676e`, thêm một tài khoản tổng hợp và chạy lại hàm kiểm tra cơ sở dữ liệu cùng hàm khởi tạo ứng dụng mới hai lần. Phiên bản 11, định nghĩa 26 bảng và tài khoản giả được giữ nguyên. Bảng `policy_layer` trống, không có lỗi toàn vẹn hoặc khóa ngoại. Không sử dụng dữ liệu thật hay xuất bản chính sách.
- Kiểm tra bổ sung bằng Chrome với ba trẻ, bốn máy tổng hợp, 7 trạng thái × 8 độ rộng từ 320 đến 1.366 px. Cả 56 bố cục đều không tràn ngang, nút và liên kết hiện ra đều chọn được. Đã kiểm tra cú pháp JavaScript, Python và `git diff --check`.

### Hồi quy cục bộ sau tích hợp

Các lệnh dùng zsh, thư mục tạm riêng cho từng lượt, trình duyệt chỉ kết nối loopback. Tách hai tệp cần Tk sang Python 3.11.16 vì Python 3.15.2 thiếu mô-đun này.

```zsh
python -B -m pytest -p no:cacheprovider -q --tb=short -rs tests/integration/test_{dashboard,dashboard_commands,dashboard_editor,dashboard_policy,dashboard_reports,heartbeat,ownership,parent_auth,pairing_identity,named_devices,device_revocation,device_report_tabs,requests,requests_browser,requests_auth_browser,appeal_picker,app_appeal_flow,reports,report_parity,enrollment,report_ui,family_reports,cloud_edge}.py tests/unit/test_report*.py tests/integration/test_{policy_push,propagation,application_picker,audit_pagination,child_view_freshness,audit}.py tests/contract/test_{policy_integrity,field_migration}.py
python -B -m pytest -p no:cacheprovider -q --tb=short -rs tests/integration/test_{pairing_labels,profile_list,dashboard_countdown,dashboard_live,dashboard_session,dashboard_browser,named_device_browser}.py
python -B -m pytest -p no:cacheprovider -q --tb=short -rs tests/integration/test_{parent_auth_browser,parent_workspace,family_overview,windows_report_flow,family_report_browser,report_browser,child_web_browser,family_policy}.py
python -B -m pytest -p no:cacheprovider -q --tb=short -rs tests/unit/test_{browser_dns,child_cards,dashboard_queue,dashboard_tabs,popup_close,dashboard_lifecycle,dashboard_process,cloud_setup,cloud_update,request_retry,request_ipc,audit_ipc,web_signal,dns_activity_scope,windows_resolution,cloud_route,domain_update,app_rules,notification_visibility,product_ui,native_quota,quota_engine}.py tests/integration/test_{windows_product,windows_dns_continuity,dns_service,child_web_session}.py tests/integration/test_{activity_sources,windows_cloud_dns}.py
python3.11 -B -m pytest -p no:cacheprovider -q --tb=short -rs tests/unit/test_{web_popup,application_popup}.py
```

| Nhóm | Đạt | Bỏ qua | SHA-256 của tóm tắt pytest |
|---|---:|---:|---|
| API, hợp đồng và tích hợp | 337 | 1 | `82a2f86c7e67908fec0b88305eb18bd2c3d6640185f8dac98b677d59000bf763` |
| Hồ sơ, ghép nối, phiên và đồng hồ | 39 | 0 | `a739c32dd554ea70512a56c2839c60659165776037b9370dc4d566e0cd3aa5f8` |
| Báo cáo, điều hướng và chính sách | 41 | 1 | `b838864c23ee51cacca7f4f90de9bba7966e317d57d20a3527a805c0f8c8cfb7` |
| Agent, DNS và đồng bộ | 345 | 12 | `5ae25efa9a78cdf352a12b4d5c8f32aa7cb58b82c4f020b2ebf07b457f3c4501` |
| Hộp thoại với Python có Tk | 47 | 0 | `19bec9c0c3e6192c515d4a54e4f2b03efbef38c78eff401c44dc9ba46439dc40` |
| **Tổng** | **809** | **14** | Các ca bỏ qua cần Windows, Tk trên Windows hoặc lab tương tác. |

Chỉ tính một lần mỗi ca trong các nhóm trên. Kiểm tra giao diện bổ sung và khởi động SQLite ghi riêng. Không chạy CI, không cài hoặc kích hoạt Agent, không xác nhận nghiệm thu Windows hay thay thế đánh giá độc lập. Các điều kiện T086 và các gate còn mở được giữ nguyên.

<a id="parent-navigation"></a>

## 21/12/2026 · Menu phụ huynh bốn mục

P4 · T054/T062 (FR/AC-003), T061/T069 (FR/AC-043). Nhánh `codex/child-profile-list` sau `6afb39772e06719a1c227e363f19511bdb3bc213`. [Mã và kiểm thử f85c6e7](https://github.com/techeback-ctrl/OpenGuard/commit/f85c6e7dee36e53aa0d774ce02a48044a1ebc0d1).

- Bỏ mục Yêu cầu và số chưa đọc bên cạnh khỏi menu chung. Trên điện thoại, các mục còn lại chia đều một hàng. Trang yêu cầu vẫn mở được từ Tổng quan, chi tiết máy, chuông và báo cáo. Số yêu cầu chờ duyệt độc lập với số thông báo chưa đọc.
- Web lấy trạng thái bật tính năng từ máy chủ qua `data-requests-enabled`. Trước đó, việc tải yêu cầu phụ thuộc vào liên kết trong menu. Khi máy chủ tắt tính năng, Tổng quan và chi tiết máy vẫn ẩn phần yêu cầu và không gọi API tương ứng. Không thay đổi xử lý yêu cầu, xác thực hay quyền.
- Chạy từ 18 giờ 49 đến 18 giờ 54 UTC+7 trong cùng môi trường HTTPS cục bộ với [đợt kiểm tra Hồ sơ trẻ](#child-profile-list), dùng dữ liệu tổng hợp. [Kiểm tra giao diện và điều hướng](../../../tests/integration/test_family_overview.py) cùng [kiểm tra trang phụ huynh và trẻ](../../../tests/integration/test_appeal_picker.py) phát hiện hai trang còn mục thứ năm. Ca đối chứng ban đầu chờ bảng web khi dữ liệu trống, đã sửa để chờ lịch của thiết bị. RED có 2 lỗi đúng phạm vi và 1 ca đối chứng đạt. GREEN đạt 3/3 trong 3,33 giây.
- Chạy lại lệnh ở biên bản Hồ sơ trẻ sau khi thêm 2 ca. API và tích hợp kể cả ghép nối đạt 181 ca trong 84,89 giây. Nhóm web đạt 62 ca trong 171,32 giây, bỏ qua 1 ca cần phòng lab Windows tương tác. Tổng cộng **243 đạt, 1 bỏ qua**. Cú pháp JavaScript, giới hạn 500/40 và `git diff --check` đạt.
- Hai phép kiểm tra bổ sung bằng script tạm đều đạt. Kiểm tra bố cục ở 8 độ rộng từ 320 đến 1.366 px trong 5,23 giây. Kiểm tra HTTP 200, bốn mục điều hướng, mục đang chọn và loại bỏ số đếm cũ trong 0,82 giây trên 7 trang gồm Dashboard, yêu cầu, chính sách, lịch sử chính sách, điều khiển, báo cáo trẻ và báo cáo thiết bị.

| Tóm tắt pytest | SHA-256 |
|---|---|
| API và tích hợp | `757a4e30db7cab850ca838f4a7312fe0448836f3b97c6860f6375f41fd8fbfc5` |
| Web | `f2635797319cc0e133425d66653492c3459aa3c01879cf9569d4f56bcb36a391` |
| Bố cục | `bdbf5559238fb03688581eb47693d12c5e76839ad429565d191362fc23286a01` |
| Điều hướng 7 trang | `f110ea65f6d33cdc6322b155f056abd01a7abd63e18b0f61e05569402024ad9d` |

Phạm vi chỉ gồm merge vào `main`. Không chạy CI hoặc triển khai Railway. Giữ nguyên các điều kiện nghiệm thu Windows và đánh giá độc lập.

<a id="child-profile-list"></a>

## 21/12/2026 · Quản lý máy theo từng hồ sơ trẻ

P2/P4 · T010/T021 (FR/AC-009), T011/T022 (FR/AC-041), T013/T024 (FR/AC-037), T061/T069 (FR/AC-043). Nhánh `codex/child-profile-list` từ `2888f30de63ae2da601e647b87ce66a077d52f36`. [Mã và kiểm thử ffabad6](https://github.com/techeback-ctrl/OpenGuard/commit/ffabad69ca35aed88d42d4198f5478bdcc4bc9b7).

- Khi vào Hồ sơ trẻ lần đầu, mở hồ sơ đầu tiên có máy chờ ghép. Nếu không có máy chờ thì mở hồ sơ đầu tiên. Liên kết từ một máy mở đúng hồ sơ của máy đó. Mỗi nhóm đóng mở độc lập. Máy đã thu hồi nằm trong nhóm riêng và không tính vào tổng máy đã ghép. Tên hồ sơ trùng nhau có mã rút gọn để phân biệt.
- Nút **Thêm thiết bị** nằm trên từng hồ sơ. Có thể lưu tên rồi chọn **Để sau**. Khi cấp mã, giữ mã hồ sơ đầy đủ và yêu cầu xác nhận đồng ý. Đồng hồ đếm ngược từ lúc gửi yêu cầu, máy chủ vẫn kiểm tra thời hạn 10 phút và chỉ cho dùng mã một lần. Đồng bộ nền giữ nhóm đang mở, vị trí nhập và bản nháp. Khi tạm dừng phiên, web xóa cả các hàng trong danh sách đã tách khỏi trang.
- **⋯** chứa các thao tác theo quyền của hồ sơ hoặc máy. Đóng menu sẽ bỏ xác nhận thu hồi. Không đổi API, cơ sở dữ liệu, Windows Agent hay quyền truy cập. Giữ các điều kiện Q4-B/C, M03 và M12.

### Kiểm thử cục bộ

Chạy ngày 21/12/2026 từ 18 giờ 35 đến 18 giờ 46 UTC+7 trên macOS 26.6 (25G72) arm64, Python 3.15.2, pytest 9.2.0, Chrome 159.0.8154.108 và SQLite 3.54.1. Máy chủ HTTPS trên loopback, hồ sơ trình duyệt riêng, dữ liệu gia đình và thao tác đồng ý giả lập.

1. Ba ca RED ban đầu phát hiện thiếu nút mở nhóm và menu. Các ca bổ sung tái hiện nút thu hồi bị khuất, tên máy chưa bấm được và danh sách còn giữ hàng sau khi mất mạng. Kiểm tra bước đồng ý cũng phát hiện việc ẩn mã hồ sơ khi tên không trùng. Đã giữ mã đầy đủ ở bước này. Cả [8 ca mới](../../../tests/integration/test_profile_list.py) đạt trong lượt cuối.
2. API và tích hợp đạt **155** trong 76,05 giây. Nhóm web đạt **58**, bỏ qua **1** trong 168,17 giây. Sau các sửa đổi cuối, nhóm ghép nối, quyền sở hữu, phiên, thu hồi và Hồ sơ trẻ đạt **76/76** trong 66,81 giây. Đối chiếu danh sách ca bằng `pytest --collect-only` cho **241 ca riêng biệt đạt và 1 bỏ qua**. [Ca báo cáo Windows](../../../tests/integration/test_windows_report_flow.py#L169) cần phòng lab Windows tương tác.
3. Kiểm tra bố cục bổ sung bằng script tạm đạt trong 4,82 giây, tính riêng. Dữ liệu gồm 3 trẻ, 4 máy đã ghép, 1 máy chờ và 1 máy đã thu hồi. Đã kiểm tra vùng bấm và tràn ngang ở bề rộng 320, 390, 540, 650, 768, 920, 1.024 và 1.366 px. Thử riêng tên dài 40 ký tự ở 6 bề rộng. Cú pháp JavaScript, giới hạn 500/40 và `git diff --check` đạt.

| Tóm tắt pytest | SHA-256 |
|---|---|
| API và tích hợp | `c331dfb6524d3adb5d14141c92288ed4a9024e223f05a37dace11152cfd167d6` |
| Web | `77428276412077bdbb95faf12b05d50bb1f80472b549e3065128c7e86e50c0f1` |
| Nhóm kiểm tra cuối | `d9221e6cd54bd4cd2090713c833f3f2ccd84d55e85a1389a03c14c9f78741760` |
| Bố cục bổ sung | `732760a7870e440c27b01f7050cbc0b59de973d60de25370705d56e61b9cd4fe` |

Chạy lại 242 ca của đợt kiểm tra này bằng zsh với Chrome trong PATH.

```sh
python -B -m pytest -p no:cacheprovider -q --tb=short -rs \
  tests/integration/test_{dashboard,dashboard_commands,dashboard_editor,dashboard_policy,dashboard_reports,heartbeat,ownership,parent_auth,pairing_identity,named_devices,device_revocation,device_report_tabs,requests,requests_browser,requests_auth_browser,appeal_picker,app_appeal_flow,reports,report_parity}.py \
  tests/integration/test_{profile_list,dashboard_countdown,dashboard_live,dashboard_session,dashboard_browser,named_device_browser,pairing_labels,parent_auth_browser,parent_workspace,family_overview,windows_report_flow}.py \
  tests/integration/test_enrollment.py
```

Phạm vi được duyệt dừng ở `main`. Không chạy CI hoặc triển khai Railway. Chưa nghiệm thu trên Windows hoặc qua đánh giá độc lập. Giữ nguyên các điều kiện nghiệm thu của dự án.

<a id="compact-family"></a>

## 21/12/2026 · Danh sách máy thu gọn và thời gian còn lại

P4 · T055/T063, T061/T069 · FR/AC-010, 043. Nhánh `codex/compact-family-overview` từ `ac99bd19a57e25d062411178f51fe3138bba9a03`. [Mã và kiểm thử 8653e5a](https://github.com/techeback-ctrl/OpenGuard/commit/8653e5a48380d2a452a0329418891e3d60277d35).

- Tổng quan mặc định thu gọn theo trẻ. Mỗi nhóm mở và đóng độc lập. Chỉ tính máy đã ghép và chưa thu hồi trong hai số trực tuyến và ngoại tuyến. Máy đang chờ ghép có nhãn riêng. Liên kết báo cáo và thao tác mở chi tiết vẫn giữ phạm vi theo hồ sơ và máy.
- Đồng hồ của từng máy dùng cùng mẫu tín hiệu và cách định dạng với chi tiết. Khi mở lại một nhóm, web đọc lại số giây còn lại tại thời điểm đó. Tạm dừng khi Agent báo không tính giờ, dừng ước tính khi tín hiệu hết hạn. Không thay đổi Agent, DB, API, quyền hay thời hạn phiên. Trạng thái mở nhóm chỉ tồn tại trong giao diện hiện tại.
- Lab cục bộ ngày 21/12/2026, 18 giờ 07–18 giờ 17 UTC+7. macOS 26.6 arm64, Python 3.15.2, Chrome 159.0.8154.108, HTTPS loopback và SQLite với dữ liệu tổng hợp.

### Kiểm thử và hồi quy

1. RED ghi nhận hai lỗi ở trạng thái mở sẵn và số ngoại tuyến còn thiếu. Khi bổ sung đồng hồ, hai ca khác cho thấy chỉ có thời gian làm tròn đến phút. Đã chỉnh dữ liệu kiểm thử thu hồi vì máy chủ rút gọn không có endpoint này. Kiểm thử bàn phím gửi đầy đủ phím Enter. [Các ca tương tác, trạng thái và thời gian](../../../tests/integration/test_family_overview.py).
2. Hồi quy nhóm web có **51 đạt, 1 bỏ qua** trong 158,56 giây. Nhóm API, ghép nối, báo cáo và yêu cầu có **141 đạt** trong 72,96 giây. Ca bỏ qua thuộc [phòng lab Windows tương tác](../../../tests/integration/test_windows_report_flow.py). Không chạy CI.
3. Kiểm tra với 3 trẻ, 5 máy và 2 yêu cầu ở cả hai trạng thái, bề rộng 320, 390, 560, 740, 768, 920, 1.024 và 1.366 px. Phép đo liên kết cuộn từng mục vào vùng nhìn. Lượt bổ sung với 3 máy chờ ghép phát hiện tên dài bị ép hẹp ở 768 và 920 px. Sau khi dành đủ chỗ cho tên, hai lượt kiểm tra bố cục đạt. [Ca tên dài](../../../tests/integration/test_named_device_browser.py) chạy với hồ sơ đã đăng nhập vì bộ dữ liệu yêu cầu đơn giản chỉ hiển thị ID. Nhóm tập trung cuối đạt **19/19** trong 39,38 giây, gồm 18 ca đã chạy và một ca mới. Tổng cộng **193 ca riêng biệt đạt, 1 bỏ qua**. Kiểm tra cú pháp JS, giới hạn 500/40 và `git diff --check` đạt.
4. Hai lần đồng bộ không tua nhanh trong 31 giây. Một lần điều hướng, giữ đúng nhóm mở và vị trí bàn phím. Số máy trực tuyến thay đổi từ 1 lên 2 rồi về 1. Khi Agent giả lập báo khóa, đồng hồ giữ 00:07:52. Các lượt kiểm tra bổ sung dùng script tạm, tính riêng với pytest trong kho.

| Bản tóm tắt pytest | SHA-256 |
|---|---|
| Web | `16c6a2c769101de14d83a6ded9c27aabf15f44e96c2e6090ed494d6e47101e9e` |
| API và tích hợp | `3a352cdce796b70383972330d554d99efebe8a6613aa04f7f8cada0252e230e4` |
| Kiểm tra tập trung cuối | `a8abc3a5bb9e57d19d357cc7d4592f0d00ccf43f608b2e13abf962e2796cfab5` |

Chạy lại trên zsh với Chrome trong PATH.

```sh
python -B -m pytest -p no:cacheprovider -q --tb=short -rs \
  tests/integration/test_{dashboard_countdown,dashboard_live,dashboard_session,dashboard_browser,named_device_browser,pairing_labels,parent_auth_browser,parent_workspace,family_overview,windows_report_flow}.py \
  tests/integration/test_{dashboard,dashboard_commands,dashboard_editor,dashboard_policy,dashboard_reports,heartbeat,ownership,parent_auth,pairing_identity,named_devices,device_revocation,device_report_tabs,requests,requests_browser,requests_auth_browser,appeal_picker,app_appeal_flow}.py
```

Phạm vi được duyệt dừng ở main. Chưa triển khai Railway. Giữ nguyên các điều kiện nghiệm thu Windows và đánh giá độc lập.

<a id="family-overview-live"></a>

## 21/12/2026 · Tổng quan gia đình và cập nhật tại chỗ

P4/P5 · T054/T062, T061/T069, T073/T080, T075/T082, T077/T084 · FR/AC-003, 043, 027, 029, 034. Nhánh `codex/family-overview-live-updates` từ `f8bd1cbbfe31a5e4ba0526e552eb55697621b3d5`. [Mã và kiểm thử 2103288](https://github.com/techeback-ctrl/OpenGuard/commit/2103288bb365dce925cce93a63ff8a3385f3560f).

- Tổng quan nhóm máy theo trẻ, hiển thị tên, kết nối, thời gian riêng từng máy và yêu cầu chờ duyệt. Máy chờ ghép có nhãn riêng. Máy đã thu hồi nằm trong phần quản lý. Khi mở trang, chưa chọn máy nào để xem chính sách hoặc gửi lệnh. Khi danh sách yêu cầu bị giới hạn, nhãn ghi rõ phạm vi 100 mục mới nhất.
- Thay việc tải lại trang hoặc xóa khung khi chờ dữ liệu bằng cập nhật tại chỗ. Đối chiếu phiên, phạm vi và hạn hiển thị trước khi tiếp tục dùng dữ liệu. Giữ [quy tắc bảo vệ phiên khi trở lại thẻ quản lý](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#khi-quay-lại-thẻ-quản-lý-gia-đình) theo T013/T024, T011/T022 và T010/T021. Không thay đổi Agent, API nghiệp vụ hay lược đồ dữ liệu.

### Kết quả cục bộ ngày 21/12/2026, giờ Việt Nam

macOS 26.6 arm64, Python 3.15.2, Chrome 159.0.8154.108, SQLite và HTTPS loopback. Tài khoản và dữ liệu gia đình giả lập. [Kiểm thử Tổng quan](../../../tests/integration/test_family_overview.py) kiểm tra phạm vi trẻ và máy, chuyển tới chi tiết, thu hồi, phản hồi đến sau khi mất mạng và giữ thao tác qua lần đồng bộ.

1. RED có 6 ca thất bại trên mã cũ trong 35,31 giây. Trang đầu thiếu nhóm gia đình. Yêu cầu, lịch sử và báo cáo chưa đồng thời nhận được bản cập nhật và giữ được thao tác trên trang.
2. GREEN và hồi quy đạt **256 ca**, **1 ca bỏ qua**. Bỏ qua `test_oversized_history_through_windows_pipe` trong [kiểm thử phân trang](../../../tests/integration/test_audit_pagination.py) do cần môi trường Windows được phép. Kiểm tra cú pháp JavaScript và `git diff --check` đạt.
3. Hai lượt kiểm tra bổ sung, tính riêng. Trong 34 giây trên Chrome, cả Tổng quan, Yêu cầu, Lịch sử chính sách, Báo cáo phụ huynh và Báo cáo trẻ đều nhận ít nhất hai lần đọc thành công. Mỗi trang giữ nguyên tài liệu và ô đang thao tác, chỉ có một lần điều hướng. Lựa chọn 30 phút, phiên bản chính sách và bộ lọc trang bị chặn được giữ. Bố cục với 3 trẻ, 5 máy và 2 yêu cầu không tràn ngang tại 320, 390, 768, 1.024 và 1.366 px.

| Nhóm | Kết quả | SHA-256 của bản tóm tắt pytest |
|---|---|---|
| Tổng quan và trình duyệt | 56 đạt · 171,66 giây | `1b2b4534e2e0355259cadcd9ad8bf82c9f5bc12b10caeb31d442ec9413a7cbbc` |
| API và quản lý thiết bị | 95 đạt · 40,57 giây | `2ad89cbfa28240c9a87c0b7ff3516552a1984aded409bae00da2c467ad731522` |
| Báo cáo, yêu cầu và lịch sử | 105 đạt, 1 bỏ qua · 60,86 giây | `ecbefd6836afa9de3dc7a0fbf7d7b335fcb5000213345f044b2f7e82534e6ac7` |

Có thể chạy lại các nhóm trên với Chrome trong PATH bằng zsh.

```sh
python -B -m pytest -p no:cacheprovider -q --tb=short -rs \
  tests/integration/test_{dashboard*,parent*,ownership,pairing*,named*,device_revocation,heartbeat,family_overview}.py \
  tests/integration/test_{report*,device_report_tabs,request*,audit*,child_web*,app_appeal_flow,appeal_picker,cloud_edge}.py
```

Chưa chạy CI hay nghiệm thu Windows trong lượt này. Giữ nguyên các điều kiện nghiệm thu độc lập và các gate còn mở.

## Biên bản trước đây

Baseline 03d6cd0 (465 Linux / 269 Windows / 5 SCM PASS). Hosted network closure committed [1d7156c](https://github.com/techeback-ctrl/OpenGuard/commit/1d7156c16b237356686b8c97105309dc11915768); Windows client acceptance moved to [T086/T087](../final-product-acceptance.md), not waived.

## Bảng quản lý của phụ huynh

Ngày 21/12/2026, nhánh `codex/parent-dashboard`, baseline `3e08e7235abbf9ccba1f56f36ffcefc45aaffd22`. Phạm vi P4 và P5 gồm T011/T022, T037/T038, T054/T062, T061/T069, T073/T080 và T077/T084. Đối chiếu FR/AC-003, 014, 015, 027, 034, 041 và 043.

- Tổng quan ưu tiên yêu cầu cần phản hồi của hồ sơ đang chọn. Hoạt động và chính sách theo thiết bị. Hạn mức đã xuất bản và trạng thái xác nhận tách riêng. Máy chủ chưa có số phút còn lại để hiển thị.
- Biệt danh cập nhật trong trường đã mã hóa của hồ sơ thuộc phụ huynh. Không sao chép biệt danh vào nhật ký. Giữ cấu trúc phản hồi JSON cho Agent và bảy trường ActivityEvent.
- Ma trận lịch có 336 ô, 30 phút mỗi ô theo giờ Việt Nam. Bản xem trước chỉ đọc. Bước xuất bản kiểm tra lại phiên bản. Lịch sử theo máy lấy các thay đổi chính sách do phụ huynh thực hiện còn trong thời hạn 90 ngày. Chỉ phiên bản có biên nhận phù hợp mới hiện xác nhận từ thiết bị.
- Bảng web gộp top 10 tên miền theo truy vấn được phép và top 10 theo số truy vấn bị chặn, dùng số đếm đầy đủ của cả hai nhóm. Cột thời gian là lần ghi nhận gần nhất trong kỳ. DNS có thể phát sinh từ ứng dụng chạy nền.

### Kiểm thử cục bộ

Máy macOS 26.6 arm64, Python 3.15.2, Chrome 159.0.8154.108, SQLite và HTTPS/WSS loopback với tài khoản, thiết bị và bản ghi giả lập. Không dùng dữ liệu trẻ thật.

1. RED ghi nhận ba thiếu sót ở đường dẫn đổi tên, lịch sử theo thiết bị và bảng đếm tên miền hai chiều. Các ca tương ứng ở [ownership](../../../tests/integration/test_ownership.py), [policy editor](../../../tests/integration/test_dashboard_editor.py) và [report UI](../../../tests/integration/test_report_ui.py).
2. Khi chạy thử, phát hiện hộp so sánh bị xóa nếu mở lại quá nhanh, liên kết báo cáo không cập nhật khi chuyển kỳ và fixture cũ cố đổi vai trò bất biến. Đã sửa vòng đời hộp thoại, liên kết báo cáo và kiểm tra riêng tài khoản admin lịch sử. Lượt kiểm thử chạy trong lúc cập nhật mẫu đăng nhập dùng phiên bản Python cũ nên thiếu biến `shield`. Đã chạy lại trong tiến trình mới với cùng một bộ tệp.
3. GREEN và hồi quy đạt **198 ca**, **1 ca bỏ qua** trong 147,75 giây. Ca `test_oversized_history_through_windows_pipe` cần phòng lab Windows được phép. [Luồng mới](../../../tests/integration/test_parent_workspace.py) kiểm tra đổi trẻ, lọc tên miền, xem và hủy bản nháp, xác nhận xuất bản, chọn phiên bản, từ chối CSRF sai và xung đột phiên bản. Đã kiểm tra bố cục 320, 390, 1.024 và 1.366 px. Kiểm tra cú pháp JavaScript và `git diff --check` đạt.
4. SHA-256 của bản tóm tắt pytest là `9a5877c61c737b8d103cd1c2b4caa71d93f685b338d0f82431ae33eac4e4f2ed`. Kết quả chỉ áp dụng cho phạm vi kiểm thử cục bộ. Nghiệm thu độc lập, Windows native và các gate còn mở giữ nguyên.

Lệnh kiểm thử trên zsh với Chrome có trong PATH

```sh
python -m pytest -q -p no:cacheprovider -rs --tb=short tests/integration/test_{dashboard,dashboard_browser,dashboard_live,dashboard_editor,dashboard_policy,dashboard_reports,dashboard_commands,dashboard_session,report_ui,report_parity,reports,report_browser,device_report_tabs,parent_auth,parent_auth_browser,ownership,audit,audit_browser,audit_pagination,requests,requests_browser,requests_auth_browser,policy_push,request_activity,request_recovery,pairing_labels,device_revocation,application_picker,parent_workspace,enrollment,cloud_edge}.py tests/unit/test_reporting.py
```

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
