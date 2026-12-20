# Chọn ứng dụng Windows theo tên

Ngày 20/12/2026, nhánh `codex/windows-application-picker`, nền `90bd487`. Phạm vi T044/T049, T061/T069 và T086, FR/AC-021 và FR/AC-043. Dashboard lấy danh sách khi phụ huynh bấm nút, hiển thị tên từ menu Start của tài khoản đang được quản lý và đưa ứng dụng được chọn vào bản nháp chính sách. Kiểm tra xuất bản qua luồng đang dùng. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#chọn-ứng-dụng-theo-tên-trong-dashboard). [Kiểm kê dữ liệu](../../../PRIVACY.md#chọn-ứng-dụng-trên-thiết-bị-windows).

## Kết quả

| Lớp | Kết quả |
| --- | --- |
| RED | Ba ca luồng web báo thiếu điểm vào và điều khiển chọn ứng dụng. Ca Agent trước chính sách đầu tiên báo thiếu xác nhận phiên hiển thị. |
| Server và Chromium | 43 ca đạt. Dùng Chromium thực trên macOS, hồ sơ thử nghiệm, viewport điện thoại và HTTPS loopback. Chọn tên tiếng Việt, xác minh tệp mẫu qua kết nối ghim chứng chỉ và IPC mô phỏng, kiểm tra bản nháp và chính sách đã xuất bản. Kiểm tra từ chối CSRF sai, phụ huynh khác, thiết bị khác và phiên bị thu hồi trong lúc chờ. |
| Agent và tích hợp | 169 ca đạt. Dùng dữ liệu tổng hợp và Win32/SCM mô phỏng. Kiểm tra menu riêng và menu dùng chung, bỏ lối tắt ngoài phạm vi, từ chối phiên sai, mất phạm vi khi đang chờ và lựa chọn hết hạn. Các ca SCM chạy lại với bốn ống đúng tên và yêu cầu Standard User trên từng ống. |
| Server và dữ liệu | 92 ca đạt trong lượt hồi quy HTTPS, policy, heartbeat, thu hồi và kiểm kê. 22 ca trình duyệt bỏ qua ở lượt này vì chưa cấu hình đường dẫn Chromium, sau đó có lượt Chromium riêng. |
| Kiểm tra lần cuối | 10 ca đạt, 1 ca Windows Shell bỏ qua. Kiểm tra cú pháp JavaScript, `git diff --check` và giới hạn 500/40 cho tệp Python thay đổi đều đạt. |
| Windows Client | Ca tạo lối tắt `.lnk` tổng hợp bằng Windows Shell được bỏ qua trên macOS. Còn kiểm tra trên Windows 10/11 x64, tài khoản Standard User đã được phép, Named Pipe và hai tiến trình Core/Trạng thái thực. |

Ca chính nằm trong [test_application_picker.py](../../../tests/integration/test_application_picker.py) và [test_app_picker_agent.py](../../../tests/unit/test_app_picker_agent.py). Lệnh chạy dùng `python -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no`. Nhật ký và hồ sơ thử nghiệm nằm trong `codex-work/tmp/ogk-app-picker.UHEUY9` trên máy thực hiện.

## Phạm vi hiển thị

Dashboard liệt kê tối đa 100 ứng dụng desktop từ các lối tắt cục bộ trong menu Start. Danh sách có thể thiếu ứng dụng Store và ứng dụng cài riêng không có lối tắt phù hợp. Cách hiển thị tên thân thiện áp dụng khi chọn ứng dụng và trong phiên chỉnh sửa hiện tại. Kiểm tra tác động của quy tắc trên Windows, phê duyệt độc lập và triển khai Railway còn mở.

## Giao diện phụ huynh chọn ứng dụng theo tên

Ngày 20/12/2026, nền `76bb406` trên nhánh `codex/profile-create-dialog`, T049/T069 và FR/AC-021, 043. Nút lấy danh sách nằm trước các quy tắc đã lưu. Phụ huynh chọn tên từ Agent, đổi hành động hoặc xóa quy tắc. Giao diện lấy nhãn từ menu Start trong phiên chỉnh sửa. Quy tắc đã lưu dùng tên rút gọn nếu chưa có nhãn do Agent trả trong phiên. Tên tệp và mã băm nằm trong dữ liệu nội bộ của quy tắc để tiếp tục dùng đường xuất bản hiện hành. [Giao diện](../../../server/templates/policy_editor.html) · [Kiểm thử](../../../tests/integration/test_application_picker.py).

- RED ghi nhận 3 lỗi vì trang vẫn có nút và trường nhập kỹ thuật. Hồi quy đạt 26 ca trên HTTPS loopback và Chromium cục bộ. Ca trình duyệt chọn ứng dụng bằng tên tiếng Việt rồi xuất bản, đổi hành động và xóa một quy tắc cũ có cùng mã nhận diện với quy tắc khác. Kết quả đối chiếu giữ đúng mã nhận diện và quy tắc tên miền của bản đã lưu.
- Kiểm tra cú pháp JavaScript, `git diff --check` và giới hạn 500/40 cho tệp Python thay đổi đều đạt. Nhật ký nằm trong `codex-work/tmp/ogk-app-rules-ui.io6elR`.
