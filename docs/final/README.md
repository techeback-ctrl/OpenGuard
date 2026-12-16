# OpenGuard Kids — Thiết kế và nghiệm thu Cloud

## 01 · OpenGuard Kids

### Quản lý máy tính trẻ em từ xa qua Internet

Phụ huynh dùng trình duyệt trên điện thoại hoặc máy tính. Một máy Windows 11 x64 của trẻ chạy Agent. Máy chủ Railway tiếp nhận yêu cầu, lưu chính sách và chuyển lệnh qua kết nối do Agent chủ động mở.

![Hình 01. Kết nối giữa ba thành phần](figures/01.svg)

Hình 01. Kết nối giữa ba thành phần

### Bố cục tài liệu

Trang 2–5 mô tả thiết bị và thành phần. Trang 6–10 trình bày các luồng tương tác. Trang 11–14 xác định phần cần tích hợp, phép thử, kịch bản trình diễn và bằng chứng.

### Phạm vi nghiệm thu đã chốt

Chỉ nghiệm thu một máy Windows 11 x64. Khi trình diễn, máy trẻ dùng Wi-Fi hoặc Ethernet, phụ huynh dùng mạng di động 4G/5G. Không cần máy chủ tại nhà, chuyển tiếp cổng trên router, IP tĩnh của gia đình hay ứng dụng di động riêng.

> Trạng thái ngày 16/12/2026  •  Bản thiết kế đã thống nhất. Bản Lab 507afd3 đã qua CI. Chưa triển khai Railway, chưa nghiệm thu trên Windows 11 qua Internet.

## 02 · Thiết bị và cách bố trí

Trong buổi demo, phép thử quan trọng nhất là gửi lệnh khi điện thoại tắt Wi-Fi. Người quan sát phải thấy tác động trên máy trẻ và kết quả tương ứng trên Dashboard.

|Thành phần|Chuẩn bị cho buổi nghiệm thu|
|---|---|
|Máy trẻ|01 laptop hoặc PC Windows 11 x64. Đề xuất CPU 4 nhân, RAM 8 GB, trống 10 GB. Dùng Chrome hoặc Edge.|
|Tài khoản Windows|Administrator cài đặt, phục hồi và gỡ phần mềm. Standard User chạy phiên thử nghiệm của trẻ. Người lớn đóng vai với dữ liệu tổng hợp.|
|Thiết bị phụ huynh|01 điện thoại có 4G/5G để trình diễn. Có thể dùng trình duyệt tương thích trên Android, iOS, máy tính bảng, Windows hoặc macOS.|
|Kết nối|Máy trẻ có Internet riêng với mạng của phụ huynh. Chuẩn bị điểm phục hồi hệ thống, đường đăng nhập quản trị và ghi lại cấu hình mạng ban đầu.|
|Máy chủ|01 dịch vụ Railway, tên miền HTTPS, một volume lưu trữ. Chỉ sử dụng địa chỉ thực sau khi triển khai và kiểm tra chứng chỉ.|
|Công cụ|GitHub Actions kiểm thử bản dựng. Có thể dùng OBS ghi màn hình và Wireshark quan sát giao thức trong Lab được phép. Che thông tin nhận dạng và bí mật.|

### Kết nối Internet

Máy trẻ chủ động kết nối ra ngoài qua cổng 443. Không cần cấu hình IP công khai tại nhà. Nếu Cloud gián đoạn, việc điều khiển mới sẽ tạm dừng cho đến khi Agent nối lại.

### Vai trò của môi trường cũ

Local/LAN tiếp tục phục vụ phát triển và hồi quy. Kết quả từ Windows Server hay hai mạng Linux cô lập không xác nhận hoạt động trên Windows Client. Windows 10 nằm ngoài đợt nghiệm thu này.

> Chi phí Cloud phụ thuộc tài nguyên sử dụng. Cần đo tải và kiểm tra hạn mức tài khoản trước khi triển khai. Phạm vi hiện tại không cần VPS thứ hai.

## 03 · Agent và giao diện Windows

![Hình 02. Phân quyền và trao đổi cục bộ](figures/03.svg)

Hình 02. Phân quyền và trao đổi cục bộ

### Hai bước cài đặt độc lập

Administrator kiểm chứng gói, chuẩn bị cấu hình và đăng ký Core bằng Core-Setup.ps1. Sau đó Standard User chạy OpenGuard-Kids-Setup.exe cùng tệp runtime để cài Tray UI. Bộ cài Lab chưa tự cài trọn hệ thống qua một lần nhấp.

|Thành phần|Trách nhiệm và giới hạn|
|---|---|
|Core Service|Chạy dưới LocalSystem. Tính hạn mức, đánh giá quy tắc ứng dụng, điều phối DNS và mạng, xác minh lệnh và đồng bộ với Cloud.|
|Tray UI|Status UI thông báo lúc khởi động và hiển thị trạng thái. Child Dashboard cho trẻ xem báo cáo, xin thêm giờ hoặc báo chặn nhầm.|
|Named Pipe|Kiểm tra danh tính, phiên và quyền từng thao tác. Giao diện người dùng không giữ khóa ký chính sách.|

> Mất biểu tượng trạng thái trong phiên được quản lý thì dừng thu thập và hạn chế. Đóng riêng cửa sổ báo cáo không làm mất phiên nếu Status UI vẫn hiển thị và các điều kiện an toàn còn đủ.

## 04 · Railway và lưu trữ dữ liệu

![Hình 03. Các mô-đun trong một dịch vụ](figures/04.svg)

Hình 03. Các mô-đun trong một dịch vụ

### Cấu hình khởi điểm cho Cloud Lab

Một instance, một tiến trình phục vụ ứng dụng, dự kiến 1 vCPU, RAM 512 MB–1 GB và volume 1 GB. Đo độ trễ, bộ nhớ và dung lượng thực trước khi chốt. Dashboard, REST API và kênh WebSocket dùng chung một ứng dụng.

|Thành phần|Điều kiện trước khi đưa lên Internet|
|---|---|
|Điểm vào|Tên miền Railway hoặc tên miền riêng, cổng công khai 443. Xác minh Host, Origin, giao thức và ranh giới tin cậy của proxy. Chỉ tin thông tin chuyển tiếp từ nguồn được kiểm soát.|
|Dữ liệu|Đặt SQLite cùng các tệp WAL trên volume gắn đúng đường dẫn. Thử khởi động lại và triển khai lại để chứng minh dữ liệu còn nguyên.|
|Vận hành|Tách bí mật khỏi mã nguồn. Kiểm tra nhật ký, quyền truy cập, snapshot và xóa dữ liệu. Volume là kho lưu chính. MVP không tích hợp sao lưu đám mây.|

> Chứng chỉ có thể thay đổi khi gia hạn. Phải thử chuyển pin, từ chối pin sai và phục hồi có kiểm soát trước khi nghiệm thu. Không bỏ qua xác minh TLS.

## 05 · Quản trị bằng trình duyệt

![Hình 04. Từ đăng nhập đến kiểm tra kết quả](figures/05.svg)

Hình 04. Từ đăng nhập đến kiểm tra kết quả

|Khu vực|Nội dung và thao tác|
|---|---|
|Gia đình|Quản lý hồ sơ trẻ, thêm hoặc thu hồi thiết bị. Một phụ huynh có thể quản lý nhiều trẻ. Thiết bị hiển thị lần kết nối gần nhất.|
|Chính sách|Đặt hạn mức riêng theo thiết bị, ngày thường và cuối tuần. Lịch tuần gồm 7 ngày, mỗi ngày 48 ô nửa giờ. Quản lý danh sách ứng dụng và tên miền.|
|Điều khiển|Gửi LOCK, UNLOCK, ADD15. Xem yêu cầu thêm giờ hoặc báo chặn nhầm. Phân biệt đã nhận yêu cầu, đang chờ, đã áp dụng và thất bại.|
|Báo cáo|Xem theo ngày hoặc tuần, 10 ứng dụng dùng nhiều nhất, lượt truy vấn và lượt chặn. Xem lịch sử thay đổi, thời hạn lưu và xác nhận xóa.|

> Phụ huynh quản lý thiết bị đã ghép nối. Quyền này không bao gồm quyền quản trị hạ tầng Railway hay quyền điều khiển màn hình từ xa.

## 06 · Ghép nối và đồng bộ chính sách

![Hình 05. Lần đầu kết nối có sự đồng ý](figures/06.svg)

Hình 05. Lần đầu kết nối có sự đồng ý

### Xác thực theo từng vai trò

Mật khẩu phụ huynh tối thiểu 10 ký tự, băm Argon2id với salt riêng. Phiên web dùng cookie Secure, HttpOnly và SameSite=Lax, giới hạn 12 giờ. Đăng xuất phải hủy phiên. Kiểm tra quyền sở hữu ở từng yêu cầu.

Token truy cập của thiết bị có hạn 15 phút. Xoay vòng refresh token, kiểm tra thu hồi và bảo vệ kho cục bộ bằng DPAPI cùng quyền truy cập Windows. Không ghi mã ghép, token hay khóa vào nhật ký.

### Chính sách có thể xác minh

Agent kiểm tra TLS 1.2 trở lên, tên máy chủ và pin trước khi gửi thông tin xác thực. Kiểm tra HMAC-SHA256, phạm vi thiết bị và chống lùi phiên bản. Thay đổi thông thường phải có hiệu lực trong 60 giây khi online.

> Nhập mã trực tiếp là thao tác của người dùng trên máy trẻ. Mọi trao đổi mạng giữa phụ huynh và Agent đều đi qua Cloud.

## 07 · Khóa, cộng giờ và mở khóa

![Hình 06. Lệnh và biên nhận trên hai mạng khác nhau](figures/07.svg)

Hình 06. Lệnh và biên nhận trên hai mạng khác nhau

### Đo riêng từng lệnh

Mục tiêu dưới 5 giây khi online, tính từ lúc Server chấp nhận yêu cầu đến lúc Agent áp dụng. Ghi cùng mã lệnh, thời điểm, cách đồng bộ đồng hồ và tác động quan sát được. Đo thêm thời gian nhận ACK để phân biệt độ trễ phản hồi.

Mỗi ID chỉ tạo hiệu lực một lần. Thử mất ACK và kết nối lại, đối chiếu nhật ký bền vững để bảo đảm ADD15 không cộng hai lần. Lệnh hết hạn hoặc sai phạm vi phải bị từ chối.

> ADD15 tăng số phút khả dụng. UNLOCK gỡ khóa thủ công. Máy vẫn phải tuân theo lịch, hạn mức còn lại và các quy tắc đang có hiệu lực.

## 08 · Safe Lock và ngoại lệ an toàn

![Hình 07. Quyết định tại máy trẻ khi đang khóa](figures/08.svg)

Hình 07. Quyết định tại máy trẻ khi đang khóa

### Thời gian sử dụng

Dùng đồng hồ đơn điệu để tính thời gian hoạt động. Không tính thời gian máy khóa, ngủ hay người dùng không hoạt động theo ngưỡng quy định. Thử lùi đồng hồ, khởi động lại và đổi ngày. Sai số mục tiêu không quá 30 giây mỗi giờ.

Khi hạn mức sắp hết, cảnh báo ở các mốc 10, 5 và 1 phút nếu thời lượng cho phép. Dành 60 giây để lưu bài khi hết giờ. Safe Lock hạn chế mở ứng dụng và truy cập mạng trong phạm vi được phép. Không làm mất đường phục hồi của quản trị viên.

### NT6 luôn được ưu tiên

Giữ quyền tiếp cận cổng trường học, Tổng đài quốc gia bảo vệ trẻ em 111, dịch vụ cứu hộ và chức năng gọi khẩn cấp của hệ điều hành. Dùng dữ liệu mô phỏng để thử. Không gọi số khẩn cấp thật.

> Kênh quản lý cần được kiểm tra riêng, bao gồm phân giải tên miền Cloud, thay đổi IP và mở lại phiên WSS sau gián đoạn. Nếu đường truyền mất hoàn toàn, phụ huynh không thể mở khóa tức thời.

## 09 · DNS và giới hạn kiểm soát mạng

![Hình 08. Hai kết quả của truy vấn DNS cục bộ](figures/09.svg)

Hình 08. Hai kết quả của truy vấn DNS cục bộ

### Quy tắc lọc

Ngoại lệ NT6 luôn ưu tiên. Khi lọc DNS, xét luật chặn của phụ huynh trước luật cho phép, rồi đến danh mục và mặc định. Áp dụng đúng ranh giới tên miền con. Danh mục yêu cầu tối thiểu 200 mục trong 6 nhóm. Phải chặn ít nhất 48/50 miền thử và không chặn nhầm bất kỳ miền nào trong 20 miền giáo dục. Kiểm tra SafeSearch trên dịch vụ hỗ trợ và làm mới cache khi chính sách đổi.

|Ca kiểm thử|Bằng chứng cần thu trên Windows 11|
|---|---|
|UDP/TCP, IPv4/IPv6|So sánh tên miền được phép, bị chặn và ngoại lệ. Đo trước khi khóa, khi khóa và sau khi mở. Kiểm tra TTL, cache và đường phân giải thực tế.|
|Direct IP, DoH, DoT|Ghi riêng kết quả từng đường truy cập được phép thử. DNS Proxy cục bộ không đủ để chứng minh mọi kết nối đều bị chặn.|
|Kết nối đã mở|Kiểm tra phiên có sẵn và phiên mới. Xác nhận HTTPS/WSS quản lý vẫn hoạt động và người dùng khác không bị ảnh hưởng.|
|Phục hồi|So sánh cấu hình DNS và tường lửa với bản ghi ban đầu sau dừng, lỗi, khởi động lại và gỡ cài đặt.|

> Adapter mạng của bản Lab còn là công cụ thử riêng. Chưa có bằng chứng bộ cài tự áp dụng chính sách mạng toàn máy. Chỉ thử trên máy có sự đồng ý và phương án khôi phục.

## 10 · Mất mạng và phục hồi

![Hình 09. Đồng bộ lại sau gián đoạn](figures/10.svg)

Hình 09. Đồng bộ lại sau gián đoạn

### Khi máy trẻ hoặc máy chủ mất kết nối

Agent thông báo offline, tiếp tục tính giờ theo chính sách đáng tin cậy và giữ hàng đợi qua khởi động lại. Khi chính sách hết hạn sau 72 giờ kể từ mốc xác nhận tin cậy, dừng hạn chế và thu sự kiện mới, thông báo cho người dùng. Chỉ tiếp tục sau khi xác thực lại.

Nếu chỉ thiết bị phụ huynh mất mạng, Agent vẫn có thể trao đổi với Cloud. Dashboard phải truy vấn lại trạng thái trước khi phụ huynh quyết định gửi lệnh tiếp.

### Báo cáo và quyền riêng tư

ActivityEvent gồm 7 trường thuộc 9 loại sự kiện cho phép. Chỉ lưu thời điểm, mã thiết bị, mã trẻ, loại sự kiện, đối tượng tối thiểu, thời lượng và mã chính sách. Không thu phím gõ, nội dung tài liệu, ảnh màn hình, tiêu đề cửa sổ hay URL đầy đủ.

> Giữ dữ liệu hoạt động tối đa 90 ngày. Khi xóa, Server tăng thế hệ xóa và ghi mốc thời gian. Từng Agent dọn bản cục bộ rồi xác nhận. Kiểm tra dữ liệu cũ không xuất hiện lại khi nối mạng.

## 11 · Từ bản Lab đến Cloud

![Hình 10. Trình tự triển khai và nghiệm thu](figures/11.svg)

Hình 10. Trình tự triển khai và nghiệm thu

|Hạng mục|Việc cần hoàn thành|
|---|---|
|Địa chỉ và kết nối|Bản Lab dùng IP riêng và danh sách máy ngang hàng. Thêm cấu hình tên miền Cloud riêng. Giữ kiểm tra chặt cho chế độ LAN. Không dùng địa chỉ IP di động làm danh tính thiết bị.|
|Server và proxy|Tách điểm vào công khai khỏi tiến trình nội bộ. Kiểm tra Origin, Host, cookie, chống giả mạo yêu cầu, giới hạn đăng nhập và chống truy cập chéo tài khoản.|
|Agent và TLS|Kiểm tra pin đúng, sai, hết hạn và thay mới. Không hạ cấp sang kết nối không xác thực. Thử mất mạng, token hết hạn, thu hồi và nối lại WSS.|
|Bộ cài|Đóng gói cấu hình Cloud, kiểm tra quyền, khôi phục và gỡ bình thường. Kiểm thử trên bản cài mới, tránh dùng môi trường đã cấu hình sẵn làm bằng chứng.|

### Lộ trình sau khi thống nhất hồ sơ

Chốt cấu hình Cloud, thử nghiệm trên Railway, đo điều khiển qua hai mạng, nghiệm thu Windows 11, kiểm tra bộ cài cuối rồi hoàn thiện báo cáo và video. Mỗi bản sửa phải có kiểm thử và bằng chứng theo đúng mã nguồn.

### Vị trí rà soát trong mã nguồn

Địa chỉ và kênh truyền nằm ở shared/lab_address.py, agent/sync/lab_server.py, shared/pinned_https.py và shared/pinned_wss.py. Điểm vào Server nằm ở server/runtime.py và server/lab_endpoint.py.

## 12 · Bảng kiểm Windows 11 và Cloud

Toàn bộ 14 ca dưới đây đều chưa chạy trên bản Cloud. Mỗi ca cần ghi mã bản dựng, phiên bản Windows, kết quả thực tế, số đo, tham chiếu bằng chứng đã lọc và cách khôi phục nếu có lỗi.

|Ca kiểm thử|Điều kiện đạt|
|---|---|
|C01 · Cài đặt|Xác minh SHA-256, quyền Core và Tray, từ chối cấu hình sai, mở giao diện trong tài khoản Standard User.|
|C02 · Khác mạng|Điện thoại 4G/5G và PC qua Internet. HTTPS/WSS đúng tên miền, chặn sai pin và sai nguồn. Thử gia hạn chứng chỉ.|
|C03 · Ghép nối|Mã một lần, có đồng ý. Từ chối mã cũ và truy cập chéo. Kiểm tra khóa thiết bị, DPAPI, ACL và thu hồi.|
|C04 · Thời gian|Hạn mức, lịch, idle, khóa, ngủ, lùi giờ, 10/5/1 phút, ân hạn 60 giây. Sai số không quá 30 giây mỗi giờ.|
|C05 · Điều khiển|LOCK, UNLOCK và ADD15 từng lệnh dưới 5 giây online. Đối chiếu tác động, ACK, phát lại và hết hạn.|
|C06 · Ứng dụng|Chặn và cho phép ứng dụng thử theo chính sách. Có lý do, bảo toàn NT6 và kênh quản lý.|
|C07 · Mạng|Đạt 48/50 trở lên và 0/20 chặn nhầm. Đo UDP/TCP, TTL, SafeSearch, IPv6, IP trực tiếp, DoH/DoT, phiên có sẵn và khôi phục cấu hình.|
|C08 · Báo cáo|Đối chiếu hai vai trò, thời gian app, số lượt DNS, yêu cầu, quyết định và nhật ký. Không lộ dữ liệu cấm.|
|C09 · Offline|Thử mất mạng, mất Cloud, hết 72 giờ, kết nối lại, không mất hoặc nhân đôi sự kiện và lệnh.|
|C10 · Khởi động lại|Thử khôi phục Service và Railway. Kiểm tra volume, phiên ghép nối, quota và dữ liệu sau khởi động lại.|
|C11 · Xóa|Thu hồi quyền. Thử mốc 89/90/91 ngày, thế hệ xóa và ACK. Không phục hồi bản ghi đã xóa.|
|C12 · Gỡ|Gỡ đúng quyền, xác nhận Service biến mất, cấu hình mạng trở về ban đầu, NT6 vẫn khả dụng.|
|C13 · Lỗi cài đặt|Thử sai băm, thiếu tệp, thư mục đã có và dừng giữa chừng. Không ghi đè hoặc để Service đăng ký dở.|
|C14 · Bàn giao|Đánh giá độc lập quyền riêng tư, an toàn, yêu cầu và bằng chứng. Video quay đúng bản cài trên Windows 11.|
## 13 · Kịch bản bảo vệ đồ án

Mỗi cảnh cần cho thấy thao tác, thay đổi quan sát được và bằng chứng tương ứng. Chỉ dùng tài khoản giả lập, ứng dụng và tên miền được phép. Che mật khẩu, mã ghép nối, token và định danh cá nhân khi quay.

|Trình tự|Thao tác và kết quả cần quan sát|
|---|---|
|01–03 · Kết nối|01. Kết nối laptop với Wi-Fi. 02. Tắt Wi-Fi điện thoại và bật 4G/5G. 03. Đăng nhập Dashboard, xác nhận đúng thiết bị và trạng thái online.|
|04–06 · Chính sách|04. Đặt hạn mức và đo thời gian cập nhật. 05. Truy cập tên miền thử được phép rồi tên miền bị chặn. 06. Mở ứng dụng thử và xem lý do từ chối.|
|07–08 · Khóa|07. Nhấn LOCK từ điện thoại. 08. Đối chiếu tác động mạng, ngoại lệ an toàn, trạng thái Tray và ACK. Ghi thời gian từ lúc chấp nhận đến khi có hiệu lực.|
|09–10 · Cấp thêm giờ|09. Trẻ xin thêm giờ. 10. Phụ huynh duyệt ADD15 và mở khóa nếu cần. Xác nhận chỉ cộng một lần và đúng lịch.|
|11–12 · Gián đoạn|11. Ngắt mạng máy trẻ, quan sát offline. 12. Nối lại, xác minh chính sách, hàng đợi sự kiện và biên nhận.|
|13–15 · Bàn giao|13. So sánh báo cáo hai phía. 14. Trình bày lưu lượng DNS, TLS và WSS đã lọc. 15. Gỡ cài đặt, kiểm tra lại cấu hình mạng.|

### Cách đánh giá

Nếu Dashboard báo thành công nhưng máy trẻ vẫn mở được ứng dụng bị hạn chế, ca tương ứng thất bại. Nếu chưa có quan sát thực tế, giữ trạng thái chưa chạy. Không thay thế video sản phẩm bằng bản mô phỏng.

> Chỉ công bố kết quả cho chính bản dựng và môi trường đã đo. Không suy rộng kết quả Windows 11 sang Windows 10 hay từ một chương trình thử sang mọi ứng dụng.

## 14 · Bằng chứng và điều kiện phát hành

### Mốc đối chiếu ngày 16/12/2026

Bản 507afd3 đạt 4/4 workflow GitHub Actions. Bản 4670fdf bổ sung công cụ xác minh và biểu mẫu Lab. Các số liệu sau chỉ áp dụng cho môi trường đã chạy.

|Phạm vi|Bằng chứng đã ghi nhận|
|---|---|
|Hồi quy nền tảng|2.024 test đạt, 41 bỏ qua. Windows Native đạt 7/7 nhóm trên Windows Server 2022.|
|Runtime|25/25 lượt gồm 5 lần kết nối WSS sau mở lại kho, 10 lần kiểm tra báo cáo và 10 lần đo thời gian. DNS đạt 100 vòng đời socket.|
|Windows Service|16/16 test mục tiêu và 10/10 lượt kiểm tra quota qua Service Control Manager trong Lab.|
|Gói cài đặt|13/13 tệp khớp SHA-256. Runtime CPython 3.13.18 x64. Gói Lab chưa ký. Kiểm tra nguồn gốc và quyền phân phối trước khi phát hành.|
|Mạng cô lập|Hai namespace Linux đã trao đổi qua HTTPS/WSS. Bằng chứng giới hạn ở đường truyền thử, chưa đo Internet trên Client.|

### Điều kiện phát hành v1.0.0

Hoàn thành cấu hình Cloud và kiểm thử bản mới bằng TDD, hồi quy và CI. Triển khai Lab khi được phép, chạy C01–C14, đối chiếu yêu cầu, hoàn thành đánh giá độc lập, báo cáo và video thật. T086–T087 vẫn mở.

### Tài liệu đối chiếu

Các yêu cầu FR-001–FR-044, bảng truy vết, quyết định Q1–Q5 và PRIVACY.md trong kho OpenGuard quy định phạm vi chức năng và an toàn. Dùng hướng dẫn Railway để xác minh cấu hình mạng và lưu trữ tại thời điểm triển khai.

> Quyết định hiện tại  •  Giữ bản Lab để đối chiếu. Chưa phát hành, chưa xác nhận khả năng vận hành thực tế trên Internet.

[Bảng kiểm C01–C14](windows11-cloud.csv) · [Mạng Railway](https://docs.railway.com/networking/public-networking/specs-and-limits) · [Volume](https://docs.railway.com/volumes) · [Truy vết](../../specs/001-openguard-kids-mvp/traceability.md)
