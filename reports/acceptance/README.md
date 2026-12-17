# OpenGuard Kids · Theo dõi nghiệm thu

**16/12/2026 · Đang kiểm tra NT1 · Chưa đủ điều kiện phát hành.** [Mã được đánh giá tại bc7dd23](https://github.com/techeback-ctrl/OpenGuard/commit/bc7dd2386aeef3fc0fb9bda2885754a379deecd7)

[Excel](OpenGuard.xlsx) · [Trang tổng HTML](index.html) · [NT1](NT1.html) · [Đề bài 8 trang](De_bai_8_trang.md) · [Thư mục bằng chứng](evidence/)

GitHub hiển thị bảng theo dõi bên dưới. Để chọn kịch bản tương tác, tải nhánh về và mở `reports/acceptance/index.html` trong trình duyệt. Giữ Excel cùng thư mục để các liên kết tương đối hoạt động.

## NT1 · Trẻ biết mình đang được hỗ trợ

> Biểu tượng khay hệ thống luôn hiển thị khi agent chạy; thông báo khi agent khởi động.

**FR-001 / AC-001 · T007 và T018 còn mở.** Đã đạt 2/12 công việc (16,7%). Có 42 kiểm thử đơn vị đạt, hai bài desktop bị bỏ qua trên Linux và tám kịch bản thực địa chưa chạy. [Nhật ký](evidence/NT1/pytest.txt) · [JUnit](evidence/NT1/pytest.xml) · [Lệnh chạy trên Windows](evidence/NT1/TRUOC_RELEASE.txt)

### Trước khi phát hành

- [ ] **D01** — [Kiểm tra thông báo khi thay đổi kích thước, ẩn và mở lại](../../tests/lab/test_visibility.py#L34). Lưu `evidence/NT1/D01.xml`.
- [ ] **D02** — [Gỡ biểu tượng của bài thử và kiểm tra khôi phục khi khay vẫn hoạt động](../../tests/lab/test_visibility.py#L65). Lưu `evidence/NT1/D02.xml`.

Dùng tài khoản Standard User trên Windows 11 x64 có desktop tương tác. Mỗi XML phải xác nhận đúng một bài đạt, không lỗi hoặc bỏ qua. Đối chiếu cả W01–W08 trước khi đóng NT1.

| Mã | Kiểm tra | Trạng thái | Mã nguồn | Bằng chứng hoặc việc cần làm |
|---|---|---|---|---|
| A01 | Kiểm thử thông báo | Đạt | [Xem mã](../../agent/tray/setup.py#L35) | [Kết quả](evidence/NT1/test_startup_notice.txt) |
| A02 | Kiểm thử biểu tượng | Đạt | [Xem mã](../../agent/tray/notification.py#L99) | [Kết quả](evidence/NT1/test_notification_visibility.txt) |
| D01 | Windows • Thông báo co giãn và mở lại | Bỏ qua | [Xem mã](../../tests/lab/test_visibility.py#L34) | Lưu XML có đúng tên test và 1 passed, không skipped. Ghi build Windows và tài khoản thường. Nếu lỗi, kiểm tra kích thước, wrap và trạng thái hiển thị. |
| D02 | Windows • Gỡ và phục hồi biểu tượng OGK | Bỏ qua | [Xem mã](../../tests/lab/test_visibility.py#L65) | Lưu XML có đúng tên test và 1 passed, không skipped. Nếu lỗi, kiểm tra thông báo Windows, vị trí khay và lần đăng ký lại. Tiếp tục W05 và W06. |
| W01 | Thông báo khi đăng nhập | Chưa chạy | [Xem mã](../../agent/tray/product.py#L26) | Lưu ảnh thông báo và đối chiếu thời điểm Service bắt đầu. Nếu chỉ hiện khi mở thủ công, kiểm tra cấu hình khởi chạy Tray theo phiên. |
| W02 | Kiểm tra khay hệ thống | Chưa chạy | [Xem mã](../../agent/tray/notification.py#L27) | Chụp toàn thanh tác vụ kèm trạng thái. Nếu bị ẩn, kiểm tra cơ chế cảnh báo và tạm dừng trước khi thử lại. |
| W03 | Nhấn biểu tượng và mở lại | Chưa chạy | [Xem mã](../../agent/tray/notification.py#L117) | Chụp cửa sổ sau khi mở lại. Ghi riêng liệu việc thu nhỏ có làm gián đoạn quản lý. Kiểm tra điều kiện VisibleSampler nếu có. |
| W04 | Đóng Góc của em | Chưa chạy | [Xem mã](../../agent/tray/product.py#L70) | Ghi ảnh trước và sau khi đóng. Nếu biểu tượng biến mất, kiểm tra vòng đời Dashboard và Status UI. |
| W05 | Khôi phục sau khi Explorer khởi động lại | Chưa chạy | [Xem mã](../../agent/tray/notification.py#L133) | Lưu chuỗi thời điểm mất khay, tạm dừng và trở lại. Nếu không hiện, rà sự kiện tạo lại thanh tác vụ và thử phục hồi có giới hạn. |
| W06 | Mất biểu tượng kéo dài | Chưa chạy | [Xem mã](../../agent/tray/notification.py#L95) | Lưu ảnh trạng thái và log Service đã che dữ liệu. Nếu còn áp luật hoặc ghi sự kiện, ghi chưa đạt và kiểm tra đường truyền trạng thái tới Service. |
| W07 | Khởi động lại Agent trong phiên | Chưa chạy | [Xem mã](../../agent/tray/product.py#L43) | Ghi hai mốc thời gian và thông báo tương ứng. Nếu không có thông báo mới, kiểm tra việc nhận biết từng lần Service khởi động. |
| W08 | Đóng hoặc mất cửa sổ trạng thái | Chưa chạy | [Xem mã](../../agent/tray/product.py#L85) | Lưu log và ảnh từ phiên thử. Nếu còn tác động, kiểm tra vòng đời IPC và thu hồi quyền quản lý khi mất UI. |

### Cập nhật sau mỗi lần thử

Chỉ dùng dữ liệu giả trên máy được phép. Che thông tin riêng tư trước khi commit. Lưu ảnh theo mã, ví dụ `evidence/NT1/W01.png`, rồi tải lại trang NT1. Có ảnh chưa đồng nghĩa đã đạt. Ghi nhận bản dựng, Windows build, thời điểm, người thử, kết quả và đường dẫn minh chứng. Cập nhật đồng thời bảng này, Excel và HTML trong cùng commit. Sửa Excel không tự sửa HTML.

## 44 yêu cầu · 147 dòng công việc

Các mục sau NT1 là kết quả rà soát sơ bộ. Tỷ lệ kiểm chứng tính theo số dòng đạt chia tổng số dòng của từng mục, trọng số bằng nhau. Một tệp kiểm thử có thể được dùng lại ở nhiều mục. Không quy đổi ra điểm hoặc tỷ lệ hoàn thành mã nguồn.

| Mã | Yêu cầu | Task | Rà soát | Đạt / Tổng | Hồ sơ |
|---|---|---|---|---:|---|
| FR-001 | [Trẻ biết mình đang được hỗ trợ](NT1.html) | T007, T018 | Một phần | 2/12 | [Bằng chứng](evidence/NT1/) |
| FR-002 | [Giới hạn dữ liệu thu thập](NT2.html) | T071, T078 | Một phần | 2/3 | [Bằng chứng](evidence/NT2/) |
| FR-003 | [Trẻ gửi hai loại yêu cầu](NT3.html) | T054, T062 | Một phần | 1/9 | [Bằng chứng](evidence/NT3/) |
| FR-004 | [Giải thích khi bị chặn](NT4.html) | T043, T048 | Một phần | 2/3 | [Bằng chứng](evidence/NT4/) |
| FR-005 | [Hai vai trò xem cùng dữ liệu](NT5.html) | T072, T079 | Đạt trong Lab | 2/3 | [Bằng chứng](evidence/NT5/) |
| FR-006 | [Ưu tiên trường học và cứu trợ](NT6.html) | T030, T036 | Một phần | 3/4 | [Bằng chứng](evidence/NT6/) |
| FR-007 | [Kiểm tra bốn điều cấm](FR-007.html) | T008, T019 | Một phần | 2/3 | [Bằng chứng](evidence/FR-007/) |
| FR-008 | [Cài Service và Tray, phục hồi](FR-008.html) | T009, T020 | Một phần | 1/3 | [Bằng chứng](evidence/FR-008/) |
| FR-009 | [Ghép đôi và ghi nhận đồng ý](FR-009.html) | T010, T021 | Đạt trong Lab | 2/3 | [Bằng chứng](evidence/FR-009/) |
| FR-010 | [Nhịp tim và tải chính sách](FR-010.html) | T055, T063 | Một phần | 3/4 | [Bằng chứng](evidence/FR-010/) |
| FR-011 | [Khóa, mở khóa và cộng 15 phút](FR-011.html) | T056, T064 | Một phần | 2/3 | [Bằng chứng](evidence/FR-011/) |
| FR-012 | [Mất mạng và đồng bộ theo lô](FR-012.html) | T057, T065 | Đạt trong Lab | 2/3 | [Bằng chứng](evidence/FR-012/) |
| FR-013 | [Chính sách hết hạn sau 72 giờ](FR-013.html) | T058, T066 | Một phần | 2/3 | [Bằng chứng](evidence/FR-013/) |
| FR-014 | [Hạn mức ngày thường và cuối tuần](FR-014.html) | T031, T037 | Một phần | 2/3 | [Bằng chứng](evidence/FR-014/) |
| FR-015 | [Lịch tuần có 336 ô](FR-015.html) | T032, T038 | Một phần | 2/3 | [Bằng chứng](evidence/FR-015/) |
| FR-016 | [Đếm thời gian thực sử dụng](FR-016.html) | T033, T039 | Một phần | 2/4 | [Bằng chứng](evidence/FR-016/) |
| FR-017 | [Cảnh báo và lưu bài trước khi khóa](FR-017.html) | T034, T040 | Một phần | 1/3 | [Bằng chứng](evidence/FR-017/) |
| FR-018 | [Chống lùi đồng hồ ba giờ](FR-018.html) | T035, T041 | Một phần | 2/3 | [Bằng chứng](evidence/FR-018/) |
| FR-019 | [Ngân sách riêng cho nhóm ứng dụng](FR-019.html) | T088 | Chưa chứng minh | 0/1 | [Bằng chứng](evidence/FR-019/) |
| FR-020 | [Thưởng giờ khi hoàn thành nhiệm vụ](FR-020.html) | T089 | Chưa chứng minh | 0/1 | [Bằng chứng](evidence/FR-020/) |
| FR-021 | [Nhận diện ứng dụng sau đổi tên](FR-021.html) | T044, T049 | Một phần | 1/3 | [Bằng chứng](evidence/FR-021/) |
| FR-022 | [Kết thúc ứng dụng và giải thích](FR-022.html) | T044, T049 | Một phần | 1/3 | [Bằng chứng](evidence/FR-022/) |
| FR-023 | [Lọc miền và toàn bộ miền con](FR-023.html) | T045, T050 | Một phần | 2/3 | [Bằng chứng](evidence/FR-023/) |
| FR-024 | [Sáu nhóm website cho trẻ 6–11](FR-024.html) | T046, T051 | Đạt trong Lab | 1/2 | [Bằng chứng](evidence/FR-024/) |
| FR-025 | [Buộc tìm kiếm an toàn](FR-025.html) | T047, T052 | Một phần | 1/4 | [Bằng chứng](evidence/FR-025/) |
| FR-026 | [Đúng bảy trường và chín loại sự kiện](FR-026.html) | T071, T078 | Đạt trong Lab | 2/3 | [Bằng chứng](evidence/FR-026/) |
| FR-027 | [Báo cáo ngày, tuần và Top 10](FR-027.html) | T073, T080 | Đạt trong Lab | 3/4 | [Bằng chứng](evidence/FR-027/) |
| FR-028 | [Màn hình Hôm nay em đã dùng gì](FR-028.html) | T074, T081 | Một phần | 2/4 | [Bằng chứng](evidence/FR-028/) |
| FR-029 | [Tự xóa sau 90 ngày và xóa theo yêu cầu](FR-029.html) | T075, T082 | Một phần | 3/4 | [Bằng chứng](evidence/FR-029/) |
| FR-030 | [Bảng minh bạch PRIVACY.md](FR-030.html) | T076, T083 | Đạt trong Lab | 2/3 | [Bằng chứng](evidence/FR-030/) |
| FR-031 | [Một phụ huynh, nhiều trẻ và máy](FR-031.html) | T011, T022 | Đạt trong Lab | 1/3 | [Bằng chứng](evidence/FR-031/) |
| FR-032 | [Thời hạn áp dụng chính sách và lệnh](FR-032.html) | T059, T067 | Một phần | 3/4 | [Bằng chứng](evidence/FR-032/) |
| FR-033 | [Xác minh phiên bản và chữ ký luật](FR-033.html) | T060, T068 | Đạt trong Lab | 2/3 | [Bằng chứng](evidence/FR-033/) |
| FR-034 | [Nhật ký thay đổi cho cả hai vai trò](FR-034.html) | T077, T084 | Một phần | 2/4 | [Bằng chứng](evidence/FR-034/) |
| FR-035 | [Mật khẩu và khóa đăng nhập](FR-035.html) | T012, T023 | Đạt trong Lab | 2/3 | [Bằng chứng](evidence/FR-035/) |
| FR-036 | [Xác thực hai bước TOTP](FR-036.html) | T090 | Chưa chứng minh | 0/1 | [Bằng chứng](evidence/FR-036/) |
| FR-037 | [Phiên đăng nhập và CSRF](FR-037.html) | T013, T024 | Đạt trong Lab | 2/3 | [Bằng chứng](evidence/FR-037/) |
| FR-038 | [TLS và ghim chứng chỉ](FR-038.html) | T014, T025 | Một phần | 2/3 | [Bằng chứng](evidence/FR-038/) |
| FR-039 | [Token thiết bị và thu hồi](FR-039.html) | T015, T026 | Đạt trong Lab | 1/3 | [Bằng chứng](evidence/FR-039/) |
| FR-040 | [Mã hóa dữ liệu lưu trữ](FR-040.html) | T016, T027 | Một phần | 2/4 | [Bằng chứng](evidence/FR-040/) |
| FR-041 | [Phân quyền và chống truy cập chéo](FR-041.html) | T011, T022 | Đạt trong Lab | 2/4 | [Bằng chứng](evidence/FR-041/) |
| FR-042 | [Quyền cục bộ và ACL](FR-042.html) | T009, T020 | Một phần | 1/3 | [Bằng chứng](evidence/FR-042/) |
| FR-043 | [Dashboard trên trình duyệt điện thoại](FR-043.html) | T061, T069 | Một phần | 2/4 | [Bằng chứng](evidence/FR-043/) |
| FR-044 | [Lưu bền, phân trang và khôi phục](FR-044.html) | T017, T028 | Một phần | 2/4 | [Bằng chứng](evidence/FR-044/) |
