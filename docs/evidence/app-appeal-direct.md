# Duyệt ứng dụng từ yêu cầu của trẻ

P4 · T054/T062 · FR-003/AC-003 · 21/12/2026, 16h50–17h02, UTC+7. Nhánh `codex/windows-stable-quota`, nền `c2bfbd051772e125a6751243e5712b1bb3d204c4`. Bản thiết kế 3a8a3f0. Commit chứa biên bản xác định bản sửa. Windows build 22631, Python trong `.worktrees/report-events/.venv`, dữ liệu tổng hợp, HTTPS/WSS loopback và SQLite tạm. Không thay đổi cấu hình máy, không chạy CI hay triển khai.

## Phạm vi

Owner yêu cầu Agent tự gửi thông tin nhận diện khi trẻ xin dùng ứng dụng, web tự xử lý và ẩn chọn ứng dụng trong yêu cầu. Server nhận mã từ thiết bị xác thực, kiểm tra quyền và phiên bản trước khi ghi quy tắc. Xem [phạm vi lưu trữ](../../PRIVACY.md). Chỉ xác minh trong phiên quản lý hiện tại. Tệp trùng tên khác mã trong bộ nhớ tạm không được tự chọn. Yêu cầu cũ chưa đủ thông tin cho ứng dụng ngoài chính sách cần đóng bằng Giữ chặn rồi gửi lại từ thông báo mới. Không tự hồi tố, không nới quyền theo tên. Trang chỉnh chính sách riêng vẫn giữ bộ chọn.

## Kiểm thử

- RED trước sửa. [Kiểm thử](../../tests/integration/test_appeal_picker.py) phát hiện nút chọn vẫn hiện, chưa có bộ nhớ tạm và thao tác duyệt ứng dụng mới trả 409. Lỗi thiết lập OpenSSL ban đầu được xử lý riêng bằng OpenSSL cục bộ với OPENSSL_CONF=NUL cho CA thử nghiệm.
- GREEN. Ba ca mới qua với cấu hình phân giải mặc định. Với cloudsetupchecks.exe giả lập, Core nhận quyết định chặn mô phỏng, gửi yêu cầu qua HTTPS và nhận biên nhận không chứa mã. Gửi lại cùng ID khác mã bị từ chối. Biểu mẫu phụ huynh trả 303, v2 có quy tắc allow đúng mã, bản ghi yêu cầu sau duyệt đã bỏ mã. Kiểm tra thêm yêu cầu giả từ tài khoản trẻ, hết hạn, đổi phiên, trùng tên và HTML.
- Lượt hồi quy ban đầu với phân giải mặc định, 30 PASS, 1 FAIL trong 487,40 giây, 6 cảnh báo dọn thư mục tạm. test_picker_rechecks_policy_after_device_response hết thời gian chờ đọc HTTPS ở luồng chọn thủ công cũ. Ca này qua trên IPv4, chưa kết luận nguyên nhân gốc.
- Regression cuối sau tách hàm trả kết quả. 134 PASS trong 20,82 giây, không bỏ qua. Chỉ trong tiến trình pytest, phân giải localhost sang 127.0.0.1 theo địa chỉ bind của tls_fixture, giữ kiểm tra HTTPS. Lệnh dùng python -m pytest -q với các tệp dưới đây và thư mục tạm riêng.

```text
tests/integration/test_appeal_picker.py
tests/integration/test_requests.py
tests/unit/test_app_appeal.py
tests/unit/test_request_ipc.py
tests/unit/test_request_retry.py
tests/unit/test_app_picker_agent.py
tests/unit/test_app_rules.py
tests/unit/test_application_popup.py
tests/unit/test_game_guard.py
tests/unit/test_owned_app_activity.py
```

SHA-256 tệp kiểm thử test_appeal_picker.py tại workspace b5899aecb62d59c0e1b47fe466c66e5aaca6c294812c7176c0e716bfde4bc901. Windows native, kiểm tra ứng dụng thật, independent review và nghiệm thu AC vẫn OPEN. Không xác nhận máy trẻ đã áp dụng chính sách.

## Yêu cầu chưa đủ thông tin trên web

21/12/2026 · T054/T062, FR/AC-003. Trên nền cd34183, Windows 11 build 22631, HTTPS cục bộ, dữ liệu tổng hợp. Khi chưa có mã xác minh và chưa có quy tắc cùng tên, web hướng dẫn đóng yêu cầu cũ rồi gửi lại từ thông báo chặn. Không tự đổi quyết định, không lộ mã và không thay đổi API hay trạng thái lưu trong DB.

RED có một ca lỗi vì trang vẫn cho duyệt, ca ứng dụng đã có quy tắc đạt. GREEN và hồi quy 51 PASS trong 46,93 giây. Chạy python -m pytest -q với tests/integration/test_{appeal_picker,requests,app_appeal_flow,named_devices,device_report_tabs,requests_browser,requests_auth_browser}.py và tests/unit/test_app_appeal.py, phân giải localhost thành IPv4 trong tiến trình kiểm thử. Chưa triển khai web, chưa nghiệm thu độc lập.
