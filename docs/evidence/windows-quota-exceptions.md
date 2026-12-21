# Windows Agent · Ngoại lệ khi hết giờ

Windows 11 x64, build 22631, 21/12/2026. Nhánh `codex/windows-quota-exceptions` từ `origin/main` tại `3e08e7235abbf9ccba1f56f36ffcefc45aaffd22`.

## T045/T050 · FR/AC-023 · DNS Windows

Chủ dự án yêu cầu miễn trừ github.com theo cùng nguyên tắc với ChatGPT. Bao gồm miền gốc và tên miền con, giữ ưu tiên chặn riêng của phụ huynh. Không mở github.io hoặc tên miền có chuỗi tương tự. Chỉ chấp nhận bí danh trong chuỗi DNS đã kiểm tra.

`pytest -q tests/integration/test_windows_cloud_dns.py` lúc 13:32 UTC+7 với dữ liệu giả lập và DNS upstream cục bộ. Trước thay đổi, github.com nhận REFUSED, 1 lỗi và 10 đạt. Sau thay đổi, 11 đạt. Không thay DNS hệ điều hành, không kích hoạt Agent. Nghiệm thu thật và đánh giá độc lập còn mở.
