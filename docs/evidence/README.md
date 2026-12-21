# Evidence ledger — OpenGuard Kids

**21/12/2026 · T061/T069, FR/AC-043.** [Chính sách chung và riêng, nhãn nguồn và khôi phục từng mục](family-policy.md#field-inheritance).

**21/12/2026 · T061/T069, T073/T080 · FR/AC-043, 027.** [Biểu đồ gia đình, báo cáo từng trẻ và thiết bị, kiểm thử sau khi gộp các nhánh](parent-dashboard-integration/README.md#family-trends).

**21/12/2026 · T054/T062, T061/T069 · FR/AC-003, 043.** [Menu phụ huynh bốn mục và các lối mở yêu cầu](parent-dashboard-integration/README.md#parent-navigation).

**21/12/2026 · T010/T021, T011/T022, T013/T024, T061/T069 · FR/AC-009, 041, 037, 043.** [Hồ sơ trẻ, quản lý máy và ghép nối theo từng trẻ](parent-dashboard-integration/README.md#child-profile-list). Kiểm thử cục bộ, giữ nguyên trạng thái nghiệm thu.

**21/12/2026 · T054/T062, T061/T069, T073/T080, T075/T082, T077/T084.** [Tổng quan gia đình và cập nhật tại chỗ](parent-dashboard-integration/README.md#family-overview-live). Kết quả cục bộ, giữ nguyên trạng thái nghiệm thu.

**21/12/2026 · T055/T063, T061/T069 · FR/AC-010, 043.** [Thu gọn theo trẻ, trạng thái kết nối và đồng hồ từng máy](parent-dashboard-integration/README.md#compact-family).

**21/12/2026 · T010/T021, T014/T025, T086 · FR/AC-009, 038.** [Cập nhật tên miền](domain-update.md).

**21/12/2026 · T054/T062 · FR-003/AC-003.** [Duyệt ứng dụng trực tiếp từ yêu cầu của trẻ](app-appeal-direct.md). Giữ nguyên trạng thái nghiệm thu.

## 2026-12-21 · P3/P4 · Thông báo khi chặn ứng dụng Windows

T044/T049, T054/T062, T086 · FR/AC-021/022/003. Nhánh `codex/report-events` từ `d103995f001078115a379b580e411c28d9b7e1ff`. Windows 11 x64 build 22631, Python 3.13.18, 16 giờ 32–16 giờ 41 UTC+7. Chủ dự án yêu cầu tắt hẳn thông báo chưa xác minh quy tắc ứng dụng.

- RED. [Kiểm thử giao diện và vòng kiểm tra](../../tests/unit/test_app_notice_delivery.py) ban đầu có 6 ca lỗi. Năm lần thử lại phát năm thông báo, hộp thoại bị đưa lên trước bốn lần, yêu cầu đã gửi hoặc đang chờ vẫn mở lại hộp thoại. Hai ca cuối tái hiện dòng nhắc còn hiện trong Trạng thái khi kết quả trống hoặc tác vụ lỗi.
- GREEN. [GameGuard](../../agent/tray/game_guard.py) tiếp tục kiểm tra ngầm. [Trạng thái](../../agent/tray/quota.py) không gửi thông báo Windows trùng với [hộp ứng dụng](../../agent/tray/app_popup.py). Giữ thời hạn 30 giây ban đầu của nút. Sau khi đóng hoặc xác nhận yêu cầu, các lần phát hiện cùng ứng dụng và lý do được gộp đến khi ngắt 30 giây hoặc đổi trạng thái. Chỉ dùng bộ nhớ của giao diện. Giữ phản hồi lỗi, kiểm tra quyền và yêu cầu duyệt. Không thay đổi cơ chế chặn, thời gian, IPC hay dữ liệu lưu.
- Hồi quy. 38 ca tập trung đạt, lần chạy rộng 324 đạt, 0 bỏ qua trong 51,49 giây. Có kiểm thử tích hợp HTTPS/WSS cục bộ với tài khoản giả lập, phụ huynh duyệt 15/30/60 phút và Agent xác nhận. Môi trường thiếu OpenSSL CLI nên dùng bộ tạo chứng thư nội bộ từ `appinstall/local_tls.py` và localhost IPv4 trong cấu hình pytest tạm.
- Thử bổ sung với Tk 8.6.15 thật, giữ cửa sổ ẩn, mô phỏng tác vụ kiểm tra và kênh gửi yêu cầu. 40 kết quả trống, một lần chặn, một lần xử lý phản hồi, sau đó 100 lần xen kẽ kết quả trống và chặn trùng. 142 lượt, một hộp thoại, một yêu cầu, 0 lần gọi thông báo khay Windows. Kiểm tra AST 500/40 đạt. Chưa thay bản cài, chưa nghiệm thu trên phiên quản lý thực hoặc đánh giá độc lập.

```powershell
python -m pytest -q -ra tests/unit/test_app_notice_delivery.py tests/unit/test_application_popup.py tests/unit/test_app_appeal.py tests/unit/test_game_guard.py tests/unit/test_parent_windows.py tests/unit/test_quota_windows.py tests/unit/test_stable_quota.py tests/unit/test_product_ui.py tests/unit/test_notification_visibility.py tests/unit/test_web_popup.py tests/unit/test_startup_notice.py tests/unit/test_status_layout.py tests/unit/test_request_ipc.py tests/unit/test_request_retry.py tests/unit/test_native_quota.py tests/integration/test_app_appeal_flow.py tests/integration/test_request_minutes.py tests/integration/test_requests.py tests/integration/test_web_popup_flow.py tests/integration/test_windows_window_icon.py tests/unit/test_app_rules.py tests/unit/test_tray_info.py --tb=line --show-capture=no
```

<a id="named-devices"></a>

## 2026-12-21 · Đặt tên thiết bị trước khi ghép nối

P2/P4/P5 · T010/T021, T061/T069, T073/T080, T076/T083 · FR/AC-009, 043, 027, 030. Nhánh `codex/named-device-pairing` từ `54ecc517ed750d04135d60fc252190d9493bf8bf`. Thử trên macOS 26.6 (25G72), Python 3.15.2, SQLite 3.54.1, pytest 9.2.0 và Chrome 159.0.8154.108. Dùng HTTPS/WSS loopback, cơ sở dữ liệu tạm và phiên giả lập. Chủ dự án yêu cầu lưu tên máy theo hồ sơ trước khi cấp mã, cho phép tích hợp vào main và triển khai dịch vụ web.

- RED. [Bốn ca HTTPS](../../tests/integration/test_named_devices.py) ban đầu tái hiện việc cấp mã trực tiếp trả 200 khi thiếu máy và chưa có thao tác tạo, đổi tên. [Ca Chrome](../../tests/integration/test_named_device_browser.py) tái hiện việc mở thẳng bước tạo mã và thiếu nút đổi tên ở Tổng quan.
- GREEN. Lưu tên đã mã hóa và UUID đăng ký trước, tách máy chờ khỏi danh sách máy có quyền. Ghép hai máy theo thứ tự ngược, từ chối cấp mã khác chủ, kiểm tra CSRF, hủy, cấp lại, hai lần tiêu thụ đồng thời chỉ một lần thành công. Tải lại trang, nhận ghép nối trực tiếp khi đang mở, đổi tên và kiểm tra chiều rộng 320, 390, 1366 px. Máy và mã còn hạn từ bản cũ hoạt động sau nâng cấp, giữ UUID và biên nhận đồng ý. [Hợp đồng](../../specs/001-openguard-kids-mvp/contracts/interfaces.md) · [Kho dữ liệu](../../PRIVACY.md).
- Hồi quy. Đã sửa chênh lệch tên ở lịch sử trẻ và phụ huynh, giữ mã kỹ thuật trong mục thu gọn của báo cáo. Kiểm thử ghi WAL khi đang có trình đọc phát hiện bước tạo bảng chạy sau checkpoint. Đã đưa tạo và kiểm tra bảng vào giao dịch nâng cấp hiện có. Bổ sung ánh xạ bảng biên nhận chính sách `policy_delivery` vốn đã có trong Server và mô tả lưu trữ. Không sửa kiểm thử đối chiếu lược đồ.
- Giới hạn. Không thay giao thức Agent, không thay đổi hạn mức, chính sách hay lịch sử khi đặt tên. Mã gắn với đăng ký đã chọn. Phụ huynh cần nhập mã trên đúng máy Windows. Chưa nghiệm thu Windows native, môi trường hai mạng hoặc đánh giá độc lập. Không thay trạng thái gate.

Hai nhóm kiểm thử trước tích hợp ngày 21/12/2026 đến 17 giờ 18 UTC+7. Nhóm A đạt 409 ca trong 135,54 giây. Nhóm B đạt 249 ca trong 293,02 giây, bỏ qua một ca phân trang kiểm toán chỉ dành cho Windows Lab. Tổng cộng 658 đạt, 0 lỗi, 1 bỏ qua. Đã kiểm tra cú pháp bốn tệp JavaScript, kích thước 43 tệp mã và 391 hàm Python trong phần thay đổi. SHA-256 của `server/device_names.py` là `881cb34a7d023113674c4707d0515b936ee3486bdb2797e0bf2030878deaa5a1`. Dùng shell hỗ trợ mở rộng dấu ngoặc nhọn.

```sh
python -B -m pytest -q -p no:cacheprovider --tb=short -rs --show-capture=no tests/integration/test_{named_devices,enrollment,cloud_edge,server_runtime,server_lan_flow,product_lan,pairing_identity,parent_auth,dashboard,dashboard_reports,consent_retention,consent_reconnect}.py tests/contract/test_{privacy_inventory,field_migration,device_auth,migration_integration,core_schema,aux_schema,schema}.py tests/integration/test_{agent_credentials,core_server_bundle,child_web_browser,child_web_session,policy_push,event_key_continuity,two_roles,commands,server_lan}.py tests/unit/test_{crypto,command_retention,retention_scheduler}.py
python -B -m pytest -q -p no:cacheprovider --tb=short -rs --show-capture=no tests/integration/test_{audit,audit_browser,audit_pagination,child_consent,control_consent,dashboard_commands,dashboard_editor,dashboard_policy,device_report_tabs,report_browser,report_parity,report_ui,reports,request_activity,request_minutes,request_recovery,requests,requests_auth_browser,requests_browser,retention_lifecycle,server_command_retention,heartbeat,device_revocation}.py tests/unit/test_nt3_functional.py tests/integration/test_app_appeal_flow.py tests/integration/test_{named_device_browser,dashboard_browser,parent_auth_browser,pairing_labels,dashboard_session,ownership,dashboard_live,parent_workspace,dashboard_countdown,quota_live}.py
```

Sau khi tích hợp `5b0ec8ec781dc5282452684ef46fdc296559c967` vào nhánh ở `5b9f4478ee85e585cd9279417f0584c5c1a5524b`, đã đối chiếu cả ba tệp xử lý yêu cầu thay đổi chung. [Ca tích hợp](../../tests/integration/test_named_devices.py) kiểm tra Agent gửi nhận diện ứng dụng, đúng tên máy trong biểu mẫu, phụ huynh duyệt trực tiếp, tên mới hiện trong yêu cầu và lịch sử cả hai vai trò, không lộ tên hoặc mã nhận diện ứng dụng trong phản hồi ngoài phạm vi. Lượt tích hợp trên Python 3.15.2 đạt 249 ca trong 90,50 giây, hai ca không nạp được _tkinter, một ca cần Windows Shell và pywin32 được bỏ qua. Chạy lại toàn bộ tests/unit/test_application_popup.py trên Python 3.11.16 có Tk 9.0 bằng cùng lệnh pytest đạt 10/10 trong 0,26 giây. Sau khi loại lượt chạy trùng, 251 ca đạt, 1 bỏ qua. Cây Server `ba53c4a973500aa4c52feabff82ebc413098ff46`. Phạm vi gói Railway đã kiểm tra gồm 144 tệp với 28 thay đổi so với bản `9f0729b`. SHA-256 của danh sách đường dẫn và băm nội dung chuẩn hóa là `184973b9be3cfe733b688b3d23f45cf4ec7ad3f74e68b1330a417998f9ac82df`.

```sh
python -B -m pytest -q -p no:cacheprovider --tb=short -rs --show-capture=no tests/integration/test_{named_devices,named_device_browser,appeal_picker,app_appeal_flow,requests,request_activity,request_minutes,request_recovery,requests_auth_browser,requests_browser,dashboard_live,dashboard_reports,report_ui,reports,device_report_tabs,audit_browser,ownership,pairing_labels,device_revocation}.py tests/contract/test_{field_migration,privacy_inventory}.py tests/unit/test_{app_appeal,request_ipc,request_retry,app_picker_agent,app_rules,application_popup,game_guard,owned_app_activity,nt3_functional}.py
```

## 2026-12-21 · Biểu tượng cửa sổ Windows

T007/T018, T086 · FR/AC-001, I-01. Nhánh `codex/report-events`, mốc `6e1153a`. Windows 11 x64 build 22631, Python 3.13.18, Tk 8.6, 16 giờ 25 UTC+7. [Mẫu khiên](windows-taskbar-icon.png) và [tệp ICO dùng cho lối tắt](OpenGuard-Kids.ico). SHA-256 ICO `e101117f08faf0e06db4878c818ad7819270a736ac5d9e53cc930a54dbc4e4f4`.

- RED. [Kiểm thử cửa sổ Tk thật](../../tests/integration/test_windows_window_icon.py) đi qua điểm vào Trạng thái với kết nối và Service mô phỏng. WM_GETICON trả 0. Đặt icon mặc định cho lớp cửa sổ vẫn chưa cấp handle trực tiếp cho cửa sổ chính.
- GREEN. Dùng khiên hiện có của khay hệ thống cho cả lớp cửa sổ và cửa sổ chính. Kiểm tra handle nhỏ/lớn, màu xanh và góc trong suốt bằng DrawIconEx, trước và sau khi ẩn/hiện, cùng cửa sổ con. LoadImage đọc đủ 9 kích thước từ 16 đến 128 px. 113 đạt, 0 bỏ qua, 5,01 giây. Chưa cập nhật bản cài, chưa xác minh trực quan thanh tác vụ Explorer trên bản phát hành. Giữ nguyên kiểm tra hiển thị, gate an toàn và nghiệm thu độc lập.

```powershell
python -m pytest -q tests/integration/test_windows_window_icon.py tests/unit/test_tray_info.py tests/unit/test_notification_visibility.py tests/unit/test_dashboard_lifecycle.py tests/unit/test_dashboard_process.py tests/unit/test_dashboard_queue.py tests/unit/test_startup_notice.py tests/unit/test_status_layout.py --tb=short --show-capture=no
```

## 2026-12-21 · P5 · Báo cáo ứng dụng, tên miền và Top 10

T071/T078, T073/T080, T086 · FR/AC-002, 026, 027. [Kiểm thử từ Agent Windows qua HTTPS đến trang tổng quan và báo cáo Chrome](windows-report-events.md). Dùng tiến trình và kết nối thật trong lab với dữ liệu giả lập. Chưa nghiệm thu trên máy ghép nối thực tế.

## 2026-12-21 · P4 · Tên miền phụ trên Railway

T014/T025, T061/T069 · FR/AC-038, 043. Mốc `b96288ac9115ae0207b39d5a7aaac2f6fa8c50ec`, nhánh `codex/openguard-public-domain`. Kiểm tra lúc 16:02 UTC+7 trên macOS 26.6 arm64 (25G72), Python 3.15.2, dữ liệu giả, HTTPS/WSS loopback và Chrome headless. [Cấu hình hai tên miền](../../ops/railway/README.md).

- RED. Ba ca mới thất bại. Tên phụ bị lớp kiểm tra proxy từ chối với HTTP 403 và đường dẫn gốc của tên chính trả 404.
- GREEN. [Kiểm thử lớp proxy](../../tests/unit/test_cloud_readiness.py) kiểm tra tên miền được khai báo, từ chối Host lặp, cổng sai, tên gần giống và Origin chéo giữa hai tên miền cho HTTP và WebSocket. [Kiểm thử HTTPS](../../tests/integration/test_cloud_edge.py) chạy trang gốc, đăng nhập và mở Dashboard qua từng tên miền. Không thay cấu hình ghép máy hoặc pin của Agent.
- Hai nhóm lần lượt đạt 54 và 43 ca, không bỏ qua. Git blob của `server/cloud.py`, kiểm thử unit và tích hợp tương ứng là `877064bb`, `f178d392`, `17860236`. Chưa nghiệm thu Windows thật hoặc đánh giá độc lập.

```sh
python -B -m pytest -q -p no:cacheprovider --tb=short -rs tests/unit/test_cloud_readiness.py tests/integration/test_cloud_edge.py tests/unit/test_cloud_{route,setup,update}.py tests/integration/test_server_{lan_flow,runtime}.py
python -B -m pytest -q -p no:cacheprovider --tb=short -rs tests/integration/test_{parent_auth,parent_auth_browser,parent_workspace,dashboard_session,dashboard_browser,dashboard,ownership}.py
```

## 2026-12-21 · P4 · Khôi phục Dashboard và thời gian còn lại theo thiết bị

T055/T063, T061/T069, T054/T062 · FR/AC-010, 043, 003. Mốc `6ea1c5cb4e806ba6cb99dfddd95e7e87e439ef91` trên nhánh `codex/restore-dashboard-balance`. Kiểm tra lúc 15:52 UTC+7 trên macOS 26.6 arm64 (25G72), Python 3.15.2 và 3.11.16, SQLite, HTTPS/WSS loopback, Chrome headless với hồ sơ tạm và dữ liệu giả lập.

- RED. Ba ca trả HTTP 500 khi mở `/ui/parent` với phiên hợp lệ. Merge giữ `dashboard.html` của `c32658b` (blob `d17b709d`) có `$rail` và `dashboard_views.py` của `c2bfbd0` (blob `51eae751`) thiếu biến này. `Template.substitute` phát sinh `KeyError: 'rail'`. Sau khi khôi phục phần dựng HTML, trang trả 200 nhưng Chrome vẫn hiện thông báo chưa có số liệu khi máy đã gửi 179 giây.
- GREEN. [Kiểm thử Dashboard](../../tests/integration/test_parent_workspace.py) kiểm tra thanh điều hướng, đích liên kết, chọn hai máy cùng hồ sơ với 179 và 0 giây, giữ lựa chọn khi làm mới, bỏ số cũ khi heartbeat thiếu số dư và ẩn khi chưa ghép máy. Khôi phục chức năng đổi tên và menu tài khoản. Nút cộng nhanh 15 phút vẫn hoạt động riêng với luồng duyệt yêu cầu xin thêm giờ. Không đổi giao thức, cách tính giờ hay dữ liệu lưu.
- Bốn nhóm tách biệt bên dưới đạt 76, 79, 264 và 37 ca. Tổng 456 đạt, 1 bỏ qua tại `test_audit_pagination.py:147` vì cần Named Pipe trong lab Windows. Lượt đầu có 19 lỗi nhập mô-đun `_tkinter` trên Python 3.15.2. Hai tệp kiểm thử thông báo chạy lại trọn vẹn trong môi trường riêng dùng Python 3.11.16 có Tk. Chưa kiểm thử Windows thật hoặc đánh giá độc lập. Giữ nguyên các gate.
- Git blob đã kiểm thử của `server/dashboard_views.py`, `server/static/workspace.js`, `server/templates/dashboard.html` và tệp kiểm thử lần lượt là `4e29d4d7`, `ac996895`, `0a09add3`, `e2e0ff7a`.

```sh
python -B -m pytest -q -p no:cacheprovider --tb=short -rs tests/integration/test_{parent_workspace,quota_live,dashboard,dashboard_live,pairing_labels,pairing_identity,dashboard_browser,dashboard_session,dashboard_editor,dashboard_policy}.py
python -B -m pytest -q -p no:cacheprovider --tb=short -rs tests/integration/test_{application_picker,requests_browser,requests_auth_browser,audit_browser,audit_pagination,nt3_history,dashboard_reports,device_report_tabs,report_ui,parent_auth,parent_auth_browser,ownership,reports,report_browser,report_parity}.py
python -B -m pytest -q -p no:cacheprovider --tb=short -rs tests/integration/test_{appeal_picker,app_appeal_flow,requests,cloud_edge,audit,request_activity,request_recovery,dashboard_commands,policy_push,nt6_catalog,device_revocation,reconnect_policy,enrollment}.py tests/contract/test_policy_integrity.py tests/integration/test_{heartbeat,request_minutes,commands}.py tests/unit/test_{heartbeat_clock,stable_quota,nt3_functional,request_ipc,request_retry,web_signal,app_appeal}.py
python3.11 -B -m pytest -q -p no:cacheprovider --tb=short -rs tests/unit/test_{web_popup,application_popup}.py
```

## 2026-12-21 · P4/P5 · Khôi phục Yêu cầu và Lịch sử chính sách sau merge

T054/T062, T061/T069, T077/T084 · FR/AC-003, 043, 034. Mốc `4bcf3a469b4054ad193a71cb2ae9e982ebce8d42` trên nhánh `codex/restore-parent-requests-history`. Đối chiếu hai cha `91887ec` và `fc5233f`. Dữ liệu giả lập trên macOS 26.6 arm64 (25G72), Python 3.15.2, SQLite, HTTPS/WSS loopback và Chrome headless với hồ sơ tạm riêng. Kiểm tra lúc 15:10 UTC+7.

- RED. [Trang yêu cầu hai vai trò](../../tests/integration/test_appeal_picker.py) trả 500 do thiếu `workspace_css`. [Lịch sử từng máy](../../tests/integration/test_audit.py) trả 500 do thiếu `AuditHistory.policy_history`. Cả hai lỗi tái hiện qua HTTPS độc lập với lỗi mở Chrome qua liên kết tượng trưng. Chạy lại Chrome trực tiếp bằng tệp thực thi trên máy.
- GREEN. Khôi phục điều hướng riêng của phụ huynh, truy vấn theo chủ sở hữu và thiết bị, lọc phiên bản trước phân trang. Giữ kiểm tra ứng dụng đã chọn và hiển thị mã yêu cầu đã duyệt trong HTML. Kiểm thử hai máy cùng hồ sơ, từ chối phiên trẻ, phụ huynh khác, quản trị và phiên lạ. Không đổi dữ liệu lưu, API Agent hoặc quy tắc thời gian.
- Ba lượt dưới đây lần lượt đạt 55, 87 và 86 ca. Tổng 228 đạt, 1 bỏ qua tại `test_audit_pagination.py:147` do cần Named Pipe Windows. Chưa kiểm tra Windows thực hoặc đánh giá độc lập. Không đóng gate.
- Git blob đã kiểm thử cho `server/audit.py`, `server/audit_ui.py`, `server/request_pages.py` lần lượt là `054a0251`, `33e9a278`, `0d14aa28`.

```sh
python -B -m pytest -q -p no:cacheprovider --tb=short -rs tests/integration/test_{appeal_picker,app_appeal_flow,requests,application_picker,dashboard_editor,dashboard_policy,cloud_edge,audit,requests_browser,requests_auth_browser,parent_workspace,dashboard,audit_browser}.py
python -B -m pytest -q -p no:cacheprovider --tb=short -rs tests/integration/test_{dashboard_browser,dashboard_session,audit_pagination,request_activity,nt3_history,request_recovery,dashboard_commands,dashboard_live,policy_push,dashboard_reports,device_report_tabs,report_ui,parent_auth,parent_auth_browser,ownership}.py
python -B -m pytest -q -p no:cacheprovider --tb=short -rs tests/integration/test_{reports,report_browser,report_parity,nt6_catalog,device_revocation,reconnect_policy,enrollment}.py tests/contract/test_policy_integrity.py
```

## T031/T037, T033–T035, T039–T041, T086 · Bộ đếm Windows

[Kiểm tra bộ đếm và số dư sau khi mở khóa](windows-stable-quota.md) với SQLite, IPC Windows và Tk, dữ liệu tổng hợp. Kiểm thử máy đã ghép nối và đánh giá độc lập vẫn mở.

## T045/T050/T086 · Tuyến DNS theo vòng đời Core

[Biên bản kiểm tra DNS Windows](windows-dns-continuity.md) ghi lại cách tách định tuyến khỏi ghép nối, phiên Windows và bộ đếm. Cần kiểm chứng NRPT trên bản cài mới.

## T044/T049, T061/T069 và T086 · Chọn ứng dụng theo tên

[Biên bản kiểm thử](application-picker/README.md) ghi nhận giao diện điện thoại, xác minh tệp mẫu qua Agent và cách giới hạn theo tài khoản Windows đã ghép. Nghiệm thu Windows Client còn mở.

## T086 · Web và Windows

[Rà soát câu chữ và kiểm tra giao diện ngày 20/12/2026](ui-wording/README.md). Còn một lỗi kiểm thử phân quyền tái hiện trên bản nền.

## Windows 11 · Bộ cài Railway Lab

[Biên bản đóng gói và giới hạn kiểm thử](railway-installer/README.md) · T009/T020, T010/T021, T014/T025 và T086 · FR/AC-008, 009, 038, 042. [Hướng dẫn cài đặt và gỡ](../release/railway-installer.md). Chưa đóng nghiệm thu C01–C14.

## Final acceptance execution from 4fd422e

[Exact local Git checkout, recovered r33 UI kit, locked local tests and new CI](final-acceptance-ci/README.md). Verified 341 selected local tests, SCM hosted 6/6, source/toolchain/package artifacts; corrected synthetic resolver under the unchanged socket guard. Current final Linux/native CI pending; native Client, Core host/installer and independent release gates OPEN.

## P4 bàn giao · Video Core trong Lab

[Chỉ mục 13 cảnh, số đo và giới hạn](final-product-acceptance.md#video-từ-core-và-hai-phiên-web). Core ghi và đồng bộ hoạt động cho hai phiên web trên cùng máy. Xác minh hết giờ, duyệt thêm 15 phút, khóa thủ công và gỡ khóa. Windows và đồng hồ được mô phỏng.

## P1 và P3 bàn giao · Vòng đời Service với Core LAN

[Kiểm tra khởi động, dừng và mở lại Core LAN](windows-agent-integration/README.md#vòng-đời-service-với-core-lan). Đã thử cả bốn tình huống với SCM mô phỏng và kết nối loopback. Cần xác minh trên Windows Client.

## P1, P2 và P4 bàn giao · L01 khi khởi động lại

[Quyền khởi tạo kho một lần trong L01](windows-agent-integration/README.md#quyền-khởi-tạo-kho-một-lần-trong-l01). Đã thử gián đoạn khi tạo kho, hai Core tranh quyền, xoay token và mất toàn bộ runtime. Giữ điều kiện kiểm tra snapshot và máy Windows thật.

## P1 và P3 bàn giao · Chứng chỉ của Core LAN

[Core đối chiếu chứng chỉ trước khi ghi kho](windows-agent-integration/README.md#core-đối-chiếu-chứng-chỉ-trước-khi-ghi-kho). Đã thử cả chứng chỉ dự phòng, sửa tệp trước khi ghép và Server gửi chứng chỉ khác khi kết nối. Chưa dùng máy Windows thật.

## P1 và P4 bàn giao · Nhận diện hồ sơ

[Ghép máy khi hồ sơ trùng biệt danh](family-onboarding/README.md#ghép-máy-khi-hồ-sơ-trùng-biệt-danh). Kiểm tra riêng mã hồ sơ, đồng ý và lịch sử bằng trình duyệt trên loopback. Vẫn cần chạy giữa hai thiết bị độc lập.

## P2 và P3 bàn giao · Mốc so sánh DNS

[Đối chiếu DNS khi cài, gỡ và phục hồi Service](network-safety-closure/README.md#đối-chiếu-dns-trong-phiên-cài-và-gỡ). Kết quả từ dữ liệu tổng hợp. Chưa kiểm tra thay đổi cấu hình hay kết nối thực trên Windows Client.

## P1, P3 và P4 bàn giao · Cấu hình trước khi ghép

[Đối chiếu Server ngoại tuyến](windows-agent-integration/README.md#đối-chiếu-server-ngoại-tuyến) từ trình cài sau khi cài giao diện. Kiểm tra CA, chuỗi chứng chỉ, IP và dấu vân tay được cấp trước. Cần nghiệm thu riêng kết nối tới Server thật.

[Kiểm tra Core trước khi tạo kho](windows-agent-integration/README.md#kiểm-tra-cấu-hình-core-trước-khi-ghép), kiểm tra lại khi đã có đồng ý và mở lại kho có sự kiện chờ gửi. [Gói thử cho Windows x64](windows-agent-package/README.md#trình-cài-giao-diện-lab) chứa mã nguồn Core. Phần cài đặt vẫn giới hạn ở giao diện.

## P1 và P4 bàn giao · Phiên phụ huynh trên hai thẻ

[Chuyển tài khoản trong khi tải trang hoặc ghép thiết bị](family-onboarding/README.md#khi-quay-lại-thẻ-quản-lý-gia-đình) bằng hai tài khoản giả lập. Đối chiếu danh sách mới, kết quả cấp mã đến muộn và trạng thái khi phiên bị từ chối. Không thay phạm vi thu thập biệt danh.

## P1 và P4 bàn giao · Xác minh thiết bị sau khi ghép

[Thử ghép khi phản hồi sai định danh hoặc bị mất](device-enrollment/README.md#xác-minh-mã-thiết-bị-trước-khi-lưu) sau khi Server đã ghi nhận máy. Đối chiếu trên Dashboard, thu hồi riêng máy thử cũ và ghép với sự đồng ý mới. Trạng thái thiết bị đã được kiểm tra qua hai tiến trình giao diện trên cùng máy.

## P4 bàn giao · Xem tiếp lịch sử thay đổi

[Biên bản đọc qua giới hạn kích thước](activity-audit-integration/README.md#xem-lịch-sử-sau-một-mục-quá-lớn) ghi kết quả trên HTTPS và cửa sổ Tk, gồm lần làm mới sau 15 giây, chuyển trang chủ động và thu hồi thiết bị. Đã kiểm tra mã trong gói r24. Còn phép thử Windows qua Named Pipe và trên hai máy.

## P3 bàn giao · Gỡ giao diện khi Windows đang giữ tệp

[Biên bản r23](windows-agent-package/README.md#gỡ-giao-diện-khi-windows-đang-giữ-tệp) ghi kết quả thử từ chối quyền xóa trước khi gỡ và trong lúc gỡ. Chỉ thử lại khi còn giữ khóa của lần gỡ đã xác minh. Hành vi Windows thực và cài gỡ Core còn mở.

## P1 và P4 bàn giao · Khôi phục sau khi cấp sai khóa

[Đối chiếu khóa khi nhận lô và ghi hoạt động](offline-event-sync/README.md#đối-chiếu-khóa-trước-khi-ghi-hoạt-động) trong cùng giao dịch. Sau khi phục hồi khóa gốc, gửi lại lô đúng một lần và đối chiếu báo cáo. Xem [giới hạn khi mở lại DB](server-runtime/README.md#khi-mở-lại-cơ-sở-dữ-liệu-lab).

## P4 bàn giao · Đường dẫn kiểm thử trong hồ sơ

[Đối chiếu 41 MUST](spec-kit-activation/README.md#đối-chiếu-đường-dẫn-kiểm-thử-của-41-must) giữa Tasks, ma trận và mã kiểm thử. Có 20 tên tệp dự kiến đã được thay bằng các bài liên quan và một cặp task mã hóa được bổ sung. Trạng thái nghiệm thu giữ nguyên.

## P4 bàn giao · Phản hồi đến muộn sau khi xóa hoặc mất quyền

[Thử phản hồi cũ sau khi xác nhận xóa và khi đổi phiên](parent-child-report-ui/README.md#phản-hồi-đến-muộn-sau-khi-xóa-hoặc-mất-quyền) bằng HTTPS và SQLite. [Bản r22](windows-agent-package/README.md#bản-r22-kiểm-tra-quyền-trước-khi-trả-báo-cáo) đã được thử trên cây cài mô phỏng. Xem [bảy hạng mục còn mở](final-product-acceptance.md#bảy-hạng-mục-bàn-giao) để phân biệt kết quả này với nghiệm thu Windows.

## P1 và P3 bàn giao · Kết nối Core LAN với đúng Service

[Ghép thiết bị, nhận mẫu và đọc báo cáo](windows-agent-integration/README.md#kết-nối-core-lan-với-đúng-service) qua ba đường ống mô phỏng. Đã thử hai dạng tên Service, đổi PID và kiểm tra riêng mã nạp từ [gói r21](windows-agent-package/README.md#bản-r21-kết-nối-giao-diện-với-core-lan). Cần SCM, Named Pipe thật và phép đo liên máy trên Windows 10/11.

## P1 và P4 bàn giao · Khôi phục yêu cầu chưa xác nhận

[Đối chiếu khi đóng và mở lại](child-request-approval/README.md#khôi-phục-yêu-cầu-chưa-xác-nhận) gồm gián đoạn trước khi Server nhận hoặc sau khi đã ghi, duyệt hai lần, biên nhận sai, kiểm tra hạn và [kiểm kê L09](privacy-inventory/README.md#yêu-cầu-chưa-xác-nhận-trong-core). Còn thử Service, Named Pipe, DPAPI và thời gian sau reboot trên Windows Client.

## P3 bàn giao · Phục hồi khi cài và gỡ giao diện

[Gói r19 và biên bản](windows-agent-package/README.md#phục-hồi-khi-cài-hoặc-gỡ-giao-diện-gặp-lỗi) gồm bước thử lại sau khi sao chép bị gián đoạn và kiểm tra tệp chỉ đọc. Đã thử mã nhúng với pip ngoại tuyến, launcher và thuộc tính Windows mô phỏng. Còn chờ [bài thử trên Client](../../tests/lab/test_runtime.py) và cài/gỡ sản phẩm đầy đủ.

## P2 và P3 bàn giao · Thông báo khởi động

[Trạng thái và quyền lấy mẫu](windows-agent-integration/README.md#thông-báo-khi-mở-trạng-thái) ở ba kích thước cửa sổ Tk trên macOS. [Bản r18](windows-agent-package/README.md#bản-r18-thông-báo-khi-mở-trạng-thái) có cùng thông báo trong gói thử. Còn chờ nghiệm thu Windows 10/11 và tự dừng Core Service.

## P1 và P4 bàn giao · Báo cáo theo máy

[Đối chiếu hai thiết bị của cùng hồ sơ](parent-child-report-ui/README.md#báo-cáo-riêng-từng-thiết-bị) trên HTTPS cục bộ. Đã thử chuyển ngày, tuần và về tổng, từ chối chéo quyền và tách biên nhận xóa. Có bản ghi hình web riêng, chưa có video nghiệm thu trên hai máy Windows.

## P3 bàn giao · Kiểm tra Python trước khi cài

[Trình cài giao diện r17](windows-agent-package/README.md#bản-r17-kiểm-tra-python-trước-khi-cài-giao-diện) kiểm tra các thành phần Python trước khi tạo thư mục. [Thử thiếu pip, venv, Tcl/Tk và sai nội dung gói](windows-agent-package/README.md#thử-trình-cài-khi-thiếu-thành-phần) trên cây mô phỏng và bản sao gói thật. Chưa có kết quả cài, gỡ hay phục hồi Service và mạng trên Windows Client.

## P2 và P3 bàn giao · Dừng quản lý khi mất biểu tượng

[Kiểm tra từ biểu tượng tới Core](windows-agent-integration/README.md#biểu-tượng-trạng-thái-và-quyền-lấy-mẫu) gồm lỗi Explorer, thay thanh tác vụ, giới hạn khôi phục và hiệu lực mẫu 900 mili giây. [Gói r16](windows-agent-package/README.md#bản-r16-kiểm-tra-biểu-tượng-trạng-thái) đã được kiểm tra ngoại tuyến. Chưa xác minh biểu tượng trên Windows Client hoặc tự dừng Service.

## P3 và P4 bàn giao · Giao diện Góc của em

[Kiểm tra báo cáo tải chậm](windows-agent-integration/README.md#hàng-đợi-cho-các-tab-góc-của-em) bao gồm hủy công việc đang chờ, thay PID Service, ẩn tab web và thử lại thủ công cùng mã yêu cầu. [Gói r15](windows-agent-package/README.md#bản-r15-dùng-chung-hàng-đợi-trong-góc-của-em) đã được kiểm tra ngoại tuyến. Bài mới dùng Tk và Named Pipe thật cần Windows.

## P1 và P3 bàn giao · Chính sách khi kết nối lại

[Kiểm thử chính sách khi ngắt riêng WSS](remote-command-delivery/README.md#xác-nhận-chính-sách-khi-nối-lại-wss) đã xác nhận bản 2 hoặc bản 3 trước lệnh mới, giữ nguyên kỳ heartbeat và đối chiếu biên nhận cũ. Đã kiểm tra [gói r14](windows-agent-package/README.md#bản-r14-xác-nhận-chính-sách-trước-khi-nối-lại-wss) ngoại tuyến. Chưa đo độ trễ và tác động trên Windows Client.

## P1 và P3 bàn giao · Lệnh xếp hàng khi khởi động

[Kiểm thử WSS và khởi động lại](remote-command-delivery/README.md#lệnh-đang-chờ-khi-khởi-động-lại) giữ lệnh đang chờ đến lúc có chính sách và phiên đã xác minh, đối chiếu ACK cũ trước khi áp dụng lệnh mới. [Gói r13](windows-agent-package/README.md#bản-r13-giữ-lệnh-chờ-khi-khởi-động) đã kiểm tra ngoại tuyến. Còn nghiệm thu liên máy.

## P4 bàn giao · Vòng đời đồng ý trên Server

[Dọn biên nhận sau thu hồi](device-enrollment/README.md#dọn-biên-nhận-đồng-ý-sau-thu-hồi) kiểm tra mốc 90 ngày, giữ máy khác cùng hồ sơ, không thay ACK còn chờ và hoàn tác khi giao dịch lỗi. Còn thiếu bảo đảm toàn vẹn liên kết khi sửa trực tiếp DB, nghiệm thu xóa vật lý và quyết định cho bản ghi mã chưa dùng.

## P2 và P3 bàn giao · Khởi động DNS trên cổng tạm

[Biên bản và lệnh tái hiện](network-safety-closure/README.md#xung-đột-cổng-tạm-giữa-tcp-và-udp) ghi nhận 67/67 ca đạt, gồm va chạm thật trên loopback IPv4 và IPv6. [Gói r12](windows-agent-package/README.md#bản-r12-xử-lý-xung-đột-cổng-tạm-dns) đã được xác minh ngoại tuyến. Cổng cố định và lỗi quyền được thử bằng mô phỏng. Còn thiếu nghiệm thu trên Windows Client.

## P2 và P3 bàn giao · Giữ hạn mức khi khởi động lại

[Kiểm thử 28 ca mất hoặc hỏng kho](windows-agent-integration/README.md#mở-lại-kho-khi-thiếu-dữ-liệu) gồm mất cặp DB quota và chính sách, mất lô chờ, mất kho thông tin xác thực và kiểm tra không giải mã nội dung lúc đối chiếu. [Gói r11](windows-agent-package/README.md#bản-r11-kiểm-tra-kho-khi-khởi-động-lại) và hướng dẫn đã cập nhật. Còn thiếu kiểm chứng thời gian sau khi mất điện, ACL và DPAPI trên Windows.

## P2 bàn giao · Đổi quyền trong lúc xử lý ứng dụng, DNS và lệnh

[Biên bản và lệnh tái hiện](safe-lock-app-lab/README.md#thay-đổi-quyền-trong-khi-xử-lý) gồm 32 ca mới, nhóm 205/205 đạt. Thử UNLOCK đến giữa bước kiểm tra ứng dụng, DNS thay chính sách trong khi ghi sự kiện, lệnh hết hạn và phiên mất quyền trong khi chờ SQLite. [Gói r10](windows-agent-package/README.md#bản-r10-kiểm-tra-lại-quyền-trước-khi-thực-hiện-lệnh) đã kiểm tra ngoại tuyến. Còn phép đo tác động và khôi phục trên Windows 10/11.

## P1 và P4 bàn giao · Thu hồi quyền từng máy

[Thu hồi từ Dashboard](device-enrollment/README.md#thu-hồi-thiết-bị-từ-dashboard) đã kiểm tra trên Chrome, HTTPS/WSS và Core mô phỏng phiên Windows. 92/92 bài trong nhóm liên quan đạt. Một lần thu hồi chỉ vô hiệu hóa máy đích, giữ nguyên dữ liệu và mọi ACK xóa đang chờ. [Gói ngoại tuyến r9](windows-agent-package/README.md#bản-r9-cho-nhật-ký-thu-hồi-thiết-bị) chứa mã đọc lịch sử cùng phiên bản. Còn nghiệm thu trên máy thật.

## P1 và P4 bàn giao · Kiểm tra lại quyền điều khiển

[Biên bản HTTPS và WSS](device-enrollment/README.md#quyền-điều-khiển-trong-phiên-đang-mở) ghi nhận lỗi tiếp tục phân phối chính sách và nhận ACK khi mất biên nhận đồng ý. Sau khi sửa, 27/27 ca mới và 164/164 ca trong nhóm liên quan đạt. Đã đối chiếu lại biên nhận sau khi thiết bị cộng giờ và mất quyền trước ACK. Chưa nghiệm thu liên máy hoặc Windows Client.

## P3 bàn giao · Trình cài giao diện r8

[Bản r8](windows-agent-package/README.md#bản-r8-kiểm-tra-thư-viện-và-ngăn-gỡ-khi-đang-dùng) thay thế r7 khi thử trên VM được phép. Đã kiểm tra thư viện thiếu tệp, xung đột giữa hai tiến trình và cảnh báo trên giao diện. Nhóm 123/123 đạt. Cần kiểm tra Windows Client thực và bộ cài Service.

## P4 bàn giao · Quyền đọc sau ghép nối

[Biên bản kiểm tra quyền](device-enrollment/README.md#quyền-đọc-của-trẻ-và-thiết-bị) ghi nhận lỗi cấp mã web sau khi hồ sơ đổi chủ và đọc dữ liệu khi mất biên nhận. Đã sửa cấp mã, đổi mã, kiểm tra phiên trẻ và quyền đọc thiết bị. Nhóm tích hợp 138/138 đạt, gồm 22 ca mới. Chưa có nghiệm thu độc lập.

## P4 bàn giao · Spec Kit trong checkout

[T001/QA06 và T087](spec-kit-activation/README.md#tích-hợp-vào-checkout) ghi nhận 22/22 tệp khớp manifest và Codex nhận 9/9 skill trong repo. Các lệnh kiểm tra đọc đúng feature, không thay đổi 11 đầu vào. Chưa chạy Converge hoặc đóng gate.

## Bàn giao · Bốn tình huống trong một lần chạy Core

[Biên bản tổng hợp](final-product-acceptance.md#bốn-tình-huống-trong-một-lần-chạy-core) ghi nhận một lần ghép, một kết nối WSS và năm lần heartbeat. Đã kiểm tra hết giờ, UNLOCK, duyệt thêm giờ, khóa thủ công khi còn giờ, mất hiển thị, báo cáo và lịch sử. Nhóm 118/118 đạt, hồi quy 997 đạt và 28 bỏ qua. T029/T042/T053/T070/T085 và T086 còn mở cho các phần thiếu trên máy đích.

## P3 bàn giao · Bảo toàn tệp trong lúc cài và gỡ

[Trình cài giao diện r7](windows-agent-package/README.md#bản-r7-kiểm-tra-tệp-trước-khi-cài-và-gỡ) thay thế các bản trình cài đến r6 vì lỗi có thể xóa nhầm tệp. T009/T020, T086 và FR/AC-008, 042. Đã kiểm tra 97 bài tập trung và gỡ sạch cây mô phỏng 1.777 tệp. Hồi quy 996 đạt, 28 bỏ qua. Cần thử lại trên Windows 10/11 x64 trước khi nghiệm thu. Chưa cài/gỡ Service.

## P1 bàn giao · Kết nối Core với Server LAN

[Biên bản Core](windows-agent-integration/README.md#kết-nối-core-với-server-lan) ghi một lần ghép, mở lại kho, hai phiên WSS, xác minh chính sách và đối chiếu báo cáo, yêu cầu, lịch sử. Hồi quy 950 đạt, 28 bỏ qua. [Gói r6](windows-agent-package/README.md#bản-r6-cho-core-và-giao-diện-lab) đã kiểm tra nội dung. Chưa cài Service, cấp khóa trên máy thật hoặc chạy trên LAN vật lý.

## P1 bàn giao · Server cho mạng LAN cô lập

[Biên bản và tham số Server](server-runtime/README.md#cấu-hình-server-cho-lab-lan-cô-lập) cho T014/T025 và các luồng phụ huynh, ghép nối, chính sách, WSS, nhật ký. Đã thử TLS thật trên kênh cục bộ, mô phỏng hai địa chỉ nguồn và kiểm tra Chromium. Hồi quy 914 đạt, 28 bỏ qua. Mặc định vẫn chỉ nhận kết nối loopback. Chưa thử truy cập giữa hai máy hay cài đặt Core.

## P1 và P4 bàn giao · Làm mới phiên thiết bị

[Biên bản T015/T026](device-enrollment/README.md#thời-hạn-sau-khi-đổi-token) kiểm tra hạn access 15 phút và hạn refresh 30 ngày tính từ lần cấp hoặc đổi thành công. Ghi nhận một lần bắt tay WSS hết thời gian. Chạy lại cả nhóm đạt 110/110 mà không đổi ngưỡng. Nghiệm thu vòng đời cài đặt trên Windows Client và đánh giá độc lập còn mở.

## P1 và P4 bàn giao · Đồng ý của phụ huynh khi kết nối lại

[Biên bản kiểm thử](device-enrollment/README.md#xác-minh-đồng-ý-khi-kết-nối-lại) bao gồm xác thực lại biên nhận khi làm mới phiên, kiểm tra đồng bộ, nhận lô, gửi và duyệt yêu cầu. Khi đổi sai khóa, Server từ chối tải lên. Sau khi trả lại khóa đúng và gọi lại API làm mới, lô đang chờ được ghi đúng một lần. Hồi quy 853 đạt, 28 bỏ qua. Chưa xác minh toàn bộ bộ khóa lúc khởi động, vòng đời thu hồi hay nghiệm thu độc lập.

## P1 và P4 bàn giao · Đổi chứng chỉ trên cùng địa chỉ

[Biên bản T014/T025, T016/T027](windows-agent-integration/README.md#đổi-chứng-chỉ-trong-cặp-đã-cấp-trước) ghi nhận ghép một lần, kết nối lại HTTPS/WSS với chứng chỉ dự phòng đã cấp trước, mở lại kho và xác minh chính sách tiếp theo. Bốn tình huống không đáng tin cậy đều dừng trước khi Server nhận yêu cầu ứng dụng. Hồi quy 832 đạt, 28 bỏ qua. [Gói r5](windows-agent-package/README.md#bản-r5-với-hai-chứng-chỉ-cấp-trước) dành cho Lab, chưa có bằng chứng thu hồi pin cũ, thử Windows Client và đánh giá độc lập.

## P2 bàn giao · Hết giờ và khôi phục đúng chính sách

[Biên bản ứng dụng, DNS, HTTPS và WSS](safe-lock-app-lab/README.md#hết-hạn-mức-và-khôi-phục-sau-khi-duyệt-thêm-giờ) kiểm tra chu kỳ 180 giây và 60 giây ân hạn bằng đồng hồ giả. UNLOCK không cấp quota. Duyệt yêu cầu khôi phục kết nối thử và quyền mở ứng dụng thử, vẫn giữ luật chặn miền. Hồi quy 810 đạt, 28 bỏ qua. Đã dựng [gói r4](windows-agent-package/README.md#bản-r4-cho-bài-thử-hết-giờ-và-khôi-phục) cho mốc kiểm tra này. Windows Client và đánh giá độc lập còn mở.

## P1 bàn giao · Mất xác nhận sau khi cộng giờ

[Biên bản T054/T062, T056/T064](child-request-approval/README.md#xác-nhận-cộng-giờ-sau-khi-mất-kết-nối) phân biệt lệnh chưa từng giao và lệnh đã giao nhưng mất ACK. Sau khi kết nối lại, thiết bị giả lập vẫn chỉ được cộng 900 giây một lần. Hồi quy 796 đạt, 28 bỏ qua. [Gói giao diện r3](windows-agent-package/README.md#bản-r3-lưu-để-đối-chiếu) đã được dựng lại. Chưa thử trên Windows Client.

## P4 bàn giao · Video web trong Lab

[Mười cảnh và biên bản T070, T085, T086](final-product-acceptance.md#video-web-trong-lab) của bản f6889ab. Hai phiên Chrome, HTTPS/WSS, phản hồi yêu cầu thêm giờ, ACK và báo cáo. Tệp MP4 dài 70,75 giây lưu ngoài Git. Cần quay lại trên Windows Client với ứng dụng và mạng thật.

## P4 bàn giao · Thời hạn của lệnh trên Server

[T056/T064, T075/T082, T076/T083](command-retention/README.md#giới-hạn-lưu-lệnh-trên-server) kiểm tra lệnh, ACK, lần giao và nhật ký tại mốc 90 ngày. Hồi quy 791 đạt, 28 bỏ qua. Còn giới hạn nhận diện lại UUID sau khi xóa dữ liệu, xác minh xóa vật lý và đánh giá độc lập.

## P1 bàn giao · Xác nhận chính sách khi có hai lần sửa sát nhau

[Biên bản T055/T063, T059/T067, T060/T068](heartbeat-policy-sync/README.md#hai-lần-sửa-chính-sách-liên-tiếp) ghi kết quả HTTPS, quota và thay đổi phiên trong lúc tải. Hồi quy 776 đạt, 28 bỏ qua. Đã dựng lại [gói giao diện](windows-agent-package/README.md#trình-cài-giao-diện-lab). Chưa đo thời gian tác động trên Windows Client.

## P3 bàn giao · Cài và gỡ giao diện Lab

[Hướng dẫn và biên bản T002, T009/T020, T086](windows-agent-package/README.md#trình-cài-giao-diện-lab) cho gói ngoại tuyến của từng người dùng. Hai bản dựng khớp từng byte. Hồi quy 764 đạt, 28 bỏ qua. Chưa chạy trên Windows Client, chưa cài Service hay đổi cấu hình mạng.

## P3 bàn giao · Gói Agent ngoại tuyến

[Lock, nguồn và kết quả đóng gói](windows-agent-package/README.md) cho CPython 3.13 Windows x64. Kiểm tra 13 wheel theo SHA-256 và phụ thuộc, hai lần đóng gói khớp từng byte. Hồi quy 727 đạt, 28 bỏ qua. Gói dành cho lab, chưa cài đặt native hoặc được phê duyệt phát hành.

## P1 bàn giao · Tách tiến trình giao diện

[T009/T020, FR-008 và FR-042](windows-agent-integration/README.md#tiến-trình-góc-của-em) đã tách Góc của em khỏi tiến trình Status UI khi chạy CLI. Kiểm tra với Python spawn và tín hiệu thật, mô phỏng Tk và SCM. Hồi quy 714 đạt, 28 bỏ qua. Chưa có nghiệm thu ba tiến trình Windows Client.

## P1 bàn giao · Nhập mã ghép nối

[Biên bản T010/T021 và T009/T020](windows-agent-integration/README.md#ghép-nối-có-xác-nhận-trên-status-ui) kiểm tra đồng ý, bảng ký tự, ngăn gửi lặp, thông báo và thử lại. Hồi quy trên macOS có 688 bài đạt và 28 bỏ qua. Giao diện Windows thật vẫn chờ kiểm tra.

## P4 bàn giao · T001, T086 và T087

[Đối chiếu Spec Kit và kiểm thử](spec-kit-activation/README.md#đối-chiếu-task-và-bài-kiểm-thử) giữ nguyên 90 task, kiểm tra 44 cặp FR/AC, 80 tên trường logic và 63 tệp kiểm thử tại thời điểm rà soát. [Báo cáo kỹ thuật](../report.md) trình bày giao thức mục 2.3 và các phép đo theo đúng phiên bản. Chưa có video nghiệm thu Windows Client.

## P1 bàn giao — Lệnh chờ trong heartbeat

[FR-010/AC-010, T055/T063](heartbeat-policy-sync/README.md#tóm-tắt-lệnh-chờ) bổ sung tóm tắt hàng đợi được xác thực theo thiết bị. Xác minh HTTPS không phát lệnh hoặc tạo ACK và luồng WSS vẫn xử lý đúng thứ tự.

## P1/P2 bàn giao — Mất mạng khi làm mới phiên

[Kiểm thử tại 780 giây và 72 giờ](offline-refresh/README.md) cho T031/T037, T057/T065, T058/T066. Agent giữ mốc cũ khi gián đoạn kết nối, không gia hạn, kiểm tra độc lập việc từ chối phiên, mất hiển thị và khôi phục kết nối.

## P4 bàn giao — Kiểm kê SQLite của Agent

[T076/T083, FR-030/AC-030](privacy-inventory/README.md#agent-lab) bổ sung bốn tệp DB, chín bảng, 23 cột, thử giá trị nhạy cảm trên WAL/SHM và kiểm tra lô chờ đồng bộ trước khi gửi. Bên cấp khóa và ACL Windows dùng mô phỏng.

## P1 và P4 bàn giao — Kết nối lại sau khi biên nhận hết hạn

[Kiểm thử WSS và dọn định kỳ](command-retention/README.md) cho T056/T064, T075/T082 và T076/T083. Loại biên nhận hết hạn khỏi dữ liệu đồng bộ của Agent, giữ quyền lợi đã ghi và trạng thái khóa. Vòng đời lệnh phía Server còn mở.

## P3 bàn giao — Kiểm tra gói Python

[T002, T046/T051, T086](wheel-install/README.md) tái hiện thiếu sáu mô-đun DNS và danh mục, kiểm tra hai lần build và cài wheel ngoại tuyến vào thư mục trống. Còn thiếu bộ cài và nghiệm thu Windows Client.

## P1 bàn giao — Server HTTPS/WSS chạy độc lập

[Lệnh vận hành và kết quả](server-runtime/README.md) kiểm tra từ khởi tạo đến khởi động lại, đăng nhập, hai thiết bị giả lập cùng hồ sơ, chữ ký riêng, xin thêm giờ, ACK và đối chiếu báo cáo. Chỉ có loopback. Xem [điều kiện nghiệm thu liên máy](final-product-acceptance.md).

## M12 — Khởi tạo gia đình từ cơ sở dữ liệu trống

[Biên bản kiểm thử](family-onboarding/README.md) nối T010/T021, T011/T022, T012/T023, T013/T024, T016/T027 và T077/T084. Phạm vi gồm tài khoản phụ huynh, tạo hồ sơ giả lập, chọn hồ sơ trước khi ghép nối và nhật ký F4 trên HTTPS loopback. Nghiệm thu hai máy độc lập và Windows Client vẫn mở.

## T016/T027 and T076/T083 — 2026-12-12

[Verified CI and cross-revision replay at 428135d](private-fields/README.md#verified-revision-and-ci) recorded 587 Linux passes with 26 skips, 341 Windows loopback passes and six SCM passes. The four synthetic audit entries and pending deletion receipt survived an upgrade from the previous commit and a second restart. Windows client, key lifecycle and independent privacy acceptance remain open.

[Server field migration, rollback and ownership tests](private-fields/README.md) address the plaintext findings in the earlier SQLite inventory. The [Owner scope and rationale](../decisions.md#t016t027-t076t083--bảo-vệ-nhóm-tuổi-và-người-thực-hiện-trên-sqlite-lab-2026-12-12) apply to synthetic Lab databases. [Linux Foundation at eef7cb2](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48969769184/job/150617679897) passed 560 tests with 26 skips before this migration.

## T001 / QA06 — 2026-12-12

[Specify 1.4.8 and Codex scratch integration](spec-kit-activation/README.md) resolved the installation failure and verified all 11 project inputs. Working checkout integration and acceptance remain open. [Foundation for c649404](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48968895600/job/150614960956) passed 560 tests with 26 skipped.

## Server SQLite inventory — T076/T083, 2026-12-12

[Physical column verification and open protection findings](privacy-inventory/README.md) cover the Lab Server migrations. The [T006 Foundation run at e0ec0a3](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48967996140/job/150612095133) passed 542 tests with 26 skips in 212.13s.

## Regression tooling — 2026-12-12

[Browser driver lifecycle](parent-child-report-ui/README.md#browser-driver-lifecycle--t086-2026-12-12) at aed3e9f passed [Linux Foundation](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48967598125/job/150610832412) with 542 passes, 26 skips and no pytest warnings in 182.77s. [T006 certificate generation](t006-lab-tls/README.md#strict-certificate-generation-across-openssl-versions-2026-12-12) covers the separate strict-validation failure on macOS and the verified OpenSSL 3 and 4 fix.

## Activity & Audit Integration
[Implementation and CI receipts](activity-audit-integration/README.md#final-integration-closure--implementation-checkpoint-2026-12-12) cover nine scoped event producers, the Agent-to-child web session and independent deletion receipts. Linux at d4ad5fe had 540 passes, 26 skips and 11 warnings. Windows Server 2022 had 340 loopback passes at 04c0208 and six SCM passes at 4615c65. Windows client and independent acceptance remain open.

**Windows Agent UI closure:** [verified hosted receipts](windows-agent-integration/README.md#verified-hosted-ui-lifecycle-closure--2026-12-12), 520 Linux / 322 Windows / 6 SCM PASS; exact source revisions documented. Final client gates OPEN.

**Windows Agent UI/native regression incident:** 1f40759 Linux 514 PASS, SCM 6/6 PASS, Windows loopback 314 PASS / 1 FAILED and one focused ADD15/Tray repetition FAILED. [Repair receipt](windows-agent-integration/README.md#ui-lifecycle-and-quota-repair): test-first e5b3e4b, receipt-clock fix 56bd436, ttk/UI lifecycle fix fbededb, held-worker regression. Final exact revision CI pending; client acceptance OPEN.

**Windows Agent product integration:** [scoped receipt](windows-agent-integration/README.md). Credentials TDD RED 3/505 baseline at 65f5a38 -> GREEN 508 at da5ca42; composed rotating transport 510 at cac063a. UI, SCM product bootstrap, source package and integrated native tests implemented; final CI pending. Final client acceptance OPEN.


**Child request hosted closure:** [verified receipts](child-request-approval/README.md#verified-hosted-closure--2026-12-12), Linux 505 / Windows 303 / SCM 5 PASS at respective source revisions. Windows Agent integration next; final client gates OPEN.

**Child Request & Parent Approval:** [implementation receipt](child-request-approval/README.md). T054/T062 tests-first RED 5 failures/493 baseline PASS at fe21021; core GREEN 498 PASS at 5e05fd6. Encrypted request API, atomic ADD15/policy decision, child and parent web UI, opt-in native request channel and integration tests on branch. Final CI pending; final acceptance OPEN.


**Parent authentication verified browser closure:** c8ac357 Linux 493 PASS / Windows 292 PASS, actual Chromium login-to-logout and held-script test PASS; [exact receipts](parent-authentication/README.md#verified-browser-readiness-closure--2026-12-12). SCM 5/5 at 9701c66. Next T054/T062 child requests. Final acceptance OPEN.

**Parent auth browser incident:** 5fcc638 Linux 490 PASS / 1 browser FAILED / 20 skipped; Windows 291 PASS, SCM 5/5 on 9701c66. [Incident and readiness fix](parent-authentication/README.md#browser-regression-incident--2026-12-12). Pairing UI now disabled until listeners installed; deterministic held-script test and existing full login-to-logout test retained. New CI pending; formal acceptance OPEN.

**Parent authentication increment:** [implementation receipt](parent-authentication/README.md): test-first efd4507, Argon2id/lockout/session core 9701c66, browser/hardening b854fe5, actual authenticated policy/command/report integration; exact-revision results pending. Dashboard baseline 8e8dc9e verified 479 Linux/280 Windows. FR-035/037 remain formal OPEN pending evidence and review.


**Dashboard integration verified:** [8e8dc9e receipts](parent-dashboard-integration/README.md#verified-integration--2026-12-12-utc7): Linux 479 PASS / 20 skipped, Windows 280 PASS, Chromium policy/pairing/command tests PASS. T012/T013/T023/T024 authentication and session next; final acceptance OPEN.

**Parent Dashboard integration:** [implementation receipt](parent-dashboard-integration/README.md). Owner-scoped inventory, signed policy editing, remote command status and report navigation implemented; exact-revision regression pending. No formal product AC or independent reviewer sign-off inferred.

**Current hosted closure:** [03d6cd0 verified receipts](network-safety-closure/README.md#hosted-network-regression-closure--verified-2026-12-11): 465 Linux (20 skipped), 269 selected Windows, 5 SCM PASS. New active DNS process recovery and owned port 53 rollback PASS; real Windows Client conditions consolidated in [final product acceptance](final-product-acceptance.md). Parent Dashboard development proceeds without another design approval. Formal product ACs and independent review remain OPEN.

## Current runtime evidence index — 2026-12-11

- [Network Safety & DNS integration](network-safety-closure/README.md): exact source a6b7543, Linux 465/0 failed (18 skipped), selected Windows 268/0 failed, SCM 4/4 PASS. Includes DNS, IPv6, nslookup, isolated Chromium SafeSearch, NT6 and pinned HTTPS/WSS. New active DNS service-process crash and actual owned port-53 conflict rollback cases are pending CI; no final product gate PASS.
- [Native quota timing](native-quota-timing/README.md): 3 dedicated stopwatch runs plus grouped run PASS, maximum observed upper error 0.021s against 2s threshold, accelerated trace 1500/1500s. Exact source a6b7543.
- [DNS filtering baseline](dns-filtering/README.md) and [native session quota baseline](native-session-quota/README.md) contain preceding-revision receipts. Do not add focused repetitions to unique regression counts.

Primary AC-006/023/024/025: PARTIAL — scoped hosted Lab PASS; formal product acceptance and independent review OPEN. Existing task IDs, approved design and release gates unchanged. Historical design-only and NOT RUN statements below do not erase the dated scoped execution evidence above. No actual Windows adapter DNS configuration mutation/rollback, production browser/provider, physical Windows 10/11 client or OS-wide enforcement accepted.


**2026-12-09 — T003 started:** [synthetic fixtures / lab safety starter](t003-fixtures/README.md). Six local fixture integrity tests passed; full repository regression/native/independent review pending. Reuse this ledger for concise receipts, no duplicate approval workflow, no mandatory gate waived.

Current execution index: [Pre-Development Readiness](pre-development-2026-12-08/README.md); [T002 bootstrap increment 01](t002-bootstrap-01/README.md); [T002 dependency/environment increment 02](t002-dependencies-02/README.md); [T002 lock validator increment 03A](t002-dependencies-03a/README.md); [T002 advisory screening increment 03B](t002-dependencies-03b/README.md); [T002 authorized hosted runner](t002-runner/run-48273938657/README.md); [T002 final dependency review](t002-final-review/README.md); [T002 privacy and provenance execution](t002-privacy-provenance/README.md); [T002 residual risk and lab handover](t002-residual-handover/README.md); [T002 network transport closure](t002-network-transport/README.md); [T002 final readiness consolidation](t002-readiness-consolidation/README.md). All primary product ACs remain NOT RUN; the dated blank templates and historical statements below are retained. The bootstrap receipt is local unit/packaging and BA regression evidence, not native or independent acceptance.

> **CURRENT BASELINE — Constitution v0.1.34 · 2026-12-08 (design only).** [Decision Log: current status](../../docs/decisions.md#current-baseline--2026-12-08). Approved design commit [3a8a3f0](https://github.com/techeback-ctrl/OpenGuard/commit/3a8a3f00db535ac1f1323942fb690995e078f279). I–V/I-01, SC01–SC16, Q1–Q5 design (42/42 groups), SP01–SP07 approved; II.4 instructor confirmation satisfied by Owner attestation; SS03 Safe Lock design selected. 44 FR / 44 AC / 90 tasks (41 MUST, 1 SHOULD, 2 BONUS); 0/90 completed. Q1–Q5 acceptance dependencies and R/S/QA/A blockers OPEN; G1 CONDITIONAL/BLOCKED for dependent scope, G2/G3 and product acceptance NOT RUN. P1 official Spec Kit activation BLOCKED/not executed. No new physical/wire freeze, implementation/CI/deploy/release authorization. Historical snapshots apply only where not superseded; do not reopen approved decisions. [Handover](../../AGENTS.md) · [Integrator plan](../../specs/001-openguard-kids-mvp/plan.md#integration-execution-order).

> **Historical amendment snapshot (superseded as to status) v0.1.27:** SC01–SC16 Owner approved; see [Decision Log](https://github.com/techeback-ctrl/OpenGuard/blob/001-openguard-kids-mvp/docs/decisions.md). Per-device quota supersedes shared-child quota; no staffing/time design constraint. SS03 unresolved, Q1–Q5 OPEN, blockers unchanged, G1 CONDITIONAL/BLOCKED, G2/G3 NOT RUN. Existing draft details require reconciliation. No code/CI/deploy authorized.


**Historical controlling status — Constitution v0.1.26 (2026-12-07):** II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). Full Constitution I–V and I-01 remain ratified at principle/design level only. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory. Earlier II.4 conditional/pending wording in historical decisions, clause annotations, mappings and receipts is superseded ONLY for the instructor confirmation condition; all substantive boundaries, mapping rows and remaining blockers are unchanged. Confirmation is reported by Owner, not independently verified with instructor.

Tất cả acceptance hiện **NOT RUN**. Không có log test hoặc chứng nhận giả.

Mỗi receipt: AC-ID, FR-ID, commit SHA, timestamp, OS/build/VM, fixture version, test command/steps, expected, actual, PASS/FAIL/BLOCKED, reviewer, link tới log đã loại bí mật. Phân biệt mocked/unit/integration và Windows native. Không lưu dữ liệu trẻ thật, URL đầy đủ, nội dung cá nhân hoặc token. Snapshot/restore trước thử nghiệm. Bằng chứng emergency chỉ mô phỏng, không gọi thật.

**Historical approval snapshot:** PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.26). II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).  Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Earlier dated review/approval snapshots (including V-FINAL-RATIFICATION and the CP summary), verbatim Owner decisions and earlier validation receipts are historical and retained unchanged; their whole-Constitution pending/not-ratified wording is superseded only by FULL-CONSTITUTION-FINAL-RATIFICATION for principle/design approval. All other conditions, exclusions, technical blockers and execution statuses remain in force.

## IV-4A–4D — Owner approval of IV.1–IV.16 (2026-12-07)

**Historical approval snapshot:** IV.1–IV.16 individual approval preserved; whole IV subsequently ratified at IV-FINAL-RATIFICATION. The template below remains empty.

IV.1–IV.16 (Review 4A–4D) APPROVED BY OWNER — principle and design directions only; whole Principle IV NOT RATIFIED, pending separate Final Ratification; V and whole Constitution NOT RATIFIED.

Approved IV.10/IV.11/IV.12 design convention, extending original ledger without changing any acceptance state. Evidence ledger remains empty.

### Blank receipt — NOT RUN (template only; not a test result)

| Attribute | Fill only from actual evidence |
|---|---|
| Requirement / Acceptance / Task / case (if applicable) | — |
| Test path/name and layer (mock/unit/contract/integration/native/E2E) | — |
| Phase (RED / GREEN / regression / acceptance) | — |
| Commit SHA / candidate build / artifact SHA-256 (if applicable) | — |
| Actual run timestamp / OS, build, VM / environment | — |
| Fixture version and consented lab scope | — |
| Command/steps and preconditions | — |
| Expected result and applicable threshold | — |
| Actual result / measurements / raw test status | No actual run |
| Sanitized artifact/log links and integrity | — |
| Acceptance status | NOT RUN |
| Reviewer and actual review decision | — |

Keep raw test outcomes including skip/xfail/error, and distinguish PASS, FAIL, BLOCKED, NOT RUN, explicitly approved OUT OF SCOPE (never PASS) and PASS — DOC ONLY. RED must fail for the target behavior; environment/setup failure is not valid RED. Bind GREEN/refactor/regression receipts to actual commit and artifact as applicable. Do not infer test execution from hashes or create artificial reviewer signoffs. Record actual human review separately from AI/static analysis. No secrets, real child data, forbidden content or full URL in receipts; sanitize before sharing/storing. Use synthetic lab only, no actual emergency calls. Metadata not approved by inventory must be reviewed before collecting; this convention is not a product schema or new TTL. No receipt created or reviewer assigned in this decision.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope; R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, lock/IPC mechanism, DNS provider, quota algorithm, new tool or framework selection. Safety Gate and PQG both mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned review mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole IV, V, Constitution, Specification and Plan not approved as a whole.

## IV-FINAL-RATIFICATION — Principle IV (2026-12-07)

PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); V and whole Constitution NOT RATIFIED.

QA02: standalone heading restored for the blank receipt; original template table and NOT RUN preserved. Build/artifact hash and sanitized evidence hash identify different objects; neither is proof of execution. No actual receipt, log, reviewer assignment or signature created.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12 and QA03–QA07 remain unresolved for affected scope; R11 prior status alignment preserved. QA01/QA02/QA08 document corrections only, not acceptance or blocker closure for runtime. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, DNS provider, quota algorithm, new tool/framework or KPI measurement protocol selected. Safety Gate and PQG mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. V, whole Constitution, Specification and Plan not approved as a whole.

## V-5A–5D — Owner approval of V.1–V.16 (2026-12-07)

**Historical approval snapshot:** whole V subsequently ratified at V-FINAL-RATIFICATION; evidence remains empty and all execution states remain unchanged.

V.1–V.16 (Review 5A–5D) APPROVED BY OWNER — principle and design directions only; whole Principle V NOT RATIFIED, pending separate Final Ratification; whole Constitution NOT RATIFIED.

V.8/V.16 architecture and source coding-standard checks are future document/code-review evidence within existing G1/G2/G3, not executed receipts. No actual receipt or reviewer assignment created. Blank receipt and acceptance states preserved.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, lint tool or measurement protocol selected. Safety Gate and PQG mandatory; architecture review integrates with existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole V, Constitution, Specification and Plan not approved as a whole.

## V-FINAL-RATIFICATION — Principle V (2026-12-07)

PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); whole Constitution NOT RATIFIED, pending separate Full Constitution Final Ratification.

Architecture and V.8/V.16 checks are future evidence obligations, not actual receipts. Mandatory V.8/V.16: authored/maintained source file <=500 lines; function/method <=40 lines; split large functions into small, clear responsibilities; small reusable, inspectable and testable UI widget/component/template partials. No mechanical evasion, behavior change, bypass or self-waiver. Preserve V.8 scope interpretation (application, test/helper and UI source; not Markdown/inventory, data fixture or generated/vendor artifact); A09/Plan must settle exact counting/exclusion recognition and verification tooling before implementation; no method or tool chosen and no code measurements performed. Existing receipt template and reviewer requirements preserved; no actual run, reviewer assignment or signature.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing gates, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole Constitution, Specification and Plan remain NOT RATIFIED/NOT APPROVED.

## FULL-CONSTITUTION-FINAL-RATIFICATION — Whole Constitution (2026-12-07)

FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25).

Approved baseline: `9707cdc549b1a8576e7abd81fdd73edded5e0fa6` (Constitution v0.1.24). Version v0.1.25 records the Owner approval and document status alignment only; no principle or technical requirement is changed. Preserve I-01, II.1–II.10 (II.4 conditional), II.9.1–II.9.10, III.1–III.13, IV.1–IV.16, V.1–V.16 and their prior approvals. Mandatory V.8/V.16 source <=500 lines/file, <=40 lines/function or method, small clear functions and small reusable UI components; A09/Plan counting and verification tooling still OPEN.

II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

Administrative ratification only. Evidence ledger remains empty of execution receipts; no reviewer signature, PASS, log, artifact, native evidence or measurement is created.

## II-4-INSTRUCTOR-CONFIRMATION (2026-12-07)

II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).

Baseline: `611e3cbab5a91605b725049854978d07037c28a6` (v0.1.25). v0.1.26 records satisfaction of the instructor-confirmation condition only. Railway PaaS/Persistent Volume may replace VPS Lab; external DNS Resolver may receive only permitted minimal DNS queries after local filtering, without attached child/device IDs, credentials or activity history. Existing synthetic consented lab scope, third-party data prohibition outside the approved boundary, encryption, retention and egress restrictions remain. No direct instructor correspondence was supplied; provenance is Owner attestation. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory.

## Q1-A — Owner decision (2026-12-07)

Owner selected option C: quota exhaustion starts a fixed 60-second grace period for saving work; safe restriction follows expiry. For a 180-second quota, grace begins at 180 seconds and restriction at 240 seconds. Grace does not increase granted quota; restart, reconnect or clock rollback must not renew it. NT6 always takes precedence. No configurable or 300-second grace approved. Instructor confirmation of the interpretation of 'lock on time' remains pending; schedule and immediate remote command grace semantics remain Q1-E/F review items. Q1-A design direction approved conditionally; Q1–Q5 remain OPEN, all R/S/QA/A blockers and quality gates unchanged. No OS lock mechanism, quota algorithm or technical schema selected; no implementation, CI/deploy or runtime PASS. Constitution v0.1.26 unchanged. Existing FR-006/014/017, AC-006/014/017 and T030/T036/T031/T037/T034/T040 remain unchanged and NOT RUN.

## Q1-B — Owner approval (2026-12-07)

All six review items approved at design/acceptance-criteria level only; no exclusions or additional Owner comments. Baseline 5ddf23dc7e82ccf2b4ca16dda37b638c08f2380f; Constitution v0.1.26 unchanged.

- Q1-B01 Active Session Accounting: managed Windows session, foreground application and elapsed time since last input; no separate background process time or duplicate device time; no keystroke content, screenshots or window titles.
- Q1-B02 Idle Threshold: count first 300 seconds since last input while otherwise eligible; stop at 300 seconds, no retrospective refund; resume on input only when policy permits.
- Q1-B03 Time Source: monotonic elapsed time plus trusted-time cross-check; calendar time for schedule/day classification; clock rollback must not increase quota, renew grace or improperly reset period. Trusted-time protocol, reboot persistence/checkpoint and per-device quota persistence remain Q4/Q5/Plan dependencies. Record minimal technical anomaly, no new ActivityEvent type or field.
- Q1-B04 Warning System: remaining quota thresholds 10/5/1 minutes; omit thresholds already passed at initial short quota, no repeated unchanged warnings; if sync crosses multiple thresholds show current relevant warning only; valid extra time re-arms applicable thresholds. Fixed 60-second grace per Q1-A; no third-party personal activity notifications.
- Q1-B05 Windows Lifecycle: no quota accrual while locked, sleeping, hibernating, shut down, idle at threshold or outside managed account scope; no separate background process accrual. Grace countdown separate, no extra quota deduction; restricted time not counted as locked usage. NT6 exempt resource accounting remains Q1-D; grace behavior during sleep/recovery remains Q1-G and must not renew grace.
- Q1-B06 Acceptance Criteria: 60-minute stopwatch comparison absolute error <=30 seconds including lock/idle; idle 10 minutes counts first five only if otherwise eligible; lock 10 minutes and sleep 30 minutes excluded; rollback three hours does not increase quota; restart preserves accrued usage; no duplicate process accounting on one device; 15-minute quota warns at 10/5/1, 3-minute quota at 1; grace 60 seconds. Existing FR-016/017/018, AC-016/017/018 and T033/T039, T034/T040, T035/T041 preserved; all tests NOT RUN. No new normative IDs.

Q1-A instructor confirmation of lock-on-time interpretation still pending. Q1-C through Q1-H remain OPEN; Q1–Q5 OPEN; all R/S/QA/A blockers and Privacy/Safety/Architecture Quality Gates preserved. No physical/wire schema, Windows API, trusted-time protocol, quota algorithm or implementation selected. No code, CI/deploy, release, official Spec Kit execution or runtime PASS authorized.
### 2026-12-21 09:22 UTC+7 · Status layout · T007 / FR-001 / AC-001
Base 3e825ab9, codex/safe-lock-windows. Windows local synthetic UI mocks only.
RED tests/unit/test_status_layout.py displayed restricted detail. GREEN after footer
grouping and removal of trial controls, opt-in checkbox and redundant text.
Python unittest loader for test_status_layout plus FunctionTestCase for all
zero-argument tests in test_product_ui and test_game_guard passed 16/16.
pytest unavailable (DNS), fixture tests and native UI NOT RUN. No gate change.

### 2026-12-21 09:58 UTC+7 · Status and parent policy · FR-001 / AC-001, NT6
Base 6b4776b on codex/safe-lock-windows. Synthetic local Windows regression.
Earlier runs had 16 failures / 5 errors, then 2 failures / 5 errors. Restored
read-only guidance, corrected stale dashboard fixtures and separated normal
lab and restricted DNS expectations. Used workspace tools, temporary pywin32,
OpenSSL config and isolated temporary directories with Python 3.13.18.

Final pytest 9.2.0 run passed 177/177 in 129.83 s with no skips.
Unit test modules were status_layout, game_guard, startup_notice, native_quota,
product_ui, tray_info, dashboard_process, quota_engine, app_rules and app_picker_agent.
Integration modules were dashboard_editor, dashboard_policy, nt6_catalog and
safe_lock_domains (test_ prefix, .py suffix). Edge headless at 390 and 1080 px
passed collapsed and expanded safety sources, four app groups, 336 slots,
width and mock publish payload checks. No real policy or native restrictions
activated. Native end-to-end acceptance and independent review remain open.

### 2026-12-21 · T044/T049 · FR/AC-021, 022 · Windows foreground policy
Base 98f6905e31c63e96c467f9457ff1228a0c6df375 on codex/safe-lock-windows.
Read-only app_status on the authenticated quota pipe takes name and SHA-256 for a reviewed foreground application. Core returns block, allow or safe_stop. No PID, path, title, command, new event or persisted history. Status requests SC_MINIMIZE only for reviewed targets. An IPC failure never means allow. The fixed restricted-mode behavior remains independent.
RED 4 errors for missing policy interfaces. GREEN and regression via Python unittest, tests.unit.test_parent_windows and tests.unit.test_status_layout, plus unittest.FunctionTestCase for zero-argument tests in test_product_ui and test_game_guard. 27/27 synthetic PASS including mocked PostMessage, restored foreground, re-open, allow, grace, focus loss, service replacement and malformed replies. AST 500/40 and git diff --check PASS.
Windows native, real policy delivery, termination, background control, full pytest and independent acceptance NOT RUN. S04/QA07 and NT6 gates remain open. No process termination, deployment or native activation. No successful enforcement ACK inferred.

### 2026-12-21 · Parent-selected Windows apps and mistaken-block appeals
- P3/P4 T044/T049 and T054/T062. FR/AC-021, 022, 003. Branch codex/safe-lock-windows, local base 8cd6964, GitHub equivalent 2fb2934 (tree e2d307f38f6767d7e097a45c2f28065a3378bcf9).
- RED synthetic desktop denial and notice assertions failed, missing appeal module and owner wait. Fixture setup initially rejected an invalid synthetic password placeholder, corrected before the wait test. No change to validation.
- GREEN on Windows with Python 3.13.18. Run python -m unittest tests.unit.test_app_appeal tests.unit.test_parent_windows tests.unit.test_status_layout tests.integration.test_app_appeal_flow plus unittest.FunctionTestCase for zero-argument tests in tests.unit.test_game_guard, test_product_ui and test_request_ipc. Combined 40/40 PASS. Scope includes the name probe, hash mismatch, foreground PID replacement, time limits, IPC visibility, pending requests, stale sessions, SQLite ownership, denial, grant replay and unchanged unrelated rules. AST 500/40, node --check and git diff --check PASS.
- Separate mobile Edge headless checks, 390×844, disposable SQLite and TLS, loopback only. POST /device/requests with synthetic app, wait for unread badge, open matching request from bell, confirm allow, verify published status and policy editor version 2 with actions allow and block. Both runs PASS. POST start to badge observation 2406 ms using localhost and 504 ms using 127.0.0.1. These two local measurements are not a latency guarantee.
- Native foreground actions mocked. No real app interference, client installation, service activation, full pytest, CI or deployment. Minimize request only, no verified process exit or background suppression. Windows client acceptance, end-to-end installed sync, NT6, PQG, S04/QA07 and independent review remain open.

### 2026-12-21 · P4 T059/T067 · FR-032/AC-032

[Policy push and applied receipts](policy-push/README.md). Final scoped regression on Windows 11 passed 438/438 with synthetic inputs, Edge, loopback HTTPS/WSS and SQLite. Includes retry, consent, version ordering, runtime activation, command coexistence and the child's informational notice. Installed-client and independent acceptance remain open.

### 2026-12-21 11:29 UTC+7 · P3 T044/T049, P4 T054/T062 · FR/AC-021/022/003

- Parent 772aca8 on codex/safe-lock-windows. Synthetic Windows x64, Python 3.13. Three optional foreground cards only after GameGuard emits an existing notice. No change to process actions, quota, DNS, alerts or grant authority. Read-only child_schedule uses the existing SID/session pipe, current visible generation and verified policy. No new activity fields or persistence.
- RED five assertions in tests/unit/test_application_popup.py for missing event, card, schedule, request and isolated popup handling. GREEN seven popup tests including stale generation, explicit single click, session loss and exceptions. Regression using pytest -q with local tools namespace selected over the installed tools package. Windows UI, native_quota, request/setup IPC, app_appeal_flow, parent_windows, game_guard, agent_bundle, lab_setup, cloud_setup and core_delivery grouped with popup tests, 163 passed, three warnings. Initial collection collided with installed tools and was rerun after correcting import resolution. Python AST 500/40 and git diff --cached --check passed.
- Tk synthetic withdrawn-window smoke for all three cards and 336 alternating slots. Width 485 px, height 463–509 at 96 DPI. ImageGen brief was to isolate the clock, shield and calendar on books from the supplied designs with a transparent background, without UI text. Render resources agent/tray/art/{clock,shield,calendar}.png at 420 px. Hidden creation samples after sizing 41–73 ms, not a latency guarantee.
- No native restrictions, installed-service acceptance, CI, deployment or independent review. Existing minimize semantics, S04/QA07, NT6 and PQG gates unchanged.

### 2026-12-21 11:39 UTC+7 · P3 T045/T050, P4 T054/T062 · FR/AC-023/003

- Parent f0910b1 on codex/safe-lock-windows. [Historical Edge setup, superseded by the Windows web popup](https://github.com/techeback-ctrl/OpenGuard/blob/8b807424961b2bc3956c049b7eb98bdc53d5d4ff/browser/README.md). Optional screen for quota-only DNS refusals on Windows Cloud. Existing REFUSED answer is constructed before notification. Browser and popup load independently. Only the request helper and artwork are shared. No new history, identifiers, hostnames or activity fields. The three-second signal is temporal, not attribution to a specific tab. Concurrent queries and cached errors can cause false positives or missed notices.
- RED five initial Python checks and three Node cases for missing DNS signal, pipe, native host and extension. Additional negative tests exposed stale signals after a parent denial, setup provider exceptions and duplicate native request keys. GREEN on Windows 11 22631, Python 3.13.18. Initial TLS fixtures failed because openssl was off PATH (two failures, seven setup errors). Restored existing lab OpenSSL in-process, then 26/26 focused cases passed. No host trust changes.
- Regression used pytest -q -ra -p no:cacheprovider --tb=short with fresh temporary root, project tools namespace, OpenSSL, pywin32, local Edge and IPv4 loopback as in [policy push](policy-push/README.md). Its [42 files](policy-push/tests.txt) plus integration test_dns_existing_session, test_dns_proxy, test_dns_service, test_windows_cloud_dns, test_windows_dns_continuity, test_windows_dns_snapshot and unit test_agent_bundle, test_application_popup, test_cloud_route, test_cloud_setup, test_core_delivery, test_edge_notice, test_lab_setup, test_scm_client. 652 passed across 56 files in 181.74 s. After final native framing hardening and extra tests, reran test_edge_notice.py and test_application_popup.py, 17/17 passed including clean-process import separation. Counts overlap.
- node --test tests/unit/edge_notice.test.cjs tests/integration/edge_notice_smoke.cjs passed 4/4. Real disposable Edge 159.0.4402.72 extension, synthetic resolver failure, simulated Native Messaging replies, 1536×946, 1366×660, 1024×578 and 390×844, explicit request and close. Node syntax, Python AST 500/40 and git diff --cached --check passed. Register-OpenGuardEdge.ps1 -BuildOnly compiled x64 with warnings as errors. The binary rejected foreign origin, oversized and short frames without output.
- No registry changes, actual client install, real profile, system DNS changes, new enforcement, CI or deployment. Installed Edge to bridge to Core acceptance and timing, NT6, privacy and independent review remain open.

### 2026-12-21 11:40 UTC+7 · P3 T044/T049 · FR/AC-021/022

- Parent 8b80742. Supplemental failure isolation for application popups. Two RED tests reproduced a failing schedule provider escaping the pipe handler and an already closed popup interrupting Status cleanup. Both are now contained at their optional UI boundaries. No browser, policy or enforcement change.
- Windows 11 22631, Python 3.13.18, synthetic pytest -q with fresh temporary root. GREEN and regression 174 passed in 36.08 s across unit test_app_appeal, test_application_popup, test_dashboard_lifecycle, test_edge_notice, test_game_guard, test_native_quota, test_managed_quota, test_quota_engine, test_product_ui, test_policy_push_state, test_parent_windows, test_request_ipc, test_setup_ipc, test_scm_client, test_startup_notice, test_status_layout and integration test_app_appeal_flow. AST 500/40 and staged diff checks passed. Prior installed-client, safety and independent acceptance limits still apply.

### 2026-12-21 · Windows web popup · P3 T045/T050, T044/T049 and P4 T054/T062 · FR/AC-023, 021/022, 003

- Parent ae5dbfe, codex/safe-lock-windows. Supersedes the Edge extension and Native Messaging implementation. Deleted the extension, HTML, host, registration utility and bridge tests. No registration or host folder found for the current Windows user. No changes to the system, browser profiles, resolver configuration or registry.
- [Web popup](../../agent/tray/web_popup.py) reads only two flags over the existing authenticated setup pipe. It checks the live PID, paired scope, routed Windows DNS, quota and foreground browser. The optional probe skips a busy setup channel. [App popup](../../agent/tray/app_popup.py) still consumes GameGuard events independently. Both use [PopupView](../../agent/tray/popup_view.py), the clock art and the existing explicit time request. The app dialog takes priority. No changes to DNS decisions, foreground minimization, policy evaluation, grant authority, data schema or retention.
- [Foreground check](../../agent/tray/web_foreground.py) recognizes supported Chromium and Firefox windows and checks the Windows HTTP/HTTPS handler using [AssocQueryStringW](https://learn.microsoft.com/en-us/windows/win32/api/shlwapi/nf-shlwapi-assocquerystringw) and [protocol flags](https://learn.microsoft.com/en-us/windows/win32/shell/assocf_str). No URL, title or domain is read by the popup. Checks run at most once a second after quota and grace expire. The popup uses recent input within five seconds, a three-second anonymous DNS signal, a 30-second display period and 15 seconds of suppression after dismissal. These affect presentation only.
- Limits include DNS cache, other resolvers, unrecognized browser windows and background requests while browsing. A DNS refusal cannot prove which tab requested a domain. The browser can still show its own error behind the popup. No HTTPS interception. A matching Core and Status UI build must be installed for real-device use.
- RED missing web popup, foreground recognition, service binding, product hook and busy-pipe handling. The pre-existing test_notification_visibility expectation for the removed X-button tip failed on a clean archive of ae5dbfe as well. Commit 6b4776b removed the tip. Updated only the ready-state assertion to require a ready tray and an empty message, matching test_status_layout. All loss and fallback assertions retained.
- Windows 11 build 22631, Python 3.13.18, synthetic inputs. Focused pytest -q passed 91/91 across test_web_popup, test_web_signal, test_application_popup, test_product_ui, test_status_layout, test_notification_visibility, test_setup_ipc, test_scm_client, test_setup_wizard and integration test_web_popup_flow. Includes A and AAAA denials through the real proxy and setup dispatcher with simulated IPC, app priority, explicit click, no local grant, generation changes and cancellation. Foreground tests simulated Chrome, Firefox, Cốc Cốc and Edge. Hidden Tk smoke rendered all four cards at 485×463 or 485×509 and displayed simulated request confirmation. Agent kit and UI source layout contain the shared view, both controllers and all three images, with no web host.
- Broader regression passed 706/706 in 184.86 s at 11:51 UTC+7. pytest -q -ra -p no:cacheprovider --tb=short with fresh temporary root, Windows setup as in [policy push](policy-push/README.md). Its [42 files](policy-push/tests.txt) plus integration test_dns_existing_session, test_dns_proxy, test_dns_service, test_windows_cloud_dns, test_windows_dns_continuity, test_windows_dns_snapshot and unit test_agent_bundle, test_application_popup, test_cloud_route, test_cloud_setup, test_core_delivery, test_lab_setup, test_notification_visibility, test_scm_client, test_setup_wizard, test_web_popup, test_web_signal. This run started before adding four simulated browser cases and the two integration popup cases. All six passed in the focused run above. Counts overlap. AST 500/40 and git diff checks passed.
- Installed Windows foreground, real browser to DNS to UI behavior, NT6, S04/QA07, PQG and independent review remain open. No CI, rollout or release.
## T045/T050 and T054/T062 · Web appeal popup · 2026-12-21 14:40 UTC+7

FR/AC-023 and FR/AC-003. Owner approved the popup mockup. Base 40a367901172f44b0e4a20c47e09c85303cba3cc on codex/windows-stable-quota. Windows 10.0.22631, synthetic DNS packets and mocked foreground, IPC and request receipts. No live service or child data.

RED: six web popup cases had no probe. After fixing a missing test import the DNS case returned anonymous quota flags instead of the expected domain notice. GREEN: 40 targeted cases passed after correcting Python dependency precedence. Regression command:

    python -B -m pytest -p no:cacheprovider -q tests/unit/test_web_popup.py tests/unit/test_web_signal.py tests/unit/test_application_popup.py tests/unit/test_app_appeal.py tests/unit/test_child_web_ipc.py tests/unit/test_setup_ipc.py tests/unit/test_quota_engine.py --tb=line

Local pytest 9.2.0 with installed dnslib on fallback path. 76 passed, 0 skipped, 6 cleanup warnings (old pytest directories, WinError 145). The DNS decision stays REFUSED. The verified session can see a recent registered domain for parent/category blocks via web_notice for under three seconds. The foreground browser check does not prove origin or tab. No URL, activity attribution or automatic submission. A child confirms the displayed subject explicitly. App priority, cancellation, pending duplicate and quota regression covered.

Native end-to-end, privacy review, independent acceptance NOT RUN. No gate changes. Separate pending work: study-only app/domain requests and parent duration presets of 15, 30, 60 minutes. Do not use a permanent policy grant for timed study.
## T054/T062 · T077/T084 · Versioned appeals · 2026-12-21 14:53 UTC+7

FR/AC-003, FR/AC-034. Base fab23fbe801dd498b7347b7dd97776ba00764a1c, codex/windows-stable-quota, Windows 10.0.22631, synthetic accounts, local HTTPS/WSS. Owner requires a new policy and reason for each approved mistaken block. Existing encrypted policy audit now links the approved request. The HTML audit view extracts the reference after authorization. Policy and audit API shapes stay unchanged. No prior entries rewritten. The device must confirm delivery separately.

RED after configuring OpenSSL for temporary TLS fixtures: both reason assertions failed and the missing exact domain got 409. Parent version preview also failed before UI change. GREEN for those scenarios. Regression with Python 3.13 and pytest 9.2.0 (localhost resolved to IPv4 loopback in process for test speed, HTTPS hostname unchanged):

    python -B -m pytest -p no:cacheprovider -q tests/integration/test_requests.py tests/integration/test_audit.py tests/integration/test_audit_pagination.py tests/integration/test_dashboard_policy.py tests/integration/test_policy_push.py --tb=line --disable-warnings

47 passed, 1 skipped (authorized Windows pipe lab, test_audit_pagination.py:147), 6 pytest cleanup warnings. Verified repeat decision, rollback, prior versions, delivery pending, audit, scope and exact domain insertion. Only unique app identities already in policy can be granted here. No wildcard expansion, time credit changes, native acceptance, CI or gate closure. Independent review pending.
## T054/T062 · Verified app insertion · 2026-12-21 14:59 UTC+7

FR/AC-003, related FR/AC-034. Base 731d11f43cae0bc42a61f0e4b172cd50459565c1, codex/windows-stable-quota. Same Windows build and synthetic HTTPS environment as above. New parent HTML forms use the existing authorized device picker for previously unlisted apps. Only the selected name and verified digest enter the rule. No path, browser-supplied digest, permanent inventory or new child request fields. No revision on failed verification or stale approval.

RED: choose-app returned HTTP 404. GREEN: 2 HTTPS cases passed, including a device picker response racing a policy update. Regression with localhost resolved to IPv4 loopback as above:

    python -B -m pytest -p no:cacheprovider -q tests/integration/test_appeal_picker.py tests/integration/test_application_picker.py tests/integration/test_requests.py tests/integration/test_audit.py tests/integration/test_audit_pagination.py tests/integration/test_dashboard_policy.py tests/integration/test_policy_push.py --tb=line --disable-warnings -rs -k 'not test_parent_can_choose_app_by_display_name and not test_parent_can_edit_saved_app_rules_without_technical_fields'

52 passed, 1 skipped (Windows lab pipe), 2 browser examples deselected, 6 pytest cleanup warnings. AST size checks within 500/40. Native app picker, browser E2E and independent acceptance not run. No CI, deployment or gate changes.

## T054/T062 FR-003 AC-003 Request study exceptions from quota popups

2026-12-21T15:29:24.4382407+07:00 · Windows 10.0.22631 · codex/windows-stable-quota · base fc5233f062191c9634c93c13c4ca1ea9b05187c4
RED 4 failures (missing actions and old labels). GREEN 49 passed. pytest tests/unit/test_web_popup.py tests/unit/test_web_signal.py tests/unit/test_application_popup.py --tb=line tests/unit/test_app_appeal.py. App name or explicitly entered registered domain uses the existing mistaken_block approval. No automatic URL collection. No local grant.
Synthetic data only. Windows native acceptance and independent review pending. No CI or deploy.

## T055/T063 FR-010 AC-010 Show last confirmed per-device balance to parents

2026-12-21T15:32:37.5408075+07:00 · Windows 10.0.22631 · codex/windows-stable-quota · base 7d3ac28d8a876874e42b034638bb067db4feaf57
RED missing remaining_sec. GREEN and regression 84 passed, 6 pytest cleanup warnings. pytest tests/integration/test_quota_live.py tests/integration/test_heartbeat.py tests/integration/test_dashboard_policy.py tests/unit/test_heartbeat_clock.py tests/unit/test_stable_quota.py. Local HTTPS, IPv4 loopback localhost. Optional snapshot in process only, no browser storage. No cross-worker replication. Dashboard refresh 15s, heartbeat 60s. Legacy 400 retry without balance. No native acceptance.
Synthetic data only. Windows native acceptance and independent review pending. No CI or deploy.

## T054/T062 FR-003 AC-003 Allow parent approval of 15, 30 or 60 minutes

2026-12-21T15:35:34.9340742+07:00 · Windows 10.0.22631 · codex/windows-stable-quota · base 4cb401845e3d28036434759eeec8e101101bd95b
RED duration selector absent. GREEN 3 HTTPS/WSS cases. Regression 82 passed via pytest tests/integration/test_request_minutes.py tests/integration/test_requests.py tests/integration/test_appeal_picker.py tests/integration/test_audit.py tests/integration/test_commands.py tests/unit/test_nt3_functional.py tests/unit/test_request_ipc.py tests/unit/test_request_retry.py --tb=line -rs --disable-warnings. Edge headless (sandbox retained) 6 passed via tests/integration/test_dashboard_live.py and test_requests_browser.py. 6 pytest cleanup warnings per run. Localhost resolved to IPv4. Windows Tk smoke: both quota cards show 3 controls fitting the footer. One approval transaction enqueues 1/2/4 ordered ADD15 commands for the same device. All receipts required for applied. Mixed delivery can be partial. Policy and usage unchanged. Separate manual ADD15 control remains 15 minutes.
Synthetic data only. Windows native acceptance and independent review pending. No CI or deploy.


[Windows browser DNS and quota requests](browser-dns.md)

### Windows child dashboard • 2026-12-21 UTC+7

T071/T078, FR/AC-026/027, T086 pending. Owner requested hiding the web session tab only.
Base 2888f30 plus prior Agent fix 5ba01ef. Windows 11 x64, synthetic Tk and IPC, loopback.
RED test_dashboard_only_shows_windows_tabs found a fourth tab. GREEN 120 passed in 19.93s.
Legacy web panel mounted only in test fixtures. No server change, live install or native acceptance.

    python -m pytest -q tests/unit/test_dashboard_queue.py tests/unit/test_dashboard_lifecycle.py tests/unit/test_dashboard_process.py tests/integration/test_child_web_session.py tests/unit/test_cloud_setup.py tests/unit/test_cloud_update.py tests/unit/test_web_popup.py tests/unit/test_browser_dns.py

T054/T062, T072–T074/T079–T081, T077/T084 · [Góc của em · Windows dashboard](child-dashboard-windows.md). T086 pending.

### Popup dismissal · 2026-12-21 UTC+7

T054/T062 FR/AC-003, baseline 594fcd4. Single header close button for shared application and web cards.
Windows 11 x64 synthetic Tk RED three footer actions instead of two. GREEN study confirmation,
feedback, header dismissal and regression 86 passed in 15.91s. No install or T086 acceptance.

    python -m pytest -q tests/unit/test_popup_close.py tests/unit/test_application_popup.py tests/unit/test_app_notice_delivery.py tests/unit/test_web_popup.py tests/unit/test_child_cards.py tests/integration/test_web_popup_flow.py tests/unit/test_cloud_setup.py tests/unit/test_cloud_update.py

### Late domain and persistent quota reminder · 2026-12-21 UTC+7

T045/T050 FR/AC-023, T054/T062 FR/AC-003. Windows 11 x64 synthetic Tk, base 560dd04.
RED three premature-close assertions and missing late domain read. GREEN 131 passed in 20.58s.
Synthetic www.alibabacloud.com response matched to mocked browser PID and session, late UI
update in the same window and explicit submission of alibabacloud.com. At 65 simulated seconds
only the time request remained available. Temporary stale quota pauses actions. Scope loss closes.
Earlier mixed run 113 passed and one Tcl initialization failure. Tk tests passed independently
and together at the start of the final run. No live attribution or T086 acceptance.

    python -m pytest -q tests/unit/test_child_cards.py tests/unit/test_popup_close.py tests/unit/test_application_popup.py tests/unit/test_app_notice_delivery.py tests/unit/test_web_popup.py tests/integration/test_web_popup_flow.py tests/unit/test_cloud_setup.py tests/unit/test_cloud_update.py tests/unit/test_browser_dns.py tests/unit/test_web_signal.py tests/unit/test_dns_activity_scope.py

### Web quota lookup state · 2026-12-21 UTC+7

T050/T062 FR/AC-023 and 003. Based on 441e516 with main b6581c9. Windows 11 x64 synthetic.
RED 2 missing loading/timeout transitions. GREEN 132 passed in 5.18s. Show a pending message
immediately on a recent quota refusal, offer study only for verified choices, and switch once
to time-only fallback at the existing three-second cutoff. No live DNS capture or T086 signoff.

    python -m pytest -q tests/unit/test_child_cards.py tests/unit/test_popup_close.py tests/unit/test_application_popup.py tests/unit/test_app_notice_delivery.py tests/unit/test_web_popup.py tests/integration/test_web_popup_flow.py tests/unit/test_cloud_setup.py tests/unit/test_cloud_update.py tests/unit/test_browser_dns.py tests/unit/test_web_signal.py tests/unit/test_dns_activity_scope.py

### Web popup lookup, retry and retained choices · 2026-12-21 UTC+7

T045/T050 FR/AC-023, T054/T062 FR/AC-003. Windows 11 x64, base c7cfdd0 including b6581c9.
Owner approved 3/10 s UI phases, retry and removing the 30 s displayed domain timeout.
Existing user installation cd34183 only understands quota/recent booleans for exhausted time.
Read-only status online, DNS routed, local v4/v6 UDP 53 listeners. Two isolated Edge sessions
with synthetic example.org subdomains. Second run started without recent refusal and observed
a generic refusal flag 0.63 s after launch, no verified domain in 10 s. Cannot attribute
that flag to a specific request. Standard-user trace startup returned Win32 error 5.
No administrator elevation, settings changes or actual user browsing data recorded.

RED 3 failing behaviors. GREEN 133 passed. Final regression 216 passed in 36.30s including
Tk retry click, synthetic delayed 8 s delivery, explicit appeal at 65 s, lost authority and IPC.
Temporary test folder, local IPv4 localhost override in pytest process, OPENSSL_CONF=NUL.

    python -m pytest -q tests/unit/test_child_cards.py tests/unit/test_popup_close.py tests/unit/test_application_popup.py tests/unit/test_app_notice_delivery.py tests/unit/test_web_popup.py tests/integration/test_web_popup_flow.py tests/unit/test_cloud_setup.py tests/unit/test_cloud_update.py tests/unit/test_browser_dns.py tests/unit/test_web_signal.py tests/unit/test_dns_activity_scope.py tests/unit/test_windows_resolution.py tests/unit/test_cloud_route.py tests/unit/test_report_inputs.py tests/integration/test_windows_dns_continuity.py tests/integration/test_dns_service.py tests/integration/test_requests.py

Native end-to-end attribution with new LocalSystem service and installation pending. T086 open.

### T050/T062 · FR/AC-023 and FR/AC-003 · 2026-12-21 19:27 UTC+7

Windows 11 build 22631, Standard User, base 625eb28, codex/child-dashboard.
Read-only IPC, paired Service running and DNS routed. Local Tray web_popup.py
blob f9b3ba4 (same as cd34183) has a 30 s dismissal and lacks the screenshot
waiting text. Installed setup_ipc.py also differs from 625eb28. Core source inaccessible.
Isolated headless Edge, unique synthetic subdomain of example.org, 55 web_notice polls
at 200 ms plus IPC overhead. Recent flag at 0.73 s, absent at 4.66 s, present at 14.35 s.
No example.org choice observed. The generic flag alone does not attribute any query.
No user browsing data logged. Screenshot process and exact dismissal branch unverified.

RED 3 failures in test_browser_dns and test_web_popup. A second lookup after 2 s
discarded both responses despite disjoint valid timestamp windows. Two transient
quota samples closed the dialog. GREEN 99 passed, then added overlapping response
negative control. Expanded suite 173 passed and 1 missing OpenSSL executable.
After adding the existing lab OpenSSL directory to process PATH, OPENSSL_CONF=NUL,
174 passed, 0 skipped in 14.10 s. Command with a unique temporary basetemp:

    python -B -m pytest -q --tb=line tests/unit/test_browser_dns.py tests/unit/test_web_popup.py tests/unit/test_popup_close.py tests/unit/test_web_signal.py tests/integration/test_web_popup_flow.py tests/unit/test_dns_activity_scope.py tests/unit/test_application_popup.py tests/unit/test_cloud_update.py tests/unit/test_cloud_setup.py tests/unit/test_app_notice_delivery.py tests/unit/test_windows_resolution.py tests/unit/test_cloud_route.py tests/unit/test_report_inputs.py

Transient pause removes site/actions. Clock anomaly and lost authority still invalidate.
No change to browser ownership, IPC freshness, collection or authorization criteria.
Updated LocalSystem + interactive browser acceptance and independent review pending.

### 2026-12-21 19:30 UTC+7 · T073/T080, T074/T081 · FR/AC-027, 028

Windows Tk 8.6.15, codex/child-dashboard, base 6acaee1. Synthetic only.
Run python -m pytest -q tests/unit/test_dashboard_tabs.py tests/unit/test_browser_dns.py tests/unit/test_dns_activity_scope.py tests/unit/test_web_popup.py
RED tab widths [73,104,99] then [105,72,99]. GREEN equal across selections.
78 passed, 6 warnings (pytest temporary directory cleanup). Two DNS cases passed again after test refactoring.
After synthetic quota exhaustion REFUSED sets a recent popup signal. Matching browser evidence adds one encrypted event and one blocked domain to the report. Allowed query adds zero blocks. Popup alone does not establish identity.
tests/integration/test_report_ui.py BLOCKED (9 fixture errors, openssl executable unavailable on PATH).
Actual device incident, installed build, native acceptance and independent review remain unverified.

2026-12-21 · [Chính sách chung và riêng theo hồ sơ trẻ](family-policy.md) · T054/T062, T059–T061, T067–T069. Kiểm thử cục bộ với dữ liệu giả lập.

### 2026-12-21 19:41 UTC+7 · T050/T071/T078/T073/T080/T074/T081 · FR/AC-023, 026–028

Windows synthetic lab, codex/child-dashboard after merge 045baa4 (main b6581c9 already included,
family-policy 34f408f). Product blobs browser_dns.py 8b946536e065203e3a443ce85ef218e4dc63c01f
and windows.py d20b2ddb2ac48eb303ac1e9db8c7184c20037133.
RED delayed unique browser reply dropped on retry, configured host returned SERVFAIL via denied CNAME,
ninth query lost on overflow. GREEN 37 passed in 3.40 s with unmodified pytest fixtures.

    python -B -m pytest -q tests/unit/test_browser_dns.py tests/integration/test_windows_cloud_dns.py
    python -B -m pytest -q tests/integration/test_activity_sources.py tests/integration/test_report_ui.py tests/integration/test_family_policy.py tests/unit/test_browser_dns.py tests/unit/test_dns_activity_scope.py tests/unit/test_web_popup.py tests/integration/test_windows_cloud_dns.py tests/unit/test_dashboard_tabs.py tests/unit/test_web_signal.py tests/unit/test_windows_resolution.py tests/unit/test_cloud_route.py tests/unit/test_report_inputs.py

Expanded selection 159 passed in 24.99 s with unique temporary basetemp. On this host a temporary
pytest launcher used cryptography for disposable localhost CA/server certificates in place of
the absent OpenSSL CLI and resolved localhost to 127.0.0.1 for the IPv4 listener. TLS and pin
verification remained enabled. The new HTTPS test also passed without address substitution.
Two verified quota REFUSED queries, duplicate and ambiguous signals ignored, 2 pending after
simulated lost ACK, 0 after retry, 2 blocks on both day/week pages and paired child report.
The earlier disjoint-response test now expects the verified original and retry once each.
Only the exact configured host benefits from the validated alias chain. Direct alias denial remains.
No real browsing, installation, CI, deployment or independent/native acceptance. T086 stays open.

### T050/T062 · FR/AC-023 and FR/AC-003 · 2026-12-21 19:48 UTC+7

Windows 11 build 22631, installed Core and Tray 6acaee1, paired lab, Standard User.
Owner allowed testing the revised Tray with installed Core. No new diagnostic
installation, no Core change or IPC extension. Edge synthetic example.org subdomains.
Installed topmost windows disappeared after 0.83 s and 0.58 s. In-memory Python call
profiling on the installed UI observed _present at 59.98 s followed at 60.23 s by
product.py:108 -> web_popup.py:64 -> dismiss:231 -> popup_view.py:169.
App dialog absent, quota_exhausted, same restricted mode, ready and paired, DNS routed.
Only the scope mismatch could select that branch. Separate status polling returned
4,4,None,4,4,4,4,None,4,4 with unchanged device. No direct capture of both versions
at the profiled call. Status may lack applied_version temporarily. Previous Tray
treated an absent version as a replacement. UI now suppresses actions and clears
choices until authority returns. Actual version change still dismisses.

RED 3 cases for missing/restored/changed version, then 1 for retry deadline reset.
GREEN and regression 178 passed, 0 skipped in 8.22 s. Same command and OpenSSL
environment as 6acaee1 plus tests/unit/test_web_policy_gap.py.
With the revised Tray launched from this worktree against installed Core, interactive
Edge test, window polling at 120 ms saw a single continuous topmost Tray popup for
41.06 s. Three temporary verification layouts and recoveries, retry layout after
10.21 s. No user content, PID or raw identifiers retained. Stopped measuring at
41 s. No evidence of verified real Edge domain delivery. Native DNS attribution
still open. Owner confirmed one active trace. Isolated synthetic 3011 payload for
an isolated real Edge network process passed the in-memory parser, not native
event delivery. No independent acceptance or deployment. See prior receipt for
the limitations of actual IPC tests.

### T050/T062 T073/T080 T074/T081 · FR/AC-023, 027–028 · 2026-12-21 UTC+7

Owner requests full web domain list, newest first, alternate sort and Top 10.
Windows 11 22631, codex/web-report-recent from 043f286. No Railway deployment.
Current authorized web report scope only, no change to activity fields, TTL,
native Top 10 response, authorization, or recorded domains. In-page pagination
uses 20 rows. Sorting uses latest event time, not upload time. The full web
response size grows with distinct domains. Existing live refresh reloads the table.
RED local HTTPS browser and aggregation tests returned 11 instead of 20 visible
and 11 instead of 12 distinct rows. GREEN 16 passed. Microsoft Edge forced via
test browser selector, 3 focused tests passed (including child week at 390 and
parent day at 1280 with synthetic facebook.com and youtube.com subjects).
Regression 91 passed in 108.38 s with existing test venv and process-only
localhost IPv4 mapping, lab OpenSSL on PATH, OPENSSL_CONF=NUL, unique basetemp:

    python -B -m pytest -q tests/unit/test_browser_dns.py tests/unit/test_dns_activity_scope.py tests/integration/test_activity_sources.py tests/integration/test_report_parity.py tests/integration/test_reports.py tests/integration/test_parent_workspace.py tests/integration/test_report_ui.py tests/integration/test_family_overview.py

Prior comparison of two synthetic repeated DNS requests on 6acaee1 vs b6bf2d6:
0 vs 2 publications in both allowed and restricted states. Single query 1 on both.
Newer code retains unambiguous delayed events. Real Windows installer for 043f286,
SHA256 bc0dbc5f3a7ca7af0025475ff6ff9bc705c721b932c3dd9d8f4cb8ae5ba89c3b,
updated the lab, Service and Tray restarted. Owner confirmed device revoked or
removed. Reauthorization required before actual Edge attribution can be assessed.
Synthetic passes do not establish native attribution, T086 or independent acceptance.

## Ghép lại sau khi máy chủ từ chối phiên · 2026-12-21

T010/T021, T015/T026 · FR/AC-009, 039 · Windows, nền d33cad7. Owner duyệt ghép mới, tách dữ liệu cũ.
RED test_repair_binding chờ quá hạn khi thu hồi. GREEN chạy pytest -q với OGK_WINDOWS_LAB=1 trên tests/integration/test_windows_credentials.py tests/integration/test_repair_binding.py tests/integration/test_product_lan.py tests/integration/test_agent_credentials.py tests/unit/test_setup_ipc.py tests/unit/test_setup_wizard.py tests/unit/test_domain_update.py. 57 passed, 82.14s.
TLS loopback, vòng đời worker và pipe mô phỏng, mã sai và thiếu đồng ý không thay kho, thiết bị mới có hàng đợi riêng, mở lại đúng phiên. DPAPI và ACL thật với dữ liệu thử. Tk SetupPanel thử trạng thái chờ, giữ mã qua refresh và khóa nút trước đồng ý. Cập nhật kỳ vọng trang chủ trong test_windows_report_flow theo 5 miền mới nhất, chưa chạy lại bài foreground.
Chưa nghiệm thu SCM trực tiếp, dọn dữ liệu đã tách hoặc review độc lập. Không triển khai Server.
