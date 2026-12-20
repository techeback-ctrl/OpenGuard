# T086 · Câu chữ trên web và Windows

Ngày 20/12/2026, 12:52–13:14 UTC+7. Nhánh codex/railway-windows-installer, nền local 0425d2a và GitHub 5c788c5 cùng tree 8750864. FR/AC-008, 009, 038, 042 và các màn hình hiện có của US1–US5. Giữ nguyên mapping, chính sách, xác nhận và điều kiện vận hành. Không nghiệm thu AC.

Rà 11 mẫu HTML, 6 tệp JavaScript, nội dung sinh từ Python, 17 tệp trong agent/tray và cửa sổ cài đặt. Tên kỹ thuật của máy chủ, thư mục, dịch vụ và gói không thay đổi. Bản cài mới dùng OpenGuard Kids.lnk, bản cũ giữ tên cũ để đối chiếu khi gỡ.

Chrome trên Windows, dữ liệu và tài khoản tổng hợp trên HTTPS loopback, hồ sơ trình duyệt tạm. Ảnh chụp 1160 × 820, kiểm tra không tràn ngang tại [thiết bị](dashboard.png), [chính sách](policy.png) và [điều khiển](commands.png). Không dùng Windows Service, thay đổi giới hạn thật, kích hoạt CI hoặc triển khai.

## Kiểm tra và giới hạn

- RED trong tests/unit/test_ui_wording.py, 3 lỗi nội dung và 1 đạt, sau đó phát hiện thêm nhãn ở request_pages.py. GREEN 4/4. Kiểm tra tĩnh không chứng minh đã mở mọi hộp thoại.
- RED tại test_owned_device_dashboard và test_mobile_remote_control_receipt với câu trạng thái cũ và nút radio chiếm cả hàng. Hai tệp test_dashboard.py và test_dashboard_browser.py chạy lại đạt 7/7. node --check đạt trên 6 tệp JS.
- C# .NET Framework 4 x64 với csc /codepage:65001, BuildInfo tổng hợp, /warnaserror+ cho thư viện ngoại tuyến và CLOUD_SETUP. Biên dịch đạt. SetupPreview đạt 3/3. MenuLinkChecks.cs biên dịch riêng với MenuLink.cs, RED mã 2, GREEN mã 0 cho thư mục trống, tên mới và tên cũ. Dùng tệp tạm, không tạo lối tắt thật.
- Python 3.13.18 và pytest 9.2.0 trong thư mục tạm. Khắc phục xung đột module tools bằng namespace của repo, thiếu openssl bằng OpenSSL 3.5.10 tạm, cấu hình PATH và OPENSSL_CONF trong tiến trình. Dừng một lượt chạy chậm, chạy lại với localhost trỏ IPv4 trong tiến trình và find_browser dùng Chrome đã cài. Không sửa cấu hình máy. Lệnh pytest sau khi chuẩn bị môi trường nằm dưới đây.
- Lượt tổng 111 đạt, 7 lỗi. Năm lỗi thiếu win32file và một lỗi nhãn OGK đã được xử lý bằng pywin32 312 theo hash lock trong thư mục tạm, thêm đường dẫn DLL trong tiến trình và kiểm tra tên OpenGuard Kids đầy đủ. Chạy lại test_server_check_ui.py và test_report_ui.py đạt 21/21. Kết quả gộp theo từng ca 117 đạt, 1 lỗi.
- FAIL test_ownership.py dòng 152, test_profile_and_audit_commit_together cố đổi vai trò thành admin. SQLite báo application account role is immutable. Chạy riêng trên git archive 0425d2a tái hiện cùng lỗi. Không thay đổi quyền hoặc bỏ kiểm tra. Chưa đóng gói EXE, chưa chạy UAC, SCM, kiểm thử toàn bộ Windows native hay duyệt độc lập.

```text
python -m pytest -q -p no:cacheprovider tests/unit/test_ui_wording.py tests/unit/test_product_ui.py tests/unit/test_setup_server.py tests/integration/test_server_check_ui.py tests/integration/test_dashboard.py tests/integration/test_dashboard_commands.py tests/integration/test_dashboard_editor.py tests/integration/test_dashboard_policy.py tests/integration/test_dashboard_session.py tests/integration/test_child_web_session.py tests/integration/test_report_ui.py tests/integration/test_requests.py tests/integration/test_dashboard_browser.py tests/integration/test_requests_browser.py tests/integration/test_report_browser.py tests/integration/test_child_web_browser.py tests/unit/test_startup_notice.py tests/integration/test_audit_browser.py tests/integration/test_parent_auth_browser.py tests/integration/test_requests_auth_browser.py tests/integration/test_ownership.py tests/integration/test_two_roles.py --tb=short --show-capture=no
```
