# Cài OpenGuard Kids trên máy thử Windows 11

Bản Railway Lab dùng một tệp `OpenGuard-Kids-Railway-Setup.exe`. Máy thử không cần cài Python, chạy PowerShell hay tải thêm ZIP. Phụ huynh dùng [website OpenGuard Kids](https://openguard-server-openguard-lab.up.railway.app/ui/login). Xem [hồ sơ triển khai Railway](../../ops/railway/README.md).

## Trước khi bắt đầu

- Chỉ dùng VM Windows 11 x64 được phép, có bản chụp và đường khôi phục riêng. Người lớn đóng vai, chỉ dùng dữ liệu mẫu. Theo [hướng dẫn an toàn](../lab-safety.md).
- Chuẩn bị một tài khoản Windows **Standard User** cho người thử, một tài khoản **Administrator** riêng để phụ huynh xác nhận và tài khoản phụ huynh thử nghiệm trên website.
- Bản Lab chưa ký Authenticode. Đối chiếu SHA-256 với [biên bản bàn giao](../evidence/railway-installer/README.md) nhận qua kênh tin cậy. Chỉ dùng tệp gốc trong thư mục riêng trên ổ đĩa cục bộ. Nếu Windows chặn tệp hoặc mã băm khác, dừng để kiểm tra. Không tắt bảo vệ Windows.
- Giữ EXE này để quản lý và gỡ đúng phiên bản. Không mở bộ cài giao diện cũ hay lối tắt Local Demo.

## Cài trên máy thử

1. Đăng nhập **Standard User**. Nhấp đúp EXE. Nếu tài khoản thuộc nhóm Administrators, hãy đăng nhập tài khoản tiêu chuẩn riêng.
2. Kiểm tra tên người dùng Windows và tên miền `openguard-server-openguard-lab.up.railway.app`. Chọn **Kiểm tra máy chủ**. Máy chủ phải phản hồi và chứng chỉ phải khớp.
3. Đọc thông báo, xác nhận đã được phép và chọn **Cài đặt**. Bộ cài chuẩn bị giao diện trong hồ sơ người dùng, sau đó yêu cầu quyền quản trị cho Core.
4. Phụ huynh nhập thông tin quản trị chỉ trong [hộp thoại UAC của Windows](https://learn.microsoft.com/en-us/windows/win32/shell/launch#object-verbs). Kiểm tra đúng tài khoản đích trong hộp thoại tiếp theo rồi xác nhận cài và khởi động Core. Hủy UAC sẽ để lại phần giao diện có thể kiểm tra lại bằng **Tiếp tục cài**.
5. Chờ cửa sổ **OpenGuard Kids - Trạng thái**. Chỉ tạo mã khi dịch vụ đã kết nối với giao diện và máy ở trạng thái **Chưa ghép nối**.

## Ghép thiết bị

1. Trên điện thoại hoặc trình duyệt khác, phụ huynh đăng nhập website. Chọn **Thêm hồ sơ trẻ**, nhập biệt danh mẫu và **Tạo hồ sơ** nếu chưa có hồ sơ.
2. Dưới đúng hồ sơ, chọn **Tạo mã ghép nối**, xác nhận sự đồng ý rồi chọn **Tạo mã dùng một lần**.
3. Trên máy thử, nhập mã 8 ký tự trong 10 phút, đánh dấu đồng ý và bấm **Ghép nối**. Không gửi mã qua chat hoặc chụp mã vào báo cáo.
4. Chọn **Cập nhật trạng thái** trên website. Kiểm tra đúng thiết bị và heartbeat. Chỉ xem chính sách là có hiệu lực sau khi kiểm tra xác nhận của Agent và tác động thực tế theo [C01–C14](../final/README.md). Chưa nghiệm thu chặn ứng dụng hay mạng toàn máy.

## Mở lại, dừng và gỡ

- Mở **Start → OpenGuard Kids (Railway Lab)** hoặc mở lại EXE và chọn **Mở lại**. Khi cửa sổ đã chạy, dùng cửa sổ hiện có.
- Core dùng chế độ khởi động thủ công của Lab. Nếu dịch vụ đã dừng, chỉ khi được phép mới chọn **Khởi động Core** và xác nhận UAC. Chỉ khởi động với đúng tài khoản và phiên đã liên kết. Nếu số phiên Windows thay đổi sau đăng xuất hay khởi động lại, bộ cài từ chối khởi động thay vì tự chuyển quyền sang phiên mới.
- Dùng **Dừng Core** nếu quản trị viên cần dừng dịch vụ. Dừng và gỡ không cần kết nối Railway.
- Khi gỡ, phụ huynh thu hồi đúng thiết bị trên website nếu có thể. Đóng Trạng thái và Góc của em. Mở đúng EXE từ tài khoản đã cài, chọn **Gỡ cài đặt**, xác nhận rồi làm theo UAC.
- Sau khi xác minh mất đăng ký dịch vụ, bộ cài lưu nguyên thư mục Core được bảo vệ dưới `Program Files\OpenGuardKidsCloudLab-Removed-…`. Thư mục này có thể chứa dữ liệu và khóa cũ. Gỡ cài đặt không xóa lịch sử trên máy chủ, không xác nhận yêu cầu xóa và không tái sử dụng danh tính đó khi cài mới. Quản trị viên xử lý dữ liệu còn lại theo [quy định riêng tư](../../PRIVACY.md) và quy trình khôi phục VM.
- Nếu cài đặt bị gián đoạn sau khi bắt đầu tạo thư mục Core, không tự xóa tệp hoặc sửa ACL. Kiểm tra trạng thái dịch vụ, giữ bằng chứng tối thiểu và khôi phục bản chụp thử nghiệm nếu cần.

## Kiểm tra gói mà không cài

Hai tham số chẩn đoán trả mã thoát 0 khi đạt và 2 khi không đạt. `--check` kiểm tra tài nguyên nhúng ngoại tuyến. `--check-server` kiểm tra thêm HTTPS, tên miền, SHA-256 chứng chỉ và phản hồi `/health`. Cả hai đều không gọi UAC, đăng ký dịch vụ hoặc ghép máy. Khi chứng chỉ thay đổi, cần xác minh lại và phát hành bản Lab phù hợp. Không tự học pin mới.
