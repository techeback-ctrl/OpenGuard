# P1 bàn giao — Khởi tạo gia đình trong Lab

Ngày 12-12-2026, khoảng 16:28–16:41 UTC. Mốc [19899db](https://github.com/techeback-ctrl/OpenGuard/commit/19899db436e8704865558cf16673744a8773107c), Constitution v0.1.34. Nhánh làm việc `codex/ogk-handover-19899db`. Phạm vi M12, M03, M13 và F4. Xem [mapping FR/AC và task](../../../specs/001-openguard-kids-mvp/traceability.md#m12--bằng-chứng-thực-thi-luồng-tạo-hồ-sơ).

## Cách chạy và giới hạn

Trước thay đổi, CLI chỉ nhận schema 10 và Dashboard cần dòng child do fixture tạo. Với [Server đầy đủ](../../../server/app.py), [CLI tương tác](../../../tools/provision_parent.py) nay nhận cả schema 11. Cần bật xác thực phụ huynh, chính sách, lệnh và sự kiện để có nhật ký, dọn dữ liệu và biểu mẫu. Không có tài khoản mặc định. Dùng [hướng dẫn tạo tài khoản](../parent-authentication/README.md) trong lab cô lập với khóa riêng. Chưa cung cấp bộ cài hay trình khởi chạy LAN trong bước này.

1. Đăng nhập tại `/ui/login` trên HTTPS. Trong **Thêm hồ sơ trẻ**, nhập biệt danh giả lập. Phạm vi thử nghiệm là nhóm 6–11 tuổi, giờ Việt Nam. Tạo hồ sơ không tự cấp quyền quản lý máy.
2. Chọn **Tạo mã ghép nối**, đối chiếu biệt danh và mã hồ sơ, xác nhận đồng ý. Chuyển hồ sơ phải bỏ dấu xác nhận cũ. Không ghi lại mã ghép nối hoặc token. Dùng mã một lần trên kênh thiết bị và kiểm tra đúng hồ sơ.
3. Kiểm tra lịch sử tạo hồ sơ, công bố chính sách, mở báo cáo ngày. Từ tài khoản khác, thử đọc lịch sử và tạo mã cho hồ sơ trên, cả hai phải bị từ chối.

[Giao dịch](../../../server/profiles.py) kiểm tra vai trò trong SQLite, ghi hồ sơ và nhật ký cùng lúc. Khi retry cùng biểu mẫu, một phụ huynh chỉ nhận một hồ sơ. Thay dữ liệu trên cùng mã trả 409. Giới hạn hiện có của Dashboard được áp dụng trước khi ghi. [Kho dữ liệu](../../../PRIVACY.md#child--nt2f2f4) giữ nguyên schema, vòng đời và bảy trường ActivityEvent. Nhãn không giải mã được chỉ hiện mã hồ sơ. Không chuyển đổi biệt danh cũ. Cần cập nhật cùng bản đọc lịch sử Server và Agent để hiểu bản ghi tạo hồ sơ.

## Nhật ký đã lược bỏ dữ liệu nhận dạng

macOS 26.6 arm64 build 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. Dữ liệu tổng hợp trên DB mới cho từng bài, TLS loopback, Chrome headless với hồ sơ tạm riêng ở 390×844. CLI mô phỏng đầu vào TTY, thực thi đường ghi và xác thực thật. Không dùng máy trẻ hoặc tài khoản thật. Các lệnh dưới đây dùng `python -B -m pytest -p no:cacheprovider -q` với thư mục tạm ngoài checkout.

| Bước và đối số | Kết quả |
|---|---|
| RED · `tests/integration/test_ownership.py` | 5 lỗi ban đầu gồm CLI từ chối v11 và 4 ca thiếu biểu mẫu. Khi mở rộng, thêm ca giới hạn thiếu biểu mẫu. Phiên Chrome đầu mất kết nối nên không tính là RED. Chạy lại bằng đường dẫn thực của Chrome xác nhận thiếu biểu mẫu trong khi bài đăng nhập cũ đạt. |
| GREEN · cùng tệp | 7 đạt trong 15,20 giây. Bao gồm giao dịch bị hủy do lỗi audit, CSRF, sai Origin, logout, admin, quyền chéo, mã ghép nối dùng lại, thử đồng thời, kiểm tra ciphertext và cùng nhật ký thiết bị. |
| RED bổ sung · `tests/integration/test_ownership.py::test_new_family_mobile_browser` | Khung ghép nối không hiện hồ sơ được chọn. Sau sửa, kiểm tra pagehide phát hiện biệt danh còn trong DOM. Đã xóa nhãn và giá trị nhập khi rời trang hoặc mất mạng. |
| GREEN · `tests/integration/test_ownership.py tests/integration/test_parent_auth_browser.py tests/integration/test_dashboard_browser.py` | 12 đạt trong 21,25 giây. Chrome chuyển giữa hai hồ sơ, xác nhận lại và ghép đúng thiết bị. |
| Hồi quy · `-ra --tb=short --show-capture=no` | 592 đạt, 0 lỗi, 28 bỏ qua trong 155,96 giây. 26 bài Windows, 2 bài DNS cần trình duyệt Linux cô lập. |
| Kiểm tra tĩnh | `node --check server/static/dashboard.js` và `git diff --check` đạt. 13 tệp Python thay đổi, tối đa 217 dòng/tệp và 34 dòng/hàm theo AST. A09 vẫn mở. |

SHA-256 của [bài tích hợp](../../../tests/integration/test_ownership.py) là `fecd19938fac5e78ad7e75c7c40307134b8af72d21d7c63f47ad6c8c8e3487f7`. SHA-256 của danh sách `shasum -a 256` sắp theo đường dẫn 17 tệp thay đổi thuộc agent, server, shared, tests và tools là `1521a75346dcdcc9932b5d40311b72c019209c10af691553ff006b85e61c0943`.

**PARTIAL.** Chưa có thử nghiệm hai máy qua LAN, chỉnh sửa hồ sơ, vòng đời khóa hoàn chỉnh, gói cài Windows, nghiệm thu tác động OS hay phê duyệt độc lập. Không kích hoạt CI, triển khai, thay đổi cấu hình mạng hoặc đóng task. [Các tình huống cần nghiệm thu](../final-product-acceptance.md).
