# DNS Windows qua OpenGuard trong suốt thời gian Core chạy

Ngày 21/12/2026, UTC+7. T045/T050/T086, FR/AC-008, 042, 023. Nhánh
`codex/safe-lock-windows`, nền `d092d30`. Windows 11 Home build 22631.
Chủ dự án yêu cầu tách tuyến DNS khỏi kết nối máy chủ và quyết định lọc.

## Luồng xử lý

1. Core Cloud khởi động bộ phân giải cục bộ trước khi chờ ghép nối.
   DNS Windows dùng quy tắc NRPT cho miền gốc đến 127.0.0.1 và ::1, cổng 53.
2. Proxy xác định chính sách theo phiên. Nếu chưa ghép nối, mất xác nhận
   hoặc có nhiều phiên hoạt động, proxy tiếp tục phân giải các loại truy vấn
   được hỗ trợ mà không áp dụng hạn chế của trẻ hay ghi nhận hoạt động.
3. Với chính sách hợp lệ, proxy trả REFUSED tại máy cho miền bị chặn.
   Truy vấn được phép có thể dùng bộ nhớ đệm hoặc gửi đến máy chủ DNS
   của Windows bằng địa chỉ IP, tránh gọi lại chính proxy.
4. Thay đổi chính sách, ân hạn và chuyển phiên chỉ yêu cầu xóa bộ nhớ đệm.
   Tín hiệu giữ tuyến chạy độc lập với việc đọc chính sách. Đóng giao diện
   không dừng Core. Khi Core dừng, trình trợ giúp gỡ quy tắc mà nó sở hữu.

Vẫn giữ khôi phục khi proxy lỗi hoặc mất tín hiệu giữ tuyến 4,5 giây.
Tôn trọng quy tắc NRPT khác của quản trị viên. DNS riêng của ứng dụng,
kết nối đã mở và truy cập IP trực tiếp nằm ngoài phép kiểm tra.

## Kiểm thử

Ba kiểm thử ban đầu thất bại trước thay đổi về vòng đời tuyến, phạm vi
áp dụng chính sách và trạng thái DNS khi chưa ghép nối. Lần chạy đầu của
nhóm LAN thiếu thư viện máy chủ và OpenSSL. Đã dùng môi trường máy chủ
trong workspace và OpenSSL có sẵn cho chứng chỉ thử tạm thời.

```powershell
python -B -m pytest -p no:cacheprovider -q --tb=short `
  tests/unit/test_cloud_route.py tests/integration/test_windows_cloud_dns.py `
  tests/integration/test_dns_proxy.py tests/integration/test_dns_service.py `
  tests/integration/test_dns_safesearch.py tests/unit/test_cloud_setup.py `
  tests/unit/test_product_ui.py tests/unit/test_native_quota.py tests/unit/test_quota_engine.py `
  tests/integration/test_product_journey.py tests/integration/test_product_lan.py `
  tests/integration/test_windows_dns_continuity.py
```

Lần chạy gộp cuối cùng đạt 198/198 trong 104,05 giây. Kiểm tra kích thước
mã sản phẩm đã sửa đạt giới hạn 500 dòng mỗi tệp và 40 dòng mỗi hàm.

Thử nghiệm dùng socket IPv4 và IPv6 trên cổng tạm với UDP và TCP, resolver
tổng hợp và bộ ghi lệnh thay cho trình sửa NRPT. Quan sát một lệnh apply,
không có release trước khi dừng. Qua allowed, grace, restricted, safe_stop
và restricted, chỉ các lượt bị hạn chế trả REFUSED cho www.youtube.com
và không chuyển tiếp truy vấn đó. school.edu.vn luôn phân giải được.

Chưa cài Core mới, chưa kiểm thử thay đổi NRPT thực hoặc xác minh lại
sự cố lúc 21:36:12. Nghiệm thu độc lập còn mở.
