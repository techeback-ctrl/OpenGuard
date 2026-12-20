# P1 bàn giao — Khởi tạo gia đình trong Lab

## Thêm hồ sơ trẻ bằng hộp thoại

Ngày 20-12-2026 (UTC+7), từ nền `734efce` trên nhánh `codex/profile-create-dialog`. T061/T069, FR/AC-043. Nút **Thêm hồ sơ trẻ** mở hộp thoại tại Dashboard. Phụ huynh nhập **Biệt danh** và bấm **Tạo hồ sơ**. Biểu mẫu dùng quyền và giá trị mặc định của luồng tạo hồ sơ hiện hành. Khi đóng hoặc mất phiên hiển thị, trang xóa biệt danh đang nhập. [Biểu mẫu](../../../server/templates/profile_form.html) · [Kiểm thử Chrome](../../../tests/integration/test_pairing_labels.py).

- RED ghi nhận 3 ca lỗi ở bản nền do thiếu nút hoặc hộp thoại. GREEN đạt 7 ca, gồm mở hộp thoại, đặt con trỏ vào biệt danh, đóng bằng Esc và nút đóng, tạo hai hồ sơ, xóa nháp khi mất mạng và kiểm tra câu chữ.
- Hồi quy 51 ca đạt trên Chrome và HTTPS cục bộ, gồm quyền tạo hồ sơ, ghép thiết bị, đổi phiên, thu hồi, thông báo và tải dữ liệu nền. Kiểm tra cú pháp JavaScript, diff và giới hạn 500/40 cho tệp Python thay đổi đều đạt.
- Đã xem ảnh từ Chrome ở 390 × 844 và 1.000 × 720. Ca giao diện kiểm tra hộp thoại nằm gọn trong khung nhìn ở 320 × 640 và 1.366 × 768. Ảnh và log dùng dữ liệu tổng hợp trên HTTPS loopback, lưu trong `codex-work/tmp/ogk-profile-dialog.hlKzNf`.

## Ghép máy khi hồ sơ trùng biệt danh

**P1 và P4 bàn giao · PARTIAL.** T010/T021, T011/T022, T077/T084, T086. FR/AC-009, 041 và 034. M03, M12, Q4-B/C, 2D.1-05/06, 2D.3-14. Ngày 13-12-2026 (UTC+7), từ [b67bad9](https://github.com/techeback-ctrl/OpenGuard/commit/b67bad90204d49bc67cd049933f1c4341aa83f81) trên `codex/ogk-handover-19899db`. macOS 26.6 arm64, CPython 3.14.5, pytest 9.2.0, Chrome headless cục bộ. Dùng DB SQLite tạm, HTTPS loopback, tài khoản và hồ sơ tổng hợp. Không dùng dữ liệu trẻ.

### Điều thay đổi

[Biệt danh](../../../server/templates/profile_form.html) giúp phụ huynh nhận ra hồ sơ. Hai hồ sơ có thể cùng tên. [Bước xác nhận](../../../server/templates/dashboard.html) nay gắn ô đồng ý với cả tên và mã hồ sơ. [Mã giao diện](../../../server/static/dashboard.js) hiển thị tên theo chiều chữ riêng và luôn ghi đầy đủ mã hồ sơ ở dòng riêng. Nếu không đọc được tên, chỉ hiện mã. Không suy ra mã từ chữ trong biệt danh.

Ví dụ hai hồ sơ đều tên **Mây Xanh 27**. Với hồ sơ mẫu mang mã ngắn **27**, trang cũ bỏ dòng mã vì tìm thấy chuỗi “27” trong tên. Chọn hồ sơ còn lại vẫn phải xác nhận đồng ý lại. [Bài thử](../../../tests/integration/test_pairing_labels.py) tạo hai hồ sơ mới cùng tên qua API có phiên xác thực và thêm hai dòng mẫu trực tiếp trong DB cho mã ngắn và tên không đọc được. Chỉ thiết bị ở hồ sơ đã chọn được ghép. Dùng lại mã ghép bị từ chối. Kiểm kê JSON và nhật ký tạo hai hồ sơ không chứa biệt danh. Mỗi mục chỉ ghi trạng thái mới là đã tạo, cùng các trường kiểm toán hiện có.

### Kết quả thực thi

| Bước | Kết quả |
|---|---|
| RED | 3 lỗi trong 8,95 giây. Chưa giải thích biệt danh, không có dòng mã riêng khi tên chứa mã và thiếu phần tử tách chiều chữ của biệt danh. |
| GREEN | 3/3 đạt trong 20,34 giây. Thêm kiểm tra hai chiều rộng, nội dung kiểm kê sau giải mã JSON và việc xóa lựa chọn cũ. |
| Hồi quy liên quan | 96/96 đạt trong 84,69 giây. Có Chrome ở 320 × 640, 390 × 844 và 1.366 × 768, HTTPS, chuyển tài khoản, ghép mã một lần, thu hồi, xem lịch sử và kiểm tra hợp đồng. |
| Wheel | Dựng và cài thử ngoại tuyến. 184 tệp khớp. SHA-256 `bb7bb5ef0d97f09831c4aa4ffb3ff7eb2b313a59c2660d0a02c569a7e2501bc3`. Hai cảnh báo bỏ qua biên dịch bytecode khi chạy với -B. |
| Kiểm tra giao diện | Sau thao tác chuột, tên, mã hồ sơ và ô đồng ý cùng nằm trong vùng nhìn thấy trên cả ba kích thước. Ở lần chụp minh họa, không có mã ghép được tạo. Hai ảnh chỉ chứa giao diện và thông tin mẫu. |
| Hồi quy đầy đủ | **1.703 đạt, 0 lỗi, 34 bỏ qua** trong 565,62 giây, mã 0. Có 32 ca cần Windows và hai ca cần Linux cô lập. Không cộng dồn với các lượt trên. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_pairing_labels.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_pairing_labels.py tests/integration/test_ownership.py tests/integration/test_dashboard_session.py tests/integration/test_dashboard_browser.py tests/integration/test_parent_auth_browser.py tests/integration/test_enrollment.py tests/integration/test_device_revocation.py tests/integration/test_audit.py tests/integration/test_audit_browser.py tests/integration/test_server_lan_flow.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py tests/contract/test_privacy_inventory.py -ra --tb=short --show-capture=no
node --check server/static/dashboard.js
python -I -B tests/lab/check_installed_wheel.py "$PYTHON_BUILDER"
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

SHA-256 của danh sách `shasum -a 256` cho ba tệp giao diện và tệp kiểm thử theo thứ tự LC_ALL=C là `40d3c461835ef912f1c1052bc77e97f4269617a33b5a3ab1a96f3a9c128fad59`. Không thay mã Agent. Đã đối chiếu lại [bộ cài r28](../windows-agent-package/README.md#bản-r28-đối-chiếu-server-từ-trình-cài) với 99 tệp dự án, 13 wheel và ba mô-đun trình cài. Hai video web [báo cáo](../final-product-acceptance.md#video-đối-chiếu-báo-cáo-hai-máy) và [điều khiển](../final-product-acceptance.md#video-web-trong-lab) giữ nguyên SHA-256, lần lượt 393 và 849 khung hình đọc được. Các video quay trước lần sửa này.

Ảnh minh họa lưu ngoài Git. `OpenGuard-Kids-biet-danh-Lab.png` có SHA-256 `caef6ed65522143ef80cc20768f79f215b69c1e990f89cade2e43a403d9d5437`. `OpenGuard-Kids-ghep-ho-so-Lab.png` có SHA-256 `9484c796b58449f6da8915306233d987c319422fd1d45276dfafc2807eedd3f6`. Mã 27 là mã hồ sơ mẫu ngắn được đặt sẵn cho phép thử, khác mã ghép thiết bị. Script chụp vùng hiển thị có SHA-256 `0771c5e92f87b6bcacca6673fdb6fd5b4b40897d94676f1fdf9bf046bcbfb78c`.

**Đối chiếu Spec Kit.** Đã kiểm tra đường dẫn tính năng, 90 task, 44 cặp FR/AC, 41 MUST với 310 liên kết tới 114 tệp kiểm thử và 80 trường của 15 thực thể. Giữ nguyên T005 và T006 đã đánh dấu. Không có đường dẫn kiểm thử dự kiến bị thiếu trong T001–T087. Toàn bộ 1.737 ca được thu thập từ 147 tệp. Giữ T001/QA06 và T087 mở.

**Giới hạn.** [Hợp đồng ghép](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#phân-biệt-biệt-danh-và-mã-hồ-sơ-khi-ghép-máy) giữ nguyên phạm vi dữ liệu. Chưa cho phép sửa tên hoặc lưu biệt danh cũ và mới trong lịch sử. Còn kiểm tra trên hai thiết bị độc lập, Windows 10/11 x64, trình đọc màn hình, vòng đời khóa và đánh giá riêng tư độc lập. Không đóng task hoặc gate.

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
