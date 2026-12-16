# Final product acceptance — T086/T087

> **Hồ sơ Lab lịch sử** · [OpenGuard Kids trên Railway](../final/README.md) · Tài liệu dưới đây mô tả bản cũ hoặc quy trình LAN riêng. Đợt nghiệm thu Cloud dùng duy nhất Windows 11 x64 và bảng C01–C14 trong tài liệu liên kết.

## Bảy hạng mục bàn giao

**Chưa đủ điều kiện bàn giao.** Cập nhật ngày 13-12-2026 từ mốc [19899db](https://github.com/techeback-ctrl/OpenGuard/commit/19899db436e8704865558cf16673744a8773107c). [Bốn tình huống](#bốn-tình-huống-trong-một-lần-chạy-core) đã chạy trong Lab cục bộ. Cả bốn vẫn cần [bản cài trên Windows 10 và 11 x64](#bốn-tình-huống-cần-quay-trên-bản-cài-thực). Các giai đoạn dưới đây là cách nhóm công việc bàn giao của Owner. Giữ nguyên 90 task và quy tắc nghiệm thu.

| Hạng mục | Đã kiểm tra | Điều kiện còn thiếu |
|---|---|---|
| 1 · P1 · Vận hành liên máy | [Server với cấu hình LAN](server-runtime/README.md#cấu-hình-server-cho-lab-lan-cô-lập), [kiểm tra cấu hình trước khi ghép](windows-agent-integration/README.md#kiểm-tra-cấu-hình-core-trước-khi-ghép), [đối chiếu chứng chỉ tại Core](windows-agent-integration/README.md#core-đối-chiếu-chứng-chỉ-trước-khi-ghi-kho), [vòng đời Service](windows-agent-integration/README.md#vòng-đời-service-với-core-lan), ghép thiết bị, chính sách, HTTPS/WSS và [ba kênh IPC](#kết-nối-core-lan-với-đúng-service) trên loopback. | Cấp khóa HMAC riêng cho Core sau ghép bằng phương thức được duyệt. Chạy Service LAN với tài khoản thật trong Lab và điều khiển từ máy thứ hai. |
| 2 · P2 · Ứng dụng | [Quyết định trước khi mở và khi đang chạy](safe-lock-app-lab/README.md) trên ứng dụng hợp tác. | Kiểm tra ứng dụng thông thường đang mở và mở mới sau quota, đúng tài khoản, ngoại lệ NT6, cảnh báo và phục hồi. |
| 3 · P2 · Mạng | [DNS UDP/TCP và đóng kết nối thử](network-safety-closure/README.md), lệnh và duyệt thêm giờ trong Lab. [Đối chiếu DNS giữa các mốc cài và gỡ](network-safety-closure/README.md#đối-chiếu-dns-trong-phiên-cài-và-gỡ) đã thử với dữ liệu tổng hợp. | Đo lưu lượng thực, kiểm tra kết nối đang mở, địa chỉ trực tiếp, IPv6, DoH/DoT, ngoại lệ trường học và kênh quản lý. Xác minh phục hồi chỉ các cấu hình OGK sở hữu. |
| 4 · P2 · Windows Client | [Hướng dẫn và các ca thử Client](../windows-agent-handover.md). Windows Server 2022 là môi trường riêng. | Hai VM được phép, snapshot, tài khoản Standard User, người lớn đóng vai, giám sát biểu tượng, mất mạng, reboot, Service, NT6 và biên bản từng hệ điều hành. |
| 5 · P3 · Cài và gỡ | [Trình cài giao diện ngoại tuyến](windows-agent-package/README.md#trình-cài-giao-diện-lab), [đối chiếu Server ngoại tuyến](windows-agent-integration/README.md#đối-chiếu-server-ngoại-tuyến), thử lỗi cài đặt, kiểm tra cây và gỡ trong môi trường mô phỏng. | Tích hợp Core, cấu hình Server tin cậy, ghép thiết bị, nâng cấp hoặc phục hồi, gỡ và đối chiếu trạng thái Windows trước/sau. |
| 6 · P4 · Bảo mật và quyền riêng tư | [Kiểm kê SQLite](privacy-inventory/README.md), [mã hóa trường Server](private-fields/README.md), [thử khôi phục sau khi cấp sai khóa](offline-event-sync/README.md#đối-chiếu-khóa-trước-khi-ghi-hoạt-động), [phản hồi đến muộn và mất quyền](parent-child-report-ui/README.md#phản-hồi-đến-muộn-sau-khi-xóa-hoặc-mất-quyền). | Kiểm chứng cấp, thay và thu hồi khóa, xử lý rủi ro phụ thuộc, DPAPI/ACL và các nơi lưu ngoài cơ sở dữ liệu, kiểm tra PQG và review độc lập. |
| 7 · P4 · Hồ sơ | [Spec Kit trong checkout](spec-kit-activation/README.md#tích-hợp-vào-checkout), [đối chiếu đường dẫn kiểm thử](spec-kit-activation/README.md#đối-chiếu-đường-dẫn-kiểm-thử-của-41-must), [truy vết](../../specs/001-openguard-kids-mvp/traceability.md), [báo cáo](../report.md), [video từ Core và hai phiên web](#video-từ-core-và-hai-phiên-web) cùng hai video dùng sự kiện mẫu. | Đối chiếu Analyze trên bản cuối, xử lý phát hiện, nghiệm thu độc lập, hoàn tất hồ sơ và video từ chính bản cài Windows đã kiểm thử. |

**Cách đọc kết quả mở khóa.** UNLOCK gỡ khóa thủ công. Khi đã hết hạn mức, cần duyệt yêu cầu thêm giờ hoặc cấp ADD15 đúng thiết bị trong lịch cho phép. Không đánh dấu khôi phục nếu mới thấy lệnh được nhận. Phải thử lại ứng dụng, truy cập mạng và đối chiếu biên nhận.

**Thử khởi động lại sau khi hết giờ.** [L01 đã mã hóa](windows-agent-integration/README.md#quyền-khởi-tạo-kho-một-lần-trong-l01) phân biệt thiết bị đang chờ khóa và thiết bị đã dùng quyền khởi tạo kho. Trong bản thử tổng hợp, mất thư mục runtime sau khi hết giờ khiến Core dừng. Khi trả đúng kho và xác thực lại thời gian, UNLOCK vẫn không cấp lại quota. Trên Client, kiểm tra [khôi phục đồng bộ các kho](../windows-agent-handover.md#restart-with-existing-state) và ghi nhận riêng trường hợp mất điện. Không chỉnh L01 để tiếp tục bài thử.

**Thử phản hồi đến muộn.** T074/T081 và T075/T082. Khi đang tải báo cáo, hoàn tất xóa và đối chiếu trạng thái trên Agent trước khi cho phản hồi cũ về. Lặp lại sau khi đổi phiên. [Quy trình](../windows-agent-handover.md#check-report-deletion-and-session-changes) tách trường hợp Core loại kết quả cũ khỏi thời điểm cửa sổ đã mở xóa nội dung.

**Thử lịch sử trong tình huống 4.** Trong [lần thử r24](activity-audit-integration/README.md#xem-lịch-sử-sau-một-mục-quá-lớn), mục chứa hai chính sách vượt giới hạn kênh thiết bị. Góc của em báo rõ việc bỏ qua một mục khi chọn **Cũ hơn**. Trên [Client được phép](../windows-agent-handover.md#check-older-history-after-a-large-change), kiểm tra lại hai phiên bản trước, nút **Mới nhất**, lần tự làm mới và tình huống thu hồi quyền. Đối chiếu nội dung đầy đủ của mục lớn trong phiên phụ huynh.

**Thử mất phản hồi ghép trong tình huống 1.** [Gói r25](windows-agent-package/README.md#bản-r25-xác-minh-mã-thiết-bị-trước-khi-lưu) kiểm tra mã thiết bị trước khi ghi. [Thử cục bộ](device-enrollment/README.md#xác-minh-mã-thiết-bị-trước-khi-lưu) đã tái hiện việc Server ghi nhận thiết bị nhưng Client chưa nhận được kết quả hợp lệ. Trong [Lab được phép](../windows-agent-handover.md#if-the-pairing-result-is-uncertain), kiểm tra hai phía trước khi cấp mã mới. Dừng nếu không xác định được đúng thiết bị cần thu hồi.

**Đối chiếu hồ sơ khi ghép máy.** [Hai hồ sơ trùng biệt danh](family-onboarding/README.md#ghép-máy-khi-hồ-sơ-trùng-biệt-danh) vẫn có hai mã hồ sơ khác nhau. Trong tình huống 1, chuyển hồ sơ trước khi tạo mã ghép. Kiểm tra yêu cầu xác nhận lại, đúng thiết bị sau ghép và quyền truy cập của từng tài khoản.

**Điểm cần Owner quyết định về sửa hồ sơ.** Tại [4e9cab6](https://github.com/techeback-ctrl/OpenGuard/commit/4e9cab6e39704196d6ce949f16ec6bfae08a649e), [M12](../decisions.md) dòng 308 cho phép chủ sở hữu chỉnh hồ sơ tối thiểu. [F4 trong đề bài](../source/MoTa_Doan_QLyViecSuDungPCCuaTre.extracted.md) dòng 269–270 đòi hỏi giá trị cũ và mới cho mọi thay đổi, trong khi [kiểm kê hồ sơ](https://github.com/techeback-ctrl/OpenGuard/blob/4e9cab6e39704196d6ce949f16ec6bfae08a649e/PRIVACY.md#L190) loại biệt danh khỏi nhật ký. [Mã hiện tại](../../server/profiles.py) chỉ ghi lần tạo. Đề xuất khi đổi biệt danh, chỉ lưu hai giá trị trước và sau đã mã hóa trong nhật ký hiện có theo thời hạn tối đa 90 ngày, cho phép xem đúng phạm vi. Chưa mở rộng dữ liệu hoặc bật đổi tên. Liên quan T011/T022, T077/T084, T076/T083, FR/AC-041, 034 và 030.

**Thử đổi phiên ở tình huống 1.** Mở trang quản lý trên hai thẻ dùng chung cookie, tạo mã thử ở thẻ đầu. Tại thẻ thứ hai, đăng xuất rồi đăng nhập bằng tài khoản mẫu khác. Trở về thẻ đầu và kiểm tra chỉ có hồ sơ hiện tại. Không được tự tạo mã mới, khôi phục lựa chọn đồng ý hoặc hiện lại mã cũ. [Kết quả trên Chrome cục bộ](family-onboarding/README.md#khi-quay-lại-thẻ-quản-lý-gia-đình) còn cần đối chiếu trên trình duyệt của máy phụ huynh. Không ghi hình mã ghép, mã hồ sơ hoặc cookie.

## Kết nối Core LAN với đúng Service

**PARTIAL · T009/T020, T010/T021 và T014/T025.** [Ba kênh IPC và xử lý khởi động lại](windows-agent-integration/README.md#kết-nối-core-lan-với-đúng-service) đã chạy với mã trong bản cài giao diện mô phỏng. Khi thử tình huống 1, kiểm tra [tên dịch vụ, quyền và mã ghép](../windows-agent-handover.md#separate-lan-integration-check) trên đúng tài khoản. Tên đúng chưa chứng minh danh tính. Thu riêng kết quả sau khi Service khởi động lại lúc đang nhập mã và lúc đang chờ phản hồi. Còn chờ cấp khóa từng máy, Service LAN, kết nối ngoài loopback và phép thử Windows Client.

## Khôi phục yêu cầu khi mạng gián đoạn

**PARTIAL · T054/T062, T057/T065, T076/T083.** [Bài thử cục bộ](child-request-approval/README.md#khôi-phục-yêu-cầu-chưa-xác-nhận) đã tách trường hợp Server chưa nhận và trường hợp mất phản hồi sau khi lưu. Trong tình huống 3 và 4 trên Client, [thử lại với hai máy](../windows-agent-handover.md#check-an-interrupted-request-in-the-authorized-lab). Xác minh không có POST khi mở lại, không lộ đối tượng khi mất quyền và không cộng giờ lần hai. Cần bằng chứng cho từng bản Windows.

Owner direction: consolidate client-only checks at final product acceptance while continuing independent implementation. This is not a release approval.

## Video từ Core và hai phiên web

**P4 bàn giao · PARTIAL.** T029, T042, T053, T070, T085, T086 và T087. Dùng mã [f89e2ac](https://github.com/techeback-ctrl/OpenGuard/commit/f89e2ac69cde665b57e650ca3707d3440a82f4a9) trên `codex/ogk-handover-19899db`, ngày 13-12-2026 giờ Việt Nam. Xem [ánh xạ bốn tình huống với FR/AC](#bốn-tình-huống-trong-một-lần-chạy-core). [Bài thử Core](../../tests/integration/test_product_journey.py) cung cấp đồng hồ, các điểm kiểm tra truy cập và đối chiếu báo cáo. Trong bản ghi này, kịch bản điều khiển chuột trên giao diện web trong hai phiên Chrome tách biệt. Lô hoạt động đến từ [ProductRuntime](../../agent/service/product.py) và [bộ ghi của Core](../../agent/sync/activity.py). Không nạp sẵn sự kiện báo cáo.

**Tệp ngoài Git.** `OpenGuard-Kids-demo-Core-Lab-f89e2ac.mp4` có 1.764.435 byte, SHA-256 `84ad37f1e023730ed69ed42f92e636a60852b61c7d74eac47595161ff91daf22`. H.264, 1.600 × 900, 12 hình/giây, 1.111 khung, 92,58 giây, có lời dẫn bằng chữ và không có âm thanh. Cảnh 3 và 8 là bảng đo do bộ thử kết xuất từ kết quả quan sát trong lượt ghi. Mười một cảnh khác ghi vùng hiển thị của trang web. Các mốc dưới đây theo thời gian video.

| Từ giây | Nội dung |
|---:|---|
| 0,00 | Dashboard hiển thị hồ sơ thử và một máy đã ghép đang trực tuyến. |
| 5,67 | Xem chính sách phiên bản 1, ngày thường và cuối tuần đều 180 giây. |
| 11,83 | Sau 60 giây ân hạn, còn 0 giây. Core từ chối mở reader.exe, DNS UDP/TCP trả REFUSED cho ordinary.test và game.test, NOERROR cho school.test. Kết nối HTTPS thử đã đóng. |
| 18,83 | Gửi UNLOCK. Có biên nhận gỡ khóa thủ công. Kiểm tra lại vẫn bị hạn chế do hết giờ. |
| 26,67 | Trẻ xin thêm 15 phút. |
| 33,08 | Phụ huynh duyệt yêu cầu cho máy đã chọn. |
| 39,75 | Trẻ cập nhật phản hồi. Biên nhận và sổ lệnh của Core xác nhận cộng 900 giây. |
| 45,33 | Đã dùng 180 giây, còn 900 giây. Core cho mở ứng dụng. HTTPS kết nối mới thành công, game.test vẫn bị chặn. |
| 52,33 | LOCK khi còn giờ. Ứng dụng và kết nối thử lại bị hạn chế. |
| 60,17 | UNLOCK khôi phục truy cập. Giữ nguyên 900 giây. |
| 68,00 | Báo cáo ngày của phụ huynh sau khi đồng bộ 13 sự kiện từ Core. |
| 75,75 | Góc của em cùng ghi 180 giây dùng reader.exe, một truy vấn school.test, một lần chặn ứng dụng và một lần chặn miền. |
| 83,50 | Đối chiếu tám mục nhật ký. Phụ huynh mở giá trị trước và sau khi duyệt. |

**Cách kiểm tra.** macOS 26.6 arm64, CPython 3.14.5, Chrome 158.0.8127.109 và FFmpeg 9.0.2. [Máy chủ](../../server/app.py) và Core cùng tiến trình với SQLite, TLS, DNS và WSS trên loopback. Một hồ sơ và một máy được ghép qua HTTPS với sự đồng ý trong Lab trước cảnh đầu. Dùng một bộ khóa ngẫu nhiên riêng trong RAM cho lượt thử. Đăng nhập phụ huynh trên web, nhận mã dùng một lần cho phiên trẻ qua hàm xử lý IPC của Core. Bỏ qua các màn hình xác thực, che mã định danh và địa chỉ trong văn bản trước khi thu hình. Kịch bản một lần có SHA-256 `b970ed82db8880ac4c4be318d215aabc3529b924da0ac860b0501c3b71ac25b6`.

Trong lượt chạy có một lần ghép, năm heartbeat và một kết nối WSS. Từng lệnh trên trang được đối chiếu bằng mã mới và biên nhận, sau đó thử lại ứng dụng và mạng. Giữa cảnh 10 và 11, bộ thử mô phỏng mất hiển thị, xác minh Core từ chối thêm một lệnh LOCK và giữ nguyên hàng đợi. Khôi phục hiển thị rồi đối chiếu ngày, tuần và nhật ký qua API trước khi xem trên web. Chỉ nguồn DNS thử có danh tính tạo lịch sử. Sau khi dừng, bộ thử kiểm tra Core, cổng DNS, cache và các miền đến resolver. Lượt chạy thử đầu dừng ở cảnh 7 vì nút cập nhật nằm ngoài vùng hiển thị. Sau khi sửa bước cuộn trong kịch bản, cả lượt rút gọn và lượt ghi đầy đủ đều hoàn tất. Đếm khung bằng ffprobe, giải mã toàn bộ bằng `ffmpeg -v error -xerror -i VIDEO.mp4 -map 0:v:0 -f null -` và xem một khung đại diện mỗi cảnh.

**Đối chiếu sau ghi hình.** Chạy `python -B -m pytest -p no:cacheprovider -q tests/integration/test_product_journey.py tests/integration/test_lan_scm_adapter.py::test_four_scenarios_under_service_lifecycle tests/integration/test_child_web_browser.py tests/integration/test_requests_auth_browser.py tests/integration/test_requests_browser.py tests/integration/test_report_browser.py tests/integration/test_audit_browser.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py -ra --tb=short --show-capture=no`. Có **21 ca đạt trong 35,39 giây**, mã 0. Spec Kit trả đúng thư mục feature. Đối chiếu được 23 liên kết cục bộ trong phần hồ sơ thay đổi. Không đổi mã sản phẩm hay đánh dấu hoàn thành task.

**Giới hạn.** Hai phiên web trên cùng máy. Mô phỏng thời gian, Windows, danh tính, DPAPI, ACL, kênh IPC và mẫu hoạt động. Bài thử chỉ điều khiển kết nối hợp tác và kiểm tra quyết định mở ứng dụng mẫu. Không đo độ trễ từ video. Chưa nghiệm thu tác động đến Internet hay tiến trình Windows thật, kênh cấp khóa, bộ cài Core hoặc [bốn tình huống trên hai thiết bị](#bốn-tình-huống-cần-quay-trên-bản-cài-thực).

## Video đối chiếu báo cáo hai máy

**P4 bàn giao · PARTIAL.** [Báo cáo riêng từng máy](parent-child-report-ui/README.md#báo-cáo-riêng-từng-thiết-bị), T072/T079, T073/T080, T074/T081 và T086. FR/AC-005, 027 và 028. Ghi bằng mã của cùng thay đổi với biên bản này, ngày 13-12-2026 giờ Việt Nam. Video `OpenGuard-Kids-demo-bao-cao-hai-may-Lab.mp4` lưu ngoài Git. H.264, 1.600 × 900, 12 hình/giây, không âm thanh, 393 khung hình, 32,75 giây, 863.547 byte. SHA-256 `93a5f69325b8dd00ef3279c2e2373c2d28f0de78a3793fc62d5789a62f34f1f7`.

| Từ giây | Giao diện và quan sát |
|---:|---|
| 0,00 | Phụ huynh mở Dashboard. Hồ sơ Mây Xanh có hai máy trực tuyến. Chọn Báo cáo máy này trên thẻ A. |
| 5,67 | Báo cáo A có 90 giây dùng paint.exe, hai truy vấn school.test và mỗi loại chặn một lần. |
| 12,25 | Trở về Dashboard rồi chọn máy B. Báo cáo B có 45 giây dùng notes.exe, một truy vấn game.test và mỗi loại chặn một lần. Chọn Xem tất cả thiết bị. |
| 18,00 | Báo cáo tổng của phụ huynh có 135 giây, ba truy vấn DNS, hai lần chặn ứng dụng và hai lần chặn tên miền. Hai khoảng sử dụng có phần trùng nhau. |
| 25,33 | Góc của em trên web hiển thị cùng số liệu, cả hai ứng dụng và hai miền. Phiên trẻ không có biểu mẫu xóa. |

Máy macOS 26.6 arm64, CPython 3.14.5, Chrome 158.0.8127.109, FFmpeg 9.0.2. Chạy [Server CLI](../../server/runtime.py) trong tiến trình riêng với DB trống, khóa và CA tạm. [Tạo hồ sơ và ghép hai thiết bị](../../tests/integration/test_server_runtime.py) qua HTTPS, kiểm chữ ký chính sách bản 1 và gửi hai heartbeat. Hai máy mô phỏng gửi chín sự kiện mẫu qua API. Kiểm tra giá trị báo cáo máy qua API trước khi mở Chrome. Dùng hai hồ sơ trình duyệt tạm, đăng nhập phụ huynh qua giao diện và trẻ bằng mã web một lần. Kết nối trong máy qua 127.0.0.1. Không ghi màn hình đăng nhập hoặc ghép nối.

Quay vùng hiển thị thật bằng Chrome. Mã thiết bị và hồ sơ trong phần chữ được thay bằng A, B và tên hồ sơ mẫu. Cột trái là lời dẫn. Kiểm tra trước từng khung để tránh ghi mã hoặc thông tin xác thực. Thao tác chọn báo cáo bằng sự kiện chuột, kiểm tra số liệu trên trang và lược thời gian tải giữa các cảnh. Không dùng thời lượng video để đo độ trễ. Lượt chạy thử đầu thiếu phiên bản chính sách trong heartbeat nên Server từ chối. Đã sửa script ghi hình bằng cách gửi phiên bản vừa xác thực, chạy thử đủ năm cảnh rồi ghi bản cuối. Script dùng một lần có SHA-256 `633e5494cdc898e6ec2a07cd4d135e59460fcfd17a9459762890ce6304131674`, dùng lại bộ ghi của [video trước](#video-web-trong-lab). Đã đếm khung bằng ffprobe, giải mã toàn bộ bằng `ffmpeg -v error -xerror -i VIDEO.mp4 -map 0:v:0 -f null -` không lỗi và xem tám khung đại diện.

**Phạm vi còn thiếu.** Bản ghi bổ sung cho tình huống thứ tư. Chưa chứng minh hai máy Windows độc lập, hoạt động thực của Agent, cài/gỡ hoặc tác động và phục hồi mạng.

## Bốn tình huống trong một lần chạy Core

**Lần chạy qua lớp Service LAN.** [Biên bản r33](windows-agent-integration/README.md#vòng-đời-service-với-core-lan) và [bài thử toàn luồng](../../tests/integration/test_lan_scm_adapter.py) dùng lại các phép đo dưới đây với SCM mô phỏng. Đã kiểm tra thêm lúc dừng, mở lại, sự kiện đổi phiên, quyền của ba kênh và trường hợp không thể trả luồng về danh tính Service. Mạng liên máy và tác động lên ứng dụng Windows thực chưa được nghiệm thu.

**PARTIAL · T029, T042, T053, T070, T085 và T086.** [Mã sản phẩm 86caf39](https://github.com/techeback-ctrl/OpenGuard/commit/86caf391f26fa6ea9ef88e8a2269f2b49811d7ae) trên `codex/ogk-handover-19899db`, kiểm tra ngày 12-12-2026 UTC. [Bài tích hợp](../../tests/integration/test_product_journey.py) dùng một hồ sơ, một thiết bị và cùng một cơ sở dữ liệu từ lúc ghép đến khi kết thúc. Không thay mã sản phẩm. Tách phần chỉ dựng thành phần khỏi [fixture LAN](../../tests/integration/test_product_lan.py) để chạy vòng đời thật của `ProductRuntime` và `ServiceRuntime` trong phép thử này.

| Tình huống | Kết quả quan sát trong Lab cục bộ | Đối chiếu FR/AC |
|---|---|---|
| 1. Quản lý thiết bị | Từ DB trống, đăng nhập và tạo hồ sơ. Core từ chối danh tính phiên không khớp. Ghép đúng phạm vi, nhận chính sách bản 1. Dashboard nhận diện đúng thiết bị đang online. Năm lần heartbeat ở giây 0, 60, 120, 180, 240. Một kết nối WSS xuyên suốt. | 009 · T010/T021, 010 · T055/T063, 033 · T060/T068, 038 · T014/T025 |
| 2. Hết giờ | Quota 180 giây, ghi một cảnh báo ở mốc còn 60 giây. Trong 60 giây ân hạn, HTTPS tiếp tục dùng socket cũ. Giây 240, từ chối mở ứng dụng mẫu, DNS UDP/TCP trả REFUSED cho miền thông thường. Client hợp tác tự đóng socket. Miền và ứng dụng trường học được miễn. | 006 · T030/T036, 014 · T031/T037, 017 · T034/T040, 022 · T044/T049, 023 · T045/T050 |
| 3. Khôi phục | UNLOCK khi hết quota vẫn giữ hạn chế. Trẻ gửi yêu cầu, phụ huynh duyệt. Agent nhận ADD15, tăng 900 giây một lần dù duyệt lại. Ứng dụng được phép, HTTPS tạo kết nối mới, miền trò chơi vẫn bị chặn. Khi còn giờ, LOCK rồi UNLOCK khôi phục truy cập, còn 900 giây và vẫn tính 180 giây đã dùng. Mất hiển thị làm dừng hạn chế, không thêm sự kiện và từ chối LOCK. | 003 · T054/T062, 011 · T056/T064 |
| 4. Báo cáo và lịch sử | Trước đồng bộ, báo cáo Server có hai sự kiện yêu cầu và duyệt, thời lượng ứng dụng bằng 0. Core hiển thị riêng số mục đang chờ. Gửi lô một lần, lần sau rỗng. Cả hai bên khớp báo cáo ngày và tuần gồm 180 giây sử dụng ứng dụng, một truy vấn miền, một lần chặn ứng dụng và một lần chặn miền. Nhật ký trùng nhau, một quyết định duyệt và năm lệnh, gồm lệnh bị từ chối. | 005 · T072/T079, 027 · T073/T080, 034 · T077/T084 |

**Lớp chạy thật.** Máy chủ HTTPS và WebSocket với CA tạm và pin, luồng giao lệnh WSS và kiểm tra quyền nhận qua `ManagedQuota.eligible`, SQLite và mã hóa, bộ xử lý IPC gọi trong tiến trình, luồng DNS và kết nối HTTPS thử. Các truy vấn đến cổng DNS chung không tạo lịch sử cho trẻ. Chỉ nguồn thử có danh tính gửi sự kiện. Resolver chỉ thấy hai miền trường học và thông thường. Sau khi dừng, kiểm tra cổng TCP không nhận kết nối, UDP có thể được dùng lại, cache rỗng và Core báo đã dừng.

**Lớp mô phỏng.** Hai IP trong ASGI dùng hai cổng loopback. Cấp khóa từng thiết bị trong bộ nhớ. Thay Named Pipe Windows, ACL, DPAPI, trạng thái phiên và hiển thị. Bộ thử cung cấp mẫu mỗi 0,5 giây trong chu kỳ quota và gọi trực tiếp các bước tính, heartbeat và truyền lô theo đồng hồ điều khiển được. Chỉ thử quyết định mở ứng dụng và client mạng hợp tác. Không tác động lên chương trình, Internet, DNS hệ thống hay firewall của máy. Không dùng thời gian chạy pytest làm bằng chứng cho ngưỡng 5 giây hoặc độ chính xác thời gian Windows.

**Lệnh và kết quả.** macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0, SQLite 3.54.1, Uvicorn 0.56.0, cryptography 51.0.1. Dữ liệu tổng hợp. Đây là phép kiểm thử bổ sung đối với chức năng hiện có, không có vòng RED/GREEN mã sản phẩm mới. Lần đầu đạt trong 3,72 giây. Thêm khóa thủ công và kiểm tra dữ liệu đang chờ, đạt trong 4,31 giây. Sau khi đối chiếu trường sự kiện, hai lần khóa và kiểm tra mất hiển thị, nhóm dưới đạt 118/118 trong 33,66 giây. Hồi quy toàn bộ đạt 997 trong 158,98 giây, không lỗi. Bỏ qua 26 ca Windows và hai ca DNS cần Linux cô lập. Chạy lại bài tích hợp riêng ở ba tiến trình pytest mới đều đạt, lần lượt 4,17, 4,40 và 4,14 giây.

```sh
python -B -m pytest -p no:cacheprovider -q tests/integration/test_product_journey.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/integration/test_{product_journey,product_lan,quota_recovery,quota_live,activity_sources,dns_service,dns_existing_session,requests,audit}.py tests/unit/test_{native_quota,managed_quota,app_rules}.py tests/contract/test_delivery_trace.py --tb=short --show-capture=no -x
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

Hai tệp Python kiểm thử, tối đa 310 dòng/tệp và 31 dòng/hàm. SHA-256 danh sách băm xếp theo đường dẫn `LC_ALL=C` là `b1ef6876f02cfdc0e10ab98070743ff0183a65ab379eac8be7bb128e9676d343`. Kết quả không thay thế [nghiệm thu trên bản cài thực](#bốn-tình-huống-cần-quay-trên-bản-cài-thực) hay video Windows. Tất cả cổng native và review độc lập còn mở.

## Video web trong Lab

**PARTIAL · T070, T085 và T086.** Đã ghi giao diện web của [f6889ab](https://github.com/techeback-ctrl/OpenGuard/commit/f6889ab139a62796603dc0ec3ac4ba5f52784d87) ngày 12-12-2026 UTC. Tệp bàn giao cục bộ `OpenGuard-Kids-demo-web-Lab-f6889ab.mp4` được lưu ngoài Git. Không đưa video lên GitHub hoặc dịch vụ công cộng. Thời lượng 70,75 giây, H.264 1600 × 900, 12 hình/giây, 849 khung, 1.522.814 byte. Chú thích tiếng Việt, không thu âm. SHA-256 `66cbd8eacd5f1794e3ddf9b8c1ec279994b6954453d0496f15a287ca537f54d6`.

| Giây bắt đầu | Thao tác và điều quan sát được | Đối chiếu |
|---:|---|---|
| 0,00 | Dashboard nhận heartbeat từ một thiết bị đã ghép, hiện hồ sơ Mây Xanh và chính sách bản 1. | T055/T063 · FR/AC-010 |
| 6,00 | Từ Góc của em, gửi yêu cầu thêm 15 phút. Danh sách hiển thị đang chờ. | T054/T062 · FR/AC-003 |
| 12,67 | Phụ huynh xác nhận và chấp thuận. Trang phản hồi còn chờ Agent xác nhận. | T054/T062 · FR/AC-003 |
| 19,33 | Agent nhận ADD15 qua WSS, ghi 900 giây vào journal và gửi ACK. Phụ huynh đọc kết quả trên màn hình lệnh. | T056/T064 · FR/AC-011 |
| 24,83 | Tải lại phản hồi ở phiên trẻ. Yêu cầu đã được chấp thuận và Agent đã xác nhận. | T054/T062 · FR/AC-003 |
| 30,67 | Phụ huynh chọn khóa, xác nhận rồi gửi. Agent ghi trạng thái khóa thủ công, không cộng giờ. | T056/T064 · FR/AC-011 |
| 38,42 | Phụ huynh gửi UNLOCK. Agent gỡ khóa thủ công. Journal vẫn có đúng 900 giây đã cộng. | T056/T064 · FR/AC-011 |
| 46,17 | Báo cáo ngày của trẻ có 180 giây dùng ứng dụng, ba truy vấn DNS, một lần chặn ứng dụng và một lần chặn miền từ lô mẫu. | T072/T079, T074/T081 · FR/AC-005, 028 |
| 53,92 | Đối chiếu đủ bốn chỉ số trên trang phụ huynh cùng ngày và cùng hồ sơ. | T072/T079, T073/T080 · FR/AC-005, 027 |
| 61,67 | Hai phiên có cùng sáu mục nhật ký sau khi che định danh. Mở giá trị cũ và mới của quyết định cấp thêm giờ. | T077/T084 · FR/AC-034 |

### Môi trường và cách ghi

Trên macOS 26.6 arm64 25G72, dùng CPython 3.14.5, SQLite 3.54.1, Chrome 158.0.8127.109 và FFmpeg 9.0.2. [Khởi tạo Server](../../tests/integration/test_server_runtime.py) từ DB trống, CA tạm và bảy khóa ngẫu nhiên. Tạo tài khoản và hồ sơ tổng hợp. Ghép một thiết bị bằng mã dùng một lần, lấy chính sách qua HTTPS có pin. Bộ thử tự cấp khóa xác minh từ khóa gốc trong tiến trình thử nghiệm. Dùng heartbeat, kiểm tra chữ ký, journal và bộ tính quota với điều kiện phiên giả lập. Bảy sự kiện mẫu được gửi qua API có xác thực để kiểm tra báo cáo. Không quan sát ứng dụng hay mạng của người dùng.

Dùng [hai hồ sơ Chrome tạm](../../tests/integration/report_browser.py), một phiên phụ huynh đăng nhập bằng mật khẩu, một phiên trẻ bằng [mã web dùng một lần](../../tests/integration/test_child_web_browser.py). Chỉ quay nội dung trang sau xác thực. Thao tác biểu mẫu bằng sự kiện chuột của trình duyệt. Che UUID, mã hồ sơ và IP trong các nút văn bản dùng để ghi hình. Kiểm tra nội dung hiển thị trước từng khung. Cột bên trái là chú thích biên tập. Giữ các trang, kết quả và quyết định thật của bản web. Ghép các đoạn theo trình tự, lược thời gian chuyển cảnh và tạo kết nối. Không dùng thời lượng video để đo ngưỡng độ trễ.

Lần chạy thử đầu dừng vì cổng cô lập của bộ thử không hợp lệ. Lần sau không phân giải được tên localhost trong trình duyệt bị giới hạn mạng. Dùng cổng loopback dành riêng không nhận kết nối và địa chỉ 127.0.0.1 trong chứng chỉ, giữ kiểm tra pin của Agent. Bản chạy thử ngắn đã qua cả mười cảnh. Bản ghi cuối xác nhận lần lượt ADD15, LOCK và UNLOCK trong journal với trạng thái được phép, hạn chế rồi được phép. Hai báo cáo cùng trả `[180, 3, 1, 1]`. Script ghi hình một lần nằm ngoài dự án, SHA-256 `7b77fc9e0312c012216a11b11e5dc08e94e8fa1a9ea87d77ffb8afdd5770a24d`. Dùng ffprobe đếm khung, giải mã toàn bộ bằng `ffmpeg -v error -xerror -i VIDEO.mp4 -map 0:v:0 -f null -` không lỗi, kiểm tra hình đại diện của cả mười cảnh.

Lần chạy này chỉ ghi bằng chứng từ chức năng đã có. Không phát sinh thay đổi mã sản phẩm hoặc bước RED mới. Hồi quy của [bản nguồn](command-retention/README.md#giới-hạn-lưu-lệnh-trên-server) có 791 bài đạt, 28 bỏ qua. Sau khi quay, đối chiếu lại bằng `python -B -m pytest -p no:cacheprovider -q tests/integration/test_server_runtime.py::test_separate_server_same_family_two_devices_and_restart tests/integration/test_requests_auth_browser.py tests/integration/test_requests_browser.py tests/integration/test_child_web_browser.py tests/integration/test_report_browser.py tests/integration/test_audit_browser.py tests/integration/test_quota_live.py tests/contract/test_delivery_trace.py` đạt 11/11 trong 12,36 giây.

**Còn thiếu.** Hai trình duyệt cùng máy, Agent dùng dữ liệu và điều kiện Lab. Việc khóa chỉ thể hiện trạng thái logic. Chưa có cảnh hết hạn mức, tác động lên ứng dụng hoặc Internet thật, khôi phục mạng, ghép nối liên máy hoặc cài/gỡ trên Windows. Cần quay bốn tình huống bên dưới trên máy được phép và có review độc lập.

## Bốn tình huống cần quay trên bản cài thực

Đã [chạy trước tình huống hết giờ và khôi phục](safe-lock-app-lab/README.md#hết-hạn-mức-và-khôi-phục-sau-khi-duyệt-thêm-giờ) bằng đồng hồ mô phỏng và kết nối loopback. Bài kiểm tra phân biệt UNLOCK với duyệt thêm giờ và kiểm tra luật chặn miền còn hiệu lực sau khi khôi phục. Đây là lần chạy sau video web. Trên VM được phép, dùng [trình cài giao diện r33](windows-agent-package/README.md#bản-r33-dừng-khi-không-thể-trả-danh-tính-service) và Core cùng phiên bản. Gói này chưa cài đặt Core. [Kiểm thử Core với cấu hình LAN](windows-agent-integration/README.md#kết-nối-core-với-server-lan) chỉ thay địa chỉ trong bộ thử và cấp khóa trong RAM. Chưa có tích hợp LAN trong Service cài trên Windows.

Mốc đối chiếu [19899db](https://github.com/techeback-ctrl/OpenGuard/commit/19899db436e8704865558cf16673744a8773107c). Bốn giai đoạn bàn giao của Owner gom các task hiện có. Giữ nguyên lộ trình P0–P8 trong hồ sơ thiết kế. Tất cả các dòng sau còn **NOT RUN trên Windows Client**.

| Tình huống | Cách nghiệm thu trong lab được phép | Bằng chứng cần giữ |
|---|---|---|
| P1 · Quản lý từ máy khác | Sau khi xác nhận [địa chỉ và chứng chỉ Server](server-runtime/README.md#cấu-hình-server-cho-lab-lan-cô-lập) trong lab được phép, từ DB trống, dùng tài khoản phụ huynh đăng nhập trên máy thứ hai, tạo hai hồ sơ và chọn đúng hồ sơ để ghép thiết bị Windows. Kiểm tra mã chỉ dùng một lần, thử truy cập chéo, xuất bản phiên bản chính sách mới. | Bản dựng, cấu hình TLS đã khử bí mật, vai trò từng máy, phiên bản xuất bản và phiên bản thực sự được áp dụng trong 60 giây. [Luồng khởi tạo đã chạy cục bộ](family-onboarding/README.md). |
| P2 · Hết giờ | Trong lịch cho phép, dùng quota 180 giây và 60 giây lưu công việc. Kiểm tra ứng dụng thông thường đã mở và mở mới, kết nối đã có và kết nối mới. Kiểm tra riêng NT6 bằng đích giả lập, [thông báo khởi động](windows-agent-integration/README.md#thông-báo-khi-mở-trạng-thái), [biểu tượng Status UI](windows-agent-integration/README.md#biểu-tượng-trạng-thái-và-quyền-lấy-mẫu), Dashboard và đường điều khiển. | Mốc monotonic, thông báo, tác động quan sát được, phiên Standard User, kiểm chứng tài khoản ngoài phạm vi và từng trường hợp mạng bên dưới. Dừng nếu không bảo đảm NT6. |
| P2 · Khôi phục từ xa | Khi hết quota, thử UNLOCK và xác nhận vẫn bị giới hạn. Duyệt xin thêm giờ hoặc ADD15 đúng thiết bị trong lịch cho phép. Nếu có khóa thủ công, gỡ riêng bằng UNLOCK. Thử lại ứng dụng và Internet. | ACK, thời gian từ lệnh đến tác động thực dưới 5 giây khi online, quota tăng đúng một lần, bằng chứng đường điều khiển liên tục và cấu hình được khôi phục. |
| P4 · Đối chiếu lịch sử | Mở [Báo cáo máy này](parent-child-report-ui/README.md#báo-cáo-riêng-từng-thiết-bị) để đối chiếu với Agent cùng máy, ngày/tuần UTC+7. Chuyển về tất cả thiết bị để so với phiên web của trẻ. Đối chiếu thời lượng ứng dụng, số truy vấn miền, lần chặn, yêu cầu và nhật ký. Thử [mở các tab khi báo cáo tải chậm](windows-agent-integration/README.md#hàng-đợi-cho-các-tab-góc-của-em), mất mạng, kết nối lại, thu hồi và xóa. | Tách dữ liệu đã đồng bộ và đang chờ. Kiểm tra không ghi trùng, không hồi sinh sau xóa, không suy diễn thời gian web từ DNS. |

P3 là điều kiện chạy lại cả bốn tình huống trên bản cài. Trên từng Windows 10 và 11 x64, ghi phiên bản OS, snapshot, SHA-256 bộ cài, trạng thái trước cài, sau khởi động lại, sau dừng và sau gỡ. [Thử cài gián đoạn và gỡ khi có tệp chỉ đọc](../windows-agent-handover.md#verify-recovery-in-a-disposable-client-vm) ở thư mục tạm trước lần cài qua giao diện. Ghi từng [mốc đối chiếu DNS](../lab-safety.md#đối-chiếu-dns-trong-phiên-cài-và-gỡ) của phiên thử. So sánh riêng DNS qua khởi động lại, firewall, chính sách trình duyệt, dịch vụ, tiến trình và quyền truy cập trước/sau, bao gồm thay đổi hợp lệ của quản trị viên. Không quay mã ghép nối, bí mật hay dữ liệu thật. Giữ kết quả có sai lệch trong [sổ bằng chứng](README.md).

## Conditions for sign-off

- [ ] Authorized disposable Windows 10/11 x64 client VM, snapshot, synthetic accounts/data and independent administrator recovery.
- [ ] Trusted visible Status UI, separate Child Dashboard, standard-user session binding, fail-safe and normal uninstall.
- [ ] Real scoped app/network enforcement, DNS adapter configuration rollback, owned firewall/browser policy restoration; DNS worker exception to SCM recovery; no changes to unrelated users/services/settings.
- [ ] NT6 school and synthetic emergency dependencies, server HTTPS/WSS, IPv6/DoH/DoT/direct-IP and existing connections in consented scope; never call real emergency services.
- [ ] Actual provider SafeSearch where permitted, no adult content, no HTTPS decryption; distinguish synthetic catalog and production coverage.
- [ ] Native quota timing, offline/reconnect/revoke, policy expiry and effective-state command ACK, policy propagation <=60s and online command <5s.
- [ ] Parent/child end-to-end UI, auth/session/ownership, requests, activity generation, privacy inventory/retention, audit and responsive layout.
- [ ] Full regression, dependency/residual risk review, independent human review, Spec Kit analyze and final evidence; no release until all MUST gates pass.

Hosted Windows Server 2022 is not client acceptance. Existing source 03d6cd0 proves socket rollback and service-process recovery with active DNS, not modified adapter rollback or isolated worker exception recovery. See network-safety-closure/README.md.
