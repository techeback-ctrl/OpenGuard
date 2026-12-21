# Cập nhật tại chỗ và gỡ Windows Railway Lab

Ngày 21/12/2026, 12:56–13:09 (UTC+7). Windows 11 x64 build 22631. Nhánh `codex/windows-installer-update` từ `origin/main` tại `53e42a3f2c6c20fbf0220da6e63d2885c01e80ee`. T009/T020, T010/T021, T014/T025, T086. FR/AC-008, 009, 038, 042. [Cách sử dụng](../../release/railway-installer.md).

## Phạm vi

- Chủ dự án yêu cầu cập nhật đè để giữ ghép nối và gỡ sạch dữ liệu cục bộ mà không cần EXE đời trước. Bộ cài nhận biết bản khác qua gói giao diện có mã commit. Cấp quyền UAC cho đúng tài khoản và phiên Windows. Giữ dịch vụ, cấu hình, kho SYSTEM và dấu khởi tạo tại chỗ khi thay mã chạy.
- Gỡ độc lập với xác minh chứng chỉ máy chủ và phiên bản đang cài. Chỉ gỡ dịch vụ, DNS, tệp, dữ liệu và lối tắt của OpenGuard. Giữ dữ liệu trên máy chủ. Không thay đổi chính sách sản phẩm, logic popup, IPC, quyền sở hữu hoặc điều kiện nghiệm thu.

## Kết quả trên bản thử trước commit

| Lớp | Bài thử | Kết quả |
|---|---|---|
| RED | `pytest tests/unit/test_cloud_update.py` và kiểm tra gói 53e42a3 qua `CloudSetupChecks` | 6 ca thiếu thao tác refresh. EXE cũ từ chối thao tác update |
| GREEN | `pytest tests/unit/test_cloud_update.py tests/unit/test_cloud_setup.py` | 23 đạt. Giữ trạng thái mẫu, chặn sai SID, phiên, dịch vụ, pin và loại cấu hình |
| .NET x64 | [CloudSetupChecks](../../../tests/lab/CloudSetupChecks.cs), [SetupFolderChecks](../../../tests/lab/SetupFolderChecks.cs) | Đạt. Thay tệp, khôi phục khi lỗi, gỡ ngoại tuyến, thử lối tắt không có bản sao và giữ tệp ngoài phạm vi trong thư mục tạm |
| WinForms | [SetupPreview](../../../tests/lab/SetupPreview.cs) biên dịch với SetupWindow và SetupProgress | Đạt 4 trạng thái cài mới, tiếp tục, mở, cập nhật. Đã thử hủy, lỗi và hoàn tất tiến trình giả lập |
| Gói giao diện Windows | [CloudUpdateChecks](../../../tests/lab/CloudUpdateChecks.cs) chạy với EXE b8ca549 và EXE thử | Đạt. Cài payload cũ trong thư mục tạm, mô phỏng hủy sau thay UI, kiểm tra lại UI cũ, cập nhật, kiểm tra UI mới với cùng tên dịch vụ giả, gỡ và xác nhận thư mục biến mất |
| Hồi quy | `pytest -q -ra` với 70 tệp kiểm thử bộ cài, Core, DNS, popup, chính sách và giao diện | 932 đạt, 3 bỏ qua trên Windows theo điều kiện khóa tệp tại `test_setup_sharing.py`, 234,87 giây |

Các bài thử C# dùng trình biên dịch .NET Framework x64 với mã nguồn UTF-8. Mỗi chương trình kiểm tra trả mã 0. Gói thử là bản biên dịch cục bộ của thay đổi, chưa phải gói phát hành. Đối chiếu mã nguồn gói bàn giao và SHA-256 tại thư mục chứa EXE sau khi commit.

## Chưa nghiệm thu

Chưa chạy UAC thật, dừng, thay, khởi động, gỡ dịch vụ LocalSystem, thay DNS, xóa kho SYSTEM hay kiểm tra ghép nối với máy chủ trên VM. Trạng thái Core dùng dữ liệu mẫu và các hàm giả lập. Cần thử trên VM được duyệt với bản chụp, kiểm tra đúng một thiết bị và chính sách sau nâng cấp, sau đó gỡ ngoại tuyến và xác nhận sạch thư mục, dịch vụ, DNS và lối tắt. G3 và đánh giá độc lập còn mở. Không chạy CI, triển khai hoặc phát hành.
