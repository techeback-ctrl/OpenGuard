# Phạm vi OpenGuard: hai vai trò ứng dụng

**Quyết định chủ dự án, 19/12/2026:** chỉ có Phụ huynh và Trẻ; điều chỉnh FR-041
của bản triển khai. Không đổi yêu cầu gốc được trích xuất. Đề bài gốc yêu cầu ba
vai trò, do đó bản này không được đánh đạt FR-041 gốc nếu chưa được giảng viên
chấp thuận điều chỉnh.

| Thao tác | Phụ huynh | Trẻ |
|---|---|---|
| Ghép thiết bị và ghi nhận đồng ý | Tạo mã đúng hồ sơ | Xác nhận trên máy trẻ |
| Quota, lịch, luật, lệnh, duyệt yêu cầu | Trong phạm vi gia đình | Không |
| Báo cáo và nhật ký | Chỉ trẻ thuộc quyền mình | Chỉ dữ liệu của chính mình |
| Xin thêm giờ / báo chặn nhầm | Nhận và phản hồi đúng scope | Gửi và xem phản hồi |
| Xóa dữ liệu hoạt động | Đúng scope và có xác nhận | Không |
| Danh mục NT6 | Chỉ xem | Được bảo vệ; không quản lý |

## Ranh giới triển khai

Child-view tiếp tục dùng phiên trẻ có phạm vi riêng; không thêm tài khoản đăng
nhập mới trong bảng phụ huynh. Không còn UI/API/credential operator NT6. Xuất
bản danh mục rà soát bằng [quy trình triển khai riêng](../evidence/nt6-a04/README.md),
không chuyển quyền này cho Phụ huynh. Vai trò của hệ điều hành như Windows
Administrator/SYSTEM và các danh tính kỹ thuật Agent/Server không phải vai trò
người dùng ứng dụng.

CSDL cũ giữ lại dòng admin đã mất hiệu lực để không phá tham chiếu/audit; chúng
không được đăng nhập, cấp quyền hoặc chuyển thành parent. DB runtime chỉ nhận
tài khoản parent mới và chặn đổi cột vai trò hiện hữu. Không xóa hay chuyển dữ
liệu trên hệ thống đang chạy trong lần thay đổi mã này.

## Nghiệm thu

1. Đăng nhập hoặc dùng phiên Parent A đúng scope; từ chối dữ liệu/ghi của B.
2. Child-view chỉ đọc dữ liệu của mình và gửi yêu cầu; từ chối sửa policy/xóa.
3. Đường dẫn UI/API operator đã bỏ; payload của phụ huynh không được chỉnh NT6.
4. Nâng bản sao DB cũ: không cấp quyền cho phiên admin cũ, không làm mất tham
   chiếu, không thêm hoặc đổi role ngoài phạm vi. Chạy lại hai lượt startup.
5. NT6 tiếp tục lưu/đồng bộ signed policy từ danh mục đã xuất bản. Tích hợp
   resolver và nghiệm thu Windows Client vẫn là các gate riêng, không được
   coi là hoàn thành vì test vai trò đã xanh.
