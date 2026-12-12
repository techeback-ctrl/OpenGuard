# OpenGuard Kids · Báo cáo kỹ thuật đồ án Mạng máy tính

**Bản làm việc trước nghiệm thu Windows 10/11 x64**

Mốc bàn giao [19899db](https://github.com/techeback-ctrl/OpenGuard/commit/19899db436e8704865558cf16673744a8773107c). Video web ghi ở [f6889ab](https://github.com/techeback-ctrl/OpenGuard/commit/f6889ab139a62796603dc0ec3ac4ba5f52784d87). Các phép thử sau video gồm [mất ACK](evidence/child-request-approval/README.md#xác-nhận-cộng-giờ-sau-khi-mất-kết-nối) và [khôi phục sau hết giờ](evidence/safe-lock-app-lab/README.md#hết-hạn-mức-và-khôi-phục-sau-khi-duyệt-thêm-giờ). [Đề bài](source/MoTa_Doan_QLyViecSuDungPCCuaTre.extracted.md) · [Mã bài kiểm thử và giới hạn theo AC](../specs/001-openguard-kids-mvp/traceability.md) · [Biên bản chạy](evidence/README.md).

## 1. Bài toán và kết quả hiện tại

Phụ huynh cần quản lý thời gian theo từng máy, nhận yêu cầu của trẻ và thấy tác động của quyết định từ xa. Trẻ cần biết khi nào giới hạn có hiệu lực, ai đặt luật, cách xin thêm giờ và dữ liệu nào được ghi nhận. Hệ thống phải duy trì các đường truy cập an toàn ngay cả khi hết giờ.

Trong lần [chạy tích hợp Server](evidence/server-runtime/README.md), hai thiết bị giả lập thuộc cùng một hồ sơ dùng khóa chính sách khác nhau. Phụ huynh duyệt lại cùng một yêu cầu hai lần. Thiết bị đích chỉ nhận thêm **900 giây một lần** trong sổ lệnh thử. Báo cáo tuần ghi một truy vấn cho thiết bị thứ nhất và không có truy vấn cho thiết bị thứ hai. Sau khi Server khởi động lại, hai thiết bị, chính sách và năm mục nhật ký vẫn đọc được.

Đây là một Server chạy thành tiến trình riêng với HTTPS/WSS trên cùng máy. Trong phép thử tiếp theo, hai đầu kết nối TLS trên loopback mô phỏng hai IP riêng. Server từ chối máy ngoài danh sách ở tầng ứng dụng. Trong [bài thử Core với cấu hình LAN](evidence/windows-agent-integration/README.md#kết-nối-core-với-server-lan), sau khi đổi sai khóa, Core từ chối mở lại chính sách đã lưu trước khi khởi chạy đồng bộ. Khi dùng đúng khóa, một lô chờ được gửi và xác nhận. Chưa có phép đo liên máy hoặc bằng chứng rằng một máy Windows cài mới đã hạn chế rồi khôi phục được ứng dụng và Internet.

[Video web và chỉ mục mười cảnh](evidence/final-product-acceptance.md#video-web-trong-lab) ghi một lần chạy riêng có hai phiên Chrome và một thiết bị giả lập. Sau khi phụ huynh duyệt yêu cầu, màn hình hiện chờ Agent xác nhận. Biên nhận WSS cho biết thiết bị được cộng 900 giây. Sau lệnh khóa và mở khóa thủ công, số giây đã cộng không thay đổi. Báo cáo của hai bên cùng ghi nhận 180 giây dùng ứng dụng, ba truy vấn DNS, một lần chặn ứng dụng và một lần chặn miền. Các chỉ số lấy từ sự kiện mẫu qua API.

## 2. Thiết kế hệ thống và giao thức

### 2.1. Thành phần và ranh giới tin cậy

| Thành phần | Trách nhiệm và mã nguồn | Điểm cần phân biệt khi thử |
|---|---|---|
| Dashboard phụ huynh | [Đăng nhập](../server/auth_ui.py), [hồ sơ](../server/profile_ui.py), [chính sách](../server/parent_policy_api.py), [yêu cầu](../server/request_ui.py) và [báo cáo](../server/report_ui.py) | Server kiểm tra phiên, quyền sở hữu ở truy vấn và CSRF khi ghi. Chọn một máy để cấp thêm thời gian. |
| OGK-Server | [FastAPI và Uvicorn](../server/runtime.py), [SQLite WAL và migration](../server/db.py) | Một tiến trình phục vụ HTTPS và WSS. Mặc định nghe tại 127.0.0.1:8443. [Chế độ LAN](evidence/server-runtime/README.md#cấu-hình-server-cho-lab-lan-cô-lập) cần một IPv4 riêng, chứng chỉ đúng IP và từng địa chỉ máy khách được phép. Lớp DB này dùng trực tiếp sqlite3. |
| Core Service | [Ghép nối và vòng đời](../agent/service/product.py), [đồng bộ](../agent/sync/), [đếm giờ](../agent/time/), [DNS](../agent/dns/) | Thiết kế đặt Core dưới LocalSystem. Phần thử SCM chỉ dùng dịch vụ của lab và đầu mối mạng cục bộ. |
| Status UI và Góc của em | [Ứng dụng Windows](../agent/tray/product.py), giao tiếp với Core qua Named Pipe | Tại mốc 0530f65 hai cửa sổ còn chung tiến trình. [Bản cập nhật I-01](evidence/windows-agent-integration/README.md#tiến-trình-góc-của-em) tách Góc của em bằng spawn. Cần xác minh cả ba tiến trình và quyền Standard User trên Windows Client. |

### 2.2. Luồng dữ liệu

Dashboard gửi yêu cầu qua HTTPS. Server ghi thay đổi cùng thông tin kiểm toán và công bố phiên bản chính sách cho thiết bị. Agent lấy bản có chữ ký, xác thực và đánh giá các điều kiện tại máy trẻ. Lệnh khẩn có kênh WSS riêng. Báo cáo lấy dữ liệu đã đồng bộ theo quyền của từng bên. Trình duyệt và tiến trình giao diện không được cấp khóa gốc của Server.

Phiên kết nối còn sống chỉ cho biết kênh truyền đang hoạt động. Để đo hiệu lực một lệnh, cần ghi thời điểm phụ huynh gửi, Agent nhận, tác động quan sát được trên hệ điều hành và ACK tương ứng. Lúc mất mạng, giao diện phải phân biệt lệnh đang chờ với lệnh đã áp dụng.

### 2.3. Vòng đời và giao thức bắt buộc

| Bước | Giao tiếp trong bản lab | Điều kiện đúng và cách xử lý lỗi |
|---|---|---|
| 1. Ghép đôi | Phụ huynh chọn hồ sơ, xác nhận đồng ý và gửi [POST /enroll/code](../server/enrollment_api.py). Agent gửi mã cùng dấu nhận dạng cài đặt qua `POST /enroll`. | Mã 8 ký tự, dùng một lần trong 10 phút. Server ràng buộc chủ sở hữu và trẻ, trả định danh thiết bị, định danh trẻ, access token 15 phút và refresh token. Mã hết hạn, đã dùng hoặc sai phạm vi bị từ chối. |
| 2. Làm mới phiên | [Agent](../agent/sync/credentials.py) giữ access token trong RAM, làm mới qua `POST /auth/device/refresh`. | [Refresh token có hạn 30 ngày](evidence/device-enrollment/README.md#thời-hạn-sau-khi-đổi-token) từ khi cấp hoặc đổi thành công. Yêu cầu thất bại không gia hạn. Không lấy lại quyền từ token cũ sau khi bị từ chối. Cần thử cấp và xoay khóa trên máy cài thật. |
| 3. Nhịp tim | Mỗi 60 giây, [POST /heartbeat](../server/devices.py) gửi trạng thái, phiên bản, ngày quota và số giây đã dùng. Server trả giờ UTC, phiên bản mới nhất và tối đa 32 tóm tắt lệnh chờ đầu hàng. | Khi lệch phiên bản, Agent gọi [GET /policy](../server/device_api.py), kiểm tra phạm vi, HMAC-SHA256 và phiên bản trước khi dùng. Tóm tắt chỉ có mã lệnh, loại, hạn. WSS vẫn giao lệnh. Cần cập nhật đồng thời hai đầu cho hợp đồng này. |
| 4. Điều khiển | Phụ huynh tạo lệnh bằng [POST /commands](../server/command_api.py). Agent nhận qua [WSS /commands](../server/command_channel.py). | Theo dõi bằng mã lệnh, đối chiếu biên nhận khi mất ACK, không phát lại lệnh quá 5 phút. Mục tiêu online dưới 5 giây đến tác động thật. |
| 5. Ngoại tuyến | Lưu chính sách hợp lệ và số đã dùng theo thiết bị. [Outbox](../agent/sync/outbox.py) giữ tham chiếu lô. Khi kết nối lại, kiểm tra phiên, quyền và mốc xóa qua [GET /events/state](../server/event_api.py) trước khi gửi `POST /events`. | Server [xác minh lại sự đồng ý](evidence/device-enrollment/README.md#xác-minh-đồng-ý-khi-kết-nối-lại) trong cả hai giao dịch, kể cả khi gửi lại lô. Nếu khóa giải mã sai hoặc hồ sơ đổi chủ, lô bị từ chối và vẫn ở Agent. Giữ khóa chống trùng cho cùng lô. Server ghi giao dịch trước ACK. Agent chỉ dọn lô sau ACK hợp lệ. Kiểm tra cả trường hợp Server đã ghi nhưng phản hồi bị mất. |
| 6. Hết hiệu lực | [Thử mất mạng khi làm mới phiên](evidence/offline-refresh/README.md) dùng mốc xác nhận chính sách gần nhất và đồng hồ đơn điệu. | Hết **72 giờ**, ngừng hạn chế của OGK và thu thập mới. Không tự gia hạn khi thử kết nối lại hoặc lùi đồng hồ. Dừng an toàn sớm nếu mất hiển thị, mất quyền hoặc không chứng minh được hiệu lực. |

Chọn fail-open sau 72 giờ để một chính sách cũ không khóa máy vô thời hạn khi gia đình mất đường điều khiển. Đổi lại, thiết bị có thể hoạt động ngoài giới hạn khi mất mạng kéo dài. Cần thông báo rõ tình trạng này. Phép thử tại 72 giờ trừ một microgiây và đúng 72 giờ dùng thời gian mô phỏng.

## 3. Thời gian, ứng dụng và mạng

**F1.** Mỗi thiết bị có hạn mức riêng cho ngày thường và cuối tuần, lịch 7 × 48 ô theo giờ Việt Nam. Chỉ tính hoạt động foreground trong phạm vi. Tính tối đa 300 giây đầu của khoảng không thao tác, loại thời gian máy bị khóa hoặc ngủ. Cảnh báo ở mốc 10, 5 và 1 phút còn lại, bỏ qua mốc đã qua. Khi hết quota có 60 giây lưu bài một lần. Ngoài lịch không có ân hạn này. Thay đổi chính sách không làm mất số giây đã dùng.

**Khôi phục sau hạn chế.** Nếu chỉ khóa thủ công, dùng UNLOCK. Nếu hết quota trong khung giờ cho phép, duyệt yêu cầu thêm giờ hoặc dùng ADD15. Nếu có cả hai nguyên nhân thì xử lý cả hai. Ngoài lịch, các lệnh đó không tự mở khung giờ. Khi thử lại, kiểm tra riêng ứng dụng, kết nối cũ, kết nối mới và kênh quản lý.

Trong [lần thử liên kết quota với ứng dụng và mạng](evidence/safe-lock-app-lab/README.md#hết-hạn-mức-và-khôi-phục-sau-khi-duyệt-thêm-giờ), đồng hồ mô phỏng đi qua 180 giây sử dụng và 60 giây ân hạn. Ở giây 240, ứng dụng thử bị từ chối, DNS trả REFUSED và client HTTPS tự đóng kết nối cũ. UNLOCK vẫn giữ hạn chế. Sau khi phụ huynh duyệt thêm giờ, ứng dụng thử được phép và client mở kết nối HTTPS mới. Miền trò chơi mẫu vẫn bị từ chối. Miền trường học mẫu hoạt động xuyên suốt. Kết quả chỉ áp dụng cho các thành phần tham gia thử trên loopback.

**F2.** Bộ luật đối chiếu tên và SHA-256 của ứng dụng. [Bài thử ứng dụng](evidence/safe-lock-app-lab/README.md) quan sát tiến trình thử tự thoát theo yêu cầu. Chưa chứng minh tác động với ứng dụng thông thường trên máy trẻ. Nguy cơ mất công việc chưa lưu đòi hỏi kiểm tra ân hạn, thông báo, phạm vi phiên và ngoại lệ trước khi nghiệm thu.

[DNS Proxy](evidence/dns-filtering/README.md) nhận UDP/TCP, chuẩn hóa tên và so khớp theo ranh giới nhãn. Thứ tự xét là NT6, chặn riêng, cho phép riêng, nhóm và mặc định. Miền bị chặn nhận REFUSED, không chuyển tiếp. SafeSearch dùng bản ghi DNS cho nhà cung cấp hỗ trợ. Không giải mã HTTPS. Kết nối dùng IP trực tiếp, cache, DNS mã hóa hoặc phiên đã mở cần được thử riêng. Listener trên loopback không tự xác định được tài khoản gửi truy vấn.

## 4. Báo cáo, bảo mật và minh bạch

Trong [kiểm thử quyền đọc](evidence/device-enrollment/README.md#quyền-đọc-của-trẻ-và-thiết-bị), Server từ chối cấp mã web mới khi hồ sơ đã đổi chủ. Nếu mất biên nhận đồng ý sau khi cấp mã hoặc tạo phiên, Server kiểm tra lại trước khi đổi mã, đọc báo cáo, danh sách yêu cầu và nhật ký. Một thiết bị khác cùng hồ sơ vẫn dùng được nếu còn đủ quyền. Phép thử dùng tài khoản và dữ liệu tổng hợp trên HTTPS cục bộ.

Khi [mất quyền điều khiển giữa phiên](evidence/device-enrollment/README.md#quyền-điều-khiển-trong-phiên-đang-mở), Server dừng giao lệnh và không ghi nhận ACK mới. Trong một lần thử, máy đã cộng 900 giây trước khi mất quyền. Phụ huynh thấy kết quả chưa xác nhận. Khi khôi phục đúng biên nhận trong dữ liệu thử, Agent gửi lại kết quả đã ghi. Tổng thời gian cộng vẫn là 900 giây. Đây là phép thử lỗi dữ liệu trong Lab, chưa kiểm chứng quy trình thu hồi và ghép lại máy Windows.

Trong [bài kiểm tra thay chứng chỉ TLS](evidence/windows-agent-integration/README.md#đổi-chứng-chỉ-trong-cặp-đã-cấp-trước), Agent được cấp trước dấu vân tay của hai chứng chỉ. Sau khi máy chủ chuyển từ chứng chỉ thứ nhất sang chứng chỉ thứ hai trên cùng địa chỉ và cổng, Agent mở lại kho đã mã hóa, làm mới phiên, nhận chính sách phiên bản 2 và kết nối lại WSS mà không phải ghép nối lại. Khi gặp chứng chỉ thứ ba, sai CA, sai tên máy hoặc hết hạn, ứng dụng Server không nhận được yêu cầu HTTP hay WSS. Môi trường này mô phỏng danh tính Windows và nơi giữ khóa. Cần kiểm tra tiếp việc thu hồi pin, chuyển đổi cấu hình có kiểm soát và vòng đời khóa riêng từng máy.

Trong [ca mất ACK sau khi cộng giờ](evidence/child-request-approval/README.md#xác-nhận-cộng-giờ-sau-khi-mất-kết-nối), Agent đã ghi thêm 900 giây nhưng Server chưa nhận được biên nhận. Khi hết cửa sổ thực thi, màn hình yêu cầu cảnh báo chưa xác minh kết quả và không gửi lại. Sau khi kết nối lại, cả hai giao diện hiển thị xác nhận. Thiết bị vẫn chỉ được cộng một lần. Phần kiểm tra này thực hiện sau lần ghi video web.

- **F3 và NT2.** Mỗi sự kiện chỉ gồm `ts`, `device_id`, `child_id`, `type`, `subject`, `duration_sec`, `policy_id`. [Chín loại sự kiện](../specs/001-openguard-kids-mvp/data-model.md#activityevent-types-exact-list-from-f3) tách biệt với nhật ký kỹ thuật. Không thu nội dung nhập, tiêu đề cửa sổ, URL đầy đủ hoặc ảnh màn hình.
- **F3 và NT5.** Đối chiếu ngày và tuần từ thứ hai theo UTC+7 trên cùng tập dữ liệu. Top 10 ứng dụng theo thời lượng và top 10 miền theo số truy vấn. DNS không đo được thời gian xem trang. Tổng nhiều máy là phút thiết bị. Cần phân biệt phần đã đồng bộ và phần còn chờ.
- **F4, NT3 và NT4.** Trẻ có thể gửi yêu cầu thêm giờ hoặc báo chặn nhầm và xem phản hồi. Nhật ký thay đổi cần có người thực hiện, thời điểm, địa chỉ nguồn, giá trị trước và sau trong phạm vi được xem. Còn thiếu kiểm tra thông báo tức thời với đúng lý do và người đặt luật cho mọi trường hợp chặn.
- **F5 và NT1.** Mật khẩu tối thiểu 10 ký tự, Argon2id, khóa 15 phút sau 5 lần sai, giới hạn theo IP. Phiên phụ huynh 12 giờ, cookie HttpOnly, Secure, SameSite=Lax, thu hồi khi đăng xuất. Kết nối yêu cầu TLS 1.2 trở lên, xác minh CA, hostname và pin phía Agent. Kiểm tra riêng biểu tượng, thông báo khởi động và tự dừng khi mất hiển thị.
- **NT6.** Bảo vệ cổng trường, 111, cứu hộ, đường khẩn cấp của hệ điều hành, kênh quản lý và giao diện. Trong lab chỉ dùng đích giả lập cho các dịch vụ khẩn cấp. Nếu không bảo đảm an toàn thì dừng phần hạn chế có rủi ro.

[Kiểm kê SQLite](evidence/privacy-inventory/README.md) đối chiếu bốn DB Agent, chín bảng và 23 cột, cùng các bảng Server trong lab. AES-GCM bảo vệ các trường nhạy cảm. Thử tìm một số giá trị tổng hợp trong DB, WAL và SHM chỉ cho biết kết quả tại thời điểm đọc. Còn phải kiểm tra cấp, xoay, mất và thay sai bộ khóa, DPAPI/ACL, IPC, cấu hình, nhật ký và lưu lượng. Xem [danh mục riêng tư](../PRIVACY.md).

Hoạt động hết hạn sau tối đa 90 ngày từ lúc xảy ra. Khi xóa, Server tăng thế hệ và ghi mốc UTC không lùi. Agent dọn dữ liệu thuộc phạm vi trước khi ACK hoặc tải lô mới. Thiết bị ngoại tuyến vẫn hiện đang chờ. Gỡ cài đặt không thay cho biên nhận xóa. [Lệnh và ACK](evidence/command-retention/README.md#giới-hạn-lưu-lệnh-trên-server) hết hạn sau 90 ngày từ lúc phát lệnh. Sau khi dọn, Server không còn dữ liệu để nhận biết một UUID cũ được dùng lại trong yêu cầu mới. Xóa vật lý và đánh giá độc lập vẫn mở.

## 5. Kết quả thực nghiệm và giới hạn

| Mốc mã nguồn | Phép đo | Giới hạn suy luận |
|---|---|---|
| [4a7a92c](evidence/safe-lock-app-lab/README.md) | 19 bài ứng dụng trên Windows Server 2022 đạt. ACK và giao diện cho LOCK 4,956 giây, UNLOCK 4,927 giây. | Chỉ dùng ứng dụng thử hợp tác. Chưa đo đến lúc ứng dụng thông thường và Internet bị hạn chế. |
| [a6b7543](evidence/native-quota-timing/README.md) | Mỗi giao thức DNS chặn 50/50 mẫu, không chặn nhầm 20 miền giáo dục. Bốn lượt đo quota khoảng 20 giây có sai số biên trên tối đa 0,021 giây. | Mẫu lab có kiểm soát. Cần đo một giờ trên Client để đối chiếu sai số tối đa 30 giây, không ngoại suy từ 20 giây. |
| [428135d](evidence/private-fields/README.md#verified-revision-and-ci) | 341 bài Windows loopback và 6 bài SCM đạt. | Runner là Windows Server 2022. Chưa kiểm thử Windows 10/11 Client. |
| [0530f65](evidence/heartbeat-policy-sync/README.md#tóm-tắt-lệnh-chờ) | Hồi quy cục bộ 659 đạt, 28 bỏ qua. Lần cài wheel ngoại tuyến đối chiếu 171 tệp. | 26 ca cần Windows, hai ca cần Linux cô lập. [Wheel](evidence/wheel-install/README.md) chưa cung cấp trình cài và gỡ Service. |
| [f7dd24a](evidence/heartbeat-policy-sync/README.md#hai-lần-sửa-chính-sách-liên-tiếp) | Hai lần sửa chính sách sát nhau qua HTTPS. Agent xác nhận bản mới nhất và giữ nguyên thời gian đã dùng. | Chưa chứng minh mọi thay đổi có tác động thật trong 60 giây. |
| [f6889ab](evidence/command-retention/README.md#giới-hạn-lưu-lệnh-trên-server) | Hồi quy 791 đạt, 28 bỏ qua. Lệnh, lần giao và ACK được kiểm tra ở cả hai phía mốc 90 ngày. | 26 ca Windows, hai ca DNS trên Linux cô lập chưa chạy. Xóa vật lý và nhận diện ID đã dọn còn mở. |
| [2ec0ded](evidence/child-request-approval/README.md#xác-nhận-cộng-giờ-sau-khi-mất-kết-nối) | Hồi quy 796 đạt, 28 bỏ qua. Kết nối lại sau khi mất ACK vẫn chỉ cộng đúng 900 giây. | Chưa đo qua hai máy độc lập. |
| [Gói r4](evidence/windows-agent-package/README.md#bản-r4-cho-bài-thử-hết-giờ-và-khôi-phục) | Hồi quy 810 đạt, 28 bỏ qua. 142 bài tập trung đạt sau khi bổ sung đối chứng khôi phục DNS. | Chưa có kết quả Client hoặc đo độ trễ từ lúc gửi lệnh đến tác động thực. |
| [Gói r5](evidence/windows-agent-package/README.md#bản-r5-với-hai-chứng-chỉ-cấp-trước) | Hồi quy 832 đạt, 28 bỏ qua. 151 bài tập trung đạt, gồm chuyển đổi giữa hai chứng chỉ đã cấp trước. | Chưa nghiệm thu thay tập tin cậy trên Windows hay cấp khóa HMAC cho Agent thật. |
| [Gói r6](evidence/windows-agent-package/README.md#bản-r6-cho-core-và-giao-diện-lab) | Hồi quy 950 đạt, 28 bỏ qua. 36 bài về Core với cấu hình LAN đạt. | Dùng hai địa chỉ mô phỏng và khóa cấp trong RAM. Chưa có Service LAN trên máy thật. |
| [Trình cài r7](evidence/windows-agent-package/README.md#bản-r7-kiểm-tra-tệp-trước-khi-cài-và-gỡ) | Hồi quy 996 đạt, 28 bỏ qua. 97 bài tập trung đạt. Thử cài, đối chiếu rồi gỡ 1.777 tệp trong cây mô phỏng. | Đã thay thế r7 bằng r8. Các trình cài cũ có rủi ro xóa nhầm tệp. Cần kiểm tra venv, quyền, Service và phục hồi trên Windows thật. |
| [Trình cài r8](evidence/windows-agent-package/README.md#bản-r8-kiểm-tra-thư-viện-và-ngăn-gỡ-khi-đang-dùng) | 123 bài tập trung đạt, có thử hai tiến trình cùng dùng một bản cài. | Khóa tệp được thử trên macOS. Cần kiểm tra kế thừa handle và gỡ sau khi đóng giao diện trên Windows Client. |
| [Thu hồi thiết bị](evidence/device-enrollment/README.md#thu-hồi-thiết-bị-từ-dashboard) và [gói r9](evidence/windows-agent-package/README.md#bản-r9-cho-nhật-ký-thu-hồi-thiết-bị) | Nhóm tích hợp đạt 92/92. Khi thu hồi lúc đang khóa, Core thử dừng thu thập, ngừng hạn chế và giữ dữ liệu chờ. | Thử đăng nhập và xác nhận trên Chrome, kiểm tra Core riêng trên loopback. Chưa xác minh phục hồi cấu hình Windows, gỡ Service hay ghép lại máy. |
| [Dọn biên nhận đồng ý sau thu hồi](evidence/device-enrollment/README.md#dọn-biên-nhận-đồng-ý-sau-thu-hồi) | Dọn đúng hạn 90 ngày và giữ nguyên các máy đang quản lý, mã chưa dùng và ACK xóa đang chờ. Lỗi giữa giao dịch được hoàn tác. | Chưa xác minh liên kết bị tráo trong DB cùng hồ sơ, dấu vết trên đĩa và vòng đời mã chưa dùng. |
| [Đổi quyền giữa thao tác](evidence/safe-lock-app-lab/README.md#thay-đổi-quyền-trong-khi-xử-lý) và [gói r10](evidence/windows-agent-package/README.md#bản-r10-kiểm-tra-lại-quyền-trước-khi-thực-hiện-lệnh) | 32 ca mới đạt. Lệnh mở khóa đến trong khi kiểm tra ứng dụng đã ngăn yêu cầu đóng theo quyết định cũ. ADD15 bị từ chối khi mất hiển thị trong giao dịch. | Kiểm tra ứng dụng hợp tác, resolver thử nghiệm và kết quả logic của Core. Chưa đo tác động thực trên Windows. |
| [Khởi động lại khi kho thiếu dữ liệu](evidence/windows-agent-integration/README.md#mở-lại-kho-khi-thiếu-dữ-liệu) và [gói r11](evidence/windows-agent-package/README.md#bản-r11-kiểm-tra-kho-khi-khởi-động-lại) | 28/28 ca kiểm tra SQLite đạt. Khi trả đúng tệp, giữ nguyên lô chờ, bộ đếm và khóa thủ công. Sau UNLOCK, quota vẫn hết. | Chưa xác minh snapshot cũ, tắt nguồn thực hoặc mất toàn bộ thư mục khi thiếu mốc độc lập. |
| [Khởi động DNS khi cổng tạm UDP bận](evidence/network-safety-closure/README.md#xung-đột-cổng-tạm-giữa-tcp-và-udp) và [gói r12](evidence/windows-agent-package/README.md#bản-r12-xử-lý-xung-đột-cổng-tạm-dns) | Khởi động lại trên cổng khác khi TCP đã chọn trùng cổng UDP, giữ nguyên socket của bên đang dùng. 67/67 ca liên quan đạt. | Cổng 53 và lỗi Windows được mô phỏng. Chưa đo tác động lên cấu hình mạng của máy Windows Client. |
| [Bốn tình huống cùng một Core](evidence/final-product-acceptance.md#bốn-tình-huống-trong-một-lần-chạy-core) | Hồi quy 997 đạt, 28 bỏ qua. Một phiên WSS, năm heartbeat. Báo cáo ngày và tuần sau đồng bộ cùng ghi 180 giây dùng ứng dụng, một truy vấn, một lần chặn ứng dụng và một lần chặn miền. | Xác minh luồng WSS, DNS và dữ liệu trên loopback. Mẫu thời gian, phiên Windows và mạng vật lý được mô phỏng. |
| [Lệnh chờ khi khởi động Core](evidence/remote-command-delivery/README.md#lệnh-đang-chờ-khi-khởi-động-lại) và [gói r13](evidence/windows-agent-package/README.md#bản-r13-giữ-lệnh-chờ-khi-khởi-động) | Chưa có mẫu hoặc chính sách thì không từ chối vĩnh viễn lệnh đang chờ. Mất ACK sau khi cộng giờ, khởi động lại vẫn chỉ cộng 900 giây. | Chưa đo tác động thực trên Windows Client ở mốc này. |
| [Chính sách lúc nối lại WSS](evidence/remote-command-delivery/README.md#xác-nhận-chính-sách-khi-nối-lại-wss) và [gói r14](evidence/windows-agent-package/README.md#bản-r14-xác-nhận-chính-sách-trước-khi-nối-lại-wss) | Khi phụ huynh đổi lịch lúc kênh lệnh bị ngắt, trước khi ghi ADD15, Agent đã xác minh bản 2 hoặc bản 3 và vẫn báo hạn chế theo lịch. Đối chiếu ACK cũ không cộng lại giờ. | Mốc heartbeat và thời gian của phiên mô phỏng. Cần đo thời gian nhận chính sách, tác động và phục hồi trên hai máy thật. |

Các hàng ở các phiên bản khác nhau và có bài chạy trùng nhau. Không cộng các con số để suy ra tỷ lệ hoàn thành sản phẩm.

Từ bản nguồn [ae3b8e3](https://github.com/techeback-ctrl/OpenGuard/commit/ae3b8e325788f6a73bdab1b59409f6cf247ceb88), [trình cài giao diện Lab](evidence/windows-agent-package/README.md#trình-cài-giao-diện-lab) đóng gói 13 wheel và mã Agent để cài ngoại tuyến cho từng tài khoản. Đã thử trên thư mục tạm với môi trường Windows mô phỏng, 51 kiểm tra tập trung đạt. Bản cài này cần dịch vụ chuẩn bị riêng. Vẫn phải kiểm tra cài, gỡ và khôi phục trên cả hai Windows Client.

## 6. Tái lập và nghiệm thu cuối

Để đối chiếu yêu cầu, chạy [kiểm tra Spec Kit 1.4.8](../README.md#kiểm-tra-spec-kit-trong-checkout) trong kho mã. [Kết quả tích hợp](evidence/spec-kit-activation/README.md#tích-hợp-vào-checkout) xác nhận Codex tìm đúng chín skill và script đọc đúng feature. Đối chiếu cuối với sản phẩm đã cài trên Windows và kết luận của người nghiệm thu vẫn còn thiếu.

Chạy `python -B -m pytest -p no:cacheprovider -q tests/integration/test_product_journey.py` để tái lập [bốn tình huống trong cùng một lần chạy Core](evidence/final-product-acceptance.md#bốn-tình-huống-trong-một-lần-chạy-core). Kiểm tra riêng Server với hai thiết bị bằng `python -B -m pytest -p no:cacheprovider -q tests/integration/test_server_runtime.py` trong [môi trường lab](evidence/server-runtime/README.md). Bài này tự tạo CA, khóa và dữ liệu tổng hợp, không cần nhập bí mật vào báo cáo.

Trên mỗi bản Windows 10 và 11 x64 được phép, dùng VM có snapshot, người lớn đóng vai và tài khoản Standard User. Ghi mã bản dựng, SHA-256 bộ cài và trạng thái trước cài, sau khởi động lại, sau dừng và sau gỡ. Đối chiếu DNS, firewall, chính sách trình duyệt, Service và thay đổi của quản trị viên. Chỉ dọn tài nguyên do OGK tạo.

[Bốn cảnh cần ghi từ phần mềm thật](evidence/final-product-acceptance.md) gồm quản lý từ máy thứ hai, hết giờ và ngoại lệ an toàn, khôi phục từ xa, đối chiếu báo cáo với yêu cầu và lịch sử. Không ghi mật khẩu, mã ghép nối, token hoặc thông tin thật. **Chưa có video nghiệm thu, bộ cài hoàn chỉnh hoặc biên bản độc lập.** Đây là các điều kiện còn thiếu trước khi nộp bản cuối.
