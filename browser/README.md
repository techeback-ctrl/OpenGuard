# Trang hết giờ của OpenGuard Kids trên Microsoft Edge

Đây là tiện ích Manifest V3 cho bản Windows Cloud Lab có DNS Windows đang đi qua OpenGuard. Thành phần này cài riêng theo từng tài khoản Windows. Khi chưa có tiện ích hoặc cầu nối, DNS vẫn xử lý như trước và Edge giữ trang lỗi mặc định. Cài lại riêng tiện ích không cập nhật được Windows Agent cũ.

## Cách thử trên máy lab đã được cho phép

1. Cập nhật cả Core và giao diện OpenGuard Kids từ cùng phiên bản chứa thay đổi này theo quy trình lab hiện có. Dùng tài khoản Standard User đã ghép nối. Kiểm tra trong Trạng thái rằng dịch vụ đang chạy và DNS Windows đã đi qua OpenGuard.
2. Từ thư mục gốc của mã nguồn, dùng PowerShell của chính tài khoản đó chạy `./tools/edge_bridge/Register-OpenGuardEdge.ps1`. Script biên dịch bằng .NET Framework x64, ghi hai tệp vào `%LOCALAPPDATA%\OpenGuardKidsEdge` và đăng ký host `com.openguard.kids` trong HKCU của Edge. Script dừng nếu đã có tệp hay khóa đăng ký trùng. Tham số `-BuildOnly` chỉ biên dịch ra thư mục tạm.
3. Mở `edge://extensions` trong hồ sơ thử nghiệm. Nếu chính sách máy cho phép, bật Chế độ nhà phát triển, chọn Tải tiện ích đã giải nén và chọn thư mục [edge](edge/). Giữ nguyên thư mục đó. Kiểm tra ID `cmamjkpkhhicikcmjfkbnmodlplgfnce` trùng với cấu hình của host. Không bật trong InPrivate.
4. Dùng dữ liệu giả. Trong giờ, trong thời gian ân hạn và khi truy cập ngoại lệ hợp lệ, trang hết giờ không được hiển thị. Khi hết hạn mức và hết ân hạn, mở một tên miền thử nghiệm ngoài ngoại lệ trong tab đang hoạt động. Khi Windows từ chối phân giải vì hết giờ, Edge có thể hiện lỗi gốc thoáng qua trước khi hiện trang OpenGuard Kids.
5. Bấm **Xin thêm 15 phút**. Xác minh bố mẹ thấy một yêu cầu, thời gian chưa tăng cho đến khi được duyệt và Agent áp dụng. **Đã hiểu** đóng thẻ thông báo. Sau khi được duyệt, mở lại trang cần dùng. Trang thông báo không lưu địa chỉ để tự mở lại.

Để gỡ, xóa tiện ích trong hồ sơ Edge và chạy `./tools/edge_bridge/Register-OpenGuardEdge.ps1 -Remove` bằng cùng tài khoản trước khi gỡ Agent. Nếu sửa cấu hình hoặc có tệp khác trong thư mục, kiểm tra thủ công phần còn lại. Không cần thay DNS, cài chứng chỉ hoặc tắt kiểm tra HTTPS để hiển thị trang này.

## Phạm vi và giới hạn

- [worker.js](edge/worker.js) chỉ xét lỗi phân giải tên của khung chính HTTP hoặc HTTPS trong tab đang hoạt động. Tiện ích bỏ qua phản hồi cũ khi có điều hướng mới, tab đóng hoặc quá thời gian. Không chèn mã vào website, không yêu cầu quyền đọc nội dung trang, không đọc trường URL của sự kiện và không chuyển địa chỉ hoặc tiêu đề sang Agent.
- [web_signal.py](../agent/dns/web_signal.py) chỉ giữ trong RAM phiên bản chính sách và mốc thời gian đơn điệu của lần từ chối vì hết giờ. Tín hiệu chỉ có hiệu lực trong 3 giây. Core kiểm tra lại phiên Windows, trạng thái DNS, hạn mức và phiên bản chính sách. Lượt chặn khác hoặc lỗi DNS thượng nguồn xóa tín hiệu. Không ghi thêm sự kiện hoạt động.
- Đối chiếu theo thời điểm không xác định chắc chắn truy vấn nào thuộc tab nào. Nhiều truy vấn đồng thời có thể khiến trang hiện nhầm hoặc không hiện. DNS cache, DNS riêng, kết nối đã mở, trình duyệt khác và lỗi ngoài hai mã được hỗ trợ có thể không kích hoạt trang. Các hạn chế hiện có không phụ thuộc vào tiện ích.
- [web_host.py](../agent/tray/web_host.py) chỉ nhận hai thao tác cố định. Khi bấm xin giờ, Agent kiểm tra lại hạn mức và dùng kênh yêu cầu sẵn có. Không có lệnh mở khóa. Đồng hồ và thao tác xin giờ dùng chung với giao diện Windows. [Popup ứng dụng](../agent/tray/app_popup.py) và trang Edge không gọi nhau.

## Kiểm thử tách biệt

- `python -m pytest -q tests/unit/test_edge_notice.py tests/unit/test_application_popup.py` kiểm tra quyết định DNS, cấu trúc thông điệp, đúng phiên và xử lý yêu cầu với dữ liệu giả.
- `node --test tests/unit/edge_notice.test.cjs` kiểm tra lọc sự kiện và quyền tiện ích.
- `node --test tests/integration/edge_notice_smoke.cjs` cần Playwright và Edge. Có thể đặt biến `EDGE_EXE` nếu Edge ở đường dẫn khác. Phép thử dùng hồ sơ tạm, lỗi phân giải tên cục bộ và phản hồi Native Messaging mô phỏng.

Tham khảo hướng dẫn [Native Messaging của Microsoft Edge](https://learn.microsoft.com/en-us/microsoft-edge/extensions/developer-guide/native-messaging) và [sự kiện webNavigation của Chromium](https://developer.chrome.com/docs/extensions/reference/api/webNavigation).
