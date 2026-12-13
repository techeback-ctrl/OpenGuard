# Windows Agent — product integration (hosted Lab candidate)

## Vòng đời Service với Core LAN

**PARTIAL.** **P1 và P3 bàn giao.** T009/T020, T010/T021, T014/T025, T015/T026, T016/T027 và T086. FR/AC-008, 042, 009, 038, 039 và 040. Q4-B/D/E, 2D.2-01/02/03/04/05. Ngày 13-12-2026 giờ Việt Nam, từ [02cf0a2](https://github.com/techeback-ctrl/OpenGuard/commit/02cf0a261d25fc274d06eec91dc8d17fad3613bb) trên `codex/ogk-handover-19899db`. macOS 26.6 arm64 25G72, CPython 3.14.5 và pytest 9.2.0. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#vòng-đời-service-với-core-lan) và [điều kiện của host](../../windows-agent-handover.md#separate-lan-integration-check).

[Lớp Service](../../../agent/service/scm.py) nhận cấu hình trong RAM từ host tin cậy, kiểm tra môi trường trước khi đặt chủ sở hữu tệp, kiểm tra quyền trên thư mục và tệp CA trước khi mở [Core LAN](../../../agent/service/product.py). Dùng một tên Service để kết nối cả ba Named Pipe. [Kiểm tra token](../../../agent/service/ipc.py) loại cả thành viên nhóm Administrators có cờ deny-only. Việc xác minh danh tính và phiên vẫn diễn ra cho từng yêu cầu. Không thay cấu hình SCM v3, cài Service hay lưu SID vào kho.

### Kết quả vòng đời Service

[Bộ thử](../../../tests/integration/test_lan_scm_adapter.py) dùng SCM, token, ACL, khóa Windows, UI, phiên và thời gian giả lập. Máy chủ, HTTPS/WSS, DNS UDP/TCP cục bộ, mã hóa SQLite và các luồng Core chạy thật với dữ liệu tổng hợp. Mô phỏng hai địa chỉ mạng riêng qua loopback. Các số build là đầu vào tổng hợp, không đại diện kết quả chạy trên Windows.

- Tên mặc định và tên riêng đều ghép đúng một lần với sự đồng ý. Đối chiếu ba kênh, tải chính sách, đọc báo cáo, gửi yêu cầu, so lịch sử, chuyển phiên và nguồn điện, dừng, mở lại và làm mới thông tin xác thực một lần. Phân biệt chế độ mở lại bắt buộc với lần cấu hình đầu đang chờ khóa. Kiểm tra dừng trước và trong lúc dựng Core. Dừng trước không thay quyền mặc định của tiến trình.
- [Bốn tình huống trong một lần chạy](../../../tests/integration/test_product_journey.py) được lặp lại dưới lớp Service. Từ lúc ghép qua kênh thiết lập đến khi dừng có 5 heartbeat, 1 phiên WSS, 180 giây sử dụng, 60 giây ân hạn. Khi hết giờ, từ chối ứng dụng hợp tác và đóng kết nối HTTPS thử. Ngoại lệ trường học vẫn được trả lời. UNLOCK không xóa quota. Duyệt thêm 900 giây một lần, kiểm tra lại mạng và ứng dụng, thử LOCK/UNLOCK riêng. Đối chiếu báo cáo ngày, tuần và lịch sử. Mất hiển thị thì từ chối lệnh. Khi dừng không còn kênh thử, cache DNS hay listener.
- Các ca âm kiểm tra môi trường Server, sai kiến trúc, phiên của host, tài khoản hệ thống làm trẻ, sai tên, thiếu nguồn khóa, ACL đầu vào và token IPC. Chỉ dùng token mô phỏng trong bài thử mạo danh. Bài nhiều kênh mô phỏng lớp truyền và chuyển trực tiếp đến hàm xử lý theo SID, phiên. Cần xác minh kết hợp hai phần này trên Named Pipe thực.

| Lượt | Kết quả |
|---|---|
| RED | Hai ca dừng và ba ca từ chối nhóm quản trị hoặc lỗi truy vấn token thất bại, một ca đạt trong 1,36 giây. Khi bổ sung khung tạo lớp, 16 lỗi và 1 đạt trong 4,70 giây. |
| GREEN và mở rộng | 17 đạt trong 6,78 giây. Thêm chế độ mở lại, bốn tình huống và các cấu hình sai. 3 lỗi và 25 đạt trong 17,87 giây. Dời bước từ chối SID dịch vụ lên lúc dựng lớp, **28 đạt** trong 11,34 giây. |
| Hồi quy | Hệ thống xét quyền hết thời gian trước lần chạy đầu. Thử lại cùng bộ, **171 đạt, 1 bỏ qua** trong 49,77 giây. Bài SCM thật cần runner đã cấp quyền. |
| Đóng gói | Wheel dự án 184 tệp khớp, SHA-256 `3964773dcef7fc77c5c950583a6732f7e0565572582c8e72744aa4a3ea1cb804`. Hai cảnh báo bỏ qua bytecode do `-B`. Xác minh đầu vào Client đúng 112 mục và 4 đầu vào bị từ chối. |
| Truy vết | Spec Kit chỉ đọc trả đúng feature. 15 thực thể với 80 trường được dẫn đầy đủ. 90 task, 44 cặp FR/AC, giữ dấu hoàn thành T005, T006. 328 liên kết tới 117 tệp cho 41 MUST. Thu thập 1.816 ca trong 150 tệp. Sáu tệp Python thay đổi, tối đa 349 dòng mỗi tệp và 37 dòng mỗi hàm. SHA-256 danh sách băm theo đường dẫn LC_ALL=C `081e1b449a867f12291c9b98f5c5947f99af57896269085a42e9a38713e9d16c`. |
| [Cây cài r32](../windows-agent-package/README.md#bản-r32-tích-hợp-lớp-service-lan) | **345 đạt, 1 bỏ qua** trong 86,27 giây. Ca Named Pipe trong test_audit_pagination cần Windows. Nạp 91 mô-đun Agent và shared từ cây cài, phụ thuộc của máy dựng. Đã thử lỗi thiếu dung lượng, biên nhận chỉ đọc, xung đột chia sẻ, đối chiếu lại 1.978 mục và gỡ sạch. |
| Hồi quy r32 | `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` có **1.778 đạt và 34 bỏ qua** trong 538,44 giây, mã 0. |
| RED bổ sung | Khi hàm trả danh tính của luồng gặp lỗi, ống vẫn có thể nhận thêm thông điệp. Ba ca lỗi với token thường, nhóm quản trị chỉ dùng để từ chối, và lỗi truy vấn nhóm. Một ca mở lại kho chưa ghép đạt, 28 ca không được chọn trong 2,88 giây. |
| GREEN r33 | Báo dừng Core, kết thúc kênh lỗi và không chuyển yêu cầu cho hàm xử lý. Kho chưa ghép giữ đúng fingerprint, không tự gửi yêu cầu sau khi mở lại. **32 đạt** trong 14,17 giây. Dựng lại wheel dự án 184 tệp với SHA-256 `684edce9fb65daaf11125bd04aad566afaaaea007339ded1be69797b71575e58`. |
| [Cây cài r33](../windows-agent-package/README.md#bản-r33-dừng-khi-không-thể-trả-danh-tính-service) | **349 đạt, 1 bỏ qua** trong 91,40 giây. Ca Named Pipe trong test_audit_pagination cần Windows. Đối chiếu 91 mô-đun từ cây cài, 1.782 tệp và 197 thư mục. Lỗi thiếu dung lượng được hoàn tác, có thể thử lại. Khi biên nhận chỉ đọc hoặc tệp đang bị giữ, bảo toàn cây trước khi gỡ. Thử lại một lần sau xung đột trong lúc gỡ, không còn cây thử. |
| Hồi quy r33 | `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` có **1.782 đạt, 34 bỏ qua** trong 481,00 giây, mã 0. Có 32 ca cần Lab Windows và 2 ca cần Linux cô lập. Kiểm tra riêng hai inventory, truy vết, Spec Kit và gói có 43 ca đạt trong 3,86 giây. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_lan_scm_adapter.py tests/integration/test_service_binding.py tests/integration/test_product_journey.py tests/integration/test_product_lan.py tests/integration/test_core_storage_restart.py tests/integration/test_runtime_binding.py tests/integration/test_pin_rotation.py tests/integration/test_scm_product.py tests/unit/test_setup_ipc.py tests/unit/test_scm_client.py tests/unit/test_child_web_ipc.py tests/unit/test_request_ipc.py tests/contract/test_delivery_trace.py -ra --tb=short --show-capture=no
```

**Chưa nghiệm thu.** Lớp Service cần host riêng với mã và nguồn khóa tin cậy. Gói UI chưa có chức năng cài host. Chưa đăng ký dịch vụ, cấu hình khởi động, bật hạn chế, kiểm tra máy Windows hoặc vận hành LAN thật. Cần xác minh khôi phục khi Service lỗi, ACL, việc hiển thị, NT6, mạng, quản trị khóa và đánh giá độc lập.

## Quyền khởi tạo kho một lần trong L01

**PARTIAL.** **P1, P2 và P4 bàn giao.** T010/T021, T016/T027, T031/T037, T035/T041, T056/T064, T057/T065, T076/T083 và T086. FR/AC-009, 040, 014, 018, 011, 012 và 030. Q2/Q4/Q5 và 2D.2-06/09/18/19/28. Thực hiện ngày 13-12-2026 giờ Việt Nam trên `codex/ogk-handover-19899db`, từ [e57cba8](https://github.com/techeback-ctrl/OpenGuard/commit/e57cba83e9532fda9a57d0585843a8469f269174). macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. Ghép với dữ liệu tổng hợp. SQLite, mã hóa và TLS loopback thật. Giả lập khóa DPAPI, ACL, thời gian và điểm khởi chạy worker. [Phạm vi Owner cho phép](../../decisions.md#l01--quyền-khởi-tạo-kho-một-lần-ngày-13-12-2026), [hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#mở-lại-kho-của-core-trong-lab) và [kiểm kê](../../../PRIVACY.md#agent-sqlite-columns-in-the-lab).

Lỗi ở [bản trước](https://github.com/techeback-ctrl/OpenGuard/blob/e57cba8/agent/service/components.py) xảy ra khi cả thư mục runtime biến mất trước lúc mở Core. Thiết bị đã hết giờ được mở như lần đầu. [Kho xác thực](../../../agent/storage/credential_vault.py) nay giữ trạng thái hiện tại trong cùng bản mã L01. Chỉ ghép thành công mới tạo quyền. Khi đã nhận khóa đúng phạm vi và định dạng, [Core](../../../agent/service/components.py) đối chiếu lại fingerprint, bản ghi xác thực và trạng thái trong giao dịch `BEGIN IMMEDIATE`. So sánh bản mã vừa ghi, commit rồi mới tạo thư mục. Kiểm tra chữ ký chính sách vẫn là bước riêng.

| Trường hợp | Kết quả |
|---|---|
| [Mất thư mục trước khi mở](../../../tests/integration/test_runtime_binding.py) | Cả hai giá trị initialize đều dừng. Không thay bản mã, tạo kho hay khởi động worker. Đưa đúng kho thử về vị trí cũ, xác minh lại giờ, kiểm tra giữ nguyên trạng thái, chính sách, LOCK, biên nhận, lô và khóa chống trùng. UNLOCK vẫn để quota ở trạng thái hết giờ. |
| Hai Core, xoay token và gián đoạn | Tạm giữ Core thứ nhất sau commit, trước lúc tạo thư mục. Core thứ hai không được tạo. Thử làm mới token khi đang chờ và sau khi đã dùng quyền, cả với bản ghi đọc trước đó. Bản cũ đã ghép chỉ mở lại kho nguyên vẹn. Trạng thái không hợp lệ hoặc mâu thuẫn bị từ chối. Không tạo quyền mới nếu gián đoạn sau commit. |
| [Tích hợp với Server](../../../tests/integration/test_product_lan.py) | Thiếu khóa sau ghép thì chưa tạo kho. Sau khi cấp qua callback trong RAM, mở được, nhận LOCK và xoay refresh token. Khi mất thư mục, dừng trước cả callback lẫn kết nối. Trả đúng kho, nhận lại chính sách và xử lý UNLOCK qua WSS. Một lần ghép. |
| [Kiểm kê](../../../tests/contract/test_agent_inventory.py) | Bốn DB, mười bảng, 25 cột như cũ. Kiểm tra trường lồng trong bản mã và dò chuỗi đánh dấu trong DB, WAL và SHM đang mở. Không thêm trường vào record ba phần, báo cáo, IPC hoặc ActivityEvent. |

### Lượt chạy L01

- RED ban đầu 12 lỗi, 8 đạt trong 1,25 giây. Thêm ca đổi danh tính, fingerprint, tương thích và kiểm kê, 17 lỗi và 25 đạt trong 2,32 giây. Lượt trung gian 5 lỗi và 65 đạt do bộ thử thiếu thuộc tính cafile. Sửa bộ thử, chạy lại với ba mô-đun Core lấy từ Git `e57cba8` trong bộ nhớ, 19 lỗi và 25 đạt trong 4,31 giây.
- Thử riêng hai trường hợp SQLite bỏ qua lệnh ghi hoặc hoàn nguyên dòng ngay trong giao dịch, 2 lỗi trong 0,66 giây. Sau khi đối chiếu bản mã trước commit, nhóm kho, kiểm kê, mở lại, mất thư mục và chờ khóa có **74 đạt** trong 11,57 giây.
- Hồi quy liên quan **428 đạt, 2 bỏ qua** trong 77,33 giây, mã 0. Đó là ca Windows credentials và ca SCM dùng một lần trên hosted runner. Không cộng số ca trùng giữa các lượt.
- Sau rà soát, thử rút thư mục giữa lúc kiểm tra và mở, để lại khóa hoặc WAL/SHM khi mất DB và thử riêng hàm mở khóa với Win32 mô phỏng. **8 lỗi** trong 1,31 giây. Sửa [chế độ mở thư mục](../../../agent/storage/acl.py) và [đọc khóa](../../../agent/storage/keys.py), từ chối tạo DB mới trong thư mục kho xác thực còn tệp. Chạy lại nhóm tập trung, **82 đạt** trong 8,24 giây. Hồi quy r31 có **436 đạt, 2 bỏ qua** trong 141,66 giây. Hai ca Windows vẫn chưa chạy.

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_runtime_binding.py tests/contract/test_agent_inventory.py tests/integration/test_core_storage_restart.py tests/integration/test_product_lan.py::test_lost_runtime_is_not_a_new_device_waiting_for_its_key tests/integration/test_product_lan.py::test_absent_device_key_leaves_paired_vault_but_no_runtime -ra --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_{runtime_binding,core_server_bundle,offline_sync,quota_recovery,windows_credentials,scm_product,server_bundle_preflight,server_check_ui,core_preflight,product_lan,service_binding,product_journey,pin_rotation,agent_credentials,pairing_identity,core_storage_restart}.py tests/unit/test_{quota_engine,command_journal,event_outbox,lab_setup,agent_bundle,setup_server}.py tests/contract/test_{agent_inventory,privacy_inventory,policy_integrity}.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py -ra --tb=short --show-capture=no
```

- Spec Kit chỉ đọc xác nhận đúng feature, 322 liên kết tới 116 tệp cho 41 MUST. Pytest thu thập 1.784 ca ở 149 tệp. 90 dòng task, 44 cặp FR/AC và hai dấu hoàn thành T005, T006 giữ nguyên.
- Chín tệp Python thay đổi, tối đa 341 dòng mỗi tệp và 33 dòng mỗi hàm. SHA-256 danh sách băm theo đường dẫn LC_ALL=C `7dc93298c2fd528e0acba9b29eacd521472b82cf03f81e4c5327051e9214cb5a`. Wheel Python dự án đối chiếu 184 tệp, SHA-256 `a32f0ae1cfa1f4a12ceee807fce9a2e47f7bf04cbba02b181d8fcfd11820ff89`, hai cảnh báo bỏ qua bytecode do `-B`. Kiểm tra trước khi chạy Client xác minh đúng 112 mục và bác bốn đầu vào sai.
- [Gói trung gian r30](../windows-agent-package/README.md#bản-r30-bảo-vệ-quyền-khởi-tạo-kho) chạy từ cây cài thử với thư viện máy dựng, **309 đạt và 1 bỏ qua** trong 81,49 giây. Ca bỏ qua cần Windows ở test_audit_pagination. Đối chiếu vị trí 90 mô-đun Agent và shared, không có đường dẫn ngoài danh sách hay sai băm. Đã thử thiếu dung lượng, biên nhận chỉ đọc, lỗi chia sẻ trước gỡ và sau lần xóa thứ nhất. Kiểm lại 1.978 mục còn lại trước lần thử lại duy nhất rồi gỡ sạch.
- [Bản r31](../windows-agent-package/README.md#bản-r31-không-tạo-lại-thư-mục-khi-mở-kho) sau sửa đường mở lại có **317 đạt và 1 bỏ qua** trong 116,47 giây, cùng ca cần Windows. Vẫn nạp cả 90 mô-đun từ gói cài, đối chiếu 1.782 tệp và 197 thư mục, thử lại phục hồi cài và gỡ, không còn cây cài thử.

**Giới hạn và khôi phục.** [Quy trình dừng và bảo toàn kho](../../windows-agent-handover.md#restart-with-existing-state). Nếu đã commit nhưng lỗi trước khi tạo đủ kho, quản trị viên cần kiểm tra, không cấp lại tự động. Bản cũ đã ghép nhưng còn chờ khóa cũng dừng nếu không có kho. Khôi phục riêng một bản mã L01 cũ còn quyền chờ khi runtime bị mất có thể cấp lại quyền. Cũng chưa phát hiện được việc mất sạch cả hai kho. Cạnh tranh lúc tạo kho không chứng minh chỉ có một Service đang chạy. Chưa thử mất điện, DPAPI hay ACL thật. Còn Windows Client, PQG, Safety Gate và kiểm tra độc lập.

## Core đối chiếu chứng chỉ trước khi ghi kho

**PARTIAL.** **P1 và P3 bàn giao.** T009/T020, T010/T021, T014/T025, T016/T027 và T086. FR/AC-008, 042, 009, 038 và 040. Q4-B/D/E, 2C-08 và 2D.3-13/14. Ngày 13-12-2026 giờ Việt Nam, nhánh `codex/ogk-handover-19899db` từ [7866505](https://github.com/techeback-ctrl/OpenGuard/commit/7866505b979d1f9f50268574244627c9871345f5). macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0, cryptography 51.0.1. Máy chủ, CA, người dùng và mã ghép tổng hợp. DNS và kết nối bên ngoài bị cấm trong ca kiểm tra tệp. Các ca kết nối dùng TLS trên loopback, địa chỉ LAN và lớp Windows mô phỏng.

[Core LAN](../../../agent/service/product.py) từng tạo kho gắn với một dấu vân tay sai nhưng đủ 64 ký tự. Sau khi sửa thông số, dữ liệu xác thực của kho không còn khớp. [Kiểm tra mới](../../../agent/sync/server_bundle.py) so đúng tập dấu vân tay với một hoặc hai chuỗi công khai trước khi ghi kho và ngay trước khi gửi mã ghép. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#đối-chiếu-chứng-chỉ-trong-core-lan-trước-khi-ghép) và [tên tệp cần cấp](../../windows-agent-handover.md#separate-lan-integration-check). Không nhận kết quả của giao diện thay cho đối chiếu của Core.

| Phép thử | Kết quả quan sát |
|---|---|
| [RED và GREEN](../../../tests/integration/test_core_server_bundle.py) | 6 lỗi trong 2,73 giây. Mở rộng thành 12 lỗi trong 8,48 giây. Sau sửa **12 đạt** trong 9,61 giây. Sai pin hoặc IP, thiếu tệp, lẫn khóa riêng, dự phòng trùng, sai CA, sai mục đích hoặc hết hạn đều dừng trước khi tạo kho. Ba tệp được đọc mỗi tệp một lần ở bước đối chiếu hai pin. |
| Ghép và mở lại | Đổi tệp trước lúc đồng ý khiến Core từ chối cả lời gọi trực tiếp. Sửa lại rồi ghép một lần, nhận LOCK, mở lại khi không còn bản sao chứng chỉ đích và nhận UNLOCK. Quan sát 1 lần ghép và 2 phiên WSS. Thử riêng hai pin đảo thứ tự, cùng thiết bị và 1 lần làm mới. |
| [Chứng chỉ trực tuyến](../../../tests/integration/test_product_lan.py) | Cấu hình địa phương khớp, chứng chỉ Server thực khác pin dù cùng CA và địa chỉ. Không có yêu cầu HTTP vào ứng dụng, không gọi nguồn khóa, chưa ghép. |
| Hồi quy | **287 đạt** trong 66,67 giây, mã 0. Bao gồm 12 ca mới. Không cộng các lượt chạy trùng nhau. |
| Kiểm tra mã và truy vết | Sáu tệp Python thay đổi, tối đa 317 dòng mỗi tệp và 33 dòng mỗi hàm. SHA-256 danh sách băm sắp theo đường dẫn LC_ALL=C `45b05047e21669141c37fa42d552ace2a7e124807b02c4ff962ae85c92a324a3`. Spec Kit trả đúng feature khi kiểm tra chỉ đọc. 315 liên kết đến 115 tệp trong chỉ mục 41 MUST. Pytest nhận 1.749 ca ở 148 tệp. Giữ 90 task, 44 cặp FR/AC và hai dấu hoàn thành T005, T006. |
| Đóng gói | Wheel dự án đối chiếu 184 tệp, SHA-256 `b0fbf1115688b44aea1fe3a1c6a5e3d4a0757c3d5368e152c7f22fc4d0194cc5`, hai cảnh báo bỏ qua bytecode do `-B`. Bộ kiểm tra Client nhận đúng 112 mục của r29, từ chối bốn đầu vào sai. Chưa kích hoạt Client. |
| [Cây cài r29](../windows-agent-package/README.md#bản-r29-kiểm-tra-chứng-chỉ-trong-core-lan) | 236 đạt, 1 ca Named Pipe Windows bỏ qua trong 76,15 giây. 90 mô-đun Agent và shared nạp từ cây cài, dùng thư viện máy dựng. Kiểm tra lỗi hết chỗ, biên nhận chỉ đọc, lỗi chia sẻ trước gỡ và sau lần xóa thứ nhất. Xác minh lại 1.978 mục còn lại, thử lại một lần rồi gỡ sạch cây thử. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_{core_server_bundle,server_bundle_preflight,server_check_ui,core_preflight,product_lan,service_binding,product_journey,pin_rotation,agent_credentials,pairing_identity,core_storage_restart}.py tests/unit/test_{lab_setup,agent_bundle,setup_server}.py tests/contract/test_agent_inventory.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py -ra --tb=short --show-capture=no
```

**Còn mở.** Không sửa tự động kho cũ đã gắn sai cấu hình. Cần xác minh kênh cấp tệp, thay đổi bộ pin trên thiết bị đã ghép, khóa HMAC, ACL và Service LAN, cài và gỡ trên Windows 10/11 Client, kiểm tra mạng thật, Safety Gate, PQG và review độc lập. Không thay điều kiện của SCM v3.

## Đối chiếu Server ngoại tuyến

**PARTIAL · P1 và P3 bàn giao.** T009/T020, T014/T025 và T086. FR/AC-008, 038 và 042. Q4-D và 2C-08. Ngày 13-12-2026 giờ Việt Nam, từ [f574c85](https://github.com/techeback-ctrl/OpenGuard/commit/f574c85234f43fd107878e0642806d4de8ad31e7) trên `codex/ogk-handover-19899db`. macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0, cryptography 51.0.1. Chỉ dùng chứng chỉ và địa chỉ tổng hợp. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#đối-chiếu-máy-chủ-từ-trình-cài) và [hướng dẫn trên Windows](../../windows-agent-handover.md#đối-chiếu-server-trước-khi-cấu-hình-core).

[Trình cài](../../../tools/lab_setup_ui.py) xác minh cây tệp và [giữ biên nhận](../../../tools/lab_setup.py) trong lúc mở [cửa sổ đối chiếu](../../../agent/tray/server_check.py). Tiến trình con nhận tên mô-đun cố định. Trước khi mở biểu mẫu, tiến trình kiểm tra tài khoản Standard User và phiên tương tác. Địa chỉ, thư mục, cổng và pin chỉ được nhập sau khi mở. Khi sửa một ô, kết quả cũ biến mất. Phải bấm đối chiếu lần nữa khi nội dung tệp trên đĩa thay đổi.

[Bộ kiểm tra](../../../agent/sync/server_bundle.py) chỉ đọc hai tệp công khai. [Đọc PEM](../../../agent/sync/lab_config.py) có giới hạn, dùng chính đối tượng CA đã kiểm tra. Xác minh chuỗi đúng thứ tự, SAN theo địa chỉ IP, thời gian, mục đích máy chủ và mã băm chứng chỉ đích. Không chấp nhận chứng chỉ thừa, khóa riêng lẫn trong tệp hay pin của CA trung gian. Chỉ xác nhận cổng nằm trong khoảng cho phép. Không cài CA, cấu hình Core, mở kết nối hoặc xác nhận Server đang lắng nghe. Lệnh tùy chọn dùng tham số công khai, khác với biểu mẫu. Không nhập bí mật trên dòng lệnh.

### Kết quả kiểm tra từ trình cài

Dùng `python -B -m pytest -p no:cacheprovider -q` kèm `--tb=short --show-capture=no`. Các lượt bên dưới có ca trùng nhau.

| Bước | Kết quả |
|---|---|
| [Kiểm tra chứng chỉ](../../../tests/integration/test_server_bundle_preflight.py) | Lần đầu thiếu mô-đun khi thu thập, không tính là RED. Sau khi có khung hàm, 5 lỗi do chưa hiện thực. Bản đầu đạt 1, 4 lỗi do lời báo lỗi chung. Giữ báo lỗi chung, sửa kỳ vọng và kiểm tra lại, 5 đạt rồi 6 đạt với dòng lệnh. Bản trung gian r27 chưa có cửa sổ và chưa thử cài, gỡ. |
| RED bổ sung và GREEN | Phát hiện 4 lỗi hành vi trong 19 ca. Bộ kiểm tra đọc CA hai lần, nhận cờ lặp và bác hai chuỗi hợp lệ có CA trung gian. Sau sửa **19 đạt** trong 6,33 giây. Thử với hàm tạo socket và tra DNS bị chặn, đếm số lần đọc từng tệp, so toàn bộ nội dung trước và sau. |
| [Mở từ trình cài](../../../tests/unit/test_setup_server.py) | 9 lỗi trong 0,20 giây. Thêm trường hợp thoát thành công ngay và kiểm tra đúng lỗi khi tệp bị sửa, cả hai đều lỗi trước sửa. Sau sửa, 73 đạt với `test_setup_lifecycle.py` và `test_lab_setup.py`. Tiến trình Python thử giữ biên nhận thật trên hệ điều hành dựng, mở Trạng thái và gỡ đều bị chặn cho đến khi tiến trình thoát. |
| [Biểu mẫu](../../../tests/integration/test_server_check_ui.py) | 12 lỗi trong 12,93 giây với khung hàm. Sau sửa, cả ba tệp mới có **41 đạt** trong 5,50 giây. Kiểm tra cả trường hợp từ chối tài khoản sai, truyền tham số cho cửa sổ, thay từng ô và thay tệp sau kết quả khớp. |
| Hồi quy liên quan | **401 đạt, 1 bỏ qua** trong 133,26 giây. Bài `tests/lab/test_runtime.py` cần Windows Client có cấp quyền. Lệnh đầy đủ bên dưới. |
| Hồi quy toàn bộ | `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` có **1.629 đạt, 0 lỗi, 34 bỏ qua** trong 884,91 giây, mã thoát 0. Có 32 ca cần Windows và 2 ca trình duyệt Linux cô lập. |
| [Cây cài r28](../windows-agent-package/README.md#bản-r28-đối-chiếu-server-từ-trình-cài) | 188 đạt, 1 bài Named Pipe Windows bị bỏ qua trong 121,73 giây. Toàn bộ 90 mô-đun Agent và shared đã nạp từ cây mô phỏng, dùng thư viện máy dựng. Kiểm tra lỗi hết chỗ, biên nhận chỉ đọc và lỗi chia sẻ. Sau lỗi lúc xóa tệp thứ hai, kiểm lại 1.978 mục trước khi thử lại một lần. Gỡ sạch cây thử. |
| Giao diện Tk thật trên máy dựng | Tk 9.0, Python 3.11, đọc giao diện từ PYZ và ZIP r28. Dùng cầu nối thử qua stdin tới Python 3.14 để chạy phép đối chiếu thật với hai PEM tổng hợp. Ở 420 × 480, 660 × 560 và 850 × 680, nhãn và nút đủ chỗ. Độ cao thông báo khớp và lỗi lần lượt là 36/52, 36/36 và 20/36 pixel. Cửa sổ cài 517 × 360. Nút khởi chạy dùng tiến trình mô phỏng, không cần tên Service. Chặn gỡ khi đang mở, không lỗi callback. |
| Dòng lệnh r28 | Chạy mô-đun từ ZIP trong tiến trình riêng. Bộ đúng trả 0. Pin sai, cổng không hợp lệ, cờ thừa và cờ lặp đều trả 2. Không in lại IP, pin, chuỗi đánh dấu hoặc đường dẫn. Hai tệp công khai giữ nguyên. |
| Đóng gói và truy vết | [Biên bản SHA-256](../windows-agent-package/README.md#bản-r28-đối-chiếu-server-từ-trình-cài) khớp kích thước và nội dung. Đã so 99 tệp dự án và kiểm tra cú pháp Python 3.13 trên máy dựng. Wheel dự án 184 tệp, SHA-256 `eeedd17121b80439d83a8be532383d9ddb467f89f2f27494a3ea52f84a2073ed`. Hai cảnh báo bỏ qua bytecode do `-B`. Tám tệp Python thay đổi, tối đa 490 dòng mỗi tệp và 35 dòng mỗi hàm. SHA-256 danh sách băm theo đường dẫn `LC_ALL=C` là `cd901dd6f3ab8724d5a0d36a57b54b954ddeda8e601a507390b9f64a3c2bd939`. |
| Spec Kit | Điều kiện đầu vào chỉ đọc trả đúng feature. 6 bài hợp đồng đạt. 304 liên kết tới 112 tệp trong chỉ mục 41 MUST, không thiếu tệp. Tổng cộng 1.663 ca được pytest nhận diện ở 145 tệp. Giữ nguyên 90 dòng task, 44 cặp FR/AC và dấu hoàn thành của T005, T006. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_server_bundle_preflight.py tests/unit/test_setup_server.py tests/integration/test_server_check_ui.py tests/unit/test_setup_{lifecycle,ownership,preflight,recovery,sharing}.py tests/unit/test_{agent_bundle,lab_setup}.py tests/integration/test_{product_lan,core_preflight,pin_rotation,server_lan,server_lan_flow,service_binding,product_journey}.py tests/lab/test_{runtime,tls_loopback,wss_wire}.py -ra --tb=short --show-capture=no
```

**Còn mở.** Cần chạy cài và gỡ, kế thừa handle, kiểm tra tài khoản, ACL và cửa sổ trên cả hai Windows Client. Chưa cấp khóa HMAC cho Service LAN, chưa cài Core hoặc xác minh kết nối giữa hai thiết bị. Cần review độc lập, PQG và Safety Gate. Không dùng kết quả này để duyệt phát hành.

## Kiểm tra cấu hình Core trước khi ghép

**PARTIAL · P1, P3 và P4 bàn giao.** T009/T020, T010/T021, T014/T025, T045/T050, T046/T051, T071/T078 và T086. FR/AC-008, 042, 009, 038, 023, 024 và 026. Ngày 13-12-2026 giờ Việt Nam, trên `codex/ogk-handover-19899db` từ [f90cc04](https://github.com/techeback-ctrl/OpenGuard/commit/f90cc049c3f64c5bd40ff1c3eae3f844e4372f1d). macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0 và cryptography 51.0.1. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#kiểm-tra-cấu-hình-core-trước-khi-ghép), [ca kiểm tra](../../../tests/integration/test_core_preflight.py) và [hướng dẫn Windows](../../windows-agent-handover.md#separate-lan-integration-check). Dữ liệu tổng hợp, xác nhận ghép trong bộ thử, hai đầu HTTPS trên loopback. Không thay đổi cấu hình máy.

### Lỗi đã tái hiện và kết quả

**Chạy đối chiếu trên hai bản sao riêng.** 10 giờ 47 ngày 13-12-2026 giờ Việt Nam. Cùng cấu hình miền viết hoa `School.test` với kho mới và mã thử hợp lệ. Tại `f90cc04`, Server nhận đúng một lần ghép. Core để lại `command.db`, `policy.db` và thiếu `outbox.db`. Mở lại sau khi sửa tên vẫn gặp `incomplete runtime storage`. Tại r26, lỗi đầu vào không tạo kho, không sinh khóa và không gửi HTTP. Sửa thành `school.test`, chỉ ghép một lần, nhận chính sách bản 1 rồi bản 2 sau khi mở lại cùng thiết bị. Lệnh `python -I -B ogk-f90cc04-r26-preflight.py` chạy riêng bên ngoài Git, mã thoát 0. SHA-256 script dùng một lần `e631148502ca173dd478dd9b06697481fb850f9b70f98967236ffbbc47981d81`.

Trước sửa, [Core](../../../agent/service/product.py) tạo kho trước khi kiểm danh sách miền. [Outbox](../../../agent/sync/outbox.py) chỉ bác miền sai sau khi ghép và mở kho quota. Bước khởi tạo cũng chấp nhận tệp CA lẫn khóa riêng. Khi ghép hai bản sao chứng chỉ vào một tệp hoặc làm hỏng danh mục sau lúc khởi tạo, Server vẫn ghi nhận thiết bị. Xóa kho để ghép lại có thể làm mất dữ liệu và tạo thêm định danh.

- [Kiểm tra cục bộ](../../../agent/sync/lab_config.py) trước khi tạo mới. Giữ bản sao danh sách miền hợp lệ cho sự kiện, dùng lại quy tắc đích DNS và danh mục khi bật DNS. Kiểm tra theo thứ tự từ thư mục gốc trước khi đọc tệp. Một CA công khai duy nhất còn hạn, chấp nhận CRLF, từ chối chứng chỉ máy chủ, lẫn khóa, dữ liệu thừa, quá 64 KiB và sai quyền ký. Kiểm tra cả [cấu hình LAN](../../../agent/sync/lab_server.py) và HTTPS của bộ thử SCM v3 ở bước tạo mới.
- [Bộ xử lý ghép nối](../../../agent/sync/credentials.py) kiểm tra lại các tệp trong cùng lần xử lý yêu cầu, sau khi xác minh mã đúng dạng và có đồng ý. Trong ba ca đổi tệp, có 0 yêu cầu ghép, 0 lần gọi nguồn khóa, chưa tạo thư mục runtime. Trạng thái trả về là `untrusted`. Sau khi sửa, cùng mã còn hạn tạo đúng một POST tới `/enroll` ở mỗi ca. Nếu không rõ Server đã nhận hay chưa, vẫn cần [đối chiếu danh sách máy](../device-enrollment/README.md#xác-minh-mã-thiết-bị-trước-khi-lưu).
- Sau khi sửa danh sách miền, ghép máy và nhận chính sách bản 1. Đưa một sự kiện vào hàng đợi. Thay CA bằng CA hết hạn và mở lại với cả hai giá trị `initialize`. Giữ nguyên liên kết thiết bị, chính sách và một mục đang chờ. Làm mới bị từ chối trước HTTP. Đây là lỗi TLS có chủ đích, chưa đo khởi động lại Windows khi mất mạng.

### Nhật ký kiểm thử cấu hình

Dùng `python -B -m pytest -p no:cacheprovider -q` và `--tb=short --show-capture=no` trừ khi ghi riêng. Thư mục tạm và sản phẩm dựng nằm ngoài Git. Các nhóm sau có ca trùng nhau.

| Lượt | Kết quả |
|---|---|
| RED | `tests/integration/test_core_preflight.py`, 32 lỗi trong 5,20 giây với `--tb=no`. Kiểm tra nguyên nhân bằng `--tb=line`. Cấu hình sai không bị từ chối, `None` gây TypeError muộn. Bổ sung đường ghép trực tiếp, `-k changed_files` có 3 lỗi trong 8,85 giây, cả ba đều báo đã ghép. |
| GREEN | Thêm `tests/integration/test_{product_lan,core_storage_restart}.py`, 97 đạt trong 21,93 giây. |
| RED và GREEN bổ sung | `-k "junction or replaced_file"` có 3 lỗi, 2 đạt trong 1,20 giây. Sau sửa, thêm `tests/integration/test_{service_binding,pairing_identity,product_journey}.py` và `tests/contract/test_agent_inventory.py` vào nhóm trước, 179 đạt trong 76,76 giây. Ca `-k inaccessible` phát hiện lỗi quyền có đường dẫn trong 6,12 giây. Sau sửa báo lỗi chung, kho và khóa giữ nguyên. |
| Hồi quy liên quan | **298 đạt trong 60,92 giây**, không bỏ qua. Gồm 39 ca cấu hình và các nhóm ở trên, thêm `tests/unit/test_{lab_setup,agent_bundle,categories,event_outbox}.py` và `tests/integration/test_{pin_rotation,agent_credentials,dns_proxy,dns_service}.py`. |
| Hồi quy toàn bộ | `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` có **1.588 đạt, 0 lỗi, 34 bỏ qua** trong 763,75 giây, mã thoát 0. Có 32 ca cần Windows và 2 ca trình duyệt Linux cô lập. |
| Cây cài [r26](../windows-agent-package/README.md#bản-r26-kiểm-tra-cấu-hình-trước-khi-ghép) | `tests/integration/test_{service_binding,child_view_freshness,report_ui,audit_pagination,pairing_identity,product_journey,core_preflight}.py`, **157 đạt và 1 bỏ qua** trong 73,25 giây. Bài Named Pipe cần Windows. Cả 88 mô-đun Agent và shared được nạp từ cây cài, phụ thuộc chạy theo máy dựng. Thử hết chỗ khi chép, xác minh 1.780 tệp và 197 thư mục, thử biên nhận chỉ đọc và lỗi chia sẻ. Lỗi lúc xóa tệp thứ hai dẫn đến kiểm lại 1.976 mục còn lại rồi thử lại một lần, gỡ sạch cây mô phỏng. |
| Gói và kiểm tra tĩnh | Hai lượt dựng khớp mã băm. Khớp kích thước và SHA-256 của hai tệp với biên bản. Kiểm tra cú pháp 3.13 của 94 mô-đun bằng AST trên máy dựng. Không thấy dấu đầu khối chứng chỉ PEM, khóa riêng PEM thông dụng hay tiêu đề SQLite trong 97 tệp dự án. Wheel dự án 182 tệp, SHA-256 `8e1a7e6660962ba0265ad9e1856d00b75d78eaac97acc88223a3196a28a3d449`. Hai cảnh báo bỏ qua bytecode vì dùng `-B`. Năm tệp Python thay đổi có tối đa 214 dòng, hàm dài nhất 33 dòng. SHA-256 danh sách `shasum -a 256` các tệp Python này theo thứ tự `LC_ALL=C` là `ec45d674444b37af9e19ef8755b4473a0ba5969960fe06c355e60dd43424d0be`. |
| Spec Kit | Kiểm tra điều kiện đầu vào chỉ đọc và `--collect-only -q -ra` tìm đủ 109 tệp trong 297 liên kết cho 41 MUST. Tổng cộng 1.622 ca được nhận diện trong 142 tệp. Giữ nguyên 90 task, 44 cặp FR/AC, 15 thực thể, 80 trường, chỉ T005/T006 có dấu hoàn thành. |

**Giới hạn.** Mô phỏng SID, ACL, DPAPI, loại ổ và dấu reparse. Kiểm tra thêm 10 đường dẫn bằng `PureWindowsPath` với hàm loại ổ mô phỏng, 1 chấp nhận và 9 từ chối. Chưa xác minh ổ thật, ACL, lỗi đồng thời hoặc việc thay tệp giữa bước kiểm và khi TLS đọc lại. Cần quản trị viên bảo vệ tệp và đối chiếu pin. Không cấp khóa HMAC thực, không thử cài SCM, không xác nhận Client, CI mới, PQG, Safety Gate, G3 hoặc quyền phát hành. Chưa có nghiệm thu độc lập.

## Kết nối Core LAN với đúng Service

**PARTIAL · P1 và P3 bàn giao.** T009/T020, T010/T021, T014/T025. FR/AC-008, 009, 038, 042. I-01, M02, 2D.3-04/05, Q4. Ngày 13-12-2026 giờ Việt Nam, từ [34cb30a](https://github.com/techeback-ctrl/OpenGuard/commit/34cb30ab5462b5a88a4f0f7da379198b86b36fcc) trên `codex/ogk-handover-19899db`. macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0. Tài khoản, thiết bị và dữ liệu tổng hợp. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#kết-nối-core-lan-với-đúng-service).

### Kiểm tra danh tính khi kết nối

- [Bài LAN trước](../../../tests/integration/test_product_lan.py) từng dùng `ogk-report-lan`. Giao diện không thể tạo tên này từ một Service hợp lệ. [Core LAN](../../../agent/service/product.py) nay bắt buộc truyền `service_name` thay cho `pipe`. [Ánh xạ chung](../../../agent/service/ipc.py) cho hai dạng tên tại [hướng dẫn Windows](../../windows-agent-handover.md#separate-lan-integration-check). Kiểm tra tên, SID, phiên dương và điều kiện Lab trước khi thử CA và mở kho. Loại ba SID dịch vụ hệ thống. Bản thân tên và cú pháp SID không xác nhận Standard User.
- [Trạng thái](../../../agent/tray/product.py) dùng PID của phản hồi đã xác minh. [Mã ghép](../../../agent/tray/scm_client.py) chỉ gửi cho tiến trình đang chờ và có đồng ý. Chỉ gửi mẫu cho tiến trình đã ghép, đang chạy. So lại PID khi mở được ống, trước khi ghi và sau phản hồi. Nếu PID đổi trước khi ghi, số lần ghi bằng 0. Nếu đổi sau khi ghi, bỏ phản hồi và không ghi lần hai. [Biểu mẫu](../../../agent/tray/setup.py) xóa mã và lựa chọn đồng ý khi thay đổi hay mất xác nhận PID.
- [Kiểm thử tích hợp](../../../tests/integration/test_service_binding.py) chạy cả tên mặc định lẫn tên có hậu tố. Client thật dùng tên ống, mã hóa JSON, kiểm tra PID, SID, phiên, kích thước khung và đọc phản hồi qua các hàm Win32 mô phỏng. Mỗi tên chỉ dẫn đến đúng đối tượng đang phục vụ. Thử sai tên, chủ ống, tài khoản và phiên, không có POST ghép. Sau khi ghép một lần, Core lấy khóa trong RAM, nhận chính sách bản 1 qua HTTPS và chấp nhận mẫu. Góc của em đọc báo cáo, gửi yêu cầu thêm giờ, đọc lại cùng UUID và đối chiếu nhật ký với phụ huynh. Không cấp mã web cho máy chủ từ xa. Đóng hết handle và ba điểm phục vụ sau khi dừng.

### Kết quả thử kết nối

| Lượt | Kết quả |
|---|---|
| RED | 5 lỗi, 2 đạt, 10 không chọn trong 2,12 giây. Sai tên mặc định và có ghi khi PID đổi trước hoặc trong lúc mở ống. Hai ca thay sau khi gửi đã đạt. |
| RED biểu mẫu | [Hai ca lỗi](../../../tests/unit/test_pairing_panel.py), 26 không chọn trong 0,13 giây. Còn mã khi mất PID hoặc chuyển tiến trình. |
| GREEN | 63/63 đạt trong 13,93 giây. |
| Bổ sung điều kiện lấy mẫu | 1 lỗi, 6 đạt, 11 không chọn trong 0,85 giây. Trạng thái đang chờ vẫn có thể gửi mẫu khi gọi trực tiếp client. Sau sửa, 7 đạt, 11 không chọn trong 0,75 giây. |
| Hồi quy nhóm | 190 đạt, 5 bỏ qua trong 35,77 giây. Chưa chạy hosted SCM và cửa sổ Windows. |
| Hồi quy đầy đủ | 1.401 đạt, 0 lỗi, 33 bỏ qua trong 377,25 giây, mã 0. Có 31 ca cần Windows và 2 ca cần Linux cô lập. Kiểm tra lại 5 ca Spec Kit và truy vết sau khi cập nhật ma trận đều đạt trong 1,96 giây. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_service_binding.py -k 'can_address or pid_change' --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_pairing_panel.py -k another_service --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_service_binding.py tests/unit/test_pairing_panel.py tests/unit/test_scm_client.py tests/unit/test_dashboard_lifecycle.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_service_binding.py -k 'waiting_or_lost or pid_change' --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_{service_binding,product_lan,product_journey,scm_product,windows_product,pin_rotation,request_recovery}.py tests/unit/test_{pairing_panel,scm_client,dashboard_lifecycle,dashboard_process,dashboard_queue,setup_ipc,lab_setup,agent_bundle}.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py -ra --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=no --show-capture=no
```

**[Gói r21](../windows-agent-package/README.md#bản-r21-kết-nối-giao-diện-với-core-lan).** Nạp mã trình cài từ zipapp, so ZIP nhúng với gói rời. Dùng pip ngoại tuyến, 13 wheel đã khóa và trình chạy trơ trên cây thử. Mô phỏng ENOSPC trước tệp nguồn thứ hai, xác nhận hoàn tác rồi cài lại. Chạy Python `-I -B` ở thư mục tạm với phụ thuộc của máy dựng. Nạp Agent và shared từ thư mục cài trước khi cho pytest chạy hai tệp `test_service_binding.py` và `test_pairing_panel.py`. Đạt 46/46 trong 3,94 giây. Xác nhận đường dẫn của cả 86 mô-đun Agent và shared đã nạp đều thuộc cây cài. Mã Server và kiểm thử đến từ checkout. Kiểm tra lại 1.779 tệp và 197 thư mục trước và sau lượt thử và sau lần từ chối gỡ với biên nhận chỉ đọc mô phỏng. Gỡ lại sạch. Không chạy nhị phân Windows.

**Cửa sổ thật trên macOS.** CPython 3.11.16, Tk 9.0, nạp biểu mẫu từ ZIP r21 và thay client bằng mô phỏng. Ở ba cỡ 660 × 560, 420 × 480 và 850 × 680, ô nhập che mã mẫu. Làm mới cùng PID vẫn giữ mã và lựa chọn đồng ý. Đổi hoặc mất PID xóa cả hai. Sau khi kết nối trở lại, nút gửi vẫn bị vô hiệu hóa cho đến khi người dùng thao tác lại. Không gửi mã hoặc gặp lỗi callback.

SHA-256 danh sách băm 9 tệp Python thay đổi theo thứ tự LC_ALL=C là `8a1de4466317cdaf06601a793e9ae2711660c8d10023f362afed6e95806e4863`. Tối đa 311 dòng/tệp và 33 dòng/hàm. Wheel dự án khớp 181 tệp, SHA-256 `2406e777153e012f644973befb22d6233e541f931ac7218ede753781dbcae4bd`. Hai cảnh báo bỏ biên dịch bytecode khi dựng với `-B`.

**Giới hạn.** Chỉ chạy TLS loopback với địa chỉ mô phỏng, IPC trong tiến trình, đồng hồ điều khiển được và ACL, DPAPI, SCM giả lập. [SCM v3](../../../tools/scm_lab/product_runtime.py) vẫn dùng localhost và khóa thử. Không ghi thêm SID vào vault, không kiểm chứng được tái sử dụng cùng số PID, thay đổi sau lần kiểm tra cuối hay định danh bền vững qua reboot. Chưa có cơ chế cấp khóa liên máy được duyệt, Service LAN cài sẵn, bằng chứng kiểm tra tài khoản thật, Native, NT6 hoặc nghiệm thu độc lập. Không đăng ký Service, thay cấu hình Windows, chạy CI hoặc triển khai.

## Thông báo khi mở Trạng thái

**P2 và P3 bàn giao · PARTIAL.** NT1, I-01, F5, T007/T018 và T009/T020, FR/AC-001 và 008. Liên quan 2D.2-15 và 2D.3-06. Từ [31a7460](https://github.com/techeback-ctrl/OpenGuard/commit/31a7460237a229534b716cf9731af9c7c8caf5c9) trên `codex/ogk-handover-19899db`, ngày 13-12-2026 giờ Việt Nam. macOS 26.6 arm64 25G72, CPython 3.14.5 và pytest 9.2.0. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#thông-báo-khi-mở-trạng-thái).

[ProductWindow](../../../agent/tray/product.py) trước đây chỉ báo kết nối, chính sách và biểu tượng. [Thông báo mới](../../../agent/tray/setup.py) giải thích dữ liệu hoạt động mẫu, báo cáo của phụ huynh và cách xem báo cáo, xin thêm giờ, báo chặn nhầm trong Góc của em. Thông báo nằm trước phần ghép nối và vẫn hiện khi phần đó ẩn. Không dùng hộp thoại chặn tác vụ, hẹn giờ ẩn, ghi thêm sự kiện hay thay người dùng đồng ý.

Tiêu đề ban đầu chỉ xác nhận mở cửa sổ. Khi đã ghép và Core trả trạng thái đang chạy, đổi tiêu đề để báo dịch vụ đã khởi động. Nếu mất xác nhận, trở lại tiêu đề cũ. Việc áp dụng giới hạn, kết nối và tình trạng biểu tượng vẫn có chỉ báo riêng. [Bộ lấy mẫu](../../../agent/tray/notification.py) kiểm tra cả hai nhãn và biểu tượng trước và sau khi đọc. Khi nhãn chưa hiện, bị cắt hoặc đã bị hủy, không gửi mẫu hoạt động hợp lệ. Nhãn tự xuống dòng theo chiều rộng thực tế.

### Thử cửa sổ và gói cài

| Lượt | Kết quả |
|---|---|
| RED | [14 lỗi và 1 đạt](../../../tests/unit/test_startup_notice.py) trong 0,15 giây. Không có thông báo trong cửa sổ. Ca mất biểu tượng đã đạt từ trước. |
| GREEN | 57/57 đạt trong 0,14 giây, gồm cả xử lý đồng ý, đóng và mở Dashboard. Bổ sung đối tượng mô phỏng thông báo vào [fixture tiến trình](../../../tests/unit/test_dashboard_process.py). |
| Hồi quy nhóm | 113 đạt, 0 lỗi và 6 bỏ qua trên macOS trong 15,17 giây. Hai ca cần Client, bốn ca cần Lab Windows. |
| Hồi quy đầy đủ | 1.307 đạt, không lỗi và 31 bỏ qua trong 282,36 giây, mã 0. Có 29 ca cần Windows và 2 ca cần trình duyệt Linux cô lập. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/unit/test_startup_notice.py --tb=no --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_startup_notice.py tests/unit/test_pairing_panel.py tests/unit/test_dashboard_process.py tests/unit/test_product_ui.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_startup_notice.py tests/lab/test_visibility.py tests/unit/test_product_ui.py tests/unit/test_notification_visibility.py tests/unit/test_pairing_panel.py tests/unit/test_dashboard_lifecycle.py tests/unit/test_dashboard_process.py tests/unit/test_setup_ipc.py tests/integration/test_windows_product.py tests/integration/test_product_journey.py tests/unit/test_agent_bundle.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py -ra --tb=no --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=no --show-capture=no
```

**Cửa sổ Tk thật.** Python 3.14.5 trên máy dựng thiếu `_tkinter`. Dùng CPython 3.11.16 và Tk 9.0 sẵn có, chạy riêng trên mã nguồn và trên ba mô-đun nạp trực tiếp từ ZIP r18. Mỗi lượt mở cửa sổ thật, mô phỏng IPC, biểu tượng, đồng hồ quota, bộ đọc Windows và Dashboard. Dùng dữ liệu tổng hợp, không theo dõi ứng dụng hoặc đầu vào của người dùng. Ở các kích thước 660 × 560, 420 × 480 và 850 × 680, cả trước và sau ghép nối, nhãn, nút và ô nhập đang dùng đều hiển thị với kích thước ít nhất bằng kích thước Tk yêu cầu. Không có lỗi callback. Không gửi thao tác ghép nối, ô đồng ý vẫn trống. Ẩn cửa sổ làm mất quyền lấy mẫu, hiện lại khôi phục quyền với biểu tượng giả còn hợp lệ. Khi mất phản hồi Service, tiêu đề trở lại thông báo mở cửa sổ. Thử riêng mất biểu tượng trên mã trong ZIP, giao diện báo dừng và bộ đọc trả mẫu không hiển thị.

SHA-256 danh sách băm sáu tệp Python thay đổi theo thứ tự LC_ALL=C là `ca2d8ed66b2b4ffe0ba61f9685f4187aecd538e971d94772b9d8f3bd2f3713d7`. Tối đa 208 dòng/tệp và 33 dòng/hàm. Wheel dự án khớp 180 tệp, SHA-256 `82668ad1614f64bb80ca6ab0fae82e5e1c28b589055d84c73a74993e8be9f1fc`. [Gói r18](../windows-agent-package/README.md#bản-r18-thông-báo-khi-mở-trạng-thái) qua hai lượt dựng và hai lượt cài/gỡ mô phỏng, một lượt nạp trực tiếp mã từ zipapp.

**Windows Client NOT RUN.** [Hai bài Lab](../../../tests/lab/test_visibility.py) tách phép thử Tk với đầu vào giả khỏi phép thử biểu tượng thật. [Quy trình cho Client](../../windows-agent-handover.md#verify-status-ui-before-collecting-a-sample) cần xác nhận trên cả Windows 10 và 11. Phép đo bố cục chưa chứng minh người dùng nhìn thấy thông báo, trường hợp khởi động lại Service giữa hai lần lấy trạng thái, chuyển phiên, DPI hoặc tự dừng Core khi không phục hồi được hiển thị. Chưa thay SCM, cấu hình mạng hoặc quyền của tài khoản. S09–S12 và đánh giá độc lập còn mở.

## Biểu tượng Trạng thái và quyền lấy mẫu

**P2/P3 bàn giao · PARTIAL.** I-01, NT1, F5, T007/T018 và T009/T020, FR/AC-001 và 008, 2D.2-15 và 2D.3-06. Nhánh `codex/ogk-handover-19899db`, đầu vào [9bb88e0](https://github.com/techeback-ctrl/OpenGuard/commit/9bb88e06774d22f46673e5826e92e3cc7346215d). Ngày 13-12-2026 giờ Việt Nam. macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1 và pytest 9.2.0. [Hợp đồng hiển thị](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#kiểm-tra-hiển-thị-trước-khi-lấy-mẫu).

### Mất biểu tượng khi thanh tác vụ vẫn còn

Bản trước vẫn cho phép lấy mẫu sau khi biểu tượng biến mất giữa hai lần kiểm tra thanh tác vụ. [Status UI](../../../agent/tray/product.py) hiện phân biệt đã xác nhận vị trí, đang tạm dừng và đã dừng quản lý trong phiên này. Không tự bật tùy chọn của Windows, khởi chạy tiến trình hay ghi tọa độ vào nhật ký.

- [Bộ kiểm tra](../../../agent/tray/notification.py) gọi [Shell_NotifyIconGetRect](https://learn.microsoft.com/en-us/windows/win32/api/shellapi/nf-shellapi-shell_notifyicongetrect) cho [định danh](https://learn.microsoft.com/en-us/windows/win32/api/shellapi/ns-shellapi-notifyiconidentifier) của cửa sổ đang chạy, uID 0 và GUID rỗng. Yêu cầu S_OK và hình chữ nhật có diện tích nằm trọn trong thanh tác vụ hiện tại. [IsWindowVisible](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-iswindowvisible) có thể vẫn đúng khi bị che. Kiểm tra thêm tâm và bốn góc bằng [WindowFromPoint](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-windowfrompoint) và [IsChild](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-ischild). Các phép thử này chưa chứng minh người dùng thực sự nhìn thấy biểu tượng.
- Trước khi đọc trạng thái phiên, thiếu xác nhận thì bỏ qua lần đọc. Mất xác nhận ngay sau khi đọc thì bỏ kết quả. Cả hai trường hợp trả mẫu trung tính với `visible=false`, `locked=true` và mốc monotonic. Các kiểm tra cửa sổ Trạng thái, tài khoản, phiên và chính sách vẫn áp dụng.
- Trong Lab, thử đăng ký lại một lần sau 2 giây, cho thêm tối đa 2 giây xác nhận. Qua 4 giây kể từ lần đầu mất hoặc nhận WM_QUIT qua [PumpWaitingMessages](https://timgolden.me.uk/pywin32-docs/win32gui__PumpWaitingMessages_meth.html), ngừng cấp quyền đến khi người dùng mở lại Trạng thái. Explorer khởi động lại không đặt lại hạn. Đây là lựa chọn thử nghiệm cần đo trên Client, chưa thành ngưỡng nghiệm thu. Cờ dừng của UI không tự dừng Core Service hay can thiệp SCM.

### Kiểm thử quyền lấy mẫu

[Kiểm thử đơn vị](../../../tests/unit/test_notification_visibility.py) mô phỏng Tk, pywin32, đồng hồ và phiên. Dùng SQLite, chữ ký, quota và luồng xử lý `quota_request` thật với dữ liệu tổng hợp. Khi nhận mẫu mất hiển thị, Core ngừng thu thập, không cho áp dụng lệnh mới và trả quyết định dừng an toàn cho ứng dụng và mạng. Nếu mất IPC, mẫu trước hết hiệu lực ở đúng 900 mili giây. Khôi phục biểu tượng vẫn cần mẫu hợp lệ mới. Khóa thủ công còn nguyên, thời gian đã dùng không tăng. Không đóng tiến trình, cấu hình mạng hay thu thập hoạt động thật.

| Lượt | Kết quả |
|---|---|
| RED | 16 lỗi trong 0,06 giây. Chọn lại 6 ca, cả 6 lỗi và 10 không chọn trong 0,09 giây. Vẫn gọi bộ đọc, bỏ qua vị trí biểu tượng, đăng ký 6 lần thay vì 2. |
| GREEN | 21/21 đạt cùng [kiểm thử giao diện](../../../tests/unit/test_product_ui.py) trong 0,12 giây. |
| RED bổ sung | 3 lỗi, 16 không chọn trong 0,07 giây với WM_QUIT, lỗi xử lý thông điệp kéo dài và quá hạn kiểm tra. |
| GREEN bổ sung | 24/24 đạt trong 0,12 giây. Sau khi bổ sung tình huống mất IPC, phục hồi, tọa độ âm và nhãn giao diện, 27/27 ca riêng đạt trong 2,47 giây. |
| Hồi quy nhóm | 153 đạt và 7 ca Windows bỏ qua trong 20,76 giây. |
| Hồi quy đầy đủ | 1.247 đạt, 0 lỗi, 30 bỏ qua trong 275,55 giây, mã 0. Có 28 ca cần Windows, gồm bài mới về mất biểu tượng, và 2 ca cần trình duyệt Linux cô lập. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/unit/test_notification_visibility.py --tb=no --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_notification_visibility.py -k 'lost_between_polls and missing or loop or at_initialization or messages or own_registered or alone' --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_notification_visibility.py tests/unit/test_product_ui.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_notification_visibility.py -k 'pump or missing_poll' --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_notification_visibility.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_notification_visibility.py tests/lab/test_visibility.py tests/unit/test_product_ui.py tests/unit/test_native_quota.py tests/unit/test_inflight_decisions.py tests/unit/test_app_rules.py tests/unit/test_dashboard_queue.py tests/unit/test_dashboard_lifecycle.py tests/unit/test_dashboard_process.py tests/integration/test_windows_product.py tests/integration/test_windows_quota_native.py tests/integration/test_product_journey.py tests/unit/test_agent_bundle.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py -ra --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

SHA-256 danh sách băm của 5 tệp Python thay đổi theo thứ tự LC_ALL=C là `16a531966f4481d76ef7d49ecea9f5313c14f6c8fdf96105d4233d68e187d67d`. Tối đa 308 dòng/tệp và 36 dòng/hàm. Wheel thử nghiệm khớp 180 tệp, SHA-256 `7cb50bff9db2502fa0c5fdc7714d3589d51dcf50e80948d9689c980954026bc2`. [Gói r16](../windows-agent-package/README.md#bản-r16-kiểm-tra-biểu-tượng-trạng-thái) đã kiểm tra ngoại tuyến.

**Windows Client NOT RUN.** [Ca tương tác](../../../tests/lab/test_visibility.py) chỉ tạm gỡ biểu tượng của chính fixture, dùng mẫu tổng hợp và yêu cầu Client x64, Standard User cùng quyền Lab như [hướng dẫn](../../windows-agent-handover.md#verify-status-ui-before-collecting-a-sample). Chưa kiểm chứng vùng tràn, tự ẩn, DPI, đa màn hình, đổi phiên, Explorer khởi động lại, thông báo lúc khởi động và tự dừng Core sau khi phục hồi thất bại. S09–S12, nghiệm thu F5 và đánh giá độc lập vẫn mở.

## Hàng đợi cho các tab Góc của em

**P3/P4 bàn giao · PARTIAL.** T009/T020, T054/T062, T072/T079, T074/T081 và T077/T084. FR/AC-008, 003, 005, 028, 034. M02, M10, M11 và phần giao diện của 2C-24, 2C-25, 2C-26. Từ [d626f3b](https://github.com/techeback-ctrl/OpenGuard/commit/d626f3bcdcd31e07eeacfb52fd7436a210fe2bfc) trên nhánh `codex/ogk-handover-19899db`, ngày 13-12-2026 giờ Việt Nam. macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1 và pytest 9.2.0. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#một-hàng-đợi-cho-các-tab-góc-của-em).

### Mở cửa sổ khi báo cáo tải chậm

[Named Pipe](../../../agent/service/ipc.py) dành cho Dashboard phục vụ một giao dịch mỗi lần. Khi ba tab vừa được tạo đã cùng mở ống, hai tab có thể hết hạn chờ 2 giây nếu báo cáo đang đợi HTTPS. [Bài kiểm tra cục bộ](../../../tests/unit/test_dashboard_queue.py) giữ lần đọc đầu bằng tín hiệu giữa các luồng. Dùng lớp cửa sổ, bốn panel và luồng Python thật, mô phỏng Tk, SCM, PID, Named Pipe và dữ liệu. Không cài dịch vụ hay gọi hệ điều hành Windows.

- [DashboardWindow](../../../agent/tray/child_dashboard.py) xếp lần lượt báo cáo, danh sách yêu cầu, lịch sử và thao tác xin mã web của người dùng. Cửa sổ sở hữu luồng xử lý. Đóng một tab chỉ hủy việc chưa chạy của tab đó. Đóng cửa sổ, hủy giao diện, mất tiến trình cha hoặc nhận tín hiệu dừng đều hủy việc còn chờ và bỏ qua kết quả muộn. [Status UI, ghép nối và quota](../../../agent/tray/product.py) giữ kênh riêng.
- [Danh tính Service](../../../agent/tray/scm_client.py) được kiểm tra khi đến lượt, trước lúc gửi sau khi mở ống và khi nhận phản hồi. Kiểm tra PID đầu ống và SID, session ở phía Service vẫn áp dụng. Với PID đổi trong lúc chờ mở ống, quan sát không có lần gửi. Đổi sau khi gửi cho kết quả chưa xác minh, đúng một lần ghi. Khi thử lại, [panel yêu cầu](../../../agent/tray/requests.py) dùng lại mã ban đầu sau thao tác rõ ràng của người dùng.
- [Panel web](../../../agent/tray/child_web.py) hủy yêu cầu chưa chạy và báo mất hiển thị cho phía [gửi IPC](../../../agent/service/child_web_ipc.py) trong lúc chờ mở ống. Cờ kiểm tra chỉ ở bộ nhớ tiến trình. Không thêm trường truyền, mã web, trạng thái hay dữ liệu vào nhật ký. Sau khi đã gửi thì không thể thu hồi qua thao tác hủy cục bộ. Không hiển thị kết quả đến muộn của tab đã ẩn.

### Bằng chứng kiểm thử

| Lượt | Kết quả |
|---|---|
| RED lần đầu | 10 lỗi trong 0,22 giây. Hai lỗi do fixture thiếu trường requests nên không dùng hai lỗi này làm bằng chứng hành vi. |
| RED sau sửa fixture | 11 lỗi, 1 đạt trong 0,15 giây, mã 1. Có giao dịch chồng nhau, việc vẫn chạy sau đóng và một lần gửi khi PID đã đổi trong lúc mở ống. |
| GREEN | 12/12 trong 0,83 giây. Kiểm thử nhóm được 113 đạt, 4 bỏ qua trong 32,11 giây. Bốn ca Windows chưa chạy. |
| RED bổ sung | Hai lỗi, một đạt, 12 không chọn trong 0,21 giây. Khi đã bắt đầu chờ mở ống, ẩn tab hoặc đóng cửa sổ vẫn phát yêu cầu xin mã. |
| GREEN bổ sung | 15/15 đạt trong 0,90 giây. Bao gồm trường hợp người dùng tự thử lại sau phản hồi không chắc chắn. |
| Chạy lại | Năm tiến trình độc lập đều 15/15 trong 0,84, 0,81, 0,79, 0,80 và 0,80 giây. Kiểm tra cùng các ca IPC, giao diện, Spec Kit và truy vết được 31/31 trong 1,38 giây, đối chiếu 67 liên kết mới. |
| Hồi quy đầy đủ | 1.220 đạt, 0 lỗi, 29 bỏ qua trong 277,21 giây, mã 0. Có 27 ca cần Windows gồm bài mới về báo cáo chậm và hai ca DNS cần trình duyệt Linux cô lập. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/unit/test_dashboard_queue.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_dashboard_queue.py --tb=line --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_dashboard_queue.py tests/unit/test_dashboard_lifecycle.py tests/unit/test_dashboard_process.py tests/unit/test_product_ui.py tests/unit/test_scm_client.py tests/unit/test_request_ipc.py tests/unit/test_audit_ipc.py tests/unit/test_child_web_ipc.py tests/unit/test_setup_ipc.py tests/integration/test_report_ui.py tests/integration/test_child_web_session.py tests/integration/test_child_consent.py tests/integration/test_request_activity.py tests/integration/test_requests.py tests/integration/test_audit.py tests/integration/test_report_browser.py tests/integration/test_requests_browser.py tests/integration/test_child_web_browser.py tests/integration/test_audit_browser.py tests/integration/test_windows_product.py tests/unit/test_agent_bundle.py -ra --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_dashboard_queue.py -k 'disappears or manual_retry' --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py tests/unit/test_dashboard_queue.py tests/unit/test_product_ui.py tests/unit/test_scm_client.py tests/unit/test_audit_ipc.py tests/unit/test_request_ipc.py tests/unit/test_child_web_ipc.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

SHA-256 danh sách băm của 12 tệp Python sửa và thêm theo thứ tự LC_ALL=C là `7b5425e9a36f3bc17e006e90b4f8440490b1df9d04d2c93f315b4b9e47d6c9ea`. Tối đa 337 dòng/tệp và 39 dòng/hàm. Wheel thử nghiệm khớp 180 tệp, SHA-256 `e583cf3c580493014a0404e44c8f2d375d77a834e3ac40383e64aa251fb14b76`. [Gói r15](../windows-agent-package/README.md#bản-r15-dùng-chung-hàng-đợi-trong-góc-của-em) đã kiểm tra ngoại tuyến.

**Windows NOT RUN.** Trong [test_dashboard_slow_initial_report_does_not_starve_other_tabs](../../../tests/integration/test_windows_product.py), giữ báo cáo 2,25 giây trên Named Pipe, kiểm tra cả ba tab Tk hiển thị đúng kết quả. Cần Lab Windows được cấp quyền. Không thay timeout mạng hoặc giới hạn 8 giây đọc phản hồi, không ngăn ứng dụng khác đồng thời mở ống. Cần kiểm tra thời gian chờ tổng, khởi động lại Service, đối chiếu hai vai trò và quyền trên Windows Client. Chưa nghiệm thu độc lập.

## Mở lại kho khi thiếu dữ liệu

**PARTIAL · P2 và P3 bàn giao.** Đầu vào [d7fdc43](https://github.com/techeback-ctrl/OpenGuard/commit/d7fdc43d360462ad3044fce18c25489203750dfe), nhánh `codex/ogk-handover-19899db`. Ngày 13-12-2026 giờ Việt Nam, macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. Theo Q1-A/B, Q2, Q4-E/G/H và Q5. T031/T037, T035/T041, T056/T064, T057/T065, liên quan T076/T083, FR/AC-014, 018, 011, 012, 030. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#mở-lại-kho-của-core-trong-lab) và [hướng dẫn](../../windows-agent-handover.md#restart-with-existing-state).

### Hành vi và phép thử

[Kiểm thử khởi động lại](../../../tests/integration/test_core_storage_restart.py) dùng tệp thật trong thư mục tạm, đường dẫn tiếng Việt có dấu cách, ký tự # và %. Chính sách có chữ ký. Quota thử một giây, sau đó tiến đồng hồ đến khi hết 60 giây ân hạn. Ghi LOCK và một lô đang chờ. Kiểm tra độc lập với bài demo ba phút. Mô phỏng trạng thái đăng nhập, ACL, DPAPI, phản hồi ghép máy, đồng hồ và điểm bắt đầu worker. Không thay đổi máy thật.

- Trước khi sửa, [Core](../../../agent/service/components.py) có thể tạo lại cặp `command.db` và `policy.db` đã mất dù kho ghép và hàng đợi vẫn còn. [Bộ thử khóa](../../../tests/conftest.py) trước đó từ chối mở lại khóa nếu cho phép tạo. Đã sửa để phản ánh đúng [hành vi mở khóa đã có](../../../agent/storage/keys.py).
- [Bộ mở SQLite](../../../agent/storage/database.py) dùng URI mã hóa đường dẫn và chế độ rw khi mở lại. Chỉ khởi tạo lúc tạo kho mới. Từ chối mất tệp trong quá trình chạy ở cả bốn DB. Không tự tạo kho thông tin xác thực mới trên runtime cũ. Khi Service Lab yêu cầu mở lại trạng thái đã ghép, [kiểm tra cả thư mục runtime](../../../tools/scm_lab/product_runtime.py).
- Thử tách riêng từng tệp, cả cặp quota, cả ba DB runtime, cả thư mục quota, tám bảng và các bản ghi bắt buộc. Khi thiếu kho, không khởi động đồng bộ. Trả lại đúng tệp thử rồi mở lại, bộ đếm, khóa, biên nhận và lô chờ khớp dữ liệu cũ kể cả khóa chống trùng. Phải xác minh lại giờ trước khi dùng. UNLOCK gỡ khóa thủ công và quota vẫn hết.
- [Hàng đợi](../../../agent/sync/outbox.py) từ chối lô mất sự kiện, chỉ kiểm tra tồn tại theo khóa hàng ở bước này. Bài thử buộc thất bại nếu giải mã sự kiện trước khi tái xác thực. Giữ nguyên [kiểm kê bốn kho](../../../PRIVACY.md#agent-sqlite-columns-in-the-lab). Không quét tệp ngoài thư mục thử hoặc tạo bảng đánh dấu lần mở.

### Nhật ký kỹ thuật

| Lượt | Kết quả |
|---|---|
| RED lần đầu | 16 lỗi, 5 đạt trong 1,11 giây. Mất hai tệp quota vẫn gọi điểm khởi động. Mất hàng đợi, bảng hoặc tệp đang dùng có thể tạo lại kho rỗng. |
| GREEN và kiểm tra bổ sung | 113/113 đạt trong 4,62 giây. Thêm trường hợp mất mốc dọn, mất chính sách sau khi đã tính quota, mất kho thông tin xác thực và thiếu sự kiện. 4 lỗi và 22 đạt trong 1,06 giây. Sau sửa 118/118 đạt trong 2,77 giây. |
| RED và GREEN lần cuối | Hai lỗi trong 0,34 giây khi kiểm tra lô giải mã nội dung không cần thiết và thư mục biến mất sau mở kho. Tệp kiểm thử đạt 28/28 trong 1,14 giây sau sửa. |
| Hồi quy trước chỉnh bộ thử | Lượt nhóm 205 đạt, một lỗi khi dừng TLS trong 37,07 giây. Hồi quy 1.149 đạt, 28 bỏ qua, một lỗi khi dừng TLS trong 225,47 giây. Cả hai lượt trả mã 1. |
| Dừng máy chủ thử | [Điều phối kết thúc](../../../tests/integration/tls_fixture.py) từng yêu cầu dừng lúc kết nối còn đang đóng. Quan sát InvalidState từ luồng Server ở hai ca stop và hidden. [Thử thứ tự](../../../tests/integration/test_tls_teardown.py) có 1 lỗi, 2 đạt trong 0,06 giây. Thêm thời gian chờ kết nối tối đa một giây trước yêu cầu dừng. Giữ nguyên các kiểm tra lỗi, rò kết nối và tác vụ. Đạt 3/3 trong 0,04 giây. Chỉ điều chỉnh fixture, không thay máy chủ sản phẩm hay phụ thuộc. |
| Thử lại | 208/208 đạt trong 37,83 giây. Ba tiến trình chạy riêng ba ca `-k rechecks_before_owned_close` của test_product_journey đều đạt trong 23,38, 16,31 và 18,68 giây. Truy vết và Spec Kit 5/5 đạt trong 1,94 giây. |
| Hồi quy sau sửa bộ thử TLS | 1.151 đạt, 28 bỏ qua, một lỗi trong 400,86 giây, mã 1. Không lặp lỗi TLS. Trong test_loopback_ptr_diagnostic_local_only, cổng TCP tạm được cấp nhưng UDP cùng số đang bận, errno 48. Chạy riêng test_dns_proxy.py và test_dns_service.py đạt 24/24 trong 4,00 giây. Không đổi ngưỡng hoặc bỏ ca kiểm tra. |
| Đối chiếu sau cập nhật hồ sơ | 41/41 ca kiểm kê, truy vết, Spec Kit và gói nguồn đạt trong 7,75 giây. |
| Hồi quy cuối | Chạy riêng sau nhóm DNS, 1.152 đạt, 0 lỗi và 28 bỏ qua trong 314,67 giây, mã 0. Có 26 ca Windows và 2 ca trình duyệt Linux cô lập. Xung đột giữa cổng tạm UDP/TCP chưa được xử lý ở mốc này. |
| Đóng gói | Wheel SHA-256 `d1aa0c4131f000e9452be981acf7c736cc3790fb5b6018962fa6edb6eb03558b`, đối chiếu 180 tệp, hai cảnh báo bỏ qua biên dịch bytecode do -B. [Gói r11](../windows-agent-package/README.md#bản-r11-kiểm-tra-kho-khi-khởi-động-lại) khớp checkout. |
| Tĩnh | 12 tệp Python, tối đa 339 dòng/tệp và 33 dòng/hàm. SHA-256 của danh sách băm mã và kiểm thử theo LC_ALL=C là `d7a1f403142a7bcab7e6d4db442c231bc0cb674770225472f5bdd41a671ba4d4`. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_core_storage_restart.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_tls_teardown.py tests/integration/test_core_storage_restart.py tests/integration/test_product_lan.py tests/integration/test_product_journey.py tests/integration/test_pin_rotation.py tests/integration/test_offline_sync.py tests/unit/test_event_outbox.py tests/unit/test_quota_engine.py tests/unit/test_command_journal.py tests/unit/test_retention_scheduler.py tests/contract/test_policy_integrity.py tests/contract/test_agent_inventory.py tests/unit/test_agent_bundle.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

**Giới hạn tại r11.** Mất cả thư mục runtime trước khi mở Core LAN vẫn có thể trùng với tình trạng ghép mới đang đợi khóa. Khi không có dấu mốc độc lập chưa phân biệt được hai trường hợp này hoặc snapshot cũ nhất quán. Không phục hồi từ bản sao thật, không tự dọn khi khởi tạo dở. Kiểm thử kiểm tra tệp, một số liên kết và mốc, không phát hiện mọi dạng mất dữ liệu. [Kiểm tra L01 mới](#quyền-khởi-tạo-kho-một-lần-trong-l01) xử lý riêng việc mất thư mục khi còn kho ghép đã mã hóa. Chưa có thử mất điện, WAL và ACL thực, hiệu lực qua reboot hoặc dừng WSS sản phẩm trên Windows Client. Cần nghiệm thu độc lập. Không đóng AC, task hay gate.

## Kết nối Core với Server LAN

**PARTIAL · P1 bàn giao.** Đầu vào [8f17452](https://github.com/techeback-ctrl/OpenGuard/commit/8f17452ab2f39bf6e95a316b6de6a7b4a2f07b7d), nhánh `codex/ogk-handover-19899db`. Chạy ngày 12-12-2026 UTC trên macOS 26.6 arm64 25G72 với CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0, cryptography 51.0.1 và Uvicorn 0.56.0. Dùng DB trống, tài khoản tổng hợp và CA tạm. Không mở cổng LAN, không sử dụng tài khoản trẻ hoặc điều khiển hệ điều hành.

| FR/AC và task liên quan | Phạm vi đã kiểm tra |
|---|---|
| 038 · T014/T025, 009 · T010/T021, 040 · T016/T027 | [Core](../../../agent/service/product.py) nhận địa chỉ IPv4 riêng, cổng, CA tệp cục bộ và một hoặc hai pin qua `for_lan_lab` khi bật `synthetic=True`. [Cấu hình](../../../agent/sync/lab_server.py) cố định cho cả HTTPS và WSS. Sai pin không gửi mã. Đổi địa chỉ, cổng hoặc tập pin không mở được kho đã ghép. Từ chối đường dẫn UNC hoặc đường dẫn thiết bị tường minh trước khi kiểm tra tệp. Kiểm tra ổ đĩa thật, ACL, thư mục cha và chuyển hướng trên Windows còn mở. |
| 033 · T060/T068, 012 · T057/T065 | Sau khi ghép và đối chiếu phạm vi trong kho, Core yêu cầu khóa của đúng cặp thiết bị và hồ sơ. Thiếu khóa không tạo kho quota hay hàng đợi. Sai khóa khi nhận chính sách lần đầu không nạp chính sách. Khi mở lại mà chữ ký đã lưu không hợp lệ, dừng trước các luồng nền. Trả lại khóa đúng rồi mở lại, lô một mục vẫn còn và được Server xác nhận. |
| 010 · T055/T063, 011 · T056/T064 | Một lần ghép, một lần làm mới sau khi mở lại, hai phiên WSS. Xác minh phiên bản 1 rồi 2 qua heartbeat. LOCK, đọc lại khóa thủ công từ journal và UNLOCK, so khớp từng ACK với kết quả phía phụ huynh. Điều kiện nhận lệnh được cấp trực tiếp trong bài thử. |
| 003 · T054/T062, 005 · T072/T079, 034 · T077/T084 | Bộ tạo sự kiện nhận một truy vấn `school.test` tổng hợp, hai báo cáo ngày đều đếm một truy vấn. Core gửi yêu cầu, phụ huynh duyệt hai lần, journal cộng đúng 900 giây một lần. Hai bên nhận cùng lịch sử và đúng một lần duyệt. |

### Phạm vi mô phỏng

[Bài tích hợp](../../../tests/integration/test_product_lan.py) dùng hai listener TLS loopback thật, thay địa chỉ nguồn ở ASGI, chuyển duy nhất đích Server cấu hình về cổng cục bộ và từ chối kết nối IP khác ngoài loopback. Vẫn kiểm tra tên IP trong chứng chỉ, CA, pin, Host, phiên và CSRF. [Phần mô phỏng Windows](../../../tests/conftest.py) thay SID, ACL và nguồn khóa tại chỗ. SQLite và AES-GCM chạy thật. Dừng tại bước ghép các thành phần của Service, gọi trực tiếp bộ cung cấp dữ liệu của IPC, không chạy Named Pipe, giao diện hoặc worker Windows. Đăng nhập web dành cho trẻ vẫn giới hạn ở loopback. [Core từ chối](../../../agent/sync/child_web_source.py) trước khi cấp mã cho địa chỉ ngoài phạm vi này.

Bộ thử giữ khóa gốc ở phía Server và chỉ cung cấp khóa theo thiết bị qua hàm tra cứu trong bộ nhớ. Không thay API ghép, bản ghi kho, giao thức, quyền hay cấu hình SCM v3. Chưa có phương thức cấp khóa và xoay khóa trên máy thật. Sự có mặt của hàm tra cứu không chứng minh nguồn khóa đã được ủy quyền. [Gói r6](../windows-agent-package/README.md#bản-r6-cho-core-và-giao-diện-lab) không cài đặt Core.

### Kết quả chạy

| Lượt | Quan sát |
|---|---|
| RED · tệp tích hợp | 19 lỗi, 1 đạt trong 5,45 giây. Thiếu API cấu hình và Core vẫn gọi Server trước khi từ chối cấp mã web. |
| GREEN ban đầu | 20/20 đạt trong 5,79 giây. Sau đó thay CA không tồn tại trong nhóm tham số bằng tệp CA hợp lệ để từng điều kiện được kiểm tra riêng. |
| RED bổ sung | 3 lỗi, 26 đạt trong 9,07 giây do kiểu ngoại lệ của CA và phiên không hợp lệ. Thêm 7 phép thử sai khóa sau khởi động lại và kiểm tra đường dẫn trước khi truy cập tệp. 6 lỗi, 1 đạt, 29 không chọn trong 1,74 giây. |
| GREEN · cùng tệp | 36/36 đạt trong 8,33 giây. |
| Nhóm tích hợp, đơn vị và hợp đồng | 151/151 đạt trong 39,79 giây. |
| Hồi quy toàn bộ | 950 đạt, 28 bỏ qua trong 169,01 giây. 26 ca cần Windows, hai ca DNS qua trình duyệt cần Linux cô lập. |
| Đóng gói | `tests/lab/check_installed_wheel.py` cài thử biệt lập và kiểm tra 177 tệp. SHA-256 wheel `636e046f0ea89641844945367a9e0d6c474e58231285c32e57a8767545d8bce3`. Kiểm tra gói UI và ZIP riêng theo biên bản r6. |

```bash
python -B -m pytest -p no:cacheprovider -q tests/integration/test_product_lan.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_{product_lan,server_lan,server_lan_flow,server_runtime,pin_rotation,quota_recovery,agent_credentials,child_web_browser,requests,report_ui}.py tests/unit/test_{child_web_ipc,agent_bundle}.py tests/contract/test_{agent_inventory,delivery_trace}.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

SHA-256 của danh sách SHA-256 và đường dẫn tám tệp Python thay đổi theo thứ tự `LC_ALL=C` là `ce827161601ab3a0b0cab9decac17ee4e91e4a5c22754eaae6f443bef4eee98f`. Tối đa 306 dòng/tệp và 33 dòng/hàm trong thay đổi này. Còn thiếu phép đo liên máy, hành vi của phiên Standard User thật, tác động đến ứng dụng và mạng, kiểm tra thời gian, xác minh vòng đời khóa, kiểm tra độc lập và quyết định Owner. Không đóng AC hoặc task.

## Đổi chứng chỉ trong cặp đã cấp trước

**PARTIAL · T014/T025, T016/T027, FR/AC-038 và 040, 2D.3-13, Q4-D/E.** Đầu vào [52346cf](https://github.com/techeback-ctrl/OpenGuard/commit/52346cf07e98a36f5b4abccf5bee210b99253d83), nhánh `codex/ogk-handover-19899db`. Thử ngày 12-12-2026 UTC trên macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0, cryptography 51.0.1, Uvicorn 0.56.0. Dùng CA tạm, dữ liệu tổng hợp, cùng một listener loopback. Không cài CA hệ thống hay tạo dịch vụ.

### Kết quả và giới hạn

- [Core v3](../../../tools/scm_lab/product_runtime.py) nhận một chuỗi như trước, hoặc một mảng JSON gồm hai SHA-256 khác nhau, mỗi giá trị có 64 ký tự hex chữ thường. Chỉ đọc cấu hình riêng đã được kiểm tra quyền. [Chính sách TLS](../../../shared/transport_policy.py) xác thực tất cả thành viên rồi cố định cặp trước khi kết nối. [HTTPS](../../../shared/pinned_https.py) và [WSS](../../../shared/pinned_wss.py) dùng cùng quy tắc. Xác minh chuỗi CA, hạn, tên máy và dấu vân tay chính xác của chứng chỉ lá trên cùng socket trước khi gửi nội dung ứng dụng. Không tự nhận pin mới, bỏ qua lỗi hay chuyển sang giao thức khác.
- [Thử thay chứng chỉ](../../../tests/integration/test_pin_rotation.py) dùng hai chứng chỉ có khóa riêng khác nhau, cùng CA, cùng tên máy và cổng. Ghép nối một lần với chứng chỉ thứ nhất. Sau khi chuyển sang chứng chỉ thứ hai và mở lại các thành phần Core, Agent làm mới phiên cho đúng thiết bị, tải và xác minh chính sách bản 2, giữ trạng thái khóa thủ công rồi nhận UNLOCK qua WSS. Trong ca riêng, phía Server quan sát một lần ghép, một lần làm mới, hai heartbeat và hai kết nối WSS.
- Kiểm tra riêng chứng chỉ thứ ba hợp lệ cùng CA nhưng không thuộc cặp, chứng chỉ sai CA, sai tên, hết hạn. Ba ca cuối có pin khớp. Không có lời gọi HTTP hoặc WebSocket vào ứng dụng Server ở cả bốn ca. Sau khi trả lại chứng chỉ hợp lệ vẫn dùng được mã ghép ban đầu. Khi gặp chứng chỉ lạ ở phút 13, Core báo mất tin cậy, không dùng ngoại lệ mất mạng và không gửi refresh token. Phải khởi tạo lại với cấu hình tin cậy để thử lại.
- [Kho thông tin xác thực](../../../agent/storage/credential_vault.py) giữ nguyên dữ liệu xác thực bổ sung cho cấu hình một pin. Với hai pin, AES-GCM ràng buộc toàn bộ cặp theo thứ tự chuẩn cùng host và port. [Kiểm thử kho](../../../tests/contract/test_agent_inventory.py) cho thấy đảo thứ tự mở lại được, thay một thành viên, đổi host hoặc cổng, tự rút xuống một pin hay thêm pin cho kho cũ đều không mở được. Không ghi đè kho cũ khi thất bại.
- [Hướng dẫn](../../windows-agent-handover.md#trusted-current-and-backup-certificates) áp dụng cho tập pin tin cậy đã chuẩn bị trước khi ghép. Cả hai pin còn hợp lệ trong giai đoạn giao nhau. Chưa có chuyển đổi kho sang tập khác, thu hồi pin cũ, xử lý khóa bị lộ, kiểm tra LAN, Railway, DPAPI/ACL thực hoặc nghiệm thu độc lập. Mô phỏng quyền, danh tính Windows và nguồn khóa cục bộ bằng [fixture](../../../tests/conftest.py). Cơ chế ký chính sách của Service vẫn dùng khóa thử. Không chạy SCM, Named Pipe hoặc xác nhận tác động Windows từ ACK này.

### Nhật ký kiểm thử

Dùng `python -B -m pytest -p no:cacheprovider -q`, thêm `--tb=short --show-capture=no`. Chỉ số giữa các hàng có phần trùng nhau.

| Phạm vi | Kết quả |
|---|---|
| RED · ba tệp đầu trong lệnh dưới, `-k 'trusted_pair or malformed_pair or vault_binds or single_pin or pin_rotation'` | 19 lỗi, 1 đạt, 27 không chọn trong 3,07 giây. Trước khi sửa, từ chối cặp đúng, kho phụ thuộc thứ tự và có trường hợp đọc CA trước khi phát hiện cấu hình sai. |
| GREEN · cùng phạm vi | 20 đạt, 27 không chọn trong 4,80 giây. |
| Bổ sung đường cấu hình tới Core, kho và chính sách | 23 bài tích hợp và kiểm kê đạt trong 5,25 giây. |
| Sau tách hàm và thêm tình huống làm mới | 1 lỗi, 150 đạt trong 36,89 giây do tên `build_agent` nằm ngoài phạm vi import của hàm kiểm thử. Chuyển import vào đầu mô-đun, chạy lại 151 đạt trong 37,72 giây. |
| Hồi quy · `-ra --tb=short --show-capture=no` | 832 đạt, 28 bỏ qua trong 131,51 giây, mã thoát 0. 26 ca cần Windows và 2 ca DNS cần môi trường Linux cô lập. |
| Tĩnh và đóng gói | 10 tệp Python, tối đa 199 dòng/tệp, 25 dòng/hàm. SHA-256 danh sách băm theo đường dẫn `fc0d58492dc9a2d76bdca86c465e0e8d9bb425e6760aef11121c08a23172f614`. Wheel cài thử đối chiếu đủ 174 tệp, hai cảnh báo bỏ qua bytecode do -B, SHA-256 `1a764a1934fe74f882d124edd9fb59dcf6f3e0884d1f6a28f47d89652330fa25`. [Gói r5](../windows-agent-package/README.md#bản-r5-với-hai-chứng-chỉ-cấp-trước) đã dựng hai lần. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/unit/test_transport_policy.py tests/contract/test_agent_inventory.py tests/integration/test_pin_rotation.py tests/integration/test_enrollment.py tests/integration/test_agent_credentials.py tests/integration/test_managed_commands.py tests/integration/test_heartbeat.py tests/integration/test_propagation.py tests/integration/test_offline_sync.py tests/integration/test_server_runtime.py tests/unit/test_quota_refresh_outage.py tests/contract/test_delivery_trace.py --tb=short --show-capture=no
```

## Tiến trình Góc của em

T009/T020, FR-008/AC-008 và FR-042/AC-042, I-01 và III.8. Đầu vào [93a3645](https://github.com/techeback-ctrl/OpenGuard/commit/93a3645b98d925bfeac592995343b91ee8ce2e79), nhánh `codex/ogk-handover-19899db`. 12-12-2026 UTC, macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0, tài khoản và dữ liệu tổng hợp.

[Điểm vào Status UI](../../../agent/tray/product.py) chỉ khởi tạo hai client cho ghép nối/trạng thái và quota. Cả hai UI kiểm tra phiên tương tác và từ chối token chứa nhóm Administrators, kể cả khi nhóm chỉ dùng để từ chối quyền. [Bộ điều khiển](../../../agent/tray/dashboard_process.py) dùng spawn với tên dịch vụ lab đã kiểm tra, PID Service đối chiếu từ SCM và hai tín hiệu đóng/đưa lên trước. Không chuyển mã, khóa, dữ liệu báo cáo hoặc đối tượng Tk từ cha. [Góc của em](../../../agent/tray/child_dashboard.py) tự tạo bốn client theo phạm vi, kiểm tra đúng Service trước và sau IPC. Việc tách client không thay cơ chế xác thực SID, phiên và thao tác tại Core.

Chỉ mở từ thao tác người dùng sau ghép nối. Nhấn lại đưa cửa sổ đã có lên trước. Khi mất phiên, nhận trạng thái từ chối, đổi thiết bị hoặc PID Service, Status UI yêu cầu đóng cửa sổ cũ. Mất mạng đơn thuần với thiết bị đã ghép không đổi chủ thể. Vòng lặp giao diện con kiểm tra tín hiệu đóng và tình trạng tiến trình cha mỗi 150 ms khi vòng lặp có thể chạy. Gỡ callback, đóng bốn bảng và xóa mã web khi thoát. Không buộc kết thúc tiến trình, không tự mở lại. Worker đang chờ IPC có thể cần chờ hết thời gian chờ trước khi tiến trình thoát.

| Bước | Kết quả |
|---|---|
| RED · [test_dashboard_process.py](../../../tests/unit/test_dashboard_process.py) | Sau khi tách lỗi môi trường thiếu Tk khỏi fixture, 11 lỗi hành vi trong 0,13 giây, gồm tự tạo Toplevel, cho phép mở sau khi mất quyền và thiếu phản hồi lỗi. |
| GREEN · thêm [test_dashboard_lifecycle.py](../../../tests/unit/test_dashboard_lifecycle.py), test_product_ui.py và test_scm_client.py trong tests/unit | 30 đạt trong 0,57 giây. Hai lần spawn thật để kiểm tra mở trùng, đổi thiết bị và đóng. |
| RED bổ sung, GREEN | 2 lỗi trong 0,10 giây vì chưa giữ PID từ lần xác minh Service. Sau sửa 32 đạt, sau khi thêm vòng lặp con mô phỏng và thoát lỗi đạt 34 trong 0,95 giây. Cùng kiểm tra truy xuất tài liệu đạt 37 trong 1,35 giây. |
| Hồi quy · `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` | 714 đạt, 0 lỗi, 28 bỏ qua trong 119,95 giây. 26 ca Windows và hai bài DNS cần trình duyệt trên Linux cô lập. |
| [Cài wheel ngoại tuyến](../wheel-install/README.md) | 174 tệp khớp. SHA-256 `f3b0128d730e3f67d7546521e2dae0ea52dff39da661ebef8efd65e3bf6cf40a`. Hai cảnh báo không biên dịch bytecode vì -B. |
| Tĩnh | Bảy tệp Python, tối đa 299 dòng/tệp và 39 dòng/hàm. SHA-256 danh sách `shasum -a 256` theo đường dẫn là `eb0470d4f2e428b1fc37ec3a3e19562667cdca323317ccf554d73e97cddba1d0`. |

**PARTIAL.** Python tạo tiến trình thật với Tk và Win32 mô phỏng. [Bài Windows cũ](../../../tests/integration/test_windows_product.py) dùng adapter trong tiến trình kiểm thử để tiếp tục kiểm tra widget, chưa chạy lại. [Quy trình Client](../../windows-agent-handover.md#verify-the-child-process-on-an-authorized-client) yêu cầu kiểm tra riêng ba tiến trình, Standard User, xử lý mất cha, restart, khay hệ thống, ACL và xóa dữ liệu hiển thị. Còn thiếu kiểm tra nhận dạng khi tái sử dụng PID, chính sách offline, bản cài và đánh giá độc lập. Không chạy CI, cài Service hoặc bật hạn chế.

## Ghép nối có xác nhận trên Status UI

T010/T021 và T009/T020, FR-009/AC-009 và FR-008/AC-008, phạm vi nhập mã và IPC. Nhánh `codex/ogk-handover-19899db`, đầu vào [4b04450](https://github.com/techeback-ctrl/OpenGuard/commit/4b04450f2ef38a02c8608cd87a7aacf94d25f9db), 12-12-2026 UTC. macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0. Tài khoản và mã thử tổng hợp.

[Status UI](../../../agent/tray/setup.py) kiểm tra ASCII trước khi viết hoa để tránh biến ký tự Unicode thành mã khác. Chỉ gửi khi người dùng đồng ý và Service đang đợi ghép. Mỗi lần gửi xóa mã và bỏ chọn đồng ý. [Named Pipe](../../../agent/service/setup_ipc.py), Core và Server cùng dùng [quy tắc mã](../../../shared/pairing.py) cũ, không chấp nhận chữ thường trên đường truyền. Lỗi định dạng không bị nhịp cập nhật trạng thái xóa mất. Thời gian chờ UI bám theo khoảng thử lại 10 giây của Core sau phản hồi thất bại, tính từ khi UI nhận kết quả. Nếu mất IPC, yêu cầu kiểm tra lại trạng thái, không khẳng định mã sai hoặc lệnh thành công.

| Phép thử | Kết quả |
|---|---|
| RED · [test_pairing_panel.py](../../../tests/unit/test_pairing_panel.py) | 24 lỗi, 1 đạt trong 0,53 giây. Giao diện chuyển mã sai xuống IPC, bỏ qua trạng thái dịch vụ hoặc thiếu phản hồi. |
| GREEN · cùng tệp và test_product_ui.py, test_setup_ipc.py, test_scm_client.py trong tests/unit | 34 đạt trong 0,18 giây. |
| RED bổ sung và GREEN | Thông báo chờ vẫn còn ở giây thứ 10, 3 lỗi và 23 đạt. Sau sửa, cả nhóm 35 đạt trong 0,16 giây, gồm rút lại đồng ý, nhập mã thứ hai ở 9,9 giây và thử lại đúng hạn. |
| Hồi quy · `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` | 688 đạt, 0 lỗi, 28 bỏ qua trong 122,75 giây. 26 ca Windows và hai ca trình duyệt DNS trên Linux cô lập. Có kiểm tra ghép nối và xoay token qua HTTPS loopback. |
| [Cài wheel ngoại tuyến](../wheel-install/README.md) | Khớp 172 tệp. SHA-256 `807b4bd9bbb9c1789402c1e7c256aa19c2754b81ff160462aa1633688f2f152d`. Hai cảnh báo không biên dịch bytecode với -B. |
| Tĩnh | Sáu tệp Python, tối đa 170 dòng/tệp, 33 dòng/hàm. SHA-256 danh sách `shasum -a 256` theo đường dẫn là `df4faef1d0757785b62994947f661f6a4b2b6de1a6aca7c8aa94f99e42d8e960`. |

**PARTIAL.** Kiểm tra callback bằng widget và IPC giả, không mở cửa sổ thật. Chưa nghiệm thu giao diện, SID, phiên và quyền Standard User trên Windows 10/11, ghép nối liên máy, cấp khóa chính sách hoặc review độc lập. Không bật CI hay triển khai.

Baseline Child Request and Approval: [verified receipts](../child-request-approval/README.md#verified-hosted-closure--2026-12-12), Linux 505 / Windows 303 / SCM 5 PASS. T007/T009/T010/T018/T020/T021/T025/T027/T028/T063/T064/T079 and related FR-001/004/005/007/008/009/010/011/038/040/042/044; existing task IDs and client acceptance remain.

## Increment history and actual CI

- [65f5a38](https://github.com/techeback-ctrl/OpenGuard/commit/65f5a3842f8b6836be7c024e4c9b2658f7d60942): test-first credential scenarios, prior receipts. [Linux 48943122055](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48943122055), job 150532582213: 505 passed, 3 failed (missing module), 21 skipped, 9 warnings, 155.85s. RED.
- [da5ca42](https://github.com/techeback-ctrl/OpenGuard/commit/da5ca4281c363175b27fd41d86fe53733cd18a63): pinned enrollment/refresh API, core credential owner, DPAPI-backed ACL SQLite vault, Windows vault tests. [Linux 48943179329](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48943179329), job 150532768956: **508 passed, 22 skipped, 9 warnings in 159.01s**. All three initial credential tests GREEN. [SCM 48943179337](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48943179337) success on that source; legacy fixture only.
- [cac063a](https://github.com/techeback-ctrl/OpenGuard/commit/cac063aa026ac1aac93c389ff1b9c03491872e70): ProductRuntime, authenticated setup pipe, managed event sync and rotating WSS reconnect, protected composition of quota/command/report/request and optional loopback DNS, ServiceRuntime owned application gate. [Linux 48943259594](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48943259594), job 150533013155: **510 passed, 22 skipped, 9 warnings in 158.96s**, including rotation and setup allowlist. [SCM 48943259613](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48943259613) success on that source; legacy fixture only.
- [40c1820](https://github.com/techeback-ctrl/OpenGuard/commit/40c1820f067c020062734cfd3ce508f56afeb0a5): visible Status UI, native Notification Area registration, independent Child Dashboard, async pairing/status, actual Windows UI/IPC tests. 
- [48519d2](https://github.com/techeback-ctrl/OpenGuard/commit/48519d22d21d5f6aee8f2a0128f6f0bcf94717e1): disposable LocalSystem product marker and SCM start/pair/restart/rotate/stop/uninstall test, stale heartbeat labeling, hard event errors stop product runtime.
- [6d619e2](https://github.com/techeback-ctrl/OpenGuard/commit/6d619e2b413d7a7e011f0dc5c4c1f87666d354b0): credential-loss quota fail-safe, source-only ZIP/manifest staging, [handover runbook](../../windows-agent-handover.md), package and fail-safe tests.
- Current increment: integrated native synthetic policy/Quota/LOCK/UNLOCK/owned app admission/UDP-TCP DNS safety regression through same ProductRuntime; separate UI/report/request test; detect missing/replaced taskbar and retry icon registration. Final source-specific native, SCM and Linux CI pending.

## Architecture and privacy

`ProductRuntime(..., synthetic=True)` explicitly requires a loopback HTTPS origin, pinned certificate and an interactive SID/session. Setup pipe exists before pairing; exact SID/session and trusted service PID, no arbitrary operations. Operator obtains one-use parent-authorized code; UI sends code only after consent and clears it; core requests /enroll using a random persisted pseudonymous installation fingerprint, never hardware inventory. Existing server code/consent/ownership and expiry retained, enrollment and refresh reject HTTP/query. CredentialVault uses existing DPAPI-protected independent AES-GCM key, private ACL, SQLite WAL FULL sync, compare-and-swap durable encrypted record bound to origin host/port/cert pin. Access token in memory only. Refresh token plus existing device/child ID stored in protected record, not UI. Refresh at 780s (120s before 900s expiry), one manager serializes callers; restart uses existing refresh token. Scope mismatch, wrong certificate, corrupt vault or missing key fail closed. Refresh response loss may require deliberate reauthorization; no automatic duplicate enrollment. No production re-pair/key rotation procedure yet. Status is limited to state/device ID/runtime/heartbeat/policy revision/reason/DNS listener readiness; no secret, hardware data or activity history.

Existing EventSync, WSS durable ACK, signed policy, quota, report, request and retention modules reused. Managed event sync waits for credentials, reconnects after unauthorized and stops on untrusted/storage error; WSS reconnects with changed access token and resumes journal. Missing credential invalidates trusted quota anchor and observation. DNS listener optional, loopback only; app gate only evaluates/reconciles explicitly owned cooperative fixtures, never arbitrary PIDs. Service stops workers and releases listeners on stop; product status does not claim actual Windows-wide enforcement.

UI: setup, actual credential state, fresh heartbeat, confirmed policy only when trusted, separate Child Dashboard using existing report/request IPC. Notification Area registered via Win32 shell, status window shown and normally closable; missing icon readiness or hidden/minimized Status UI withdraws visible-scope signal. Child Dashboard can close independently. No stealth, autostart, privilege escalation, anti-uninstall or actual host network settings changes. Native icon presence is not independently certified on every shell configuration; actual client shell/Explorer restart acceptance remains OPEN.

## Installation scope and remaining gates

Existing authorized hosted SCM harness creates only temporary demand-start unique fixture; new v3 config has no preissued credentials and uses fixed synthetic policy signing fixture only. New SCM pairing test binds runner caller SID, not separate Standard User positive pairing. Existing Standard User ACL/recovery tests stay unchanged; full Windows 10/11 dedicated Standard User pairing, actual native shell, production installer signing, real scoped OS enforcement and adapter rollback remain T086/T087 gates. Source ZIP staging is **not MSI/EXE or release**, no production install or deployment. Activity generation from real allowed sources, unified audit history, profile CRUD and final report/demo remain next increments. No main change or OpenAI API key.


## Native regression incident — 2026-12-12

Exact source 1f40759: [Linux 48943661815](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48943661815), job 150534309550: 514 passed, 25 skipped, 9 warnings, 181.69s. [SCM 48943661885](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48943661885), job 150534309638: 6/6 PASS including v3 unpaired bootstrap, protected restart rotation and normal removal. [Windows 48943661853](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48943661853), job 150534330059: focused stopwatch repetition 2 failed at add15 service and Tray after parent ACK; repetitions 1 and 3 PASS, upper error .002s and .008s. Remaining focused steps skipped after failure; loopback regression 314 passed, 1 failed, 1 warning (Tk Variable.__del__ main thread not in main loop), 1911.10s. Product pairing and workers ready PASS; child dashboard entry timed out. DNS 7/7 lifecycle, 35/35 focused, 50/50 blocked per protocol, 0/20 education false positives; app 19/19 PASS. No ALL PASS claim.

Source review identified native Tcl state comparison to Python string, incomplete deterministic UI disposal, and loss of elapsed time between authenticated heartbeat receipt and later policy confirmation. These are concrete defects consistent with failure modes; the old log does not uniquely establish the ADD15 cause. New tests must preserve all original checks, 5s post-ACK wait, 900ms observation lease, 200ms poll, 2s stopwatch tolerance and three repetitions. No real client monitoring or new enforcement.


## UI lifecycle and quota repair

- [e5b3e4b](https://github.com/techeback-ctrl/OpenGuard/commit/e5b3e4bf9c084371fc3c5d22ba84ae315bd958ca): preserve exact baseline failure receipts; add deterministic six-second policy-fetch delay, receipt monotonic/floor checks, ttk state helper and poll-disposal tests; extend actual Windows pairing case to invoke button, reopen child window and validate native callback/cleanup.
- [56bd436](https://github.com/techeback-ctrl/OpenGuard/commit/56bd43602b9f74d349d05fd64a2d99b2a26791c6): record monotonic receipt before policy verification; preserve that origin through authenticated confirmation; reject future, regressed or expired receipt and projected time below durable floor. Existing policy version, epoch, monotonic trust, command timestamp checks, lease and durable transaction semantics retained. No guessed clock adjustment to command timestamps. Add bounded synthetic timeout diagnostics for service/tray mode/reason, trusted time lag, bonus and in-flight IPC.
- [fbededb](https://github.com/techeback-ctrl/OpenGuard/commit/fbededbf772c8f51e66c8ebf2d8263b17f2a5446): use ttk.instate/ttk.state for native enablement and actual invoke rather than Tcl object versus Python string comparison. Remove reentrant update_idletasks in state handler; explicit idempotent UI disposal cancels after jobs, releases Tk variables on owning thread, discards late IPC responses and closes panels. Notification callback accepts only currently registered ready icon; missing shell remains safe stop, no simulated icon success. 
- Final increment: actual Tk teardown test while setup/report/request worker replies are held; release only after window destruction, confirm no callbacks from late responses; three focused native UI repetitions with unraisable exceptions treated as failures. Existing three stopwatch repetitions, complete native loopback suite, 5s ACK-to-UI check, 2s stopwatch threshold, 900ms lease and 200ms poll unchanged. Native stopwatch still runs if UI focus fails. No test omitted or timeout increased to hide error.

Historical log established two failure stages, not a unique cause for ADD15. Receipt delay is a source-level defect with a deterministic regression; final exact-revision Windows results are required before closure. Notification Area actual shell acceptance is conditional on shell availability in hosted Runner; full Windows 10/11 client remains OPEN. No new enforcement, deployment or main changes.

## Verified hosted UI lifecycle closure — 2026-12-12

Exact [4a8cdd0](https://github.com/techeback-ctrl/OpenGuard/commit/4a8cdd078e54f0b3b629a820d0abae5a05c45b48): [Linux 48949795335](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48949795335) job 150554038132, 520 passed / 26 skipped / 9 warnings, 155.93s. [Windows 48949795337](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48949795337) job 150554058529, 322 selected passed in 1925.95s; UI pairing, child dashboard, actual notification restore callback and held-worker teardown each 3/3, no unraisable warning; stopwatch upper errors .016/.003/.010/.015s <=2s; ADD15 ACK+UI 4.109–4.137s in focused repetitions; 1500/1500 accelerated active seconds. DNS UDP/TCP 50/50 each, education 0/20, owned app 19/19, NT6 and rollback PASS. [SCM 48949717293](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48949717293) job 150553786464, 6/6 PASS on fbededb; last change tests/workflow/docs only. Actual RED 514 PASS/5 FAIL on e5b3e4b, clock fix 517 PASS/2 FAIL, UI fix 520 PASS. Windows Server 2022 ProductType3; actual client acceptance OPEN. Next Activity & Audit integration.
