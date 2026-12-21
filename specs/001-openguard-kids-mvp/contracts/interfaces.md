# Interface contracts (design draft)

## T061/T069 · FR-043/AC-043 · Khôi phục từng thiết lập của trẻ

Khi có chính sách gia đình, bản nháp gửi đến `POST /parent/policies/child-{id}` và `/preview` có thể kèm `inherit`. Đối tượng này chỉ gồm các nhóm cần khôi phục, mỗi nhóm là một danh sách khóa chuỗi duy nhất, không rỗng. Nhóm `quota` dùng `weekday_sec` hoặc `weekend_sec`, `slots` dùng vị trí "0" đến "335", `app_rules` dùng SHA-256 ứng dụng, `domain_rules` dùng tên miền. Mỗi khóa phải có trong ngoại lệ đã lưu và giá trị gửi lên phải khớp chính sách chung, kể cả khi quy tắc không còn trong chính sách chung. Không kết hợp với `reset: true`.

Phiên, CSRF, quyền sở hữu, phiên bản và dấu kiểm tra phạm vi vẫn bắt buộc. Máy chủ so sánh lại khi xuất bản, trả 409 nếu dữ liệu đã thay đổi. Xem trước không ghi. Khôi phục xóa liên kết riêng của đúng mục, kể cả khi hai giá trị hiện bằng nhau. Giữ nguyên hợp đồng Agent, lịch 336 ô, quyền ưu tiên NT6 và hạn mức tính riêng từng máy.

## T059/T067 · FR-032/AC-032 · Đồng bộ sau xuất bản

Ứng viên triển khai ngày 21/12/2026. Kênh WSS `/policy-updates` dùng cùng xác thực thiết bị và TLS pin với `/commands`, tách luồng để không xen vào thứ tự lệnh và biên nhận. Sau khi giao dịch xuất bản hoàn tất, Server báo phiên bản cho đúng thiết bị. Khi nối lại, Server gửi lại phiên bản hiện hành. Heartbeat 60 giây vẫn hoạt động độc lập.

| Hướng | Khung | Nội dung và điều kiện |
|---|---|---|
| Server → Agent | `policy_version` | `device_id`, `child_id`, `version` chỉ dùng để đối chiếu và đánh thức luồng xác thực. |
| Agent → Server | `policy_ack` | `version`, `result` thuộc `pending`, `failed`, `applied`. Chỉ xác nhận áp dụng khi phiên quản lý còn hiệu lực, bản có chữ ký đã được xác nhận và bộ tính giờ đã ghi trạng thái tương ứng. |
| Server → Agent | `policy_receipt` | `version`, `outcome` thuộc `confirmed`, `superseded`. Biên nhận cũ không thể thay thế kết quả mới. Gửi lại không làm tăng hạn mức hoặc đổi giờ ACK thành công đầu tiên. |

`GET /parent/devices/{device_id}/policy/sync` kiểm tra phiên phụ huynh, quyền sở hữu và đồng ý. Kết quả gồm `version`, `state` (pending, offline, failed, applied), `ack_ms` (UTC epoch) và `delay_ms` (từ thời điểm ghi nhận xuất bản đến khi nhận ACK). Mốc không có dữ liệu trả về null. ACK phản ánh Agent đã dùng chính sách, không phải bằng chứng trẻ đọc thông báo hoặc mọi tác động Windows đã được nghiệm thu. Không thay đổi hợp đồng lệnh khẩn hay lịch sử đã duyệt.

> **Phạm vi nghiệm thu 16/12/2026** · [OpenGuard Kids trên Railway](../../../docs/final/README.md) · HTTPS và WSS công khai qua tên miền cổng 443. Agent mở kết nối ra ngoài. Kiểm tra TLS, pin, Origin, Host, phạm vi và thời hạn. Heartbeat mỗi 60 giây, cập nhật policy trong 60 giây, lệnh online dưới 5 giây. Hợp đồng LAN bên dưới chỉ áp dụng cho Lab nội bộ.

## Chọn ứng dụng theo tên trong Dashboard

T044/T049 và T054/T062, FR/AC-021, 022, 003. Trạng thái dùng thao tác đọc `app_status` trên ống quota đã xác thực SID và phiên. Khi còn thời gian, truy vấn chỉ có `operation,name` có thể trả `candidate` để tính mã băm, `allow` hoặc `safe_stop`. Chỉ truy vấn đủ `operation,name,sha256` mới có thể nhận `block` theo quy tắc riêng hoặc `quota_exhausted`, `schedule`, `manual` theo giới hạn hiện hành. Quy tắc `allow` trùng tên và SHA-256 miễn giới hạn ngày. Agent đối chiếu lại lý do giới hạn với trạng thái hiện hành. Chỉ gửi yêu cầu thu nhỏ cửa sổ trong phiên hợp lệ. Chưa xác nhận kết thúc tiến trình theo AC-022.

Nút báo chặn nhầm dùng `request_submit` với `mistaken_block` và `subject_type=app`. Sau khi ghi thành công, Server đánh thức các lượt GET `/parent/requests/notifications` của đúng phụ huynh đang chờ với header `X-Wait-Unread` là số chưa đọc. Tối đa 8 lượt chờ đồng thời mỗi phụ huynh, khoảng 12 giây mỗi lượt, đọc lại quyền trước khi trả kết quả. Không giữ giao dịch khi chờ. Duyệt yêu cầu dùng `grant` với `expected_version`, giữ nguyên quy tắc dùng `deny`. Chỉ phiên bản được xuất bản mới đi qua đồng bộ chính sách đã ký.

T044/T049, T061/T069 và T086, FR/AC-021 và 043. `POST /parent/devices/{device_id}/app-picker` nhận `{}` để lấy danh sách hoặc `{"choice_id": "<uuid>"}` để xác minh lựa chọn. Server kiểm tra phiên phụ huynh, Origin, CSRF, quyền sở hữu và đồng ý. Khi chờ, `GET /device/app-picker` chỉ giao yêu cầu cho thiết bị đã xác thực và có đồng ý. `POST /device/app-picker` kiểm tra lại thiết bị, mã yêu cầu và cấu trúc kết quả. Danh sách tối đa 100 mục `{id, label}`. Một yêu cầu chờ tối đa 18 giây và kết quả dùng `no-store`.

Core chuyển tác vụ qua Named Pipe `-apps` suy từ tên Service. Ống chỉ nhận hai thao tác lấy tác vụ và trả kết quả từ đúng SID và phiên Standard User. Trạng thái kiểm tra PID qua SCM và đọc hai thư mục Programs của menu Start và AppsFolder cho ứng dụng Microsoft Store bằng quyền hiện tại trong phiên còn hiển thị. Mã lựa chọn hết hạn sau 120 giây. Kết quả xác minh là `{name, sha256}` của tệp thực thi cục bộ thuộc lối tắt hoặc mục trong gói đã chọn. Dashboard điền mục đó vào bản nháp. Xuất bản và đưa chính sách đã ký xuống Agent qua luồng hiện hành. [Kiểm kê dữ liệu](../../../PRIVACY.md#chọn-ứng-dụng-trên-thiết-bị-windows). [Windows Shell Link của Microsoft](https://learn.microsoft.com/en-us/windows/win32/api/shobjidl_core/nf-shobjidl_core-ishelllinkw-getpath).

## Đối chiếu chứng chỉ trong Core LAN trước khi ghép

P1 và P3 bàn giao. T009/T020, T010/T021, T014/T025, T016/T027, T086. FR/AC-008, 042, 009, 038 và 040. Q4-B/D/E, 2C-08, 2D.3-13/14. Trước khi tạo kho LAN mới và ngay trước khi gửi mã có sự đồng ý, Core tự đối chiếu cấu hình của chính mình với các tệp công khai do quản trị viên cấp. Cùng thư mục với tệp CA có `server.pem` và, khi đã cấp hai pin, `server-next.pem`. Mỗi tệp chứa một chứng chỉ đích kèm các chứng chỉ trung gian cần thiết. Cả hai chuỗi phải hợp lệ tại thời điểm đối chiếu, cùng địa chỉ IP và cùng gốc tin cậy. Mỗi pin phải khớp đúng một chứng chỉ đích, không phụ thuộc thứ tự. Không nhận kết quả hoặc cấu hình qua IPC từ giao diện.

Lỗi đối chiếu ở lần khởi tạo phải dừng trước khi tạo kho, mở kết nối hoặc lấy khóa. Nếu tệp thay đổi sau khi mở, kiểm tra lại trước khi ghép, giữ kho chưa ghép và cho phép thử lại sau khi sửa. Không ghi nội dung, đường dẫn hoặc pin vào thông báo. Không thay thế pin, sửa hay xóa kho khi không mở được. Máy đã ghép không yêu cầu hai tệp chứng chỉ đích để mở lại. Việc kết nối vẫn kiểm tra CA, địa chỉ, pin và thời hạn qua TLS cho từng phiên HTTPS/WSS. Không thay đổi cách cấp khóa chính sách hoặc ràng buộc kho với địa chỉ, cổng và toàn bộ tập pin. SCM v3 trên loopback giữ riêng điều kiện hiện có.

## Phân biệt biệt danh và mã hồ sơ khi ghép máy

P1 và P4 bàn giao. T010/T021, T011/T022, T077/T084, T086. FR/AC-009, 041 và 034. M03, M12, Q4-B/C. Biệt danh giúp phụ huynh nhận ra hồ sơ và có thể trùng. Trước khi lấy xác nhận ghép, hiện riêng mã hồ sơ đầy đủ do Server cung cấp, kể cả khi biệt danh chứa chính mã này hoặc không đọc được biệt danh. Gắn phần đối chiếu với ô xác nhận đồng ý. Khi đổi hồ sơ, xóa lựa chọn và kết quả cũ. Gửi đúng mã hồ sơ đã chọn, Server kiểm tra lại quyền sở hữu.

Chỉ cho phép tạo hồ sơ như hiện tại. Không thêm chức năng đổi biệt danh, không đổi mã, đường cấp quyền hay thời hạn lưu. Không đưa biệt danh vào yêu cầu cấp mã ghép, dữ liệu kiểm kê JSON, lịch sử hoặc đầu ra chẩn đoán.

## Đối chiếu DNS trong một phiên Windows

P2 và P3 bàn giao. T009/T020, T045/T050, T086. FR/AC-008, 042 và 023. Q3, Q4-I, 2D.2-29. Sau kiểm tra quyền Lab, lấy mốc DNS ngay trước thao tác trên máy. Client cần đúng Windows 10/11 x64, Standard User và bộ cài đã đối chiếu. Ca SCM giữ điều kiện riêng trên runner dùng một lần. Chỉ đọc danh sách máy chủ DNS qua Windows PowerShell hệ thống, lệnh cố định, có thời hạn. Không chạy PowerShell từ PATH, không đổi cấu hình, không truy vấn tên miền.

So với mốc đầu trong cùng tiến trình sau các lần thử và khi thoát, kể cả khi có lỗi. Nhận diện từng hàng theo chỉ số giao diện và họ địa chỉ, bỏ qua thứ tự hàng, giữ thứ tự ưu tiên các máy chủ. Giữ cả danh sách trống của giao diện. Thiếu hẳn IPv4 hoặc IPv6, trùng khóa, lỗi đọc hoặc dữ liệu không hợp lệ phải dừng với BLOCKED. Khác biệt phải báo CHANGED theo họ địa chỉ và dừng thử, kể cả thay đổi hợp lệ của quản trị viên. Dọn tài nguyên của ca thử theo biên nhận. Không tự ghi lại giá trị ban đầu.

Chỉ giữ dấu so sánh có khóa ngẫu nhiên trong RAM theo phiên. Không in dữ liệu PowerShell, địa chỉ, chỉ số, khóa hay dấu so sánh. MATCH chỉ có nghĩa danh sách khớp tại mốc đo. Không suy ra nguồn DHCP, khả năng truy cập, phục hồi qua reboot hoặc tình trạng firewall và trình duyệt.

## Đối chiếu máy chủ từ trình cài

P1 và P3 bàn giao. T009/T020, T014/T025 và T086. FR/AC-008, 038 và 042. Q4-D, 2C-08, 2D.2-01/02/03. Sau khi cài giao diện, người dùng Standard User có thể đối chiếu dữ liệu công khai do quản trị viên Lab cung cấp. Trình cài xác minh cây cài, giữ biên nhận khi chạy và chỉ mở mô-đun kiểm tra cố định. Không chuyển dữ liệu biểu mẫu qua tham số tiến trình, không yêu cầu quyền quản trị hoặc tên Service. Đóng cửa sổ này trước khi mở Trạng thái hoặc gỡ giao diện.

Kiểm tra một bộ gồm IPv4 riêng, cổng 1024–65535, một dấu vân tay SHA-256 cấp trước và thư mục cục bộ chứa hai tệp công khai `ca.pem`, `server.pem`. Đối chiếu chuỗi chứng chỉ máy chủ với CA, hạn, địa chỉ IP trong SAN, mục đích máy chủ và dấu vân tay chứng chỉ đích. Từ chối khóa riêng hoặc dữ liệu lẫn trong PEM. Với chứng chỉ dự phòng, đối chiếu riêng bằng bộ tương ứng. Khi sửa bất kỳ đầu vào nào, bỏ kết quả cũ.

Kết quả chỉ xác nhận các dữ liệu cung cấp khớp nhau và cổng có định dạng hợp lệ. Không kết nối mạng, không ghi cấu hình, không cấp pin, không can thiệp Core, kho hoặc ghép nối. Không suy ra Server đang nghe, thiết bị đang sử dụng bộ này hoặc có quyền kích hoạt LAN. Khi kết nối thật vẫn phải kiểm tra TLS, danh tính và pin.

## Kiểm tra cấu hình Core trước khi ghép

P1, P3 và P4 bàn giao. T009/T020, T010/T021, T014/T025, T045/T050, T046/T051, T071/T078 và T086. FR/AC-008, 042, 009, 038, 023, 024 và 026. Q3, Q4-B/D/E, 2D.2-01/02/03 và 2D.3-13/14. Trước khi tạo kho mới, Core Lab kiểm tra tại chỗ danh sách miền sự kiện tổng hợp, địa chỉ đích DNS và danh mục sáu nhóm nếu bật DNS. Giữ bản sao danh sách đã kiểm tra. Với HTTPS Lab, kiểm tra tệp CA công khai do quản trị viên cung cấp. Chỉ nhận một chứng chỉ CA dạng PEM, còn hạn và có quyền ký nếu có phần KeyUsage. Tệp thường cục bộ, tối đa 64 KiB, không liên kết, không lẫn khóa riêng hoặc dữ liệu khác.

Khi cấu hình sai, dừng trước khi tạo kho, gọi nhà cung cấp khóa hay gửi mã. Kiểm tra lại đầu vào từ tệp trước lần ghép có đồng ý. Cho sửa cấu hình và thử lại với mã còn hạn theo quy tắc hiện hành. Không ghi nội dung tệp, đường dẫn, miền hoặc mã vào thông báo. Giữ cách mở lại kho đã ghép khi ngoại tuyến, không xóa hay tạo lại trạng thái. Mọi lần nối mạng vẫn xác minh CA, danh tính Server và pin. Bước này không cấp khóa HMAC, không mở cổng, không đổi cấu hình Windows hoặc mở rộng quyền của UI.

## Khi quay lại thẻ quản lý gia đình

P1 và P4 bàn giao, T013/T024, T011/T022, T010/T021 và T061/T069. FR/AC-037, 041, 009 và 043. Q4-A/C, M12, 2D.3-27 và 2D.3-28. Khi thẻ quản lý gia đình chuyển sang nền, rời trang hoặc mất mạng, dừng dùng danh sách cũ. Ẩn bảng quản lý, xóa nhãn và biệt danh đang nhập, mã ghép, lựa chọn đồng ý và xác nhận thu hồi. Phản hồi cấp mã đến sau đó không được hiển thị. Nếu Server từ chối quyền cấp mã, ngừng hiển thị hồ sơ của phiên đó.

Khi trở lại thẻ đang trực tuyến, chỉ hiển thị danh sách sau khi tải lại bằng GET đã kiểm tra quyền của phiên hiện tại. Nếu đã đăng xuất, trở về trang đăng nhập. Không tự gửi lại biểu mẫu, thu hồi thiết bị, hủy mã còn hạn hay ghi dữ liệu vào bộ nhớ trình duyệt. Không thay thời hạn, dữ liệu kiểm toán hoặc quyền sửa hồ sơ.

Trước khi hiện trang, kiểm tra phiên lần nữa để xử lý việc đổi tài khoản trong lúc tải mã giao diện. `HEAD /ui/parent` chỉ kiểm tra phiên phụ huynh đang có quyền và đối chiếu đúng một `X-CSRF-Token` của trang với cookie hiện tại. Cần HTTPS, không có chuỗi truy vấn, không lưu cache. Trả 204 khi khớp và 403 khi mất quyền hoặc sai phiên. Không trả nội dung, tạo hồ sơ hoặc gia hạn phiên. Khi không kiểm tra được, ẩn dữ liệu và cho phép tải lại bằng liên kết.

## Xác minh mã thiết bị trước khi lưu

P1 và P4 bàn giao, T010/T021, T015/T026 và T009/T020, FR/AC-009, 039 và 008, Q4-B, M03, M05, M12. Định danh thiết bị do Server cấp khi ghép là UUIDv4 chuẩn dạng chữ thường có dấu gạch nối như khi cấp khóa chính sách và thu hồi. Core kiểm tra trước khi ghi kho, khi đọc lại và khi làm mới. Không tự sửa chuỗi sai dạng. Giữ nguyên định danh hồ sơ theo quy tắc hiện có. Khi làm mới, mã thiết bị phải khớp cả giá trị đã ghép. Trạng thái đã ghép qua IPC cũng phải có định danh đúng dạng. Không xác nhận kết nối, yêu cầu xác thực lại hoặc báo Core đang chạy khi chưa có liên kết thiết bị. Khi mất mạng hoặc không xác minh được phản hồi, giữ riêng cờ đã ghép theo kho thực tế.

Nếu phản hồi ghép sai, Core không lưu cặp thông tin xác thực, không yêu cầu khóa chính sách hoặc báo đã kết nối. Khi mất phản hồi hoặc chưa xác minh được kết quả, hướng dẫn phụ huynh đối chiếu Dashboard trước khi tạo mã mới. Không giả định giao dịch trên Server đã hoàn tác, không gửi lại, tự thu hồi, ghi đè kho hỏng hoặc tự ghép lại. Nếu kho đã lưu có bản ghi sai dạng, dừng trước khi dùng thông tin đó và bảo toàn bản ghi để quản trị viên kiểm tra.

## Xem lịch sử sau một mục quá lớn

P4 bàn giao, T077/T084, T017/T028 và T015/T026, FR/AC-034, 044 và 039, Q4-C, 2C-25, 2D.1-15 và 2D.3-26. Trên thiết bị, `page` là vị trí đầu tính từ 1 trong nhật ký đã lọc và xếp mới nhất trước. Khi trả về dữ liệu, dùng `next_page` do Server tính từ số hàng thực sự gửi. Giữ giới hạn 10 mục, 120.000 byte cho danh sách qua đường thiết bị và vị trí bắt đầu tối đa 10.000.

Nếu ngay mục đầu tiên đã vượt kích thước, Server trả 413 cho lần đọc đúng quyền. Với phiên còn hiệu lực, Góc của em báo không hiện được mục đó, không cắt dữ liệu hoặc tự bỏ qua. Cho phép người dùng chọn Cũ hơn để kiểm tra từ vị trí kế tiếp nếu còn trong giới hạn. Không khẳng định có mục tiếp theo trước khi đọc. Giữ cách xem bản đầy đủ qua trang web riêng khi được cấp quyền. Mất quyền, đổi token giữa chừng, lỗi mạng hoặc phản hồi không hợp lệ không mở đường xem tiếp. Không đổi hợp đồng API, IPC, khóa, thời hạn lưu hay phạm vi. Vì dùng vị trí, kết quả có thể thay đổi khi nhật ký thay đổi giữa hai lần đọc.

## Gỡ giao diện khi Windows đang giữ tệp

P3 bàn giao, T002, T009/T020 và T086, FR/AC-008 và 042. Trước khi xóa mục đầu tiên, kiểm tra quyền mở để xóa trên thư mục gốc và từng mục đã xác minh của bản cài giao diện Lab. Khi gỡ, kiểm tra quyền này trên chính handle độc quyền của biên nhận. Thao tác Kiểm tra và Mở giao diện chỉ yêu cầu đọc như cũ. Không đặt cờ xóa khi đóng, đổi thuộc tính, sửa ACL, đóng tiến trình khác hay nâng quyền.

Nếu phát sinh xung đột chia sẻ giữa lúc gỡ, chỉ thử lại một lần trong cùng lượt gỡ, khi còn giữ khóa. Trước khi tiếp tục, xác minh lại gốc, biên nhận và toàn bộ phần còn lại với danh sách đã kiểm tra trong RAM, chỉ bỏ mục đã xóa thành công. Không suy quyền từ một biên nhận bị rút gọn, không tự tiếp tục sau khi tiến trình đã dừng và không dùng lại danh sách qua lần chạy khác. Nếu đã xóa một phần và không thể hoàn tất, thông báo rõ, giữ nguyên phần còn lại để quản trị viên kiểm tra. Không thử lại sau khi nhả khóa hoặc trong quá trình hoàn tác chưa có biên nhận.

## Đối chiếu khóa trước khi ghi hoạt động

P1 và P4 bàn giao, T057/T065, T016/T027, T054/T062, T071/T078 và T075/T082. FR/AC-012, 040, 003, 002, 026 và 029. Q2, Q4-C/E/G/H, M06 và M13. Trong cùng giao dịch ghi, sau khi xác thực quyền và đồng ý, đối chiếu khóa hoạt động với sự kiện còn hạn gần nhất của đúng máy và trẻ. Với subject đã mã hóa, xác thực AES-GCM theo dữ liệu liên kết của bản ghi trong RAM. Khi subject rỗng, dùng HMAC của nội dung đã ghi trên biên nhận sự kiện. Mọi loại cho phép subject rỗng đều có thời điểm bắt đầu bằng ts. Không đọc lịch sử của máy khác hoặc lùi qua mốc xóa để tìm bằng chứng.

Không xác thực được bản ghi dùng để đối chiếu thì trả lỗi tạm thời 503, không ghi hoạt động, không xác nhận lô và hoàn tác thay đổi nghiệp vụ đi kèm sự kiện. Giữ nguyên UUID và dữ liệu đang chờ trên Agent. Sau khi khôi phục đúng khóa, thử lại theo cơ chế đối chiếu hiện có. Giữ nguyên thời hạn, điều kiện xóa, kiểm tra quyền, cấu trúc bảy trường và giao thức ACK.

Máy chưa có dữ liệu còn hạn sau khi ghép, hết hạn hoặc xóa có thể bắt đầu ghi bình thường. Không dùng sự vắng mặt của dữ liệu để xác nhận bộ khóa. Kiểm tra này chỉ bảo vệ đường ghi ActivityEvent trong phạm vi đã xác thực, không xác nhận đủ bảy khóa khi khởi động hoặc khôi phục kho đã lẫn nhiều khóa.

## Phản hồi đến muộn sau khi xóa hoặc mất quyền

P4 bàn giao, T072/T079, T074/T081, T075/T082, T077/T084, T015/T026 và T011/T022, FR/AC-005, 028, 029, 034, 039 và 041. M02, M11, M12 và Q4. Khi đọc báo cáo cho Góc của em, đối chiếu thiết bị, hồ sơ, kỳ, thế hệ xóa, mốc xóa và giờ Server. Trước khi trả về IPC, kiểm tra tiếp với trạng thái đã lưu của hàng đợi Agent và mốc của báo cáo hợp lệ gần nhất trong phiên. Không chấp nhận phản hồi lùi, kể cả khi hai GET cùng trả về trạng thái cũ sau lần mở kho mới.

Đọc báo cáo không thay trạng thái đồng bộ, xác nhận xóa, dọn hàng đợi hoặc gia hạn đồng hồ. Khi Server đã xóa mà Agent chưa đối soát xong, không hiển thị số chờ của thế hệ cũ. Nếu chỉ mất mạng và còn quyền, giữ lần đọc thành công gần nhất cùng số chờ riêng, ẩn nội dung báo cáo.

Với phiên do Core quản lý, kiểm tra lại đúng quyền thiết bị khi lấy trạng thái xóa, báo cáo, nhật ký hoặc mã đăng nhập web và trước khi chuyển kết quả cho UI. Mất quyền hay đổi token trong lúc chờ thì bỏ kết quả, không cập nhật mốc thành công. Phản hồi 401/403 chỉ làm mất hiệu lực thông tin xác thực đã dùng, không ảnh hưởng token thay thế. Không tự gửi lại, cấp lại mã hoặc lưu thêm báo cáo. Giữ nguyên giới hạn máy cục bộ của mã web và các bước xác thực khi đổi mã.

## Kết nối Core LAN với đúng Service

### Vòng đời Service với Core LAN

**P1 và P3 bàn giao.** T009/T020, T010/T021, T014/T025, T015/T026, T016/T027 và T086. FR/AC-008, 042, 009, 038, 039 và 040. Q4-B/D/E, 2D.2-01/02/03/04/05. Host tin cậy có thể dựng một lớp Service cho Lab từ cấu hình trong bộ nhớ. Kiểm tra tên Service, phiên đích và điều kiện Lab. Trước khi chuẩn bị quyền sở hữu tệp hoặc mở Core, phải xác nhận host là LocalSystem phiên 0 trên Windows 10/11 Client x64. Thư mục cha của kho và thư mục cấp CA là các thư mục riêng do quản trị viên chuẩn bị, chỉ SYSTEM và Administrators có toàn quyền. Kiểm tra cả tệp CA. Không dùng đường dẫn mạng, thư mục chuyển hướng hoặc mã do Standard User có thể sửa làm mã chạy của Service.

Dùng cùng tên cho lớp Service, Core và các ống của Agent. Với LAN, mỗi thông điệp phải đi qua token Windows thuộc phiên tương tác đã gắn, không có nhóm Administrators kể cả khi chỉ dùng để từ chối quyền. Gỡ mạo danh và đóng token cả khi từ chối. Nếu không trả được luồng về danh tính ban đầu, dừng kênh và báo dừng Core trước khi xử lý thêm. Giữ phạm vi loopback của fixture v3. Kho chưa ghép có thể mở lại đúng danh tính cài đặt ban đầu, vẫn phải đợi mã và xác nhận. Từ chối mở lại khi bắt buộc kho cũ nhưng kho đã ghép thiếu runtime. Giữ trạng thái chờ khóa trong lần cấu hình đầu và quy tắc L01. Không tự tìm SID, cấp khóa, tăng quyền, đăng ký Service, tạo cấu hình bền vững hay bật hạn chế.

Đã nhận lệnh dừng thì không gọi tiếp hàm tạo Core hoặc chạy Core vừa dựng. Khi dừng trong lúc hoạt động, chuyển tín hiệu dừng cho Core và thu hồi các kênh IPC. Không tự khởi động lại. Cần thử riêng SCM, ACL, Standard User, mất điện và kết nối giữa các máy thật.

P1 và P3 bàn giao, T009/T020, T010/T021, T014/T025, FR/AC-008, 009, 038 và 042. Core LAN, Trạng thái và Góc của em suy ra Named Pipe theo từng thao tác từ tên Service Lab. Chấp nhận `OpenGuardKidsLab` hoặc tên này với dấu gạch ngang và 32 ký tự hex thường. Không nhận tên ống riêng qua cấu hình LAN. Kiểm tra tên, SID hợp lệ của phiên tương tác và điều kiện Lab trước khi mở kho. Tên không thay thế xác thực của Windows.

Trạng thái chỉ chuyển mã sau khi xác nhận đúng tiến trình đang chờ ghép và người dùng đồng ý. Từ chối gửi mã hay mẫu khi PID đã đổi từ lần xác nhận, kể cả trong lúc chờ mở ống. Kiểm tra lại PID sau giao dịch. Nếu mất xác nhận sau khi ghi, không kết luận thành công, không tự gửi lại. Giữ xác thực SID và phiên ở Core, giới hạn thao tác của từng ống, kiểm tra phiên Dashboard và điều kiện hiển thị hiện có.

Không lưu thêm định danh hoặc thay định dạng kho. Không cấp khóa, cài Service, mở listener LAN hay đổi phạm vi SCM v3 qua thao tác này. Xác nhận PID chỉ có hiệu lực trong giao dịch được quan sát. Vẫn cần xác minh vòng đời tiến trình, tài khoản và tệp cấu hình trên Windows Client.

## Khôi phục yêu cầu chưa xác nhận

P1 và P4 bàn giao, T054/T062, T057/T065, T076/T083, FR/AC-003, 012 và 030. Trong ProductRuntime Lab, khi Core đã nhận thao tác gửi hợp lệ với phiên và giờ còn tin cậy, lưu một yêu cầu có cấu trúc trong L09 trước POST. UUID, loại và đối tượng không thay đổi. Nếu đang có bản chờ, báo bận và không ghi đè. Một chỗ chờ tương ứng với biểu mẫu hiện có, chưa phải nghiệm thu hàng đợi ngoại tuyến đầy đủ. Không lưu biểu mẫu chưa gửi, token, phản hồi hoặc bản sao lịch sử.

Sau GET đã xác thực đúng trẻ và thiết bị, `requests_read` có thể trả thêm `retry` rỗng hoặc bốn trường của yêu cầu chưa rõ kết quả. Không hiển thị chi tiết khi mất quyền hay chưa xác minh. Khớp đầy đủ với biên nhận POST hoặc hàng trong GET mới được xác nhận. Danh sách giới hạn 100 hàng, vắng mã không chứng minh chưa nhận. Khi thử lại, `request_submit` chỉ nhận UUID để Core tìm đúng bản đang chờ và đối chiếu lại trước khi gửi. Không dùng nội dung sửa trong biểu mẫu. Giữ quyền SID, phiên, PID Service và hợp đồng HTTP. Mở cửa sổ, làm mới và khởi động lại không tự POST.

Không gia hạn mốc lưu ban đầu. Xóa bản cục bộ khi xác nhận đúng, bị từ chối dứt điểm vì dữ liệu sai hay xung đột (400/409), hoặc đủ 90 ngày theo giờ tin cậy. Không gửi bản cũ sau khi dọn, khi chưa có mốc sau khởi động hoặc khi mất quyền. Đây là yêu cầu nghiệp vụ, tách khỏi lô ActivityEvent, thao tác xóa hoạt động và lệnh ADD15. Không tạo thêm giờ, quyết định hoặc sự kiện từ bản lưu tạm.

## Phục hồi khi cài hoặc gỡ giao diện gặp lỗi

P3 bàn giao, T002, T009/T020 và T086, FR/AC-008 và 042. Sau khi xác minh cây Python riêng, theo dõi trong RAM những thư mục tạo mới và tệp nguồn đã ghi thành công. Nếu lỗi khi sao chép, chỉ hoàn tác khi khớp trọn cây đã biết và trạng thái biên nhận. Giữ nguyên khi có thay đổi ngoài dự kiến, kể cả tệp dở, thư mục lạ, liên kết hay biên nhận không thuộc lượt cài. Không suy quyền sở hữu từ tên đường dẫn hoặc danh sách trong biên nhận.

Trước lần xóa đầu tiên khi gỡ hoặc hoàn tác, kiểm tra thuộc tính chỉ đọc của tệp thường, kể cả biên nhận nếu đã ghi. Khi gặp thuộc tính này, dừng và giải thích cách xử lý, không tự sửa thuộc tính hay ACL. Kiểm tra và mở giao diện chỉ đọc không bị cấm bởi thuộc tính này. Giữ khóa độc quyền, xác minh nội dung và điều kiện Standard User. Phạm vi là cây giao diện của một tài khoản, không bao gồm Service, dữ liệu quản lý hoặc cấu hình mạng.

## Thông báo khi mở Trạng thái

NT1, I-01, F5, T007/T018 và T009/T020, FR/AC-001 và 008. Mỗi lần mở Status UI Lab, hiển thị một thông báo trong cửa sổ chính trước phần ghép nối. Nêu điều kiện ghi nhận, dữ liệu hoạt động mẫu, nơi xem báo cáo và gửi yêu cầu. Không mở hộp thoại chặn tương tác, thay đổi đồng ý hoặc ghi sự kiện. Việc mở cửa sổ không xác nhận Core đã khởi động, có kết nối hay đã áp dụng hạn chế.

Giữ thông báo khi chưa có IPC, khi ẩn mẫu ghép nối, khi mở lại Góc của em và khi mất biểu tượng. Chỉ báo dịch vụ đã khởi động khi phản hồi hợp lệ cho biết máy đã ghép và Core đang chạy. Kiểm tra hiển thị trước và sau mỗi lần lấy mẫu theo trạng thái cửa sổ bên dưới. Giữ điều kiện về phiên, chính sách và ACL. Kích thước cửa sổ chưa chứng minh người dùng đã đọc thông báo.

## Biểu đồ gia đình trên Dashboard

T061/T069, T073/T080 · FR/AC-027, 043 · Q5-G/H. Web dùng `GET /parent/reports/{period}` cho cả gia đình, thêm `/{child_id}` khi chọn trẻ và `/{child_id}/{device_id}` khi chọn máy. Chỉ dùng HTTPS, không có chuỗi truy vấn, một phiên phụ huynh hợp lệ và một `X-CSRF-Token` khớp phiên Dashboard. Lỗi trả thông báo chung, không kèm số liệu từng phần. Kiểm tra quyền và lấy số liệu trong cùng giao dịch đọc.

Kỳ `day` tính từ đầu ngày và `week` tính từ thứ Hai tới lúc lập báo cáo theo múi giờ hồ sơ (giờ Việt Nam). Tổng hợp các sự kiện hợp lệ qua bộ tính dùng chung trước khi xếp hạng 10 ứng dụng và tên miền. Mỗi trẻ có mốc xóa riêng. Phản hồi có các tổng, bảng xếp hạng, `days`, `period`, `timezone`, `server_time_utc` và `usage` gồm mã trẻ, mã thiết bị và mảng số giây theo thứ tự ngày cho máy có sự kiện trong kỳ. Tên hiển thị lấy từ danh sách máy của Dashboard. Không gửi sự kiện gốc, biên nhận xóa hoặc dữ liệu thiết bị khác khi lọc riêng một máy. Không ghi bộ nhớ đệm. Giữ phản hồi Agent và Child Dashboard hiện hành.

## Báo cáo riêng từng thiết bị trên Dashboard

Q5-G/H, T072/T079, T073/T080, T074/T081 và T011/T022, FR/AC-005, 027, 028 và 041. Khi bật báo cáo, phụ huynh mở trang chỉ đọc `GET /ui/parent/{child_id}/devices/{device_id}/reports/{period}` từ thẻ máy. Giữ nguyên thiết bị khi chuyển `day` hoặc `week`, giữ nguyên kỳ khi trở về tất cả thiết bị của hồ sơ. Nêu rõ phạm vi bên cạnh số liệu. Tổng nhiều máy cộng thời gian ghi nhận ở mỗi máy, kể cả khi sử dụng đồng thời.

Chỉ chấp nhận HTTPS không có chuỗi truy vấn. Kiểm tra phiên phụ huynh, quyền đối với trẻ và liên kết máy trong cùng giao dịch đọc như API hiện có. Không nhận phiên trẻ, admin hoặc phiên phụ huynh khác. Dùng chung bộ tính báo cáo của Agent, quy tắc hết hạn và mốc xóa. Trang một máy không đọc hoặc hiển thị biên nhận xóa của cả hồ sơ, không cấp biểu mẫu xóa hoặc CSRF. Thao tác xóa vẫn ở báo cáo toàn hồ sơ. Không thay API JSON, dữ liệu lưu, quyền hiện có hoặc báo cáo tổng hợp của trẻ trên web.

## Kiểm tra Python trước khi cài giao diện

Nếu không đọc hoặc không xác minh được nội dung nhúng, báo lỗi gói trước khi mở trình cài. Với `--check`, dùng mã thoát 2 và thông báo ngắn trên luồng lỗi nếu có, không mở hộp thoại.

P3 bàn giao, T002, T009/T020 và T086, liên quan FR/AC-008 và 042. Trước khi tạo thư mục giao diện, yêu cầu venv với hai trình chạy và một wheel pip đọc được, đúng phiên bản ensurepip của Python chuẩn trong Lab. Kiểm tra lại khi người dùng thử lại. Nếu thiếu thành phần thì hướng dẫn sửa bản Python, không tải phụ thuộc, không ghi biên nhận hay động đến bản cài có sẵn. Không tự dọn cây chưa rõ quyền sở hữu.

Khi mở trình cài mà Tcl/Tk thiếu hoặc lỗi, báo cách khắc phục bằng tiếng Việt, không đưa đường dẫn, nội dung lỗi nội bộ hoặc thông tin phiên vào thông báo. Giữ chế độ `--check` để chỉ xác minh nội dung gói trên máy dựng, không cần giao diện và không xác nhận cấu hình máy đích.

## Kiểm tra hiển thị trước khi lấy mẫu

I-01, F5, T007/T018 và T009/T020, FR/AC-001 và 008. Khi mở, Trạng thái phải hiện đủ thông báo. Sau khi thông báo đã hiện, nút – giữ cửa sổ trên thanh tác vụ. Nút X chỉ thu về khay khi xác nhận được mục OpenGuard. Khi cửa sổ đã ẩn, kiểm tra đúng Explorer và mục khay của ứng dụng bằng NIM_MODIFY. Không phụ thuộc vị trí biểu tượng hay việc mở menu ^. Không lưu tọa độ, định danh cửa sổ ngoài hay hình ảnh.

Không tự mở hoặc đưa cửa sổ lên trước khi mất khay, kết nối lại hoặc có cảnh báo. Chỉ mở lại theo thao tác người dùng. Nếu Explorer mất mục khay, thử đăng ký lại có giới hạn. Khi cửa sổ đã ẩn và mục khay thực sự không còn, tạm dừng lấy mẫu và hạn chế đến khi có dấu hiệu hợp lệ theo F5. Không tự khởi chạy tiến trình, thay tùy chọn Windows hoặc thay đổi SCM.

## Một hàng đợi cho các tab Góc của em

T009/T020, T054/T062, T072/T079, T074/T081 và T077/T084, FR/AC-008, 003, 005, 028 và 034. Báo cáo, yêu cầu, lịch sử và cấp mã web dùng một Named Pipe phục vụ từng giao dịch. Trong mỗi cửa sổ Dashboard, chỉ một thao tác được dùng đường ống này tại một thời điểm, không chặn luồng giao diện. Phiên, PID Service, danh tính đầu ống và quyền vẫn phải được kiểm tra khi thực hiện. Giữ riêng kênh Status UI, ghép nối và lấy mẫu.

Khi cửa sổ đóng, hủy công việc đang chờ, bỏ qua phản hồi đến muộn và không chờ mạng trên luồng giao diện. Không cấp mã đang xếp hàng sau khi ẩn tab web. Không tự thử lại thao tác ghi hoặc thông báo thành công khi không chắc kết quả. Sau khi mất xác nhận, chỉ người dùng mới có thể chọn gửi lại cùng mã yêu cầu. Không thay quyền IPC, thời hạn hoặc API.

## Chính sách khi kết nối lại kênh lệnh

Q2-A–G, T055/T063, T056/T064 và T059/T067, FR/AC-010, 011 và 032. Sau khi kênh lệnh gián đoạn, kể cả lỗi khi mở kênh, Core phải nhận phản hồi heartbeat mới qua HTTPS đã ghim, kiểm tra phiên bản và chữ ký chính sách đúng thiết bị trước khi tiếp tục nhận lệnh mới. Giữ nguyên quyền đối chiếu biên nhận đã ghi khi chưa thể xác nhận chính sách. Không dùng dữ liệu xem trước để ghi tác động. Kiểm tra lại phiên, trạng thái dừng và thông tin xác thực trước khi nhận lệnh.

Không dời kỳ heartbeat kế tiếp khi xác nhận sớm. Tuần tự hóa các lần đồng bộ mà vẫn cho phép lấy mẫu, dừng và thu hồi quyền trong lúc chờ mạng. Mất mạng tạm thời không cấp thêm hiệu lực cho cache 72 giờ. Phản hồi sai hoặc chính sách không xác minh được phải dừng an toàn. Không tự tính thêm quota, tạo sự kiện hoặc thay đổi gói tin trong lần xác nhận.

## Lệnh đang chờ lúc khởi động Core

T054/T062 và T056/T064, FR/AC-003 và 011, Q1, Q2, Q4 và M10. Khi Core khởi động hoặc nối lại kênh lệnh, chỉ bắt đầu nhận lệnh mới sau khi có mẫu phiên đang hiển thị, thời gian và chính sách đã xác thực đúng thiết bị. Chưa có mẫu hoặc chưa xác nhận chính sách không tạo kết quả từ chối vĩnh viễn cho lệnh đang xếp hàng. Giữ nguyên hạn năm phút, mốc cuối ngày của ADD15 và thứ tự giao lệnh. Kiểm tra lại quyền khi nhận lệnh và trước khi ghi tác động.

Khi mất xác nhận sau commit, đối chiếu biên nhận đã lưu ngay cả khi chưa sẵn sàng nhận lệnh mới. Không cộng giờ lần hai hoặc chờ UI để xác nhận việc đã ghi. Trong phiên đang hoạt động, giữ cách xử lý mất hiển thị, dừng Service, thay token và hết hạn. Không thay gói tin, không dùng tóm tắt heartbeat để áp dụng lệnh.

## Biên nhận đồng ý sau thu hồi thiết bị

Q4-G/I, M03 và M12 · T075/T082, T076/T083, FR/AC-029 và 030. Trong thời gian quản lý, giữ biên nhận đồng ý đã dùng của từng lần ghép. Khi thiết bị đã bị thu hồi và mốc thu hồi thông tin xác thực hợp lệ, dọn từ đúng mốc kết thúc quản lý cộng 90 ngày. Mốc phải dương, không trước lúc dùng mã và không được bỏ qua nhật ký thu hồi mới hơn còn hạn. Chỉ chọn một liên kết duy nhất, đúng mã đã dùng, thiết bị, trẻ, phụ huynh và vai trò. Không đọc nội dung biên nhận để dọn.

Lịch dọn Server khi khởi động và định kỳ dùng kiểm tra thời gian hiện có. Xóa liên kết và bản ghi ghép trong cùng giao dịch, hoàn tác khi lỗi. Không đổi trạng thái thiết bị, dữ liệu thu hồi, thế hệ, mốc xóa hoặc ACK. Không dùng hạn mã ghép, hạn refresh, trạng thái offline hoặc lỗi xác minh quyền làm mốc kết thúc quản lý. Nếu liên kết hay thời gian không đủ căn cứ, giữ bản ghi để xử lý thay vì xóa theo suy đoán. Vòng đời bản ghi mã chưa dùng còn mở.

## Cổng tạm của DNS Lab · T045/T050

Khi bộ thử yêu cầu cổng 0, hệ điều hành chọn cổng tạm cho TCP. Nếu UDP cùng địa chỉ và số cổng đang bận, đóng socket TCP chưa công bố rồi xin lại cổng tạm, tối đa bốn lần cấp tính cả lần đầu. Chỉ mở luồng phục vụ khi cả hai giao thức dùng chung địa chỉ và cổng. Không lặp lại thao tác của bên gọi sau khi đã trao quyền sử dụng socket.

Giữ điều kiện hiện có với cổng 53, chỉ thử một lần trong phạm vi được cấp phép. Giữ nguyên lỗi về quyền truy cập, lỗi khác và giới hạn loopback. Không chiếm cổng, không thay đổi resolver hay cấu hình mạng của máy.

## Mở lại kho của Core trong Lab

T031/T037, T035/T041, T056/T064 và T057/T065. Sau khi xác minh khóa chính sách, chỉ khởi tạo bộ kho cho lần dùng đầu tiên. Khi thư mục runtime đã tồn tại, phải có hàng đợi, sổ lệnh cùng bộ đếm quota và kho chính sách. Không tự thay thế kho thiếu, bảng đã mất hoặc bản ghi trạng thái bắt buộc bằng dữ liệu trống. Dừng trước các luồng đồng bộ nếu không mở lại được. Khi chạy, việc kết nối lại SQLite không tự tạo tệp đã mất. Yêu cầu mở lại của Service Lab (`require_existing`) bao gồm thư mục runtime của máy đã ghép.

Theo [quyết định của Owner](../../../docs/decisions.md#l01--quyền-khởi-tạo-kho-một-lần-ngày-13-12-2026), Core lưu `binding_status` của L01 cùng fingerprint và record trong cùng một bản mã. Chưa ghép là `unpaired` với record rỗng. Chỉ giao dịch lưu lần ghép thành công mới cấp trạng thái `pending`. Không có khóa chính sách hợp lệ thì giữ quyền chờ. Trước lần tạo thư mục runtime, giao dịch ghi độc quyền phải đọc lại đúng fingerprint, record hiện hành và trạng thái chờ, đổi thành `claimed` và commit trước mọi thao tác tạo kho. Không trả quyền nếu việc khởi tạo bị gián đoạn. Đổi refresh token giữ nguyên trạng thái này. Không truyền trạng thái nội bộ ra IPC hoặc lên Server.

Với `claimed`, chỉ mở lại kho đầy đủ của thiết bị. Nếu thiếu toàn bộ thư mục, dừng cả khi `initialize=True`. Ngược lại, có runtime khi đang chờ hoặc chưa ghép cũng là mâu thuẫn. Dữ liệu cũ đúng hai trường và đã ghép chỉ được mở lại, không được khởi tạo. Dữ liệu cũ chưa ghép phải ghép mới. Không ghi lại bản mã khi chỉ đọc hoặc khi dữ liệu sai. Giữ nguyên AAD, khóa, thời hạn lưu và ba trường record. Không phục hồi từ lịch sử, thay khóa hoặc đặt lại quota. Mở lại thư mục riêng và khóa không tự tạo thư mục thiếu. Khi mất DB xác thực nhưng còn tệp trong thư mục của kho, không được tạo lại DB. Không xác minh được độ mới của một bản mã cũ hợp lệ đã lưu khi còn quyền chờ nếu runtime cũng mất. Việc khôi phục snapshot và mất toàn bộ dấu vết cần kiểm chứng riêng.

## Quyết định đang xử lý khi quyền thay đổi trong Lab

T044/T049, T045/T050, T056/T064 trong phạm vi Q1–Q3 và I-01. Trước khi yêu cầu ứng dụng thử tự đóng, kiểm tra lại danh tính đích, Service, phiên và chính sách sau khi hỏi trạng thái chạy. UNLOCK gỡ riêng khóa thủ công. Luật chặn riêng vẫn áp dụng. Không chờ thao tác của ứng dụng trong khi giữ khóa phiên.

Khi quyền thay đổi trong bước ghi nhận truy vấn DNS, bỏ kết quả cũ, xóa cache, trả SERVFAIL để thử lại. Không gửi truy vấn vừa bị chặn đến resolver. Không lấy lần thử lại để sửa hoặc tạo thêm trường sự kiện.

Kiểm tra phiên và thời gian tin cậy sau khi đọc kho chính sách và quota. Nếu phiên không còn đủ điều kiện, lệnh nhận qua kênh còn hiệu lực phải bị từ chối. Nếu Service đang dừng hoặc phiên WSS đã đổi thông tin xác thực, bỏ đề nghị chưa áp dụng, không tạo ACK mới. Lệnh đã commit vẫn dùng biên nhận cũ để đối chiếu. Giữ nguyên định dạng truyền, TTL và phạm vi tổng hợp.

## Thu hồi một thiết bị trong Lab · M12 và Q4-I

Ở Server Lab có xác thực phụ huynh và nhật ký F4, dùng `POST /parent/devices/{device_id}/revoke` qua HTTPS cùng nguồn. Biểu mẫu URL-encoded chỉ gồm `csrf` và `confirmation=revoke`, do phụ huynh xác nhận riêng trên thẻ máy. ID thiết bị là UUIDv4 chuẩn. Xác định chủ và hồ sơ bằng truy vấn trong giao dịch. Cho phép chủ ngừng quyền với cả máy ngoại tuyến, thông tin xác thực hết hạn hoặc mất liên kết đồng ý. Không nhận ID chủ hay trẻ từ biểu mẫu.

Thành công và gửi lại cùng đích trả 303 về trang quản lý. Lỗi định dạng hoặc thiếu xác nhận trả 400, sai quyền, nguồn hay CSRF trả 403, không thể ghi đủ giao dịch trả 503. Thu hồi trạng thái, thông tin xác thực, mã web và phiên trẻ của riêng máy đích cùng một bản ghi F4 `revocation`, từ trạng thái `active` sang `revoked`. Kiểm tra gửi lại đồng thời, lỗi nhật ký, refresh đồng thời, từ chối WSS/HTTPS, phiên trẻ, máy cùng hồ sơ và xóa còn chờ trong [kiểm thử tích hợp](../../../tests/integration/test_device_revocation.py).

Trạng thái trên Dashboard chỉ xác nhận thu hồi ở Server. Không xóa hồ sơ, hoạt động hoặc chính sách, không tạo sự kiện hoạt động hay xác nhận xóa. Không có lệnh ngược để bật lại thiết bị. Xác minh phản ứng của máy ngoại tuyến và khôi phục cấu hình thuộc nghiệm thu Windows riêng.

## Quyền điều khiển trong Lab · FR-009, FR-010, FR-011, FR-039 và FR-041

[Kiểm tra quyền](../../../docs/evidence/device-enrollment/README.md#quyền-điều-khiển-trong-phiên-đang-mở) áp dụng cho các đường dẫn đã có. Khi thiết bị mất quyền quản lý, `POST /heartbeat` và `GET /policy` trả 401. Kênh WSS từ chối nâng cấp với 403. Trong phiên đang mở, kiểm tra lại khi tiếp tục phiên, lấy lệnh và nhận ACK. Đóng với 1008 nếu mất quyền. Khi chờ khung hết hạn mà quyền vẫn hợp lệ, dùng 1013. Agent chỉ ghi nhận Server đã xác nhận khi nhận đúng phản hồi. Phiên chỉ thông báo phiên bản cũng yêu cầu WSS, một Authorization hợp lệ và không có chuỗi truy vấn.

Ở phía phụ huynh, đọc hoặc thay đổi chính sách và phát lệnh chỉ cho phép khi thiết bị còn hoạt động, thông tin xác thực để làm mới còn hiệu lực, đúng chủ và có biên nhận đồng ý hợp lệ. Từ chối với 403 khi không đủ quyền. Giữ riêng đường đối chiếu ACK xóa và lịch sử lệnh đã phát. Không thêm trường hoặc thay đổi thời hạn.

## Heartbeat trong Lab · FR-010

`POST /heartbeat` qua HTTPS đã xác thực trả đúng `server_time_utc`, `latest_policy_version`, `pending_commands`. Hai số nguyên đầu là giờ UTC tính bằng microgiây và phiên bản mới nhất. Danh sách tóm tắt có tối đa 32 lệnh queued đầu tiên theo issued_at của thiết bị đang hoạt động, từ đúng chủ sở hữu và còn hạn tại thời điểm đọc. Mỗi mục chỉ có `command_id` UUIDv4, `kind` thuộc lock/unlock/add15 và `expires_at` UTC tính bằng microgiây. Lệnh tiếp theo vẫn ở hàng đợi. Khi không có lệnh hoặc cấu hình không bật kênh lệnh, danh sách rỗng.

Heartbeat cung cấp thông tin để đối chiếu. Chỉ phiên WSS /commands được giao lệnh và nhận ACK. Agent từ chối phản hồi thiếu danh sách, trùng ID, thừa trường, vượt giới hạn hoặc có hạn không hợp lệ. Cần cập nhật Agent và Server cùng phiên bản trong lab. [Bằng chứng](../../../docs/evidence/heartbeat-policy-sync/README.md#tóm-tắt-lệnh-chờ). Trạng thái xóa vẫn đi qua /events/state, quota do từng máy tính. Các mục thiết kế còn lại chưa được nghiệm thu toàn bộ.

## Implemented Lab contract addendum — Final Integration Closure
- `POST /auth/child/ticket`: paired device bearer, pinned HTTPS, exactly {consent:true}; returns {ticket,expires_in:120}. No child/device ID supplied by browser. `GET /ui/child/login` creates signed pre-login challenge; `POST /auth/child/redeem` same-origin CSRF form {ticket,csrf}, single-use, 303 to child report, secure 12h cookie. Active parent/different child cookie returns 409. `GET /ui/child/session` and `POST /auth/child/logout` CSRF; `GET/POST /ui/parent/{child_id}/child-sessions` owner-only, explicit confirmation + CSRF; revoke current sessions/tickets. No new parent authority. IPC operation child_web_ticket with consent=true, existing verified SID/session/PID; explicit visible Lab UI, manually enter ticket.
- `POST /children/{child_id}/delete-data`: exact body {confirmation:true,idempotency_key,expected_generation}; existing owner/session/CSRF; read current generation before explicit confirmation. The added expected_generation is required (older payloads rejected). Retry original payload; stale generation/expired receipt returns conflict, never silently create a new deletion. `GET /deletions/{receipt_id}` checks owner + retained keyed reference independent of audit. Pending preserved until completion; completed receipt expiry 90d. `POST /deletion/ack` unchanged. No receipt reconstruction from deleted activity.
- Device ActivityEvent batch remains seven fields, nine-type schema; unlock_request and override_granted are now server-authoritative transition events, device upload of them rejected. All other existing types unchanged. [Evidence](../../../docs/evidence/activity-audit-integration/README.md#final-integration-closure--implementation-checkpoint-2026-12-12). Lab implementation only; independent acceptance not granted.

> **CURRENT BASELINE — Constitution v0.1.34 · 2026-12-08 (design only).** [Decision Log: current status](../../../docs/decisions.md#current-baseline--2026-12-08). Approved design commit [3a8a3f0](https://github.com/techeback-ctrl/OpenGuard/commit/3a8a3f00db535ac1f1323942fb690995e078f279). I–V/I-01, SC01–SC16, Q1–Q5 design (42/42 groups), SP01–SP07 approved; II.4 instructor confirmation satisfied by Owner attestation; SS03 Safe Lock design selected. 44 FR / 44 AC / 90 tasks (41 MUST, 1 SHOULD, 2 BONUS); 0/90 completed. Q1–Q5 acceptance dependencies and R/S/QA/A blockers OPEN; G1 CONDITIONAL/BLOCKED for dependent scope, G2/G3 and product acceptance NOT RUN. P1 official Spec Kit activation BLOCKED/not executed. No new physical/wire freeze, implementation/CI/deploy/release authorization. Historical snapshots apply only where not superseded; do not reopen approved decisions. [Handover](../../../AGENTS.md) · [Integrator plan](../../../specs/001-openguard-kids-mvp/plan.md#integration-execution-order).

> **Historical amendment snapshot (superseded as to status) v0.1.27 (SC01–SC16):** See [Owner decision](https://github.com/techeback-ctrl/OpenGuard/blob/001-openguard-kids-mvp/docs/decisions.md). Independent daily quota per managed device replaces shared-child quota, including offline semantics; ADD15 targets selected authorized device; no regrant. Earlier conflicting draft rows require reconciliation before approval. No staffing/time design constraint. Retain generation and cutoff pending Q4, all inventory and controls, Q1–Q5 OPEN, SS03 unresolved, blockers and gates unchanged. No schema or protocol freeze. Spec/Plan NOT APPROVED.


**Historical controlling status — Constitution v0.1.26 (2026-12-07):** II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). Full Constitution I–V and I-01 remain ratified at principle/design level only. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory. Earlier II.4 conditional/pending wording in historical decisions, clause annotations, mappings and receipts is superseded ONLY for the instructor confirmation condition; all substantive boundaries, mapping rows and remaining blockers are unchanged. Confirmation is reported by Owner, not independently verified with instructor.

**Historical approval snapshot (2026-12-07):** PRINCIPLE II (II.1–II.10) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; II-FINAL-RATIFICATION); II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). II.9.1–II.9.10 prior approval preserved. Q1–Q5 OPEN; PRINCIPLE III (III.1–III.13 and Review 3A–3D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; III-FINAL-RATIFICATION); PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.26). Specification/Plan not approved as a whole. No physical/wire schema, new TTL, provider, mechanism or quota algorithm freeze. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit remain mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083 and 111 applicable 2D cases NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime test, official speckit-analyze, CI/deploy/release authorized. II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).  Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

Earlier dated review/approval snapshots and verbatim decisions are historical. Prior pending/unapproved wording about II.9, whole II and whole III is superseded only as to Owner principle/design approval by II-2D-FINAL-RATIFICATION, II-FINAL-RATIFICATION, III-3A–3D and III-FINAL-RATIFICATION. All prior decisions, dependencies and exclusions remain unchanged; current approval follows docs/decisions.md. Earlier pending wording for individual IV clauses and whole IV is superseded only as to principle/design approval by IV-4A–4D and IV-FINAL-RATIFICATION; all technical conditions and NOT RUN statuses remain. Earlier pending wording for V clauses and whole V in all dated review/approval sections is historical, superseded only as to principle/design approval by V-5A–5D and V-FINAL-RATIFICATION. I–IV approvals and all technical conditions, exclusions and NOT RUN statuses remain. FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25). Earlier dated review/approval snapshots (including V-FINAL-RATIFICATION and the CP summary), verbatim Owner decisions and earlier validation receipts are historical and retained unchanged; their whole-Constitution pending/not-ratified wording is superseded only by FULL-CONSTITUTION-FINAL-RATIFICATION for principle/design approval. All other conditions, exclusions, technical blockers and execution statuses remain in force.

Đề bài quy định các nhóm endpoint `/auth`, `/enroll`, `/policy`, `/events`, `/commands`, `/reports`, `/audit` và heartbeat/WebSocket. Các đường dẫn chi tiết dưới đây là đề xuất để review, không phải API đang chạy. Tất cả thao tác truy cập dữ liệu phải kiểm tra scope; state-changing session requests phải có CSRF; thiết bị dùng credential riêng. RBAC theo II.5/FR-041: parent chỉ đúng scope được sở hữu; child-view chỉ xem dữ liệu, báo cáo, luật/audit của mình và gửi yêu cầu, không sửa policy hoặc xóa activity. Admin ứng dụng chỉ được cấp quyền tối thiểu theo nhiệm vụ hợp lệ; mặc định không xem lịch sử hoạt động/báo cáo/audit của trẻ, không sửa policy hoặc xóa activity; không tự có thêm quyền do tên vai trò. Không giao diện nào trả password hash, mật khẩu thô, token thô hoặc khóa bí mật cho các vai trò nghiệp vụ. Quyền Windows Administrator/Railway Owner là đặc quyền hạ tầng riêng, không đồng nghĩa vai trò admin ứng dụng và không cam kết ngăn tuyệt đối người có toàn quyền hạ tầng. Cơ chế xác thực admin/child-view, quyền chi tiết và schema vẫn chờ Q4/Plan; không cấp quyền mới.

| Method / route | Actor | Input / output semantic | Errors / acceptance |
|---|---|---|---|
| POST /auth/login | parent | login -> server session | 401/429, khóa tạm, cookie flags |
| POST /auth/logout | parent/child-view | CSRF -> revoke session | phiên cũ không dùng lại |
| POST /parent/devices | parent | child_id, name → registration_id | pending only, no credentials |
| POST /parent/devices/rename | parent | device_id, name → empty object | owned paired device only |
| POST /parent/devices/cancel | parent | registration_id → empty object | owned pending device only, invalidates its code |
| POST /enroll/code | parent | selected child, registration_id, consent_confirmation → short-lived code | owned pending registration for this child only |
| POST /enroll | lab device | code + device fingerprint -> device_id and tokens | expired/used denied |
| POST /auth/device/refresh | device | refresh credential -> new access + rotated refresh | revoked/wrong device/old rotated token denied; lost-response recovery Q4 |
| POST /heartbeat | device | state, used quota, policy_version -> latest version, waiting command summaries | auth, scope; offline pending |
| GET /policy | device | identity -> verified versioned policy | mismatch/replay rejected by agent |
| PUT /policy/{device_id} | parent | revision-bound policy -> new version | 403/409; audit transaction |
| WS /commands | device | scoped command messages + ACKs, version notifications | no arbitrary commands; authenticated; replay/expiry |
| POST /commands | parent | lock/unlock/add15 (fixed allowlist) -> command_id/status | Q1 safety gate; under 5s online measured |
| POST /events | device | strict 7-field activity events + batch idempotency envelope | 400/409/429; dedup, current generation and trusted cutoff |
| POST /requests | child-view/device | structured request type and safe subject -> request ID | scoped; no raw free-text collection by default |
| GET /requests | parent/child-view | page, own scope -> pending and decided items | 403 on cross-scope |
| POST /requests/{id}/decision | parent | granted/denied + response -> status | no duplicate grant |
| GET /reports | parent/child-view | own child and range -> same aggregates + freshness/last sync | authorization, pagination; parity on identical synchronized data; retention/deletion filter |
| GET /audit | parent/child-view | scoped policy revisions -> old/new, actor, IP, ts | no credentials; IDOR denied |
| POST /children/{id}/delete-data | parent | explicit confirmation -> receipt | server deletion + pending offline ack |
| GET /deletions/{id} | parent | status -> pending/confirmed | no false completion |

## Cross-cutting
- HTTPS TLS1.2+; lab certificate validation/pinning; no insecure fallback. Token/session expiration as F5. Error bodies omit secrets and activity outside scope.
- No general remote shell or arbitrary process command. Only enumerated policy functions in authorized lab.
- No endpoint to capture content, keystrokes, screenshots or messages. Events cannot contain full URLs or titles. Local IPC is scoped to approved UI/service messages; threat model/review before enabling active restriction.
- Stable idempotency envelope is transport metadata, not additional ActivityEvent fields. Exact JSON schema and OpenAPI generated/validated during implementation; not claimed complete here.

## Local IPC boundary — I-01
Status UI và Child Dashboard là hai client Standard User trong phiên người dùng; Core Service LocalSystem. IPC cục bộ có xác thực/phân quyền, chỉ cung cấp trạng thái, quota, lý do, báo cáo/nhật ký đúng scope và yêu cầu có cấu trúc; không lệnh tùy ý/nâng quyền. Khi không thể hiển thị, không tiếp tục thu thập hoặc hạn chế. Trạng thái vận hành dùng heartbeat hiện có; không bổ sung ActivityEvent fields/types ngoài F3. Chi tiết schema IPC chờ thiết kế/kiểm thử lab.

## Hybrid deletion contract (II.8 approved; detailed protocol Q4 OPEN)
Hybrid Deletion Generation: mỗi trẻ có generation hiện hành và deleted_through (mốc xóa UTC do Server xác định); không lưu nhiều phiên bản lịch sử, không thêm trường vào ActivityEvent. Server tăng generation và cập nhật mốc xóa không lùi trong giao dịch xóa. Agent nhận trạng thái mới trước upload, loại dữ liệu trước hoặc tại mốc xóa, chỉ chuyển sự kiện mới được xác minh đáng tin cậy sang lô thế hệ hiện hành. Server kiểm tra độc lập generation, cutoff, thời hạn 90 ngày, scope và idempotency. Dùng mốc giờ Server đã xác thực kết hợp monotonic clock và kiểm tra sai lệch; không chuyển sự kiện nếu không chứng minh được nằm hoàn toàn sau mốc xóa (kể cả khoảng thời lượng vắt qua mốc, reboot, mất anchor hoặc clock rollback). Không cam kết giữ mọi dữ liệu mới khi thời gian không đáng tin. Hiển thị ACK từng thiết bị; chỉ xác nhận hoàn tất khi Server và tất cả Agent liên quan đã xác nhận. Không cho backup/retry làm hồi sinh dữ liệu; chi tiết backup, TTL metadata, audit/consent, quota, phạm vi xóa và protocol/clock tolerance chờ Q4. Không lưu nội dung hoạt động trong metadata chống hồi sinh.
Reconciliation metadata thuộc envelope/state, không thêm trường ActivityEvent; không tin timestamp do client tự khai nếu thiếu căn cứ. ACK chỉ sau local commit; server kiểm tra độc lập và giao dịch nguyên tử với ingest; schema chi tiết, anchor trust/uncertainty và restore fence chờ Q4.

## ActivityEvent privacy contract (II-2A approved)
II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo usage cục bộ theo thiết bị cho quota độc lập theo thiết bị (SC02), không đếm trùng sự kiện; Q5 OPEN. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.
II.3: không triển khai đọc nội dung tài liệu/tin nhắn/email, title, full URL, keystroke, screenshot, lịch sử trình duyệt, clipboard, microphone/webcam hoặc giải mã HTTPS để giám sát. Kiểm soát nhiều lớp từ source, privacy boundary, cache, transport, server đến audit; lỗi chỉ log mã lỗi, thời điểm, component và scope tối thiểu; không log nguyên payload, debug/crash dump hoặc backup chứa nội dung bị cấm. Test bằng fixture giả lập và review source/dependencies, DB/cache/log/traffic/backup, không thử trẻ thật.
Reject invalid body with sanitized errors; no raw input echo or payload in logs. Same event-specific validation before local persist, upload and server insert; exact API schema remains to implement.

## Review 2C — approved security/report contract
II.5.1–II.5.9: chọn Argon2id với salt riêng, mật khẩu tối thiểu 10 ký tự, khóa tài khoản 15 phút sau 5 lần sai và rate limit theo IP. Session 12h, cookie HttpOnly/Secure/SameSite=Lax, logout thu hồi phía server, CSRF cho thao tác ghi bằng session. Agent credential độc lập, access 15 phút gắn device_id, thu hồi thiết bị và Refresh Token Rotation: token cũ không dùng lại sau rotation; Server lưu digest/hash, Agent bảo vệ refresh credential bằng DPAPI. TLS 1.2+ với xác minh chứng chỉ và certificate pinning, không fallback không an toàn. AES-256-GCM cho trường nhạy cảm, nonce không lặp với cùng khóa, thư viện chuẩn; khóa Server từ môi trường và khóa Agent bảo vệ DPAPI theo danh tính Service kết hợp ACL, hai khóa độc lập, không hardcode. Không lưu password/token/key thô trong DB server hoặc log/source. Mã hóa subject ứng dụng/miền, định danh cá nhân nhạy cảm, yêu cầu/phản hồi, trường audit nhạy cảm gồm IP; các ID/thời điểm dùng truy vấn vẫn cần bảo vệ ACL/quyền truy cập và mã hóa ổ đĩa nếu có. Giải mã/tổng hợp trong bộ nhớ sau khi kiểm tra scope, không tạo lịch sử plaintext. RBAC parent/child-view/admin + ownership tại tầng truy vấn (IDOR), thiết bị chỉ scope đã ghép; parent quản lý con mình; child-view chỉ xem dữ liệu/chính sách/audit của mình và gửi yêu cầu; admin ứng dụng quản trị theo nhiệm vụ, mặc định không xem lịch sử hoạt động, sửa luật hay xóa dữ liệu. Windows Standard User không được ghi cấu hình/cache ProgramData, SYSTEM/Administrators được ghi, giữ quyền gỡ bình thường. TOTP vẫn BONUS. Không tuyên bố chống được OS Administrator hoặc Server đã bị xâm phạm. Chi tiết key lifecycle, pin rotation, refresh TTL/rotation recovery, xác thực child-view và danh mục field mã hóa chính xác chờ Q4/Plan và II.9.

II.6.1–II.6.6: Shared Report Engine/hợp đồng báo cáo chung cho parent và child-view đúng scope, cùng dữ liệu đã đồng bộ, kỳ báo cáo và múi giờ; khác cách trình bày và quyền thao tác. Child UI thân thiện, xem ngày/tuần, top 10 ứng dụng, top 10 miền theo số truy vấn DNS (II.10, tiêu chí Q5), số lần/lý do chặn, yêu cầu/phản hồi, chính sách và audit gồm actor, ts, IP nguồn thay đổi luật, giá trị cũ/mới. Không thu thập thêm dữ liệu. Khi offline hiển thị rõ last sync và tách dữ liệu cục bộ chưa đồng bộ khỏi snapshot đồng bộ gần nhất; không hứa bằng nhau tức thời; so sánh parity trên cùng dữ liệu hợp lệ đã đồng bộ, hội tụ sau sync thành công. Áp dụng retention II.7 và Hybrid Deletion II.8 trước khi hiển thị/đồng bộ; invalidate/recompute aggregate/cache để không hồi sinh dữ liệu; không giữ plaintext history phục vụ báo cáo. Chi tiết cache, offline scope/xác thực và timezone/multi-device/Top 10 chờ Q4/Q5/Plan.

Child-view authentication flow, credential and pin rotation and precise schema still to design; never authorize child by arbitrary client child_id. All browser writes CSRF protected; device credentials independently scoped. No raw credentials returned by report/audit APIs.

## II-2B — egress and backup scope
II.4.1–II.4.10: giữ nguyên Danh mục cấm của đề bài (không gửi dữ liệu tới dịch vụ bên thứ ba). Owner duyệt cách diễn giải có điều kiện: phân biệt hạ tầng kỹ thuật cần thiết cho OGK với tổ chức khai thác dữ liệu cho mục đích riêng. Railway Cloud Lab chạy OGK-Server (FastAPI/Uvicorn, Python 3.11+, SQLite WAL + SQLAlchemy trên Persistent Volume); giữ Local/LAN cùng source. DNS Resolver chỉ phục vụ phân giải tên miền được phép qua DNS proxy cục bộ; xử lý chặn trước khi forward, không đính kèm child_id, device_id, fingerprint, lịch sử hoặc credential; không fallback sang upstream ngoài cấu hình. Chỉ truyền dữ liệu tối thiểu cần thiết, dùng đúng mục đích đã xác nhận; không bán/chia sẻ dữ liệu, quảng cáo, analytics hành vi hoặc AI training bên ngoài. GitHub/CI/dependency tooling chỉ source, tài liệu, fixture giả lập và dữ liệu build cần thiết; không gửi lịch sử trẻ/secret. Tài nguyên tĩnh bên ngoài nếu cần phải được kiểm soát, không tracking; ưu tiên đóng gói cục bộ. Kiểm kê provider/luồng dữ liệu, mục đích, quyền, log, retention tại PRIVACY.md (II.9 approved at principle/design level only). AES-256-GCM, TLS 1.2+, certificate pinning, RBAC, 90 ngày và Hybrid Deletion giữ nguyên. Kiểm soát egress do OGK thực hiện theo allowlist, không mở rộng giám sát toàn máy hoặc ảnh hưởng NT6. Xác minh bằng test và review source, dependency, provider config và lưu lượng lab.

Điều chỉnh Owner về Cloud Backup: KHÔNG tích hợp tính năng Cloud Backup/Restore vào MVP, không có UI/API/lịch tự động sao lưu cloud hoặc tác vụ OGK gọi backup provider. Người triển khai chịu trách nhiệm cấu hình hạ tầng, kiểm tra backup/snapshot tự động của Railway hoặc bản sao do mình tạo, chính sách lưu/xóa, kiểm soát truy cập và phục hồi an toàn. Persistent Volume là lưu trữ chính, không phải tính năng backup. Không tự bật hoặc cấu hình backup chứa activity trong phạm vi OGK. Không miễn trừ II.7/II.8: nếu bản sao/snapshot tồn tại ngoài ứng dụng, không đưa database phục hồi vào hoạt động khi chưa xác minh retention, cutoff/generation hiện hành từ nguồn đáng tin không bị rollback cùng snapshot và không hồi sinh dữ liệu; khi không chứng minh được thì không phục hồi dữ liệu hoạt động cũ. Dùng fixture stale snapshot trong lab để kiểm chứng quy trình/gate, không xây Cloud Backup/Restore. Chi tiết trách nhiệm triển khai, snapshot mặc định/provider, TTL và restore fence vẫn OPEN tại Q4/II.9/Plan; chưa xác minh cấu hình Railway thực tế.

No new backup/restore endpoint, UI, job or provider backup integration. HTTPS/WSS pinning must hold on actual connection, no insecure fallback. Instructor confirmation and provider configuration still pending.

## II-2D.1 — reviewed server field boundary and Q5 scope
Review 2D.1 A–J được Owner duyệt về thiết kế inventory Server: (A) giữ 14 thực thể logic Railway/Local-LAN, chưa chốt số bảng vật lý; (B) giữ đúng 7 field/9 type ActivityEvent; (C) đặc tả metadata kỹ thuật tối thiểu có mục đích; (D) kiểm kê từng thuộc tính lồng nhau (policy/consent/receipt); (E) AES-256-GCM cho field nhạy cảm, Argon2id/digest đúng mục đích, RBAC/ownership, không plaintext secret; (F) không tạo lịch sử heartbeat hoặc báo cáo trùng lặp; (G) kiểm soát xóa SQLite, WAL/SHM và dữ liệu phục hồi; (H) Privacy Inventory Quality Gate đối chiếu model, migration, schema, API và PRIVACY.md, fail khi thiếu mục đích/retention/quyền hoặc field chưa duyệt; (I) không phát triển Cloud Backup/Restore, người triển khai chịu trách nhiệm bản sao; (J) không chốt retention mới, Q4 OPEN. Inventory theo vị trí lưu/xử lý, luồng dữ liệu, quyền, bảo vệ và cơ chế xóa. Các tên field vật lý, candidate metadata, lựa chọn SQLAlchemy Core/rowid, pragma secure_delete/checkpoint/VACUUM, TTL và cấu trúc lồng nhau chi tiết vẫn cần Plan/Q4 review, không tự coi đã duyệt triển khai. Không cam kết xóa vật lý tuyệt đối khỏi hạ tầng/snapshot.

Q5 — SC02: quota ngày thường/cuối tuần độc lập theo Device; parent cấu hình theo thiết bị, Agent đo usage cục bộ. F4 vẫn 1:n:m. Không lưu lịch sử heartbeat hay thêm ActivityEvent field. Q5 OPEN về reset/múi giờ, persistence, policy changes, cộng giờ, deletion interaction, report và nghiệm thu.

Existing /heartbeat, /policy, /commands and /events contracts must be refined after Q5. No new endpoint or exact payload frozen; no additional ActivityEvent key. Authorization binds device to child at query layer; no full server data replication.

## II-2D.2 — reviewed Agent field boundary and offline quota scope
Review 2D.2 A–J được Owner duyệt ở mức thiết kế inventory Agent: (A) Core Service LocalSystem quản lý SQLite trong ProgramData, Status UI/Child Dashboard Standard User nhận dữ liệu qua IPC xác thực và đúng scope, ACL hạn chế đọc/ghi DB/WAL/SHM/secret; giữ I-01, gỡ bình thường; (B) 12 nhóm logic L01–L12, chỉ lưu field/bảng thực sự cần, không chốt số bảng vật lý; (C) device binding tối thiểu, chỉ phiên Windows được phép, cache chính sách hợp lệ gần nhất, xác minh scope/version/integrity, không sao chép toàn bộ history Server; (D) đúng 7 field/9 type ActivityEvent, outbox metadata riêng, tham chiếu ổn định, tránh sao chép payload, retry idempotent; (E) AES-256-GCM cho field nhạy cảm, khóa Agent độc lập với Server, DPAPI theo danh tính Service kết hợp ACL, access token RAM, refresh credential được bảo vệ, IPC đúng phạm vi; (F) quota độc lập theo thiết bị với số dư offline hợp lệ, thuật toán Q5 OPEN; (G) 90 ngày từ ts, Hybrid Deletion local, đối soát trước upload, transaction xóa/outbox/cache, ACK sau commit, kiểm tra SQLite/WAL/SHM, không cam kết xóa vật lý tuyệt đối; (H) báo cáo offline tối thiểu, phân biệt snapshot đồng bộ và local pending, ưu tiên RAM, report_cache chỉ nếu cần qua restart; (I) không thu/lưu nội dung cấm, không lịch sử heartbeat/quota chi tiết, không Cloud Backup/Restore hoặc replica đầy đủ database Railway; (J) Privacy Inventory Quality Gate kiểm kê field/tệp/config/secret/metadata/schema, 30 case 2D.2, retention mới Q4 OPEN. Tên bảng, đường dẫn, trường ứng viên, Windows user binding cụ thể, IPC, stable event_ref, local journal mode/secure_delete/checkpoint/VACUUM, cấu trúc lồng nhau, khóa/credential lifecycle và TTL còn phải đặc tả và nghiệm thu, không mặc nhiên phê duyệt schema vật lý. Không tuyên bố ngăn OS Administrator hoặc xóa mọi dấu vết SSD/pagefile/snapshot.

SC02 — Offline: mỗi Device dùng số dư cục bộ hợp lệ của chính nó, không cấp lại khi restart/reconnect/rollback; hiển thị offline/last sync. Không cần ngân sách chung, lease/reservation hay đối soát vượt quota liên thiết bị. Q1/Q2/Q4/Q5 OPEN.

Existing /heartbeat, /policy, /commands, /events and IPC contracts remain to refine after Q5/Q4. Outbox refs and receipt metadata separate from ActivityEvent; only scoped views via IPC; no frozen new API payload.

## II-2D.3 — approved semantic transport boundary (2026-12-07)
Review 2D.3 A–J được Owner duyệt ở mức nguyên tắc và inventory giao tiếp: (A) dữ liệu RAM tối thiểu theo mục đích, không tạo lịch sử từ PID/path/hash/idle/session/full DNS qname hoặc debug dump; (B) IPC xác thực theo danh tính/phiên Windows, đúng binding, allowlist thao tác, không tiết lộ bí mật, không tin scope tự khai; ưu tiên đánh giá Named Pipe có ACL nhưng chưa chọn giao thức; giữ visibility gate I-01; (C) DNS proxy cục bộ, lọc trước khi forward, resolver đã cấu hình, không đính kèm định danh OGK hoặc metadata không cần thiết, không fallback trái phạm vi, chỉ ghi nhận ActivityEvent DNS khi có căn cứ phạm vi trẻ; quy kết DNS theo phiên và upstream còn cần nghiệm thu Q3/Plan/2D.4; không đọc nội dung tìm kiếm hay giải mã HTTPS để giám sát; (D) TLS >=1.2, CA/hostname/hạn chứng chỉ và pinning trên chính HTTPS/WSS connection trước khi gửi credential/payload, reject mismatch, không downgrade/tự học pin mới; (E) auth/enrollment/refresh theo yêu cầu F5 và II.5, code 8 ký tự/10 phút, consent, fingerprint tối thiểu, token riêng Agent, rotation, no raw secrets in logs/Server DB; (F) heartbeat 60 giây và quota độc lập theo thiết bị, giữ số dư offline hợp lệ, chỉ trạng thái hiện hành, không lưu lịch sử heartbeat; (G) policy version/scope/integrity, remote command allowlist lock/unlock/add15, ACK thực tế, chống replay/expiry, kiểm tra hết hạn/thu hồi credential trên WSS, không cộng giờ trùng; (H) ActivityEvent đúng 7 field/9 type, batch envelope riêng, retry idempotent, Hybrid Deletion đối soát trước upload và ACK sau local commit; (I) request/report/audit đúng scope, structured request, minh bạch hai chiều, browser session/CSRF, không lưu secret/activity trong Web Storage/IndexedDB/service worker cache, no-store phản hồi nhạy cảm, dọn UI khi logout, log/error sanitize; (J) Privacy Quality Gate cho RAM/IPC/API/transport/browser/logs và field lồng nhau, 30 case 2D.3 theo review, Q4/Q5 OPEN.

Phê duyệt inventory/ngữ nghĩa, KHÔNG đóng băng JSON/OpenAPI/IPC message schema, tên trường vật lý, loại token, endpoint mới, HTTP error cụ thể, Named Pipe vs localhost, fingerprint, policy signing key/rotation, WSS re-auth protocol, DNS attribution/upstream, batch ACK semantics, clock proof, retry window, cache/log TTL, quota checkpoint/reconcile/đồng thời/reset hoặc cách xử lý phần vượt. Mọi ứng viên metadata chỉ triển khai nếu cần thiết và kiểm kê purpose/location/recipient/access/protection/retention/deletion; không thêm trường/type ActivityEvent. 2D.2 cached remaining quota giữ nguyên: mỗi thiết bị offline chỉ dùng số dư hợp lệ đã lưu trừ usage local chưa tính, không có ngân sách chung do nhiều máy offline, không tái cấp số dư do restart/lùi đồng hồ; Q1/Q2/NT6/visibility/retention/Hybrid không bị nới lỏng. Không cam kết RAM không bao giờ xuất hiện trong pagefile/crash dump hoặc xóa tuyệt đối dữ liệu do trình duyệt/OS/người dùng tự lưu. Phạm vi hạ tầng và xác nhận giảng viên tại II.4 vẫn là điều kiện; provider thực tế review 2D.4. Không mở rộng phạm vi thu thập, theo dõi ẩn hoặc thực thi lệnh tùy ý.

### Reviewed API and transport field candidates
All routes below refine existing interface design, not new/frozen APIs. Server derives authentication and authorization from credentials/ownership, not client claims. Sensitive payloads transient except approved scoped persistence in 2D.1/2D.2; field TTL and nested structures subject to Q4/Plan. No token/password/body echo in URL/log/error. Browser writes CSRF protected, Agent HTTPS/WSS pinned. Optional fields must be justified or removed.

#### POST /auth/login
Parent browser → Server; temporary password/TOTP; Argon2id; server session digest; response cookie; 12h validity, cleanup Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `login_identifier` | account lookup |
| request | `password` | authenticate; RAM only |
| request | `CSRF token` | protect login via appropriate pre-auth/session flow |
| request | `TOTP code (optional BONUS)` | 2FA |
| response | `Session ID cookie` | authenticate subsequent browser requests |
| response | `expires_at (if needed)` | show expiry |

#### POST /auth/logout
Parent/child-view → Server; CSRF; revoke session then clear UI/cookie; cleanup Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `Session cookie` | identify current session |
| request | `CSRF token` | protect write |
| response | `status` | revocation result |
| response | `expired cookie` | clear session |

#### Thêm thiết bị trước khi tạo mã · T010/T021, T061/T069 · 21/12/2026

Phụ huynh dùng HTTPS, cookie phiên và một `X-CSRF-Token`. Các thao tác ở trên nhận JSON. Tên có 1–40 ký tự sau khi chuẩn hóa NFC và khoảng trắng, có ít nhất một chữ hoặc số. Không trùng tên trong cùng hồ sơ khi so sánh không phân biệt hoa thường. Thêm trả 201, đổi tên hoặc hủy trả 200. Máy chờ ghép không có quyền nhận chính sách, nhận lệnh hay gửi dữ liệu.

Chỉ tạo mã khi xác nhận đồng ý. Tạo lại vô hiệu hóa mã trước của đúng máy. Ghép thành công gắn UUID đã đặt trước cho máy trong cùng giao dịch tiêu thụ mã. Hủy hoặc cấp lại sau khi ghép bị từ chối. Mã cũ chưa hết hạn lúc nâng cấp vẫn dùng được một lần. Giữ nguyên giao thức Agent và định danh máy đã ghép. Tên chỉ hiển thị trong HTML theo quyền, xem [kiểm thử](../../../docs/evidence/README.md#named-devices).

#### POST /enroll/code
Authorized parent → Server; code 8 characters/10 min; consent retention Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `child_id` | selected owned child |
| request | `registration_id` | pending device reserved under that child |
| request | `consent_confirmation` | record consent |
| request | `notice_version (if needed)` | consent context |
| request | `CSRF token` | protect write |
| response | `pairing_code` | temporary enrollment code |
| response | `expires_at` | code validity |

#### POST /enroll
Agent → pinned Server; fingerprint minimum; no raw code persistence; token storage per 2D.1/2D.2.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `pairing_code` | verify one-time code |
| request | `device_fingerprint` | pair device; exact components pending |
| response | `device_id` | binding |
| response | `child_id (if needed)` | child scope |
| response | `access_token` | authenticate; RAM |
| response | `refresh_token` | renew; Agent DPAPI |
| response | `expires_in` | 15 min access validity |

#### POST /auth/device/refresh
Agent ↔ pinned Server; server digest only; rotate refresh token, reject old; lost-response recovery Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `refresh_token` | renew session |
| request | `device_id (if needed)` | check token binding |
| response | `access_token` | new access |
| response | `refresh_token` | rotated refresh |
| response | `expires_in` | access lifetime |

#### POST /heartbeat
Agent ↔ Server each 60s online; only current state; quota scope Child; Q5 exact checkpoints pending, no history.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `device_id (if needed)` | check identity against credential |
| request | `status` | current Agent state |
| request | `policy_version` | applied revision |
| request | `quota_period` | current period |
| request | `quota_used_sec` | usage to reconcile |
| request | `usage_checkpoint (if needed)` | unaccounted usage boundary |
| request | `heartbeat_id (if needed)` | detect duplicate/stale state |
| response | `server_time_utc` | authenticated time anchor |
| response | `latest_policy_version` | policy update notification |
| response | `pending_commands` | scoped command summaries |
| response | `quota_period` | confirmed period |
| response | `remaining_sec` | confirmed shared balance |
| response | `acknowledged_usage_checkpoint (if needed)` | identify accounted usage |
| response | `current_generation` | deletion generation |
| response | `deleted_through` | deletion cutoff |

#### GET /policy
Authenticated Agent ↔ Server; verified version/scope/integrity; cache only authorized policy; expiry Q2/cleanup Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `device credential / version (if needed)` | derive scope and retrieve policy |
| response | `policy_id` | policy identity |
| response | `version` | revision |
| response | `scope` | child/device binding |
| response | `quota.weekday_sec` | weekday shared limit |
| response | `quota.weekend_sec` | weekend shared limit |
| response | `schedule` | 7x48 schedule |
| response | `app_rules[].name` | app identity |
| response | `app_rules[].sha256` | rule executable hash |
| response | `app_rules[].action` | allow/block |
| response | `domain_rules[].domain` | domain rule |
| response | `domain_rules[].include_subdomains` | subdomain scope |
| response | `domain_rules[].action` | allow/block |
| response | `category_rules` | categories; nested inventory pending |
| response | `safesearch` | SafeSearch; nested inventory pending |
| response | `safety_constraints` | NT6; nested inventory pending |
| response | `integrity_marker` | HMAC/signature |
| response | `key_id (if needed)` | verification key reference |

#### PUT /policy/{device_id}
Parent browser → Server; CSRF and ownership; revision-bound change; audit transaction; Q5 quota Child scope.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `device_id (route)` | authorized policy target; cannot create independent quota |
| request | `expected_version` | optimistic revision check |
| request | `allowed policy configuration` | same scoped policy fields; only editable properties |
| request | `CSRF token` | protect write |
| response | `new version/result` | confirm accepted revision |

#### POST /commands
Parent browser → Server; CSRF, authorization, fixed commands; actual ACK separate; Q1/Q5 semantics.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `device_id or approved scope` | authorized command target |
| request | `kind` | lock/unlock/add15 only |
| request | `allowed parameters (if needed)` | bounded command inputs |
| request | `CSRF token` | protect write |
| response | `command_id` | track command |
| response | `status` | acceptance, not execution |

#### WS /commands
Pinned TLS; authenticated Agent; revoke/expire access on long-lived connection; replay/expiry checks; ACK scoped, not arbitrary commands.

| Direction | Field/candidate | Purpose |
|---|---|---|
| Server→Agent | `message_type` | command/notification kind |
| Server→Agent | `command_id` | dedup |
| Server→Agent | `device_id (if needed)` | verify scope |
| Server→Agent | `kind` | allowlisted command |
| Server→Agent | `issued_at` | issuance |
| Server→Agent | `expires_at` | reject stale |
| Server→Agent | `approved_payload` | bounded inputs |
| Server→Agent | `policy_version (if needed)` | revision context |
| Agent→Server | `command_id` | match ACK |
| Agent→Server | `status` | applied/rejected/expired |
| Agent→Server | `applied_at` | actual execution time |
| Agent→Server | `error_code (if needed)` | sanitized error |

#### POST /events
Agent → pinned Server; strict 7-field/9-type ActivityEvent; scope derived from credential; retention 90d; Hybrid; batch metadata Q4.

| Direction | Field/candidate | Purpose |
|---|---|---|
| envelope | `idempotency_key` | stable batch retry identity |
| envelope | `deletion_generation` | current generation check |
| envelope | `reconciliation_context (if needed)` | minimal trusted-time proof Q4; nested inventory pending |
| event | `ts` | UTC event time |
| event | `device_id` | match authenticated device |
| event | `child_id` | match bound child |
| event | `type` | nine approved event types |
| event | `subject` | allowed normalized app/domain or null |
| event | `duration_sec` | measured nonnegative seconds or null |
| event | `policy_id` | applied policy |
| response | `receipt_status` | ingest result |
| response | `idempotency_key or receipt reference` | batch correspondence |
| response | `accepted_count (if needed)` | accepted count; ACK semantics pending |
| response | `error_code (if any)` | sanitized rejection |
| response | `current_generation (if needed)` | reconcile stale state |

#### POST /children/{id}/delete-data
Parent browser → Server; CSRF/ownership; explicit confirmation; no false completion.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `child_id (route)` | deletion scope |
| request | `confirmation` | explicit delete action |
| request | `CSRF token` | protect write |
| request | `idempotency key (if needed)` | avoid duplicate request |
| response | `receipt/status` | server deletion and pending Agent ACK |

#### Hybrid deletion synchronization (route pending)
Server ↔ pinned Agent; get authenticated generation/cutoff before upload; ACK after commit; Q4 exact protocol.

| Direction | Field/candidate | Purpose |
|---|---|---|
| Server→Agent | `child_id` | scope |
| Server→Agent | `current_generation` | current generation |
| Server→Agent | `deleted_through` | UTC cutoff |
| Server→Agent | `receipt_ref (if needed)` | receipt linkage |
| Agent→Server | `generation` | applied generation |
| Agent→Server | `deleted_through` | applied cutoff |
| Agent→Server | `device_id (if needed)` | ACK device |
| Agent→Server | `local_commit_status` | actual deletion commit result |
| Agent→Server | `receipt_ref (if needed)` | match receipt |
| Agent→Server | `completed_at` | completion time |

#### GET /deletions/{id}
Parent browser → Server; scoped status, no deleted activity.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `id (route)` | authorized receipt |
| response | `scope` | deletion target |
| response | `generation` | deletion generation |
| response | `deleted_through` | cutoff |
| response | `server_status` | server result |
| response | `per-device ACK` | confirmed/pending devices; nested fields pending |

#### POST /requests
Authorized child-view/device → Server; structured inputs; CSRF for browser writes; Q4 retention.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `request_kind` | extra time/mistaken block |
| request | `safe_subject (if needed)` | related app/domain |
| request | `reason_code (if needed)` | structured reason |
| request | `requested_minutes (if needed)` | requested time |
| request | `client_request_id (if needed)` | offline retry dedup |
| response | `request ID/status` | actual server acceptance |

#### GET /requests
Scoped parent/child-view; pagination/status filter; no unneeded free-text collection; Q4 retention.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `own scope/page/status filter` | bounded query |
| response | `request_id` | request identity |
| response | `kind` | type |
| response | `safe_subject` | related app/domain |
| response | `reason_code (if any)` | structured reason |
| response | `status` | pending/granted/denied |
| response | `response` | parent reply |
| response | `created_at` | submission time |
| response | `decided_at` | decision time |

#### POST /requests/{id}/decision
Parent only; CSRF and ownership; prevent repeated grant; per-device quota SC02/Q5.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `id (route)` | authorized request |
| request | `decision` | grant/deny |
| request | `structured response` | explain decision |
| request | `approved_minutes (if applicable)` | bounded extra time |
| response | `status` | actual decision |

#### GET /reports
Parent/child-view own scope; filter expiry/deletion before compute; no plaintext durable history; browser no-store; Q5 aggregation.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `child scope/range/page if needed` | authorized period query |
| response | `period_start` | start |
| response | `period_end` | end |
| response | `timezone` | calendar context |
| response | `daily_usage[].date` | day |
| response | `daily_usage[].duration_sec` | valid measured time |
| response | `weekly_usage` | weekly totals; nested schema pending |
| response | `top_apps[].subject` | app |
| response | `top_apps[].duration_sec` | app usage |
| response | `top_domains[].subject` | normalized domain |
| response | `top_domains[].query_count` | DNS queries, not time/visits |
| response | `blocked_app_count` | block count |
| response | `blocked_domain_count` | block count |
| response | `requests` | scoped request summaries |
| response | `last_sync_at` | freshness |
| response | `deletion_generation (if needed)` | cache invalidation |
| response | `earliest_source_expiry (if needed)` | aggregate expiry gate |

#### GET /audit
Parent/child-view own scope; audit from Server, no credentials; retention Q4; no-store.

| Direction | Field/candidate | Purpose |
|---|---|---|
| request | `authorized scope/range/page` | bounded query |
| response | `audit_id (if needed)` | audit reference |
| response | `actor` | who changed policy |
| response | `timestamp` | when |
| response | `source_ip` | trusted source IP of change |
| response | `target_scope` | affected child/device |
| response | `old_values` | previous policy; no secret/activity copies |
| response | `new_values` | new policy; no secret/activity copies |

### Browser and log inventory
| Data | Processing/storage | Purpose and lifecycle | Protection/authorized access |
|---|---|---|---|
| Session ID | browser cookie; server digest | 12h validity, revoke logout; cleanup Q4 | HttpOnly, Secure, SameSite=Lax, scoped session |
| CSRF token | form/header/session mechanism | protect writes; session lifecycle | no log, server validation |
| password | login DOM/RAM | authenticate temporarily | TLS, no OGK durable plaintext |
| child profile view | DOM/RAM | scoped view | no-store, clear on logout |
| policy edit state | DOM/RAM | edit authorized policy | no default durable drafts |
| report / audit | DOM/RAM | authorized view | no-store; no duplicate durable history |
| pairing code | DOM/RAM | short-lived enrollment | 10 min validity, no history |
| UI filters | RAM | view filtering | minimum non-sensitive state |
| timestamp | protected app log | technical issue time; Q4 TTL | scoped operator |
| component | protected app log | origin; Q4 TTL | scoped operator |
| error_code | protected app log | classify error; Q4 TTL | sanitized |
| HTTP status | protected app log if necessary | technical outcome; Q4 TTL | sanitized |
| random request ID | protected app log if necessary | correlation; Q4 TTL | non-identifying |
| latency | protected app log if necessary | measure service performance; Q4 TTL | no activity content |

No credential/activity in localStorage/sessionStorage/IndexedDB or Service Worker cache; sensitive responses no-store. Revoke Server session, clear view on logout and test Back/tab restore. No guarantees for user-controlled screenshots/prints/OS caches. No reading other websites' cookies/history/storage. No raw request body, Authorization/Cookie, password/token, full DNS qname, ActivityEvent/report/audit in operational logs. AuditEntry remains separate F4 authorized history. Provider-generated metadata review 2D.4. RAM-only excludes deliberate persistence, not an absolute OS guarantee.

Trạng thái lịch sử tại thời điểm duyệt 2D.3 (đã được cập nhật bởi các review sau): II.9 PARTIAL — 2D.1–2D.3 A–J approved; 2D.4 pending at that time. II.9 và toàn bộ Nguyên tắc II chưa được phê duyệt; III–V/Constitution/Spec/Plan chưa ratify toàn bộ. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab có đồng ý. Không implementation, CI, deploy, test hoặc speckit-analyze.

## II-2D.4 — provider transport boundary
Owner duyệt Review 2D.4 A–J với điều chỉnh phạm vi E theo ý kiến nguyên văn. (A) Railway Cloud Lab (FastAPI/Uvicorn, cùng source Local/LAN, dữ liệu giả lập, không public DB); (B) SQLite + SQLAlchemy trên Persistent Volume, bảo vệ DB/WAL/SHM, kiểm tra persistence/redeploy và retention/Hybrid Deletion; (C) biến môi trường cho khóa Server, ưu tiên đánh giá Sealed Variables, không hardcode/ghi log/đưa khóa vào SQLite, Git hoặc build image, kiểm soát quyền runtime/deploy và rotation; (D) Railway Edge kết thúc TLS tại endpoint public, Agent xác minh TLS>=1.2/CA/hostname/expiry/pin trên HTTPS/WSS thực tế, không coi Edge TLS là bằng chứng mã hóa end-to-end tới FastAPI, audit IP từ proxy tin cậy, rotation chờ Plan; (E) điều chỉnh ngoài phạm vi như bên dưới; (F) không Cloud Backup/Restore UI/API/job, người triển khai chịu trách nhiệm bản sao/snapshot và restore gate; (G) DNS Resolver chỉ nhận truy vấn được phép cần phân giải, không đính kèm định danh OGK hoặc dữ liệu dư thừa, không fallback trái phạm vi, chưa chọn resolver/upstream, kiểm tra NT6/SafeSearch/Q3; (H) CA nhận metadata cấp chứng chỉ, dùng tên miền chung không chứa định danh trẻ, CT logs và thời hạn CA là đặc tính hạ tầng, pin rotation chưa chốt; (I) GitHub private, Actions và registry chỉ source/tài liệu/build/fixture giả lập, quyền tối thiểu, không secret hoặc dữ liệu hoạt động thật trong Git/log/cache/artifact, dependency có version/hash phù hợp, không telemetry trái phép; (J) inventory provider và luồng dữ liệu, phân định trách nhiệm, Quality Gate, Q4/Q5 OPEN. Không tự chọn gói/vùng/domain Railway, DNS provider, TTL, khóa/token/pin rotation, cơ chế quota, hoặc thêm dịch vụ ngoài phạm vi.

Điều chỉnh E — Railway Logs và retention của provider: Owner ghi rõ “Không cần quan tâm đến \"E — Railway Logs và retention của provider\"”. Ghi nhận E là OUT OF SCOPE theo ý kiến Owner: không đưa quản trị, giám sát, cấu hình, đo thời hạn lưu, hoặc yêu cầu kiểm thử retention nội bộ Railway Logs thành chức năng hay gate nghiệm thu riêng của OGK; không chọn gói dựa trên retention log, không yêu cầu chứng minh xóa log do provider tự sinh. Chỉ giữ ghi chú minh bạch rằng provider có thể xử lý metadata/log theo chính sách riêng, không tuyên bố không có log hoặc đã xóa vật lý. Điều chỉnh này KHÔNG bãi bỏ II.1–II.8, NT2/F3/F4/F5, 2D.1–2D.3, hoặc nghĩa vụ không phát tán dữ liệu cấm: OGK vẫn sanitize stdout/stderr/build log/error, không ghi raw request/response, credential/key, activity/report/audit vào log vận hành; AuditEntry nghiệp vụ F4 giữ nguyên; giảm dữ liệu nhạy cảm trong URL/header và kiểm soát lookup do Backend tạo. Không triển khai log forwarding bên thứ ba. Các biện pháp kiểm soát dữ liệu do OGK phát sinh thuộc scope sản phẩm, không phải quản lý log của Railway. Case 2D.4-15 và -16 chỉ kiểm tra phần dữ liệu/log/lưu lượng do OGK kiểm soát; case 2D.4-17 loại khỏi nghiệm thu (OUT OF SCOPE, không PASS). Case 2B-08 và các yêu cầu log trước đây được hiểu theo phạm vi OGK kiểm soát, không yêu cầu kiểm chứng TTL hoặc truy xuất log nội bộ Railway. Retention dữ liệu nghiệp vụ 90 ngày và các TTL Q4 khác không đổi.

Cloud Backup vẫn không thuộc MVP. Persistent Volume là lưu trữ chính. Không tự bật backup chứa activity hoặc tạo backup service. Người triển khai chịu trách nhiệm bản sao hạ tầng, quyền, retention/xóa và restore gate; chỉ đưa database phục hồi vào hoạt động khi xác minh generation/cutoff hiện hành từ nguồn tin cậy không rollback cùng snapshot, áp dụng retention và chống hồi sinh; không chứng minh được thì không phục hồi activity cũ. Test bằng stale synthetic fixture, không xây tính năng restore. Không cam kết xóa vật lý tuyệt đối khỏi provider/SSD/bản sao.

Trạng thái lịch sử tại thời điểm duyệt 2D.4 — II.9 PARTIAL: 2D.1–2D.4 đã hoàn tất review từng nhóm và Owner duyệt phạm vi A–J (2D.4 E ngoài phạm vi theo Owner); chờ vòng tổng kết/phê duyệt II.9 riêng. KHÔNG tự phê duyệt toàn bộ II.9, Nguyên tắc II, III–V hoặc Constitution/Spec/Plan. Q1–Q5 OPEN, II.4 vẫn có điều kiện xác nhận giảng viên (PaaS/DNS và phạm vi hạ tầng). Chỉ dữ liệu giả lập trong lab có đồng ý. Chưa xác minh Railway Project/gói/vùng/domain/backup/permissions hoặc DNS provider thực tế; GitHub private đã xác minh, Actions permissions/cache chưa xác minh. Không implementation, CI, deploy, test hoặc speckit-analyze.

Railway Edge termination must be acknowledged; review trusted proxy handling and minimize identifying data in URLs/headers without freezing routes. No new physical payload schema or endpoint approved. No provider-log retention test; app log/error sanitation and F4 audit unchanged.

## II-2D-FINAL-DM — transport minimization
DM01–DM08 APPROVED BY OWNER (2026-12-07), design-level data minimization only. K = necessary semantic information/function at its permitted processing/storage location, not a separate physical column mandate; C = conditional, implement only with demonstrated need and approved design; M = merge/derive where safe, preserve required function, scope, evidence and transaction/retry invariants; X = exclude from default MVP, retain inventory decision history; K/C = composite entry with required core and optional metadata. Classification does not alter existing purposes/access/encryption/retention, approve a new physical field or payload schema, or waive mandatory requirements. 426 inventory rows classified by occurrence (80 Server, 88 Agent, 18 outside SQLite, 61 RAM/IPC/DNS/common protocol, 165 API, 14 browser/log); not unique physical columns. Server K69/C6/M5/X0; Agent K47/C28/M9/X4. Combined 168: K116/C34/M14/X4; 52 conditional/merge/exclusion candidates (30.95% design opportunity, not promised column reduction).

Exclude L01.enrolled_at, L06.allocation_id, L06.allocated_sec and L06.allocation_expires_at from default MVP. Keep rows as X for traceability, not required schema; reintroduction requires documented need and Owner review (allocation only if Q5 later justifies it; no shared-budget reservation required under SC02). Keep Server consent evidence and quota snapshot validity metadata. Keep exact 7 ActivityEvent fields and 9 types. K/C/M cannot expand collection/privilege or silently remove needed auth/revocation, dedup, ACK, time proof, quota, policy, F4 audit or NT6 safety. Preserve explicit child/device ownership, binding across re-enrollment, actual durable commit evidence and per-device deletion ACK. Deriving identity from authenticated credential does not omit scope checks. Derive server status only when actual durable outcome is provable. CSRF still required for applicable browser writes; login CSRF mechanism pending Plan. C for safe_subject/device association cannot remove required context of mistaken-block requests. Child/parent transparency unchanged.

DM06: Shared Report Engine computes required report fields from valid source in RAM when needed; no separate parent/child report histories or heartbeat history. Compute expiry/countdown from ts+90 days; report aggregations still use Q5 semantics, not DNS visit/time. L12 durable ReportCache conditional on justified offline restart need and expiry/generation validation; L09 request cache conditional on offline use, preserve pending requests and actual ACK. PolicyCache current valid policy only; local re-verification must not extend last authenticated sync/offline validity. Outbox references preferred over duplicate JSON only with stable refs, immutable retry content, transactional deletion and crash consistency. Keep current quota separate from activity history as a design concern, Q4/Q5 interaction unresolved. Cached remaining offline behavior unchanged: each device uses at most valid cached balance minus locally used unaccounted time, accept total multi-device offline overrun, no repeated allowance after restart or rollback. Warning/grace still satisfy F1/Q1; not frozen. Current time anchor only, no historical anchors. Keep F4 source IP, actor, time, old/new values; no activity/secret copy in operational logs.

**Historical review snapshot — superseded as to II.9/Principle II approval:** Authoritative classifications for 19 API groups and 61 common entries in PRIVACY.md. M means derive or merge, not remove required report outputs; credential-derived scope where safe, exact ActivityEvent; no additional wire fields approved. II.9 subreviews 2D.1–2D.4, C01–C06 and DM01–DM08 approved separately; FINAL II.9 remains DISCUSSION OPEN / NOT APPROVED. M01–M13 design directions approved at the subsequent M review; detailed Q1–Q5/Plan gates still open. Canonical PRIVACY.md CP01–CP08 completed; PQG01–PQG12 design approved at the subsequent PQG review; actual gate evaluation and overall II.9/Principle II approval remain pending. Q1–Q5 OPEN; no physical schema, JSON/OpenAPI/IPC, TTL, resolver, key/pin rotation or quota algorithm selected. II.4 instructor confirmation conditional; synthetic consented lab only. No Cloud Backup/Restore; 2D.4 E Railway Logs/provider retention OUT OF SCOPE, preserve OGK-generated log sanitation, F4 audit and 90 days from ts. No implementation, test, CI, deployment or official speckit-analyze.

## II-2D-FINAL-M — M01–M13 approved design directions (2026-12-07)

- **M01 — Trạng thái xác thực và Rate Limit tối thiểu**: B — trạng thái anti-abuse tối thiểu bền vững qua restart, không lịch sử từng lần đăng nhập. Ứng viên failed_attempts, lock_until, IP rate-limit key (đánh giá keyed digest thay IP thô), request_count/window_state. Cập nhật nguyên tử, khóa 15 phút sau 5 lần sai; không password thô. IP nguồn AuditEntry F4 giữ nguyên. Pending: Q4/Plan: cấu trúc, threshold/window/reset, retention/cleanup, digest; chưa chốt schema.
- **M02 — Child-view qua Agent, Admin riêng**: B — Windows binding xác thực, IPC phân quyền, Core trung gian; không mặc định tài khoản/mật khẩu riêng cho trẻ. Backend kiểm tra child scope và quyền thao tác, không tin device_id tự khai hoặc coi credential thiết bị là quyền parent; không lộ credential UI. Admin danh tính riêng theo nhiệm vụ, mặc định không đọc/sửa/xóa dữ liệu trẻ; phân biệt đặc quyền OS/hạ tầng, giữ I-01. Pending: Q4/Plan: identity/session/credential Child-view, IPC, cấp/thu hồi Admin và quyền chi tiết.
- **M03 — Enrollment ràng buộc Parent–Child**: B — mã ràng buộc parent xác thực và child sở hữu khi tạo; 8 ký tự, 10 phút, dùng một lần, giao dịch chống dùng đồng thời. Fingerprint tối thiểu; consent actor/target/scope/timestamp cần giữ, notice_version có điều kiện. Không thu CCCD/ảnh giấy tờ/địa chỉ nhà. Mã và consent khác vòng đời; mã hết hạn không mặc nhiên xóa consent. Pending: Q4/Plan: consent retention/withdrawal, biểu diễn chứng cứ, binding/fingerprint.
- **M04 — Quota theo thiết bị, Q5 OPEN**: trạng thái hiện hành theo Device, không lấy ActivityEvent history làm nguồn duy nhất. Offline số dư cục bộ hợp lệ, không regrant. Q1/Q2/Q4/Q5 mở về checkpoint/atomicity, reset/múi giờ, validity, cộng giờ, report và xóa; không freeze schema/TTL/algorithm.
- **M05 — Rotation nghiêm ngặt và phục hồi xác thực**: B — không dùng lại refresh token đã vô hiệu; mất phản hồi rotation ưu tiên xác thực lại có phép phụ huynh. Server digest/device binding/validity/revocation, quan hệ rotation tối thiểu nếu cần; không token thô; Agent DPAPI, access token RAM. Không tự đổi trẻ hoặc hồi sinh dữ liệu. Access 15 phút; kiểm tra hết hạn/thu hồi trên HTTPS/WSS. Pending: Q4/Plan: refresh TTL, replay/window, metadata token cũ, recovery/re-enrollment protocol/lifecycle; không chọn token format.
- **M06 — Outbox dùng tham chiếu ổn định**: B — ưu tiên event_ref kỹ thuật cục bộ bền vững, không sao chép payload, không hash nội dung làm định danh duy nhất cho hai event giống nhau; không dựa mặc định rowid ẩn có thể đổi khi VACUUM. Tái tạo đúng lô retry, không tái sử dụng key với nội dung khác, xóa ref cùng nguồn, crash/ACK nhất quán; ActivityEvent đúng 7 field/9 type, envelope riêng. Pending: Q4/Plan: ref vật lý, ACK toàn lô/từng phần, retry window, immutable batch/deletion race; khóa vật lý bổ sung nếu cần phải đối chiếu giảng viên trước khi chốt; không duyệt cột thứ tám.
- **M07 — Mốc thời gian tin cậy và loại bỏ bảo thủ**: B — authenticated Server time anchor + monotonic reference + boot/validity context, uncertainty nếu cần; không lịch sử anchor. Chỉ chuyển dữ liệu chứng minh nằm hoàn toàn sau cutoff; loại trước/tại cutoff hoặc không chứng minh được (reboot, mất anchor, rollback, vắt cutoff). Không mặc định ts-duration_sec là toàn khoảng vì duration loại idle/lock. Server kiểm tra độc lập scope/generation/cutoff/retention/idempotency; monotonic metadata không bảo đảm chống Agent bị xâm phạm. Pending: Q4/Plan: ngữ nghĩa ts, phân đoạn, tolerance, anchor validity/proof, envelope/lifecycle; không thêm ActivityEvent field/type.
- **M08 — Deletion ACK từng thiết bị**: B — Deletion Receipt theo scope/generation/cutoff và ACK từng thiết bị liên quan, không chỉ online. ACK sau local commit; hoàn tất khi Server và mọi Agent liên quan xác nhận. Revoke/gỡ/offline không tự coi đã xóa; ACK generation cũ không mặc nhiên xác nhận generation mới. Metadata tối thiểu, không activity history/Cloud Backup. Pending: Q4: tập thiết bị, nhiều yêu cầu xóa, ACK recovery, máy mất liên lạc, lifecycle/retention, nested vs relation.
- **M09 — Cấu trúc lồng nhau có kiểu và allowlist**: B cấp contract — typed/allowlisted quota, lịch 7×48, app name/hash/action, domain/subdomain/action, category (6 nhóm, >=200 mục, mặc định 6–11 tuổi), SafeSearch, NT6, consent, audit, deletion ACK. Không arbitrary JSON/trường cấm. Audit chỉ phần thay đổi nếu đủ actor/time/IP/old/new F4; policy hiện hành vẫn giải thích ai đặt luật khi audit hết hạn, không kéo dài toàn bộ audit vì mục đích đó. Giữ integrity/version/scope. Pending: Q4/Q5/Plan: nested types/optionalities, canonical serialization/storage, key/version, nguồn gốc luật, TTL; không chọn JSON column hay bảng.
- **M10 — ChildRequest có cấu trúc**: B — extra-time và mistaken-block, trạng thái và phản hồi trẻ xem được; request_kind/status/response cần thiết, safe_subject theo loại báo chặn nhầm, reason_code có cấu trúc, requested_minutes/approved_minutes theo chức năng, client_request_id nếu retry offline. Không mặc định free text/attachments/full URL; phản hồi đủ rõ, không tự cấp giờ/chấp thuận. Không tự mở rộng thu thập subdomain. Pending: Q3/Q4/Q5/Plan: normalized subject, vocabulary, số phút, grant idempotency, offline cache/retry, retention; schema/route chưa chốt.
- **M11 — Tính expiry và countdown từ ts**: B — expiry từ ts hợp lệ + 90 ngày đã duyệt II.7; countdown lúc xem, parity hai vai trò; không expires_at thứ tám, upload không gia hạn. Lọc khỏi report/sync khi hết hạn dù cleanup chưa chạy; xóa tự động Server/Agent, offline/startup. earliest_source_expiry có điều kiện nếu cache cần; generation/cutoff giữ nguyên. Pending: Q4/Q5/Plan: ts/clock, cadence cleanup và metadata khác, múi giờ hiển thị; không TTL mới.
- **M12 — API quản lý trẻ, thiết bị tối thiểu**: B — parent list/tạo/chỉnh hồ sơ tối thiểu đúng sở hữu; list thiết bị, tạo mã ghép, xem trạng thái, revoke, xóa activity đúng scope. Child-view chỉ view được phép; không thêm quyền Admin. Không generic CRUD ActivityEvent/Credential/AuditEntry/DeletionState. Phân biệt xóa activity, revoke device, xóa hồ sơ; revoke offline không bảo đảm xóa local. Chưa triển khai xóa hẳn hồ sơ trước Q4. Pending: Q2/Q4/Plan: lifecycle hồ sơ/thiết bị, revoke/ACK/offline, quyền chi tiết/endpoint/payload/TTL; không đặt API vật lý.
- **M13 — Encrypted Value và Migration Metadata**: B ưu tiên đánh giá — packed encrypted value theo trường, nonce/ciphertext/tag/format-version, key reference nếu cần; chưa chọn encoding/cột. AES-256-GCM nonce không lặp cùng khóa, đánh giá AAD gắn scope/field chống tráo ciphertext. Server key env, Agent DPAPI+ACL độc lập, không hardcode/plaintext fallback. Một nguồn schema/migration version mỗi DB; migration không plaintext, thêm field chưa duyệt, phá ref hay hồi sinh. Pending: Q4/Plan: AAD/encoding/key reference/rotation, migration framework/metadata/schema; ưu tiên đánh giá, không chốt cơ chế.

**Historical review snapshot — superseded as to II.9/Principle II approval:** No route name, API/IPC JSON schema or physical field frozen. Existing 19-group candidate payload inventory retained. M01–M13 APPROVED BY OWNER at design-direction level only; detailed resolution remains gated by Q1–Q5/Plan. II.9 remains DISCUSSION OPEN / NOT APPROVED, whole Principle II not ratified; Canonical PRIVACY.md CP01–CP08 completed; PQG01–PQG12 design approved at the subsequent PQG review; actual gate evaluation and overall II.9/Principle II approval remain pending. All Q1–Q5 rows unchanged. No physical schema, payload/endpoint freeze, quota algorithm, new retention, DNS provider, rotation format, IPC mechanism or migration framework selected. C01–C06 and DM01–DM08 unchanged, four X excluded from default MVP. Preserve 7 ActivityEvent fields/9 types, II.7 90 days from ts, II.8 Hybrid, historical shared quota/offline exception (superseded by SC02), NT6/I-01, least privilege and synthetic consented lab. II.4 instructor confirmation pending; no Cloud Backup/Restore; Railway provider Logs/retention OUT OF SCOPE, preserve OGK-owned log sanitation and F4 audit. No implementation, runtime test, CI/deploy or official speckit-analyze.

## II-2D-FINAL-CP — Canonical PRIVACY.md approval (2026-12-07)
**Historical review snapshot — superseded as to II.9/Principle II approval:** [Canonical PRIVACY.md](../../../PRIVACY.md) is the authoritative inventory only. This document retains its own authority; Inventory ID is not a physical field. See sections 7–10 for protection/lifecycle/candidates/gates/traceability. CP01–CP08 APPROVED BY OWNER — document organization and preservation only. 2D.1–2D.4 (E excluded), C01–C06, DM01–DM08, M01–M13 design directions remain approved separately. FINAL II.9 DISCUSSION OPEN / NOT APPROVED; Principle II and III–V not fully ratified. Q1–Q5 OPEN; no physical schema, wire schema/endpoint, new TTL, DNS provider, pin/key/token mechanism or quota algorithm selected. II.4 conditional on instructor confirmation; synthetic consented lab only. No Cloud Backup/Restore; Railway Logs/provider retention OUT OF SCOPE, OGK-owned log sanitation and F4 audit unchanged. No implementation, runtime tests, CI/deploy or official speckit-analyze.

## II-2D-FINAL-PQG — Privacy Quality Gate design approval (2026-12-07)

**Historical review snapshot — superseded as to II.9/Principle II approval:** PQG01–PQG12 APPROVED BY OWNER — quality gate design only; NOT a PASS of G1/G2/G3, AC-030, T076/T083 or any product test. 2D.1–2D.4 (E excluded), C01–C06, DM01–DM08, M01–M13 directions and CP01–CP08 remain approved separately. FINAL II.9 DISCUSSION OPEN / NOT APPROVED; whole Principle II and III–V not ratified. Q1–Q5 OPEN; no physical schema, wire schema/endpoint, new TTL, DNS provider, pin/key/token mechanism, migration framework or quota algorithm selected. II.4 conditional on instructor confirmation; synthetic consented lab only. No Cloud Backup/Restore; Railway Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit unchanged. No implementation, runtime test, CI/deploy, release or official speckit-analyze authorized or performed in this review.

[Canonical PRIVACY.md — section 10](../../../PRIVACY.md#10-quality-gate-and-traceability) governs inventory checks; DG04–DG06, IG04–IG06/IG11–IG12 cover nested data, actual requests/responses, IPC/WSS, auth/scope, TLS, browser/cache, DNS/egress and provider boundaries. No new endpoint/payload/protocol selected; existing 19 candidate groups unchanged. G3 evidence must cover actual bindings/flows after dependent gates.

## III-3A–3D — Owner approval of III.1–III.13 (2026-12-07)

**Historical approval snapshot:** III.1–III.13 individual approvals preserved; whole III subsequently ratified at III-FINAL-RATIFICATION. All technical dependencies remain open.

III.1–III.13 (Review 3A–3D) APPROVED BY OWNER — principle and design directions only; whole Principle III NOT RATIFIED, pending separate Final Ratification; IV–V and whole Constitution NOT RATIFIED.

III.2/III.3/III.9/III.10 directions: existing enrollment scope and one-use code, revocation/consent lifecycle, authenticated local IPC by identity/session/operation, fixed lock/unlock/add15 and versioned policy only, NT6 overrides; no arbitrary remote administration. No new route, request field, wire schema or IPC selection. A successful server request is not proof of agent application; no false ACK for offline revoke/deletion. See Q1/Q2/Q4/Q5 and Plan.

I–II prior approvals preserved; II.4 conditional on instructor confirmation; Q1–Q5 OPEN; no Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, IPC mechanism, DNS provider, lock implementation or quota algorithm selected. No activation, runtime PASS, implementation, CI/deploy/release or official speckit-analyze authorized. All safety and privacy gates remain applicable; dependent scope BLOCKED until resolved.

## III-FINAL-RATIFICATION — Principle III (2026-12-07)

PRINCIPLE III (III.1–III.13 and Review 3A–3D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; III-FINAL-RATIFICATION); IV–V and whole Constitution NOT RATIFIED.

Whole III ratified without new route/field/protocol/IPC choice. Existing allowlisted commands, scope, replay and actual application ACK semantics remain; S07/S08 and Q1–Q5 open.

I–II approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope, R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC implementation, DNS provider, mechanism or quota algorithm freeze. Safety Gate and Privacy Quality Gate both mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083, 111 applicable 2D cases and 13 III mapping rows NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No activation, implementation, official speckit-analyze, runtime PASS, CI/deploy/release authorized. IV–V, whole Constitution, Specification and Plan not approved as a whole.

## IV-4A–4D — Owner approval of IV.1–IV.16 (2026-12-07)

**Historical approval snapshot:** individual IV approvals preserved; whole IV subsequently ratified by IV-FINAL-RATIFICATION. The QA01 mapping correction, QA02 formatting and QA08 status annotation supersede only the erroneous document details; all original requirements and execution statuses remain.

IV.1–IV.16 (Review 4A–4D) APPROVED BY OWNER — principle and design directions only; whole Principle IV NOT RATIFIED, pending separate Final Ratification; V and whole Constitution NOT RATIFIED.

Contract tests before implementation, validate authorized scope, typed allowlists, replay, integrity, TLS, negative cases and actual boundary observations. No route, field, wire schema, IPC selection or test execution approved.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope; R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, lock/IPC mechanism, DNS provider, quota algorithm, new tool or framework selection. Safety Gate and PQG both mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned review mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole IV, V, Constitution, Specification and Plan not approved as a whole.

## IV-FINAL-RATIFICATION — Principle IV (2026-12-07)

PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); V and whole Constitution NOT RATIFIED.

No contract, route, operation or wire schema changed; future test/evidence requirements follow IV and existing gates.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12 and QA03–QA07 remain unresolved for affected scope; R11 prior status alignment preserved. QA01/QA02/QA08 document corrections only, not acceptance or blocker closure for runtime. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, DNS provider, quota algorithm, new tool/framework or KPI measurement protocol selected. Safety Gate and PQG mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. V, whole Constitution, Specification and Plan not approved as a whole.

## V-5A–5D — Owner approval of V.1–V.16 (2026-12-07)

**Historical approval snapshot:** individual clause approvals preserved; whole V subsequently ratified at V-FINAL-RATIFICATION. V.8/V.16 source constraints unchanged. Later V mapping additions are design follow-ups, not execution results.

V.1–V.16 (Review 5A–5D) APPROVED BY OWNER — principle and design directions only; whole Principle V NOT RATIFIED, pending separate Final Ratification; whole Constitution NOT RATIFIED.

V.9 contract-first actor/scope/input/output/errors/tests; explicit boundaries, no bypass. Existing 18 route/operation rows unchanged and draft; M12 and Q4/Q5 need details. No new endpoint/payload/protocol or IPC mechanism.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, lint tool or measurement protocol selected. Safety Gate and PQG mandatory; architecture review integrates with existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole V, Constitution, Specification and Plan not approved as a whole.

## V-FINAL-RATIFICATION — Principle V (2026-12-07)

PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); whole Constitution NOT RATIFIED, pending separate Full Constitution Final Ratification.

Retain all 18 draft operation rows verbatim. Final review follow-up: `PUT /policy/{device_id}` needs clear Child-wide vs Device scope, revision/fanout, authorization and no independent quota per device, at A03/A04/Q4/Q5; Child-view/M12 and secure IPC details pending. No route, payload or wire contract frozen.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing gates, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole Constitution, Specification and Plan remain NOT RATIFIED/NOT APPROVED.

## FULL-CONSTITUTION-FINAL-RATIFICATION — Whole Constitution (2026-12-07)

FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25).

Approved baseline: `9707cdc549b1a8576e7abd81fdd73edded5e0fa6` (Constitution v0.1.24). Version v0.1.25 records the Owner approval and document status alignment only; no principle or technical requirement is changed. Preserve I-01, II.1–II.10 (II.4 conditional), II.9.1–II.9.10, III.1–III.13, IV.1–IV.16, V.1–V.16 and their prior approvals. Mandatory V.8/V.16 source <=500 lines/file, <=40 lines/function or method, small clear functions and small reusable UI components; A09/Plan counting and verification tooling still OPEN.

II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

## II-4-INSTRUCTOR-CONFIRMATION (2026-12-07)

II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).

Baseline: `611e3cbab5a91605b725049854978d07037c28a6` (v0.1.25). v0.1.26 records satisfaction of the instructor-confirmation condition only. Railway PaaS/Persistent Volume may replace VPS Lab; external DNS Resolver may receive only permitted minimal DNS queries after local filtering, without attached child/device IDs, credentials or activity history. Existing synthetic consented lab scope, third-party data prohibition outside the approved boundary, encryption, retention and egress restrictions remain. No direct instructor correspondence was supplied; provenance is Owner attestation. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory.

## Device key provisioning và Core installer candidate

Liên quan T009/T020, T010/T021, T015/T026, T016/T027, T086/T087; Q4-D/E/I, FR/AC-008, 009, 039, 040. Endpoint opt-in `GET /device/policy-key` chỉ HTTPS trong Lab LAN được cấu hình rõ. Không nhận body, query, cookie, origin hay ID đích. Bearer token xác thực device active, credential chưa hết hạn/thu hồi và consent hiện hành trong giao dịch. Đáp ứng 200 no-store với chính xác device_id, child_id, policy_key (64 hex thường, khác zero); 401 nếu không có quyền, 400 nếu sai hình thức, 403 nếu không HTTPS, 503 nếu không có khóa. Khi tắt mode endpoint không tồn tại. Server chỉ dẫn xuất và trả khóa riêng, không gửi khóa gốc. Core xác thực lại scope và token, commit khóa trong vault bảo vệ bằng DPAPI/ACL trước claim L01. Khi có khóa đã commit, không lấy lại qua mạng lúc mở kho. Claimed thiếu khóa, scope khác, response không hợp lệ hoặc ghi không chắc chắn dừng; không tạo runtime mới, không đổi khóa, không gửi bí mật tới IPC. Khóa không chứng minh quyền quản lý, các điều kiện trust/expiry/NT6 hiện có vẫn áp dụng.

Gói Core/UI xác minh receipt nguồn và SHA độc lập trước staging; Python 3.13 x64 đầy đủ, riêng và do admin kiểm soát (không dùng venv/UI user). Offline hash-locked wheels, không ghi đè code, receipt chỉ khi stage hoàn chỉnh. Core SCM chỉ dùng cấu hình được bảo vệ và điểm vào cố định, tên Lab riêng, manual start, LocalSystem, Windows Client. First-start marker bảo vệ quyền tạo vault, lần sau bắt buộc có vault gốc, cho phép pending key sau ghép và trước claim L01. Marker không chứa ID, khóa hoặc lịch sử. Service registration rollback chỉ handle mới tạo; remove đúng record, disable để tránh pending restart, stop xác nhận rồi delete, không xóa dữ liệu. UI mở bằng Standard User theo tên được cấp. Windows Server runner chỉ thử SCM với host fixture loopback; Client, LAN, cleanup và key rotation cần nghiệm thu riêng.
