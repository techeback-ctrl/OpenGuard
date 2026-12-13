# P1 bàn giao — Khởi tạo gia đình trong Lab

## Khi quay lại thẻ quản lý gia đình

**P1 và P4 bàn giao · PARTIAL.** T013/T024, T011/T022, T010/T021, T061/T069 và T086. FR/AC-037, 041, 009 và 043, Q4-A/C, M12, 2D.3-27 và 2D.3-28. Từ [e58aae9](https://github.com/techeback-ctrl/OpenGuard/commit/e58aae93a0466515ae5711ea9c03fd8624b310b2) trên `codex/ogk-handover-19899db`. Ngày 13-12-2026 giờ Việt Nam. macOS 26.6 arm64, CPython 3.14.5, pytest 9.2.0, Chrome headless với hồ sơ tạm, SQLite WAL, HTTPS loopback. Chỉ dùng tài khoản, trẻ và thiết bị giả lập.

### Điều phụ huynh nhìn thấy

Khi chuyển sang thẻ khác, [Dashboard](../../../server/static/dashboard.js) xóa danh sách, nội dung đang nhập, mã ghép hiển thị, dấu đồng ý và lựa chọn thu hồi. Khi quay lại, trình duyệt lấy lại trang, không tự gửi biểu mẫu. Nếu đã đăng xuất ở thẻ kia, người dùng thấy trang đăng nhập. Nếu tài khoản thứ hai đã đăng nhập, chỉ hồ sơ của tài khoản đó hiện ra. Khi không xác minh được, giao diện có liên kết tải lại. Mã đã cấp không bị hủy chỉ vì đóng bảng ghép. Cần tiếp tục đối chiếu với Agent trước khi xin mã khác.

[HTML](../../../server/templates/dashboard.html) đã được kiểm tra quyền khi tải bằng GET. Trang giữ danh sách ẩn đến khi JavaScript [kiểm tra lại phiên](../../../server/dashboard_ui.py) để xử lý việc đổi cookie trong khi tải script. Dùng `HEAD /ui/parent` và đối chiếu mã CSRF hiện có với phiên phụ huynh còn quyền. Không trả dữ liệu, gia hạn phiên hoặc đặt cookie trong phản hồi này. Phản hồi ghép thành công đến sau khi rời thẻ không hiện mã. Nếu Server từ chối quyền cấp mã, trang bỏ dữ liệu cũ kể cả khi người dùng đã đóng bảng ghép. Xem [hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#khi-quay-lại-thẻ-quản-lý-gia-đình).

### Nhật ký chạy đã lược thông tin xác thực

Chạy `python -B -m pytest -p no:cacheprovider -q` với các đối số sau. Không cộng các bộ thử giao nhau. [Tệp kiểm thử](../../../tests/integration/test_dashboard_session.py) dùng hai thẻ cùng hồ sơ Chrome, kiểm tra cả quyền đọc và số lượng bản ghi sau mỗi thao tác có thể cấp mã. Việc mất mạng và phục hồi từ bộ nhớ trang dùng sự kiện mô phỏng. Ca đổi phiên trong khi tải script đặt cookie của tài khoản thứ hai sau khi xác thực qua HTTPS. Ca đổi tài khoản giữa hai thẻ dùng biểu mẫu thật.

| Bước | Kết quả |
|---|---|
| RED | `tests/integration/test_dashboard_session.py` có 4 lỗi trong 7,18 giây. Bổ sung kiểm tra trực tiếp nhãn, mã hồ sơ và mất mạng, 5 lỗi trong 10,99 giây. Bốn trường hợp còn nhãn và mã cũ, sau khi mất mạng vẫn còn mã CSRF trong DOM. |
| GREEN và điều chỉnh | 5 bài mới đạt. [Bài thử thu hồi](../../../tests/integration/test_device_revocation.py) còn tìm biểu mẫu đã rời trang nên lỗi. Sửa bài thử để giữ tham chiếu, kiểm tra dấu xác nhận cũ đã xóa, biểu mẫu cũ đã rời trang và biểu mẫu mới cần xác nhận lại. Sau khi thêm ca phản hồi muộn và phục hồi trang, nhóm giao diện đạt 14/14 trong 21,89 giây. |
| RED → GREEN bổ sung | `tests/integration/test_dashboard_session.py -k "initial_check or account_change or close_pairing"` có 3 lỗi trong 15,46 giây. Phiên bị từ chối muộn vẫn hiện hồ sơ, chưa có kiểm tra HEAD và danh sách hiện quá sớm. Sau sửa đạt 3/3 trong 11,71 giây. |
| Hồi quy giữa hai lần sửa | `-ra --tb=no --show-capture=no` có 1.541 đạt, 4 lỗi, 34 bỏ qua trong 592,16 giây. Tiến trình đã nạp Server trước khi thêm HEAD, sau đó đọc tệp web mới. Ba ca chuyển báo cáo và một ca duyệt yêu cầu lỗi. Không dùng lượt này để kết luận về bản cuối. |
| Bộ thử Chrome | Nhóm giao diện có 16 đạt và một lỗi khởi tạo trong 93,97 giây khi Chrome mới tạo tệp cổng rỗng. [Mô phỏng đọc tệp](../../../tests/integration/test_browser_lifecycle.py) rỗng rồi chưa đủ dòng tái hiện IndexError, 2 đạt và 1 lỗi. [Trình điều khiển](../../../tests/integration/report_browser.py) nay chờ đủ dòng cổng, dùng chính giá trị vừa đọc, giữ hạn chờ 40 giây và địa chỉ loopback. Lượt đầu sau sửa gặp lỗi thuộc tính trong đối tượng giả. Sau khi sửa bài thử, đạt 3/3 trong 2,02 giây. |
| Kiểm tra lại | Nhóm bên dưới đạt **24/24** trong 60,43 giây, gồm ba kích thước xem báo cáo, duyệt yêu cầu, chuyển tài khoản và thao tác thu hồi. Các bài có thao tác trên Dashboard chờ tín hiệu sẵn sàng trước khi dùng điều khiển. |
| HEAD riêng | Bảy yêu cầu HTTPS liên tiếp cho phiên hợp lệ, tiêu đề lặp, tiêu đề mâu thuẫn, thiếu tiêu đề, vai trò admin, phiên không tồn tại và phiên hợp lệ. Lần lượt 204, 403, 403, 403, 403, 403 và 204. Không có nội dung hay Set-Cookie. Đối chiếu bảng phiên và số mã ghép trước sau khớp. |
| Wheel | `python -I -B tests/lab/check_installed_wheel.py PYTHON_BUILDER` dựng và thử cài ngoại tuyến, 181 tệp khớp. Hai cảnh báo bỏ qua biên dịch bytecode do `-B`. SHA-256 `31d9d29f7f5298d369e25d64b9b75a581866192ee996e5ced7c90f46b4af900c`. |
| Hồi quy cuối trên mã [727156d](https://github.com/techeback-ctrl/OpenGuard/commit/727156db56907d0e2b9b882c7d1db1e12303fb3a) | Tiến trình mới, `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no`. **1.549 đạt, 0 lỗi, 34 bỏ qua** trong 486,71 giây. 32 ca cần Windows và 2 ca DNS cần Linux cô lập. Sáu bài [hợp đồng truy vết](../../../tests/contract/test_delivery_trace.py) và [Spec Kit](../../../tests/contract/test_spec_kit_checkout.py) chạy riêng sau khi đồng bộ hồ sơ cũng đạt trong 0,59 giây. |
| Tải chậm sau khi chuyển thẻ | Chạy lại trên checkout sạch của 727156d với hai cửa sổ thử lần lượt 390 × 844 và 1.366 × 768. Trì hoãn trả JavaScript rồi mở thẻ trống. Khi thẻ quản lý đang ẩn, chỉ ghi nhận GET đầu. Khi trở về có thêm GET và HEAD. Sau sự kiện mất mạng mô phỏng, chọn liên kết tải lại có thêm GET và HEAD. Khớp chiều rộng ở cả hai cỡ, không tạo mã ghép, không có bản ghi trong localStorage hoặc sessionStorage. |

Đối chiếu GitHub cho [727156d](https://github.com/techeback-ctrl/OpenGuard/commit/727156db56907d0e2b9b882c7d1db1e12303fb3a) khớp 19/19 blob. Trong 11 tệp mã và kiểm thử thay đổi có 9 tệp Python, tối đa 332 dòng mỗi tệp và 37 dòng mỗi hàm. SHA-256 của danh sách băm theo thứ tự đường dẫn là `75f2df1600cd878bda2ea7d948d09e913c38ebdcd69dd6cb1154cda28b1d875b`. Tái lập bằng `git diff --name-only e58aae9..727156d -- server/ tests/ | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256`. Kiểm tra cú pháp bằng `node --check server/static/dashboard.js` và `git diff --check` đều đạt.

```sh
python -B -m pytest -p no:cacheprovider -q \
  tests/integration/test_dashboard_session.py \
  tests/integration/test_device_revocation.py::test_mobile_parent_confirms_the_exact_device_and_audit \
  tests/integration/test_parent_auth_browser.py \
  tests/integration/test_ownership.py::test_new_family_mobile_browser \
  tests/integration/test_dashboard_browser.py tests/integration/test_browser_lifecycle.py \
  tests/integration/test_reports.py tests/integration/test_requests_auth_browser.py \
  -ra --tb=short --show-capture=no
```

**Giới hạn.** Trang quản lý cần JavaScript và Server cùng phiên bản hỗ trợ HEAD. Việc ẩn danh sách không thu hồi HTML đã gửi khi người dùng còn quyền. Chưa xác nhận xóa vật lý trong bộ nhớ trình duyệt, hai cửa sổ luôn hiện cạnh nhau, thu hồi từ xa khi không có tương tác hoặc mọi trang khác. Không thêm quyền sửa hồ sơ, biệt danh vào nhật ký hay trường dữ liệu. Không thay mã trong [gói Agent r25](../windows-agent-package/README.md#bản-r25-xác-minh-mã-thiết-bị-trước-khi-lưu). Chưa có nghiệm thu Windows Client, PQG hoặc review độc lập. Không chạy CI hay triển khai.

## Lần đầu tạo hồ sơ và ghép thiết bị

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
