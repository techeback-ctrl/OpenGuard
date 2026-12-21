# Windows Agent · Ngoại lệ khi hết giờ

Windows 11 x64, build 22631, 21/12/2026. Nhánh `codex/windows-quota-exceptions` từ `origin/main` tại `3e08e7235abbf9ccba1f56f36ffcefc45aaffd22`.

## T045/T050 · FR/AC-023 · DNS Windows

Chủ dự án yêu cầu miễn trừ github.com theo cùng nguyên tắc với ChatGPT. Bao gồm miền gốc và tên miền con, giữ ưu tiên chặn riêng của phụ huynh. Không mở github.io hoặc tên miền có chuỗi tương tự. Chỉ chấp nhận bí danh trong chuỗi DNS đã kiểm tra.

`pytest -q tests/integration/test_windows_cloud_dns.py` lúc 13:32 UTC+7 với dữ liệu giả lập và DNS upstream cục bộ. Trước thay đổi, github.com nhận REFUSED, 1 lỗi và 10 đạt. Sau thay đổi, 11 đạt. Không thay DNS hệ điều hành, không kích hoạt Agent. Nghiệm thu thật và đánh giá độc lập còn mở.

## T044/T049, T054/T062, T086 · FR/AC-021, 022, 003 · Ứng dụng Windows

Ngày 21/12/2026, 13:32–13:42 UTC+7. Theo yêu cầu của chủ dự án, bỏ danh sách 33 tệp cố định. Sau ân hạn, Core chỉ miễn hạn mức ngày cho ứng dụng có quy tắc cho phép khớp tên và SHA-256. Khóa thủ công và lịch vẫn có hiệu lực. Giữ quyền truy cập khẩn cấp, công cụ quản trị, trợ năng, trình duyệt và kênh OpenGuard. Không đọc tiêu đề và nội dung cửa sổ. [Quyết định](../decisions.md) và [dữ liệu](../../PRIVACY.md#chọn-ứng-dụng-trên-thiết-bị-windows).

| Lớp | Phép thử và quan sát |
|---|---|
| RED | Trước khi sửa, 13 ca thất bại trong nhóm chính sách, cửa sổ và popup. Core cho phép Solitaire không có quy tắc, lớp giao diện thu nhỏ Notepad kể cả khi được phép. Bổ sung các ca tệp lớn, cửa sổ chủ ẩn và tên hiển thị của game sau khi tái hiện lỗi. |
| GREEN | 107 đạt bằng pytest trên test_quota_windows, test_app_appeal, test_parent_windows, test_app_rules, test_status_layout, test_application_popup, test_game_guard, test_app_picker_agent, test_application_picker và test_windows_cloud_dns. [Tình huống mô phỏng](../../tests/unit/test_quota_windows.py) có khung UWP, ứng dụng nằm phía sau, đổi phiên, thay tệp và mở lại ngay. |
| Hồi quy | pytest -q -ra trên 74 tệp liên quan ứng dụng, quyền, chính sách, DNS, giao diện và bộ cài. 959 đạt, 3 bỏ qua theo điều kiện khóa tệp của Windows trong test_setup_sharing.py, 207,30 giây. Nhóm 107 ca ở trên được chạy lại sau tinh chỉnh cuối. |
| Windows x64 | [quota_window_smoke.py](../../tests/lab/quota_window_smoke.py) với trình biên dịch .NET Framework x64 và Python 3.13.18. Hai tiến trình mẫu độc lập, kiểm tra cửa sổ, PID, SID, phiên, thu nhỏ, mở lại, cho phép rồi chặn riêng đều đạt. Mô phỏng cửa sổ đang được chọn, danh sách HWND và đường truyền IPC, chỉ gửi thông điệp Windows cho ứng dụng mẫu do bài thử tạo. |
| Microsoft Store | Đối chiếu cục bộ ở chế độ đọc. Agent tìm và tính được SHA-256 của Solitaire & Casual Games, Simple Solitaire và Notepad. Không chạy game hoặc áp dụng hạn chế lên ứng dụng của người dùng. |

Chưa nghiệm thu E2E trên máy ghép nối. Windows Agent yêu cầu thu nhỏ cửa sổ, chương trình có thể tiếp tục chạy nền. Không áp dụng với phiên khác, cửa sổ quản trị, hệ thống hoặc không xác minh được. Giới hạn xác minh tệp cục bộ 512 MiB và 100 mục trong bộ chọn được giữ nguyên. Cửa sổ dùng chung host không xác định được duy nhất tiến trình ứng dụng bị bỏ qua. Cần thử trên VM được phép với Store thật, bật ngoại lệ, đổi chính sách, mở lại và hoàn nguyên. AC-022, đánh giá độc lập và các điều kiện phát hành vẫn mở. Không chạy CI hoặc triển khai máy chủ.
