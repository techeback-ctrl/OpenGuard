# Device Enrollment — integration and CI closure (synthetic Linux lab)

## Xác minh mã thiết bị trước khi lưu

**P1 và P4 bàn giao · PARTIAL.** T010/T021, T015/T026, T009/T020, FR/AC-009, 039 và 008. M03, M05, M12, Q4-B, III.2, III.8–9. Từ [4e9cab6](https://github.com/techeback-ctrl/OpenGuard/commit/4e9cab6e39704196d6ce949f16ec6bfae08a649e) trên `codex/ogk-handover-19899db`. Ngày 13-12-2026 giờ Việt Nam. macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0, SQLite WAL, HTTPS/WSS loopback ghim chứng chỉ. Mọi hồ sơ, thiết bị, khóa và lịch sử trong lần thử đều là dữ liệu tổng hợp.

### Tình huống và kết quả

[Server](../../../server/enrollment.py) tạo UUIDv4 cho mỗi thiết bị. Trước sửa, phản hồi sai định dạng sau giao dịch ghép được [Agent](../../../agent/sync/credentials.py) lưu và báo đã kết nối, dù [nguồn khóa chính sách](../../../agent/sync/lab_server.py) không thể nhận mã đó. Sau khi mở lại, Agent vẫn coi máy là đã ghép.

Theo [hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#xác-minh-mã-thiết-bị-trước-khi-lưu), Agent dùng cùng phép kiểm tra UUIDv4 ở lúc ghép, mở kho và làm mới. Một mã khác dù đúng định dạng cũng không thể thay thiết bị hiện tại khi làm mới. Nếu bản ghi cũ trong kho sai dạng, từ chối mở mà không sửa dữ liệu, kể cả khi cho phép khởi tạo. Không thay định dạng dữ liệu, thuật toán cấp khóa, thời hạn hoặc giao thức.

[Trạng thái qua IPC](../../../agent/service/setup_ipc.py) không xác nhận Core đã chạy khi chưa ghép và không cấp quyền từ kết quả mâu thuẫn. Mất mạng có thể xảy ra trước hoặc sau khi ghép. [Thông báo trên giao diện](../../../agent/tray/setup.py) nhắc kiểm tra danh sách thiết bị trước khi xin mã mới nếu kết quả chưa chắc chắn. Không tự gửi lại hoặc tự thu hồi.

[Ca tích hợp](../../../tests/integration/test_pairing_identity.py) can thiệp ở đầu nhận sau khi Server đã lưu, một lần thay mã thiết bị và một lần báo mất kết nối. Trong cả hai ca, Agent không lưu thông tin xác thực, không gọi nguồn khóa hay khởi động quản lý. Đăng nhập phụ huynh, xác định bản ghi duy nhất trong hồ sơ thử, xác nhận thu hồi, tạo mã mới và lấy lại sự đồng ý. Sau khi mở kho mới, chỉ một lần làm mới phiên. Chính sách v1 xác thực thành công. Lệnh LOCK và UNLOCK qua WSS có hai biên nhận. Dashboard hiển thị máy cũ đã thu hồi và máy mới trực tuyến. Nhật ký ghi đúng một lần thu hồi ở máy cũ và cả hai lệnh ở máy mới. Dùng khóa cấp trong RAM, mô phỏng địa chỉ LAN, quyền Windows và vòng chạy Service, không tác động đến hệ điều hành.

### Kiểm thử và đối chiếu

Chạy `python -B -m pytest -p no:cacheprovider -q` trên các nhóm dưới đây, kèm `-ra --tb=short --show-capture=no` hoặc `--tb=line` ở lượt RED đầu tiên. Dùng thư mục tạm riêng bên ngoài checkout. Không cộng những bộ thử giao nhau.

| Lượt | Kết quả |
|---|---|
| RED | `tests/integration/test_pairing_identity.py tests/unit/test_pairing_panel.py` có 16 lỗi, 35 đạt trong 3,27 giây. Sáu dạng ID được chấp nhận khi ghép và qua IPC, một ca kho, một ca phản hồi sai sau khi ghi và hai thông báo thiếu hướng dẫn. |
| GREEN | 51 đạt trong 6,39 giây. Thay các ID giả rút gọn ở năm tệp thử bằng UUIDv4, giữ nguyên kiểm tra kho, quota, lệnh đang xử lý, ghép và đổi PID. |
| RED và GREEN bổ sung | Với `-k "inconsistent_setup or loss_of_connectivity"`, 6 lỗi, 4 đạt trong 0,99 giây. Thêm trường hợp đang khởi động khi chưa ghép, sau sửa đạt 11/11 trong 0,68 giây. Sau khi mở rộng phục hồi đến WSS và nhật ký, hai tệp ban đầu đạt 62/62 trong 4,46 giây. |
| Nhóm tích hợp và hợp đồng | 278 đạt, 1 bỏ qua trong 55,25 giây trước khi mở rộng hai ca WSS. `tests/integration/test_{pairing_identity,agent_credentials,enrollment,product_lan,server_lan_flow,product_journey,service_binding,core_storage_restart,pin_rotation,managed_commands,device_revocation,windows_credentials}.py`, `tests/contract/test_agent_inventory.py` và `tests/unit/test_{inflight_decisions,quota_refresh_outage,setup_ipc,pairing_panel,startup_notice,scm_client}.py`. |
| Hai tiến trình giao diện | Chromium 390 × 844 đăng nhập bằng mật khẩu tổng hợp, tạo mã với xác nhận. Tk 3.11 ẩn dùng mẫu ghép từ [gói r25](../windows-agent-package/README.md#bản-r25-xác-minh-mã-thiết-bị-trước-khi-lưu). Thay định danh trong phản hồi đầu tại Client sau khi ghi. Tk từ chối, xóa mã và lựa chọn đồng ý. Qua Dashboard xác nhận thu hồi đúng máy, tạo mã khác và đồng ý lại. Mở lại phiên từ kho trong RAM rồi gửi heartbeat. Đối chiếu hai thẻ máy, hai mã đã dùng và một bản ghi truy cập còn lại. Thay Named Pipe bằng luồng vào ra của tiến trình thử, không in mã, token hoặc ID. |
| Bố cục Tk | Hai thông báo mất kết nối và chưa xác minh được kết quả vừa khung ở 420 × 480, 660 × 560 và 850 × 680. Chiều cao thực và yêu cầu lần lượt 36 và 52 pixel trên máy thử. Không gửi lần hai khi nút bị vô hiệu hóa. |
| Cây cài r25 | `tests/integration/test_{service_binding,child_view_freshness,report_ui,audit_pagination,pairing_identity,product_journey}.py` chạy bằng mã từ cây cài thử, đạt 118, bỏ qua 1 bài Windows trong 40,34 giây. Kiểm tra 87 mô-đun Agent và shared được nạp đúng. Dùng phụ thuộc macOS và tệp khởi chạy Windows mô phỏng. Thử gián đoạn, xung đột chia sẻ, kiểm tra lại cây và gỡ sạch. |
| Wheel Python | Dựng và kiểm tra ngoại tuyến 181 tệp, SHA-256 `b332b0b16c22f7d5d2bb6d6129cae58a5f866b2e60a8420a3066228015f66e49`. Hai cảnh báo bỏ qua biên dịch bytecode khi dùng `-B`. |
| Hồi quy toàn bộ | `python -B -m pytest -p no:cacheprovider -q -ra --tb=no --show-capture=no` đạt 1.538, không lỗi, 34 bỏ qua trong 523,29 giây. 32 bài yêu cầu Windows, 2 bài trình duyệt Linux cô lập. Chạy lại hai tệp hợp đồng truy vết và checkout Spec Kit sau khi ghi hồ sơ đạt 6/6 trong 2,18 giây. |

Chín tệp Python thay đổi, dài nhất 233 dòng, hàm dài nhất 31 dòng. SHA-256 danh sách `shasum -a 256` sắp theo đường dẫn với `LC_ALL=C` là `096dc4035609f9cb9b4fbff4b852faec870528401cee3972bd6dd96c2bb7615e`. Đối chiếu 90 task và 44 cặp FR/AC giữ nguyên. 41 MUST có chỉ mục đến 107 tệp với 1.331 ca được thu thập.

**Còn mở.** Đúng định dạng không chứng minh danh tính hay quyền sở hữu. Phản hồi đầu chứa một UUIDv4 khác nhưng hợp lệ không thể phát hiện chỉ bằng hình thức của mã. Không suy ra thiết bị cần thu hồi khi nhiều máy cùng ghép hoặc phiên không rõ. Cần [kiểm tra với quản trị viên](../../windows-agent-handover.md#if-the-pairing-result-is-uncertain), cấp khóa riêng từng máy, thử Service, DPAPI/ACL, hai máy Windows thật trong Lab được phép và nghiệm thu độc lập. Chưa có khôi phục tự động khi mất phản hồi đổi token, chưa đóng AC, task hoặc gate. Không chạy CI, cài Service hay thay đổi mạng.

## Dọn biên nhận đồng ý sau thu hồi

**P4 bàn giao · PARTIAL.** T075/T082 và T076/T083, FR/AC-029 và 030, M03/M12, Q4-G/I. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#biên-nhận-đồng-ý-sau-thu-hồi-thiết-bị) và [kiểm kê](../../../PRIVACY.md#biên-nhận-đồng-ý-đã-dùng). Từ [c678ff3](https://github.com/techeback-ctrl/OpenGuard/commit/c678ff3d2abb75a84c64b0b053a902d5b8d40c06) trên `codex/ogk-handover-19899db`, ngày 13-12-2026 giờ Việt Nam. macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. Tài khoản và thiết bị tổng hợp, HTTPS loopback, đồng hồ kiểm soát được.

### Mốc kết thúc quản lý

[Đường thu hồi](../../../server/device_revocation.py) có thể ghi trạng thái thiết bị và mốc thu hồi cùng một giao dịch. Một thông tin xác thực đã bị thu hồi trước đó có thể có mốc cũ hơn. [Bộ dọn](../../../server/retention.py) chỉ chọn máy revoked có mốc thu hồi dương không trước lúc dùng mã, đã qua 90 ngày và không có bản ghi F4 thu hồi mới hơn còn hạn. Không đòi hỏi F4 đã hết hạn phải tồn tại. Mã, hồ sơ, máy và chủ phải khớp, chỉ một liên kết trên máy, không còn đồng ý chờ. Không đọc nội dung đã mã hóa.

[Lịch dọn](../../../server/retention_scheduler.py) kiểm tra tiến độ thời gian UTC và monotonic. [Giao dịch dọn](../../../server/events.py) dùng BEGIN IMMEDIATE và secure_delete, xóa liên kết, dùng chính digest vừa trả về để xóa bản ghi ghép và đối chiếu số dòng. Không thêm bước này vào xử lý yêu cầu trạng thái hoặc nhận lô. Không có trường mới. Không ghi digest, nội dung hoặc mã thiết bị vào log ứng dụng.

### Kiểm thử trên Server

[22 ca tích hợp](../../../tests/integration/test_consent_retention.py) gồm các phép kiểm tra sau.

- Dùng giao diện HTTPS thu hồi, thử trước hạn một microgiây, đúng hạn và sau một microgiây. Dọn lặp và gửi lại yêu cầu chỉ trả trạng thái đã thu hồi, không gia hạn hoặc ghi lại nhật ký.
- Dùng cùng dấu cài đặt cho ba thiết bị cùng hồ sơ, một máy ghép lại với đồng ý mới. Dọn đúng cặp của máy cũ. Kiểm tra nguyên trạng biên nhận xóa chờ, từng ACK, quyền trên hai máy còn lại và một mã chưa dùng. Riêng ca quản lý vượt 90 ngày dùng bốn lần làm mới trước mỗi hạn, sau dọn vẫn tra được danh tính.
- Giữ lại khi mất hoặc trùng liên kết, đang chờ đồng ý, sai trẻ, chủ hoặc vai trò, máy active, refresh hết hạn hoặc mốc thu hồi thiếu, bằng 0 hay trước lúc ghép. Kiểm tra riêng nhật ký thu hồi muộn hơn lúc ngừng thông tin xác thực.
- Cố tình gây lỗi khi xóa bản ghi ghép và thử trường hợp SQLite bỏ qua một dòng. Kiểm tra hoàn tác, thử lại và kiểm tra khóa ngoại. Chạy ASGI lúc khởi động và dọn định kỳ hai máy sau khi worker đã chạy, không phát sinh yêu cầu mạng. Nhảy UTC trước monotonic trả deferred, sau khi hai mốc khớp thì dọn được.

| Lượt | Kết quả |
|---|---|
| RED | 7 lỗi và 12 đạt trong 12,29 giây. Bản ghi quá hạn còn ở cả hai bảng. Không chạm trigger ngăn xóa. Đã thay cách so sánh để pytest không in dữ liệu hàng tổng hợp khi thất bại. |
| GREEN | 19/19 đạt trong 10,16 giây. |
| Hồi quy nhóm | Thêm ba ca kiểm tra bốn lần refresh, dọn định kỳ và thiếu dòng trong giao dịch. Nhóm 209/209 đạt trong 89,54 giây. |
| Kiểm tra hồ sơ | 23/23 đạt trong 1,67 giây với test_delivery_trace.py, test_spec_kit_checkout.py và test_privacy_inventory.py. Đối chiếu 27 liên kết nội bộ mới. |
| Hồi quy đầy đủ | 1.182 đạt, 0 lỗi, 28 bỏ qua trong 231,29 giây, mã 0. Gồm 26 ca cần Windows và hai ca trình duyệt Linux cô lập chưa chạy. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_consent_retention.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_consent_retention.py tests/integration/test_device_revocation.py tests/integration/test_retention_lifecycle.py tests/integration/test_server_command_retention.py tests/integration/test_deletion.py tests/integration/test_deletion_receipt_lifecycle.py tests/integration/test_consent_reconnect.py tests/integration/test_enrollment.py tests/integration/test_control_consent.py tests/integration/test_child_consent.py tests/unit/test_retention_scheduler.py tests/contract/test_privacy_inventory.py tests/contract/test_delivery_trace.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

SHA-256 danh sách `shasum -a 256` theo thứ tự server/events.py, server/retention.py và tệp kiểm thử là `420edc14cf09a39223a77a9ea8296f13b54b6eb68b1b0b2d71024d59877adc66`. Dựng và cài thử wheel Python ngoại tuyến, đối chiếu 180 tệp. SHA-256 `87b05dce37a204599a99709853f2fd6db9713a0604fafff8ada7f2c49cf99fe3`. Gói Agent r12 không chứa mã Server.

**Giới hạn.** Mốc 90 ngày là điều kiện chọn bản ghi. Thực thi ở lần dọn hợp lệ kế tiếp. Không chứng minh đồng hồ sau khởi động lại, xóa vật lý trong WAL hoặc snapshot. Quan hệ SQLite phải nguyên vẹn. Biên nhận cũ xác thực mã, chủ và trẻ nhưng không ràng buộc mật mã UUID thiết bị. Tráo trực tiếp hai liên kết cùng hồ sơ vẫn có thể làm dọn sai. Còn cần đánh giá độc lập cách bảo vệ và chuyển đổi dữ liệu cũ. Mã chưa dùng có hiệu lực 10 phút, thời hạn dọn bản ghi chưa được quyết định. Khi đã xóa digest, không có bằng chứng để loại trừ việc sinh ngẫu nhiên lại cùng chuỗi trong tương lai. Giữ mở PQG, T086 và nghiệm thu độc lập.

## Thu hồi thiết bị từ Dashboard

**PARTIAL · P1 và P4 bàn giao.** T011/T022 (FR/AC-031 và 041), T015/T026 (039), T056/T064 (011), T075/T082 (029), T077/T084 (034). M12, Q4-B/C/G/I, 2C-10/13/14/15/18/25. Đối chiếu [UC16](../../design/USE-CASES.md#uc16--thu-hồi-safe-stop-và-uninstall). Đầu vào [792ba64](https://github.com/techeback-ctrl/OpenGuard/commit/792ba64767dde1318d3fae7fdf567856b6e0892c) trên `codex/ogk-handover-19899db`, thử ngày 13-12-2026 giờ Việt Nam.

### Cách kiểm tra

Sau khi đăng nhập Server Lab đầy đủ, mở **Thu hồi thiết bị** trên thẻ đúng máy. Đối chiếu mã thiết bị và hồ sơ, đánh dấu xác nhận rồi chọn **Xác nhận thu hồi**. Chỉ máy đó đổi trạng thái. Mở **Lịch sử thay đổi** để kiểm tra người thực hiện, phạm vi, IP nguồn, thời điểm và trạng thái trước/sau. Người sở hữu có thể dừng quyền ngay cả khi mất biên nhận, máy đang ngoại tuyến hoặc thông tin xác thực hết hạn.

- [Biểu mẫu](../../../server/dashboard_views.py) và [xử lý trang](../../../server/static/dashboard.js) tách hành động này khỏi tạo mã, quản lý phiên web và xóa lịch sử. Khi thu gọn, chuyển thẻ trình duyệt hoặc rời trang, bỏ xác nhận cũ. Trang sau khi thu hồi không hiển thị lệnh và chỉnh sửa chính sách cho máy đó.
- [Đầu vào HTTPS](../../../server/device_revocation_api.py) yêu cầu cùng nguồn, CSRF, biểu mẫu đúng hai trường và xác nhận tường minh. [Giao dịch SQLite](../../../server/device_revocation.py) tra vai trò và quyền sở hữu, đánh dấu thiết bị và thông tin xác thực, bỏ digest truy cập, mã web và thu hồi phiên trẻ đúng máy. Ghi một thay đổi F4, mã hóa theo phạm vi và mục đích. Ba POST đồng thời chỉ có một thay đổi. Lỗi tại bước ghi nhật ký hoàn tác toàn bộ. Chạy refresh đồng thời không khôi phục quyền sau commit.
- [Nhật ký](../../../server/audit.py) giữ cùng giới hạn 90 ngày và [danh mục](../../../PRIVACY.md#thu-hồi-quyền-từng-thiết-bị). Đã thử tráo hai trường mã hóa, hết hạn trừ một microgiây và đúng hạn. Gửi lại sau khi dọn nhật ký không tạo lại bản ghi. Không mở rộng bảy trường hoặc chín loại ActivityEvent.
- Kiểm tra một sự kiện mã hóa trước và sau khi thu hồi, nội dung trong DB không thay đổi. Lô mới và lô gửi lại bị từ chối. Một ca khác xác nhận mốc xóa và ACK vẫn chờ, không coi thu hồi là xóa. Thiết bị mới không được dùng để xác nhận thay cho thiết bị đã thu hồi.

### Kết quả thực thi

macOS 26.6 arm64 25G72, Python 3.14.5, SQLite 3.54.1, pytest 9.2.0, Uvicorn 0.56.0, cryptography 51.0.1. Tài khoản và hoạt động tổng hợp. [Kiểm thử HTTPS, Chrome và Core](../../../tests/integration/test_device_revocation.py) dùng hồ sơ tạm, loopback và cơ sở dữ liệu riêng.

| Lượt | Kết quả thực tế |
|---|---|
| RED ban đầu | 10 lỗi trong 6,00 giây. Dashboard thiếu biểu mẫu. Chín ca POST dừng tại kiểm tra Cache-Control của đường dẫn chưa có. |
| Trong khi tích hợp | 5 lỗi, 5 đạt. Thiếu ô xác nhận bắt buộc. Bốn ca đọc lịch sử trả 503 do bên ghi và bên đọc chưa dùng cùng khóa dẫn xuất. Dùng chung khóa theo mục đích và dữ liệu xác thực gắn mã, hồ sơ, thiết bị, trường. |
| GREEN | 10/10 trong 8,09 giây. Sau khi thêm Chrome, bảo toàn dữ liệu và kiểm tra tráo trường, 13/13 trong 8,86 giây. |
| RED và GREEN trên Chrome | Ở 390 × 844, đóng phần thu hồi vẫn giữ dấu xác nhận. Lỗi trong 2,38 giây. Sau sửa, ca này đạt trong 2,47 giây, gồm đăng nhập qua mật khẩu, ghép, kiểm tra biểu mẫu, mô phỏng sự kiện ẩn trang, thu hồi và mở lịch sử. |
| Kiểm tra Core | Ca riêng đạt trong 2,92 giây. Khi đang khóa thủ công, thu hồi từ phiên phụ huynh làm WSS mất quyền. Core thử làm mới đúng một lần, chuyển sang yêu cầu xác thực lại. Lần quan sát tiếp theo cho thấy không thu thập, không nhận thêm lệnh, quyết định ứng dụng và DNS về trạng thái an toàn, giữ số mục chờ đồng bộ. |
| Nhóm liên quan | 92/92 trong 73,47 giây, gồm 15 ca mới. `node --check server/static/dashboard.js` đạt. |
| Hồi quy cuối | 1.089 đạt trong 296,84 giây, 0 lỗi. Bỏ qua 26 ca Windows và hai ca DNS cần trình duyệt Linux cô lập. Bốn tệp trong `tests/contract` gồm test_delivery_trace, test_spec_kit_checkout, test_privacy_inventory và test_agent_inventory đạt 40/40. |
| Gói | `tests/lab/check_installed_wheel.py` xác minh 179 tệp, SHA-256 wheel `0f331255a70e0a28eebbaf6f588b43bcbfbc75c6d9b09f9e0c7af899d125dceb`. [Gói giao diện r9](../windows-agent-package/README.md#bản-r9-cho-nhật-ký-thu-hồi-thiết-bị) đã đối chiếu riêng. |

```bash
python -B -m pytest -p no:cacheprovider -q tests/integration/test_{device_revocation,control_consent,managed_commands,ownership,parent_auth_browser,dashboard_browser,deletion,child_web_session,audit,request_activity,product_journey}.py tests/unit/test_audit_ipc.py tests/unit/test_agent_bundle.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

SHA-256 của danh sách SHA-256 xếp theo đường dẫn `LC_ALL=C` cho 11 tệp mã và kiểm thử thay đổi là `63cb2ffd424fab451d43ae37ebdecc2ee66b00c37d0133b7eeb08517c9dc38c5`. Tối đa 327 dòng/tệp và 36 dòng/hàm theo AST Python. [Hợp đồng kiểm thử](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#thu-hồi-một-thiết-bị-trong-lab--m12-và-q4-i) chỉ áp dụng cho Lab hiện tại.

**Giới hạn.** Lần thử Core dùng IP giả lập, đồng hồ và mẫu hiển thị điều khiển được, thay thế Named Pipe, ACL, DPAPI và chưa đo thời gian dừng trên máy thật. Khi offline, quyền theo cache cũ tối đa 72 giờ từ lần xác thực chính sách gần nhất. Dashboard chưa có xác nhận máy đã dừng. Chưa xác minh khôi phục hệ điều hành, gỡ và ghép lại, xử lý ACK xóa của máy mất liên lạc. Lượt sau kiểm tra riêng [dọn biên nhận đồng ý trên Server](#dọn-biên-nhận-đồng-ý-sau-thu-hồi). Chưa có kiểm tra độc lập. Không mở LAN, CI hay triển khai. Giữ các điều kiện A03, Q2, Q4, PQG và T086.

## Quyền điều khiển trong phiên đang mở

**PARTIAL · P1 và P4 bàn giao.** Mốc đầu [8257f59](https://github.com/techeback-ctrl/OpenGuard/commit/8257f594a394ca049afe5977f8f4d4191af4be9a), nhánh `codex/ogk-handover-19899db`, ngày 13-12-2026 giờ Việt Nam. T010/T021 (FR/AC-009), T011/T022 (041), T015/T026 (039), T055/T063 (010), T056/T064 (011), T059/T067 (032). Q2, Q4-B/C/D/E/I, các phần liên quan của 2C-09/10/13/18, 2D.1-05/06/09 và 2D.2-23. Đo hành vi từ chối và đối chiếu lệnh. Chưa đo ngưỡng áp dụng chính sách hoặc lệnh trên máy đích.

### Quyền điều khiển và xác nhận

[Kiểm tra danh tính](../../../server/device_auth.py) dùng cùng giao dịch với thao tác được bảo vệ. Thiết bị cần đúng token, trạng thái, thời hạn và biên nhận ghép máy. Phụ huynh cần đúng quyền sở hữu, thiết bị hoạt động, thông tin xác thực làm mới còn hiệu lực và biên nhận hợp lệ khi đọc hoặc cập nhật chính sách, phát lệnh hoặc duyệt cấp thêm quyền. Dùng lại liên kết đã có. Không thay TTL, schema hay quy tắc lưu trữ.

- [Heartbeat](../../../server/devices.py) và [chính sách](../../../server/policy.py) trả 401 khi mất liên kết, sai xác thực AES-GCM hoặc đổi chủ trong DB thử. Không cập nhật lần cuối trực tuyến, trả lệnh chờ hay giải mã chính sách. Phụ huynh thiếu quyền nhận 403, không có phiên bản, lệnh hoặc nhật ký mới. Máy khác cùng hồ sơ còn quyền tiếp tục hoạt động.
- [Kênh phiên bản](../../../server/device_channel.py) và [kênh lệnh](../../../server/command_channel.py) từ chối nâng cấp WSS khi thiếu quyền. Kênh phiên bản cũng chặn Authorization lặp và chuỗi truy vấn. Sau lời chào, kiểm tra lại cả khi tiếp tục với danh sách trống. [Giao lệnh và nhận ACK](../../../server/commands.py) kiểm tra riêng từng giao dịch. Mất quyền khi chờ hoặc không có lưu lượng dẫn tới mã đóng 1008 khi kiểm tra lại. Nếu chỉ hết hạn chờ phản hồi trong phiên hợp lệ, mã đóng là 1013.
- Khi biên nhận bị mất sau khi hiệu lực cộng 900 giây đã ghi trên Agent, ACK lệnh bị từ chối. Server vẫn ghi queued, ACK trống và báo kết quả chưa chắc chắn. Sau khi bộ thử đặt lại **đúng bản ghi gốc**, phiên tiếp theo đối chiếu lệnh cũ. Agent hết ACK chờ và tổng cộng vẫn là 900 giây. Đây là phép tiêm lỗi trên dữ liệu tổng hợp. Không có cơ chế tự khôi phục sự đồng ý.
- Giữ đường [ACK xóa dữ liệu](../../../server/deletion.py) tách biệt. Thử đối chiếu một ACK tổng hợp đã cam kết khi mất liên kết quản lý nhưng token vẫn hợp lệ. Kiểm tra riêng thu hồi, sai thiết bị và sai mốc trong [bộ thử xóa](../../../tests/integration/test_deletion.py). Không tuyên bố Agent đã xóa dữ liệu trên Windows.

### Bằng chứng chạy cục bộ

macOS 26.6 arm64 25G72, Python 3.14.5, SQLite 3.54.1, pytest 9.2.0, Uvicorn 0.56.0, cryptography 51.0.1. HTTPS/WSS và SQLite thật trên loopback. Tài khoản, khóa, đồng hồ cho ca biên và tác động lệnh là dữ liệu thử. [Kiểm thử mới](../../../tests/integration/test_control_consent.py) cùng nhóm liên quan chạy bằng lệnh sau.

```bash
python -B -m pytest -p no:cacheprovider -q tests/integration/test_{control_consent,commands,server_command_retention,agent_credentials,heartbeat,child_consent,dashboard_policy,requests,consent_reconnect,deletion,product_journey}.py tests/contract/test_device_auth.py tests/lab/test_asgi_wss.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

| Lượt | Quan sát |
|---|---|
| RED ban đầu | 18 lỗi, 3 đối chứng đạt trong 10,65 giây. Server vẫn trả 200, tạo chính sách 201, nhận lệnh 202, cho phép kết nối hoặc xác nhận lệnh khi phải từ chối. |
| RED khi chờ tiếp tục phiên và ACK | 2 lỗi, 2 đối chứng đạt trong 22,97 giây. Mất quyền vẫn trả 1013. |
| GREEN ban đầu | 25/25 trong 33,15 giây. Nhóm liên quan 162/162 trong 83,87 giây. Hồi quy bắt đầu trước phần bổ sung có 1.072 đạt, 28 bỏ qua, không dùng làm kết quả cuối. |
| RED, GREEN bổ sung | Khi thông tin xác thực làm mới hết hạn hoặc bị thu hồi, hai ca đều nhận 202 thay vì 403. Sau khi dùng chung kiểm tra đích, cả hai đạt trong 1,80 giây. |
| Nhóm sau chỉnh sửa | 164/164 trong 153,71 giây, gồm 27 ca mới. |
| Hồi quy cuối | 1.074 đạt trong 286,33 giây, 0 lỗi. Bỏ qua 26 ca cần Windows và 2 ca DNS cần trình duyệt Linux cô lập. Chạy riêng `tests/contract/test_delivery_trace.py` và `tests/contract/test_spec_kit_checkout.py` đạt 5/5. |
| Đóng gói Python | `tests/lab/check_installed_wheel.py` xác minh 177 tệp và cài ngoại tuyến. SHA-256 wheel `0b3bb85c402600c2e7c85d7b2abc8e325af8a47867b483cfe7c63ff79c3df38d`. |

Các phép thử cũ nay truyền bộ xác minh thật. Khi đổi chủ, [lệnh và heartbeat](../../../tests/integration/test_commands.py) phải từ chối ngay trước khi tra lịch sử phát lệnh. Sau khi phục hồi chủ gốc, vẫn kiểm tra chữ ký người phát bị tráo. [Bộ thử lưu trữ](../../../tests/integration/test_server_command_retention.py) trước đây phát lệnh trước ngày ghép. Nay ghép trước lúc phát lệnh và làm mới hợp lệ bốn lần để kiểm tra ACK ở sát mốc 90 ngày. Giữ nguyên phép đo lệch một microgiây. Trong lần RED, pytest hiển thị một token giả lập của DB tạm ở biểu thức thất bại. Đã tách biểu thức ra khỏi câu khẳng định, không lưu giá trị hoặc log thô.

Mười bốn tệp Python thay đổi, tối đa 333 dòng/tệp và 36 dòng/hàm. SHA-256 của danh sách SHA-256 các tệp Python thay đổi xếp theo đường dẫn bằng `LC_ALL=C` là `cd1975cc39e33269b57b9df96ccd85b7b93d3110fddaa4d397f6292b87c58c73`. Còn nghiệm thu trên Windows Client, quyền khi mất mạng và thu hồi thực, khả năng khôi phục, vòng đời khóa và đánh giá độc lập. Không mở LAN, chạy CI, triển khai hoặc bật hạn chế hệ điều hành.

## Quyền đọc của trẻ và thiết bị

**PARTIAL · P4 bàn giao.** Bản gốc [634254c](https://github.com/techeback-ctrl/OpenGuard/commit/634254c27392f8a4285d673b0801dcc40a9aec23), nhánh `codex/ogk-handover-19899db`, 13-12-2026 giờ Việt Nam. Q4-B/C/E, các phần liên quan của 2C-06/30 và 2D.1-05/06/07/08. T010/T021 (FR/AC-009), T011/T022 (041), T013/T024 (037), T015/T026 (039), T016/T027 (040), T054/T062 (003), T072/T079 (005), T074/T081 (028), T076/T083 (030) và T077/T084 (034). Chỉ dùng dữ liệu, khóa và tài khoản tổng hợp, DB tạm, HTTPS và WSS trên loopback. macOS 26.6 arm64 25G72, Python 3.14.5, SQLite 3.54.1, pytest 9.2.0, cryptography 51.0.1, Uvicorn 0.56.0.

### Lỗi và phạm vi sửa

[Kiểm tra đồng bộ](#xác-minh-đồng-ý-khi-kết-nối-lại) đã từ chối lô khi hồ sơ đổi chủ. Tuy vậy, cùng thiết bị vẫn có thể xin mã web mới và đọc báo cáo. Khi bản ghi đồng ý mất hoặc sai dữ liệu xác thực AES-GCM, mã chờ vẫn đổi được thành phiên và phiên cũ vẫn đọc được dữ liệu. Một trình duyệt mất quyền còn có thể gửi yêu cầu nhắm đến thiết bị khác cùng hồ sơ đang có quyền.

- [Cấp mã và đổi mã](../../../server/child_web.py) kiểm tra lại [biên nhận gốc](../../../server/enrollment.py) trong từng giao dịch. Khi từ chối đổi mã, không cấp cookie phiên và không thay thế phiên cũ. Không thay đổi hạn mã 120 giây hoặc phiên 12 giờ.
- [Phiên web](../../../server/child_web_state.py) gắn với thiết bị đã cấp phiên, trẻ và phụ huynh. Kiểm tra liên kết và biên nhận trước khi đọc. Khi gửi yêu cầu, xác minh riêng cả máy cấp phiên và máy đích. Cho phép phiên còn đúng liên kết danh tính đăng xuất theo CSRF dù mất biên nhận.
- [Báo cáo tổng hợp](../../../server/reports.py), [báo cáo chi tiết](../../../server/report_details.py), [lịch sử](../../../server/audit.py) và [yêu cầu](../../../server/requests.py) dùng cùng [kiểm tra thiết bị](../../../server/events.py) với đồng bộ khi nhận token thiết bị. Trả 401 cho token mất quyền, 403 cho phiên trẻ bị từ chối. Thiếu bộ xác minh cũng bị từ chối. Giữ nguyên quyền phụ huynh và luồng ACK xóa, không thêm trường, log hay dữ liệu lưu.

### Lượt chạy

Dùng `python -B -m pytest -p no:cacheprovider -q` với `--tb=short --show-capture=no`. [Tệp kiểm thử mới](../../../tests/integration/test_child_consent.py) kiểm tra bảy đường đọc web của trẻ và năm API đọc từ thiết bị. Một phép đối chứng ghi nhận giải mã báo cáo, yêu cầu và nhật ký khi đúng quyền, sau đó kiểm tra cả ba không hề giải mã dữ liệu nghiệp vụ khi biên nhận hỏng.

| Lượt | Kết quả |
|---|---|
| RED · 20 ca ban đầu | 18 lỗi, 2 đạt trong 7,95 giây. Nhận HTTP 200 hoặc chuyển hướng 303 ở các ca đáng lẽ từ chối. Đổi chủ sau khi đã cấp mã và đăng xuất khi mất biên nhận là hai đối chứng đạt sẵn. |
| GREEN · cùng nhóm | 20/20 đạt trong 7,71 giây. |
| Nhóm tích hợp bên dưới | 137 đạt và một lỗi fixture do thiếu policy_id trong phép đối chứng giải mã. Lấy ID đúng từ phiên bản đã lưu trong SQLite. Chạy lại riêng đạt 1/1, cả nhóm đạt 138/138 trong 65,61 giây. |
| Đóng gói Python | `tests/lab/check_installed_wheel.py` kiểm tra đủ 177 tệp và cài ngoại tuyến trong môi trường riêng. SHA-256 wheel `014403ffb33d13cce6843d4821a83564792335f98a55b3d14ab7c862737764b3`. |
| Hồi quy toàn bộ · thêm `-ra` | 1.021 đạt trong 165,72 giây, 0 lỗi. Bỏ qua 26 ca Windows và hai ca cần trình duyệt Linux cô lập. Kiểm tra riêng liên kết task và Spec Kit đạt 5/5. |

```bash
python -B -m pytest -p no:cacheprovider -q tests/integration/test_{child_consent,child_web_session,child_web_browser,consent_reconnect,report_ui,report_browser,requests,requests_browser,requests_auth_browser,request_activity,audit,audit_browser,offline_sync,deletion,server_runtime,product_journey}.py tests/contract/test_delivery_trace.py --tb=short --show-capture=no
```

Tám tệp Python thay đổi, tối đa 171 dòng/tệp và 25 dòng/hàm. SHA-256 của danh sách SHA-256 xếp theo đường dẫn bằng `LC_ALL=C` là `d5015c48f254a23f12a672fddff5eed60abc4486cbb0d03fdfa7532a00a38d5f`. Việc đổi chủ trong bài thử là thay đổi dữ liệu tổng hợp để kiểm tra quyền, không cung cấp chức năng chuyển chủ. Chưa nghiệm thu toàn bộ kênh điều khiển, vòng đời thu hồi và cấp lại, Windows Client hoặc review độc lập. Không chạy CI hay triển khai.

## Thời hạn sau khi đổi token

**PARTIAL · P1 và P4 bàn giao · T015/T026 · FR-039/AC-039.** Theo [Q4-B](../../../specs/001-openguard-kids-mvp/clarifications.md#q4-aj--owner-approved-design-2026-12-07), 2C-09/10/18, 2D.1-08 và phần liên quan 2D.3-16/21. Đầu vào [98bbafc](https://github.com/techeback-ctrl/OpenGuard/commit/98bbafc534bbd2c839360b4f951e43877929a3ca), nhánh `codex/ogk-handover-19899db`. Ngày 12-12-2026 UTC, macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. Dữ liệu và khóa tổng hợp, đồng hồ điều khiển trong tiến trình thử, Uvicorn HTTPS/WSS trên loopback.

[Server](../../../server/device_auth.py) trước đây chỉ đổi digest. Token mới vẫn hết hạn theo ngày [ghép thiết bị](../../../server/enrollment.py), khiến cả access token vừa cấp cũng có thể ngừng hoạt động sớm. Nay cùng một giao dịch xác thực thông tin cũ, kiểm tra đồng ý, thay digest và đặt hạn mới 30 ngày, hủy access cũ và tạo access mới 15 phút. Chỉ trả cặp mới sau commit. Dùng chung hằng số với lần cấp đầu. Không gia hạn khi chỉ đọc, khi gửi token cũ, sai thiết bị, thiếu đồng ý, đã thu hồi hoặc đã hết hạn. Không hồi sinh thông tin xác thực hết hạn trước bản sửa.

[Chín ca với đồng hồ giả lập và một ca qua mạng cục bộ](../../../tests/integration/test_refresh_deadline.py) kiểm tra trước hạn một microgiây, đúng hạn, mở lại DB, đổi tiếp sau mốc hết hạn ban đầu và bốn lượt cạnh tranh chỉ một thành công. Khi ép lỗi chèn access, cả hai hạn vẫn giữ nguyên, token cũ vẫn dùng được để thử lại. Ca HTTPS ghép bằng đồng hồ lùi 29 ngày rồi đổi qua giao thức có pin với giờ Server thật. Cả hai hạn bắt nguồn từ cùng một thời điểm trong khoảng gửi và nhận. WSS từ chối access cũ, chấp nhận access mới.

Dùng `python -B -m pytest -p no:cacheprovider -q` và `--tb=short --show-capture=no`. Dòng có cùng phạm vi không cộng dồn.

| Lượt | Kết quả |
|---|---|
| RED · chín ca SQLite | 4 lỗi, 5 đạt trong 0,64 giây. Hạn cũ không đổi sau các lần xoay thành công. |
| GREEN · cùng ca | 9 đạt trong 0,99 giây. |
| Nhóm bên dưới, gồm ca HTTPS bổ sung | 109 đạt, một lỗi sau 47,36 giây. `test_refresh_rotation_and_wss_revocation` chờ bắt tay WSS 5 giây khi kiểm tra từ chối sau thu hồi và hết thời gian. Chạy lại riêng đạt 1/1 trong 0,70 giây. Chạy lại cả nhóm đạt 110/110 trong 40,58 giây. Không đổi timeout hay mã nguồn giữa các lượt. Thử riêng thêm 5 lần trong các tiến trình pytest khác nhau, cả 5 đạt trong 0,60–0,93 giây mỗi lần. Chưa xác định nguyên nhân lần hết thời gian. |
| Hồi quy toàn bộ · thêm `-ra` | 863 đạt và 28 bỏ qua trong 223,97 giây. Hai ca DNS trình duyệt cần Linux cô lập, 26 ca cần Windows. Kiểm tra riêng chỉ mục `tests/contract/test_delivery_trace.py` đạt 3/3. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/contract/test_device_auth.py tests/integration/test_{refresh_deadline,agent_credentials,consent_reconnect,enrollment,heartbeat,commands,pin_rotation,server_runtime}.py tests/contract/test_delivery_trace.py --tb=short --show-capture=no
```

SHA-256 của danh sách SHA-256 và đường dẫn ba tệp Python thay đổi, sắp theo đường dẫn với `LC_ALL=C`, là `791d8a9ea5914fd6f6ad994a4545bb16301a94309e883bfd80b6b118334cd066`. Không đổi schema, wire hay thời hạn đã duyệt. Chưa nghiệm thu DPAPI, khôi phục khi mất phản hồi đổi token, thu hồi và ghép lại trên Windows Client, LAN hoặc đánh giá độc lập. Không chạy CI hoặc triển khai.

## Xác minh đồng ý khi kết nối lại

**PARTIAL · P1 và P4 bàn giao.** Đầu vào [c4f57d8](https://github.com/techeback-ctrl/OpenGuard/commit/c4f57d82b73408d7471516a03b9090e0d345408a), nhánh `codex/ogk-handover-19899db`, ngày 12-12-2026 UTC. Q2 và Q4-B/C/E, các phần liên quan của T010/T021 (FR/AC-009), T015/T026 (039), T016/T027 (040), T054/T062 (003), T057/T065 (012) và T076/T083 (030). Đối chiếu các [trường Server](../../../PRIVACY.md#server-sqlite-columns-in-the-lab), các trường hợp 2D.1-05/06/08 và 2C-10 trong phạm vi xác thực.

### Hành vi quan sát được

- [Kiểm thử kết nối lại](../../../tests/integration/test_consent_reconnect.py) dùng SQLite thật, TLS loopback có CA tạm và kiểm tra pin. Mở cùng DB với khóa mã hóa đồng ý khác. Agent dừng sau GET `/events/state` và giữ một sự kiện trong hàng đợi. POST trực tiếp và làm mới thông tin xác thực đều bị từ chối. Trả lại khóa đúng và gọi trực tiếp API làm mới với token cũ thành công. Nếu Core đã nhận 401 cả ở bước làm mới, trình quản lý phiên chuyển sang `reauthorize`. Phép thử không chứng minh Agent tự khôi phục trong cùng tiến trình. Hàng đợi về 0 sau ACK, Server có đúng một hoạt động, một biên nhận lô và một biên nhận sự kiện.
- Đổi chủ hồ sơ sau khi GET thành công nhưng trước POST. Server trả 401, cả ba bảng trên vẫn trống. Với lô đã nhận trước đó, việc gửi lại khi biên nhận đồng ý không còn hợp lệ bị từ chối trước khi trả ACK cũ. Không giải mã biên nhận cho token lạ, thiết bị bị thu hồi hoặc yêu cầu làm mới sai thiết bị. Các lỗi trả nội dung chung.
- [Xác minh trong giao dịch](../../../server/enrollment.py) yêu cầu đúng một liên kết thiết bị, đúng hồ sơ, vai trò và chủ sở hữu hiện tại, đã tiêu thụ mã, không còn đồng ý chờ. AES-GCM dùng digest mã ghép nối làm dữ liệu xác thực bổ sung. Đối chiếu đúng bốn trường, hiệu lực mã 10 phút tại thời điểm ghép và thời điểm ghép không nằm trong tương lai. Mã đã hết hạn không hủy sự đồng ý đã ghi. Không có bộ xác minh thì [đồng bộ](../../../server/events.py) và [làm mới](../../../server/device_auth.py) từ chối.
- [Kiểm thử yêu cầu](../../../tests/integration/test_request_activity.py) từ Agent và phiên web của trẻ. Khi mất liên kết, không tạo yêu cầu hoặc sự kiện mới. Nếu yêu cầu đã chờ, duyệt thêm giờ trả 409, trạng thái vẫn chờ, không tạo lệnh, không ghi sự kiện cấp giờ. Kiểm tra cùng giao dịch trước khi cấp giờ hoặc đổi luật, không thay đổi cách xử lý xóa và ACK xóa.

### Nhật ký cục bộ

macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0, cryptography 51.0.1 và Uvicorn 0.56.0. Chỉ dùng tài khoản, sự kiện, khóa và hồ sơ tổng hợp. Chạy `python -B -m pytest -p no:cacheprovider -q` với `--tb=short --show-capture=no`. Phạm vi giữa các lượt có giao nhau.

| Lượt | Kết quả |
|---|---|
| RED · `tests/integration/test_consent_reconnect.py` và `test_request_activity.py::test_request_uploads_require_current_consent` | 19 lỗi, 1 đạt trong 8,47 giây. Server nhận sai lô với khóa sai hoặc khi đổi chủ. Ca mã đã hết hạn sau ghép hợp lệ vẫn hoạt động. |
| GREEN · cùng nhóm | 20 đạt trong 8,97 giây. Nhóm tích hợp ở dưới đạt 135 bài trong 51,37 giây trước khi thêm ca duyệt muộn. |
| RED · `test_request_activity.py::test_pending_grant_rechecks_consent_before_new_activity` | HTTP 200 thay vì 409. Lần đầu 2,28 giây. Sửa tên bảng trong xác nhận cuối và chạy lại vẫn lỗi cùng hành vi trong 0,80 giây. |
| GREEN · nhóm tích hợp sau sửa | 136 đạt trong 51,40 giây. Hai fixture kiểm thử dọn dữ liệu dùng thời điểm ghép trước mốc tải giả lập. Kiểm thử hợp đồng v3 khai báo trực tiếp phạm vi thiết bị thử do schema này chưa có bảng liên kết. |
| Hồi quy toàn bộ · thêm `-ra` | 853 đạt, 28 bỏ qua trong 187,00 giây. Có 26 ca cần Windows và hai ca DNS trình duyệt trên Linux cô lập. Chạy lại `tests/contract/test_delivery_trace.py` sau cập nhật chỉ mục, 3/3 đạt. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/contract/test_device_auth.py tests/contract/test_delivery_trace.py tests/integration/test_{consent_reconnect,request_activity,enrollment,offline_sync,agent_credentials,retention_lifecycle,report_ui,deletion,deletion_receipt_lifecycle,requests,server_runtime}.py --tb=short --show-capture=no
```

SHA-256 của danh sách SHA-256 và đường dẫn 14 tệp Python thay đổi, sắp theo đường dẫn với `LC_ALL=C`, là `642b7aaa8e60190b7520f12f783697f9859604f3a8cabb2f9d59b44410c19aae`. Không ghi token, nội dung hoạt động, DB hoặc khóa vào hồ sơ.

**Giới hạn.** Đây là kiểm tra tại các giao dịch nêu trên. Biên nhận cũ liên kết với `device_id` qua bảng, chưa có ràng buộc mật mã trực tiếp chống tráo hai liên kết hợp lệ của cùng một hồ sơ. Chưa chứng minh mọi hoạt động bắt đầu sau ghép, vòng đời thu hồi và lưu đồng ý, tất cả tuyến đọc, đối chiếu cả bảy khóa khi khởi động, liên máy, Windows Client hay đánh giá độc lập. Không thay schema, TTL, định dạng truyền hoặc gói Agent. Không chạy CI, triển khai hoặc đóng gate.

## Historical Linux evidence

Date: 2026-12-10 UTC+7. Branch: `001-openguard-kids-mvp`.
Baseline: [c472c06](https://github.com/techeback-ctrl/OpenGuard/commit/c472c06540a3c1bbe07fd10f7d81b0c77aca00f8).
Related existing tasks T010/T015/T021/T026; FR-009/AC-009 and FR-039/AC-039; case mappings 2D.1-05/06/08, 2D.3-14/15/16/21, 2C-09/10/18 where exercised. This is scoped server/lab evidence, not full product/native AC closure.

## Actual hosted evidence

| Commit | GitHub Actions run | Outcome |
|---|---|---|
| c472c06 | [48492534716](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48492534716) | 161 passed in 6.11 s; prior regression only |
| 10f9ff8 | [48499463430](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499463430) | 175 passed in 10.61 s; real enrollment integration |
| 676c9be | [48499734976](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499734976) | 175 passed in 14.28 s; static crypto lock |
| 8025a33 | [48499770664](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499770664) | RED: 3 failed, 175 passed; malformed Unicode CSRF, corrupted consent and changed consent actor |
| 8768a96 | [48499832936](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499832936) | GREEN: 178 passed in 15.82 s; job 148991089932 success |
 
Runner Ubuntu 24.04, CPython 3.13.18, SQLite real database, disposable localhost CA, Uvicorn HTTPS/WSS, synthetic parent session seeded in DB. Command: `python -m pytest -q`, executed as unprivileged runner user inside a network namespace with only loopback enabled. No production listener, real child data, OS restriction, deployment or main change. Test code: [tests/integration/test_enrollment.py](../../../tests/integration/test_enrollment.py).

Verified: issue/enroll through HTTPS, one-time code/expiry and replay, ownership/role/session/CSRF denial, AES-GCM consent and tamper rejection, transaction rollback/concurrency, digest persistence, refresh rotation and exact expiry, device mismatch/revocation, WSS token authorization and refusal. WSS still sends a one-shot policy-version message; client certificate pinning on the same authenticated WSS connection is not yet verified in this increment. RED output contained disposable synthetic token values via pytest assertion introspection; subsequent commit cec342f changes that assertion to a fixed failure message. No real credentials were used. Do not reproduce token values from the log.

## Crypto dependencies

[Linux CP313 candidate lock](requirements-linux-cp313.lock) records the three exact wheel hashes obtained in run 48499463430; that run compared wheel digests to PyPI metadata, queried OSV (no matches returned), and installed with require-hashes. Static lock install and pip check succeeded in run 48499832936. Independent publisher attestation review, other platform locks and release acceptance remain open. No dependency risk is self-approved.

## Boundary / next gate

Server integration and regression PASS for the covered synthetic lab cases. Do not tick all T010/T015/T021/T026 or AC-009/AC-039 based only on this receipt: actual parent login/CSRF issuance, device enrollment UI/DPAPI, approved Windows client lab, refresh-loss recovery, production rate limiting and consent lifecycle/audit acceptance remain open. No independent reviewer approval. Preserve T001/T002 and affected privacy/safety/architecture blockers. Next increment: WSS same-connection CA/hostname/TLS/pin verification before any credential, then authenticated heartbeat and policy synchronization with scoped integrity/version checks. No real device enforcement.
