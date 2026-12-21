# T054/T062, T059–T061, T067–T069 · Chính sách gia đình

Ngày 21/12/2026 (UTC+7), Windows 11 build 22631, nhánh codex/family-policy từ b6581c9390d9b871db458167a562a697b15e39db. Dùng SQLite tạm, HTTPS loopback và Chromium với hồ sơ thử nghiệm. Không dùng dữ liệu thật.

## Phạm vi

- FR-043/AC-043 và FR-003/AC-003. Trang gia đình và hồ sơ trẻ dùng chung trình sửa. Khi xuất bản lần đầu, chọn bản mới nhất theo thứ tự ghi chính sách trong SQLite của các máy còn đủ điều kiện. Mở trang chỉ để xem không thay đổi dữ liệu. Máy mới nhận chính sách khi ghép nối sau khi có thiết lập chung hoặc riêng.
- FR-032/AC-032 và FR-033/AC-033. Tổng hợp trước khi ký riêng cho từng máy. Giữ phần riêng theo từng trường hạn mức, từng ô lịch, mã SHA-256 ứng dụng và tên miền. Hai tên miền khác nhau vẫn dùng thứ tự so khớp DNS hiện có, kể cả khi một tên miền là miền con của tên miền kia. Không thay đổi bộ đếm thời gian.
- Quy tắc Windows dùng chung nguồn với dashboard. Chặn tên miền mặc định bằng ngoại lệ và xóa ngoại lệ để khôi phục. Các nhóm dữ liệu mẫu và NT6 chỉ xem. Không đặt số phút mặc định thay phụ huynh.

## Kiểm thử

RED hai kiểm thử HTTPS đầu tiên trả 404. GREEN cả hai đạt sau khi thêm tuyến. [Tám trường hợp mới](../../tests/integration/test_family_policy.py) bao gồm phân quyền, CSRF, lưu mã hóa, ghép máy mới, chuyển dữ liệu nhiều máy, kế thừa và khôi phục, duyệt yêu cầu, trình duyệt di động, xung đột sửa, rollback và loại máy hết hạn.

Chạy pytest -q --tb=short -ra với OPENSSL_CONF=NUL, localhost IPv4 trong tiến trình test, basetemp riêng và các tệp sau.

```
tests/integration/test_family_policy.py
tests/integration/test_dashboard_editor.py
tests/integration/test_dashboard_policy.py
tests/integration/test_dashboard_browser.py
tests/integration/test_application_picker.py
tests/integration/test_parent_workspace.py
tests/integration/test_profile_list.py
tests/integration/test_family_overview.py
tests/integration/test_policy_push.py
tests/integration/test_requests.py
tests/integration/test_enrollment.py
tests/integration/test_propagation.py
tests/contract/test_policy_integrity.py
tests/contract/test_field_migration.py
tests/unit/test_windows_resolution.py
```

Lượt đầu 139 đạt trên 140. Windows báo PermissionError khi đọc DevToolsActivePort trong lúc Chromium khởi động. Cho phép thử đọc lại trong thời hạn 40 giây ban đầu. Chạy lại nhóm family_policy, dashboard_browser, application_picker và dashboard_editor đạt 19/19.

Hồi quy toàn bộ danh sách trên sau khi sửa bộ kiểm thử đạt 140/140 trong 200,26 giây, không bỏ qua bài nào.

Chưa chạy nghiệm thu Agent trên máy trẻ, đo độ trễ thực địa, CI hoặc Railway. Chưa duyệt độc lập, không đóng gate.
