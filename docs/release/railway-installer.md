# Cài OpenGuard Kids trên máy thử Windows 11

Bản Railway Lab dùng một tệp `OpenGuard-Kids-Railway-Setup.exe`. Máy thử không cần cài Python, chạy PowerShell hay tải thêm ZIP. Phụ huynh dùng [website OpenGuard Kids](https://openguardkids.eback.vn/ui/login). Xem [hồ sơ triển khai Railway](../../ops/railway/README.md).

## Trước khi bắt đầu

- Chỉ dùng VM Windows 11 x64 được phép, có bản chụp và đường khôi phục riêng. Người lớn đóng vai, chỉ dùng dữ liệu mẫu. Theo [hướng dẫn an toàn](../lab-safety.md).
- Chuẩn bị một tài khoản Windows **Standard User** cho người thử, một tài khoản **Administrator** riêng để phụ huynh xác nhận và tài khoản phụ huynh thử nghiệm trên website.
- Bản Lab chưa ký Authenticode. Đối chiếu SHA-256 với [biên bản bàn giao](../evidence/railway-installer/README.md) nhận qua kênh tin cậy. Chỉ dùng tệp gốc trong thư mục riêng trên ổ đĩa cục bộ. Nếu Windows chặn tệp hoặc mã băm khác, dừng để kiểm tra. Không tắt bảo vệ Windows.
- Bộ cài tạo từ mã mới dùng `openguardkids.eback.vn`. EXE cũ giữ địa chỉ và chứng chỉ đã nhúng. Mã băm trong biên bản ngày 20/12 chỉ áp dụng cho bản cũ. Cần xác minh riêng gói mới trước khi cài.

## Cập nhật máy đã ghép nối

Máy đã ghép với địa chỉ Railway gốc có thể chọn **Cập nhật** để chuyển sang `openguardkids.eback.vn` khi cặp tên miền và chứng chỉ khớp [bản chuyển đổi](../../agent/service/domain_update.py). Dùng đúng tài khoản và phiên Windows đã ghép. Không cần gỡ ứng dụng. Thông tin gốc vẫn dùng để mở kho cục bộ. Kết nối mới dùng chứng chỉ đi kèm bản cập nhật. Không sửa trực tiếp `core.json`. Kiểm tra Trạng thái và lần liên lạc mới nhất của đúng thiết bị trên web sau khi cập nhật.

1. Đăng nhập tài khoản Windows đã cài. Chọn **Thoát ứng dụng** trong Trạng thái và đóng **Góc của em**. Nút X chỉ thu cửa sổ về khay.
2. Mở EXE mới. Khi phát hiện bản khác, bộ cài hiện **Cập nhật**. Xác nhận quyền cập nhật và khởi động dịch vụ, chọn **Cập nhật** rồi cho phép trong hộp thoại UAC.
3. Chờ Trạng thái mở lại. Bộ cài thay giao diện và mã chạy của Core, dùng lại dịch vụ, cấu hình, dữ liệu và ghép nối hiện có. Thiết bị đã ghép nối hợp lệ không cần mã mới. Mở lại cùng bản sẽ hiện **Mở ứng dụng**.

Nếu hủy UAC, bộ cài khôi phục tệp giao diện cũ. Nếu thay Core thất bại, bộ cài thử khôi phục chương trình cũ và khởi động lại dịch vụ nếu trước đó đang chạy. Khi Windows giữ tệp hoặc từ chối quyền, đóng các cửa sổ ứng dụng rồi mở lại bộ cài. Cập nhật vẫn cần đúng tài khoản, phiên đã liên kết và chứng chỉ máy chủ hợp lệ.

## Cài trên máy thử

1. Đăng nhập **Standard User**. Nhấp đúp EXE. Nếu tài khoản thuộc nhóm Administrators, hãy đăng nhập tài khoản tiêu chuẩn riêng.
2. Kiểm tra tên người dùng Windows và tên miền `openguardkids.eback.vn`. Bộ cài tự kiểm tra kết nối và chứng chỉ máy chủ.
3. Đọc thông báo, xác nhận đã được phép và chọn **Cài đặt ngay**. Bộ cài chuẩn bị giao diện trong hồ sơ người dùng, sau đó yêu cầu quyền quản trị cho Core.
4. Phụ huynh nhập thông tin quản trị chỉ trong [hộp thoại UAC của Windows](https://learn.microsoft.com/en-us/windows/win32/shell/launch#object-verbs). Nếu hủy UAC khi cài lần đầu, hãy chọn **Tiếp tục cài đặt** khi sẵn sàng.
5. Chờ cửa sổ **OpenGuard Kids - Trạng thái**. Chỉ tạo mã khi dịch vụ đã kết nối với giao diện và máy ở trạng thái **Chưa ghép nối**.

## Ghép thiết bị

1. Trên điện thoại hoặc trình duyệt khác, phụ huynh đăng nhập website. Chọn **Thêm hồ sơ trẻ**, nhập biệt danh mẫu và **Tạo hồ sơ** nếu chưa có hồ sơ.
2. Mở **Hồ sơ trẻ**. Dưới đúng hồ sơ, chọn **Thêm thiết bị**, nhập tên dễ phân biệt như “Laptop phòng học”, rồi chọn **Thêm thiết bị** để lưu. Máy hiện ở trạng thái **Chờ ghép nối**. Bạn có thể đóng cửa sổ và tiếp tục từ thẻ máy này sau.
3. Kiểm tra tên máy và hồ sơ, xác nhận đồng ý rồi chọn **Tạo mã ghép nối**. Tạo mã mới hoặc hủy thêm thiết bị sẽ vô hiệu hóa mã cũ của riêng máy đó.
4. Trên đúng máy thử, nhập mã 8 ký tự trong 10 phút, đánh dấu đồng ý và bấm **Ghép nối**. Ai có mã hợp lệ đều có thể dùng mã trước, nên chỉ nhập trên máy đã chọn. Không gửi mã qua chat hoặc chụp mã vào báo cáo.
5. Trang tự cập nhật sau tối đa một nhịp làm mới 15 giây khi đang mở và có mạng. Kiểm tra đúng tên thiết bị và tín hiệu gần nhất. Chỉ xem chính sách là có hiệu lực sau khi kiểm tra xác nhận của Agent và tác động thực tế theo [C01–C14](../final/README.md). Chưa nghiệm thu chặn ứng dụng hay mạng toàn máy.

Máy cũ chưa có tên sẽ hiện như **Máy Windows 01**. Chọn **Mã thiết bị** để đối chiếu khi cần rồi dùng **Đặt tên** hoặc **Đổi tên**. Không cần cài lại hay ghép lại. Việc đổi tên giữ nguyên lịch sử, hạn mức và chính sách của máy.

## Mở lại, dừng và gỡ

- Mở **Start → OpenGuard Kids** hoặc mở lại bộ cài cùng bản và chọn **Mở ứng dụng**.
- Trong **Cài đặt nâng cao**, dùng **Dừng dịch vụ** hoặc **Khởi động dịch vụ** theo quyền quản trị. Khởi động cần đúng tài khoản và phiên đã liên kết.
- Để gỡ, chọn **Thoát ứng dụng**, đóng **Góc của em**, mở bộ cài mới nhất từ tài khoản đã cài và chọn **Gỡ cài đặt** ngay trên màn hình chính. Xác nhận xóa và cấp quyền UAC. Có thể gỡ ngoại tuyến, kể cả khi màn hình đang đề xuất cập nhật.
- Bộ cài gỡ dịch vụ và quy tắc DNS của OpenGuard, xóa giao diện, lối tắt, các tệp cập nhật, khóa, dữ liệu máy và hàng đợi chưa đồng bộ. Lịch sử và hồ sơ trên máy chủ được giữ riêng. Cài lại sau khi gỡ cần ghép nối mới.
- Nếu cài đặt bị gián đoạn sau khi bắt đầu tạo thư mục Core, không tự xóa tệp hoặc sửa ACL. Kiểm tra trạng thái dịch vụ, giữ bằng chứng tối thiểu và khôi phục bản chụp thử nghiệm nếu cần.

## Kiểm tra gói mà không cài

Hai tham số chẩn đoán trả mã thoát 0 khi đạt và 2 khi không đạt. `--check` kiểm tra tài nguyên nhúng ngoại tuyến. `--check-server` kiểm tra thêm HTTPS, tên miền, SHA-256 chứng chỉ và phản hồi `/health`. Cả hai đều không gọi UAC, đăng ký dịch vụ hoặc ghép máy. Khi chứng chỉ thay đổi, cần xác minh lại và phát hành bản Lab phù hợp. Không tự học pin mới.
