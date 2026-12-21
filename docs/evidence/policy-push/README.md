# P4 · Đồng bộ chính sách có xác nhận

T059/T067, FR-032/AC-032. Kiểm tra hồi quy heartbeat T055/T063, lệnh T056/T064 và lịch sử T077/T084. Ngày 21/12/2026, nhánh `codex/safe-lock-windows`. Hai đầu lịch sử 191e896 và e49ce97 có cùng cây fa154f76bbe8749f6649ad32a6b37adcae453518. Commit 955e5b5 giữ cả hai lịch sử trước thay đổi.

## Luồng được kiểm tra

- Sau commit SQLite, Server báo đúng phiên bản qua WSS riêng. Phiên mới và phiên nối lại đều đọc phiên bản hiện hành. Heartbeat 60 giây vẫn làm việc khi push hỏng.
- Agent kiểm tra phạm vi, tải qua HTTPS có pin, xác minh chữ ký, thời gian, phiên Windows và trạng thái quota. ACK thành công cần bản đã áp dụng. Server đối chiếu quyền và phiên bản trước khi commit rồi trả biên nhận. Phản hồi trùng giữ mốc thành công đầu tiên.
- Web nhận trạng thái từ API có kiểm tra quyền. Nếu WSS bị chặn, Agent vẫn có thể dùng chính sách qua heartbeat nhưng web cần ACK khi WSS kết nối lại. Trạng thái ngoại tuyến theo cửa sổ hiện diện hiện hành của Server.
- Thông báo xuất hiện khi Trạng thái quan sát phiên bản hợp lệ lần đầu trong phiên hoặc thấy phiên bản cao hơn. Trẻ chỉ đóng thông báo bằng “Đã biết” hoặc thao tác đóng cửa sổ tương đương. Lịch sử dùng nhật ký thay đổi hiện có. Xem [hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md) và [inventory](../../../PRIVACY.md).

## Môi trường và cách chạy

Windows 11 build 22631, Python 3.13.18, pytest 9.2.0, websockets 17.4, Edge 159.0.4402.72 chạy ẩn. Dữ liệu tổng hợp, chứng chỉ tạm và SQLite riêng. Chỉ loopback, mô phỏng LAN, thời gian, phiên sử dụng và quan sát hoạt động. Không gọi Windows Service thật hoặc chặn ứng dụng thật.

Danh sách 42 tệp tại [tests.txt](tests.txt). Với môi trường kiểm thử của dự án có pywin32, OpenSSL, pytest, thư viện Server và trình duyệt Chromium, chạy từ thư mục gốc.

```powershell
$cases = Get-Content docs/evidence/policy-push/tests.txt
python -B -m pytest -p no:cacheprovider -q -rs --tb=short @cases
node --check server/static/policy_editor.js
node --check server/static/policy_delivery.js
git diff --check
```

Lần chạy này dùng pytest.main với các đối số trên, tắt nạp plugin tự động, ưu tiên tools của workspace, nạp DLL pywin32 và chỉ định OpenSSL trong tiến trình. Bộ chạy chọn Edge qua report_browser.find_browser và ánh xạ localhost về IPv4 loopback trong tiến trình để khớp listener. Xác minh TLS và pin của Agent giữ nguyên. Không lưu token, chứng chỉ hay thông tin riêng của máy.

## Kết quả từng bước

**Lượt cuối lúc 11:21 UTC+7 đạt 438/438 trong 159,75 giây, không bỏ qua ca nào.** Phạm vi gồm 42 tệp kiểm thử liên quan. Node kiểm tra cú pháp hai tệp JavaScript và Git kiểm tra khoảng trắng đều đạt. Kiểm tra AST trên 21 tệp Python thay đổi đạt giới hạn 500 dòng/tệp và 40 dòng/hàm.

- RED trước triển khai. GET trạng thái trả 404. Sau khi thêm route, test chỉ cấp một mẫu rồi để hết hạn khi đang kết nối đã trả pending đúng nguyên tắc. Đã dùng luồng mẫu liên tục tương tự Agent và giữ test mất phiên riêng.
- Test nối lại phát hiện trạng thái tạm dừng còn tồn tại sau khi xác minh lại. Đã tính lại qua bộ lấy mẫu trước khi cho phép nhận lệnh. Fixture giao diện được cập nhật để kiểm tra cả khả năng gửi yêu cầu đã có từ phiên bản ứng dụng trước.
- Hai lượt gộp đầu đạt 434/435 và 430/435. Các ca lỗi chờ mở WSS hoặc chờ ngắt kết nối giả lập. Với 200 kết nối tuần tự tới endpoint TLS tối giản, 197 tới được route và 3 quá hạn bắt tay. Sau khi luồng đọc chờ ghi xong yêu cầu nâng cấp, 200/200 tới được route. Thêm ba ca kiểm tra thứ tự đọc khi gửi, lỗi ghi và đóng sớm. Không đổi timeout, CA hoặc pin.
- Đo mẫu từ lúc bắt đầu ghi xuất bản tới khi Server nhận ACK cho lần đầu và lần cập nhật liên tiếp, lần lượt 141 ms và 174 ms. Mẫu cục bộ, chưa bao gồm thời gian trình duyệt cập nhật. Không suy ra cam kết độ trễ mạng thật.
- Tk 8.6 cửa sổ ẩn đạt kiểm tra một nút duy nhất, đóng, trùng phiên bản và thay đổi quyền. Edge 390 và 1080 px với API mô phỏng đạt chuyển trạng thái lỗi, ngoại tuyến, thành công và giữ bản nháp. Bài kiểm thử browser riêng chạy trang thật với HTTPS/WSS loopback.
- Chưa chạy trên máy trẻ đã cài đặt, mạng Internet thật hoặc Railway. Chưa nghiệm thu độc lập, không đóng gate native, NT6, PQG hay task. Không chạy CI, cài đặt, phát hành hoặc deploy.
