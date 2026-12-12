# Final product acceptance — T086/T087

Owner direction: consolidate client-only checks at final product acceptance while continuing independent implementation. This is not a release approval.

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

Đã [chạy trước tình huống hết giờ và khôi phục](safe-lock-app-lab/README.md#hết-hạn-mức-và-khôi-phục-sau-khi-duyệt-thêm-giờ) bằng đồng hồ mô phỏng và kết nối loopback. Bài kiểm tra phân biệt UNLOCK với duyệt thêm giờ và kiểm tra luật chặn miền còn hiệu lực sau khi khôi phục. Đây là lần chạy sau video web. Trên VM được phép, dùng [trình cài giao diện r7](windows-agent-package/README.md#bản-r7-kiểm-tra-tệp-trước-khi-cài-và-gỡ) và Core cùng phiên bản. Gói này chưa cài đặt Core. [Kiểm thử Core với cấu hình LAN](windows-agent-integration/README.md#kết-nối-core-với-server-lan) chỉ thay địa chỉ trong bộ thử và cấp khóa trong RAM. Chưa có tích hợp LAN trong Service cài trên Windows.

Mốc đối chiếu [19899db](https://github.com/techeback-ctrl/OpenGuard/commit/19899db436e8704865558cf16673744a8773107c). Bốn giai đoạn bàn giao của Owner gom các task hiện có. Giữ nguyên lộ trình P0–P8 trong hồ sơ thiết kế. Tất cả các dòng sau còn **NOT RUN trên Windows Client**.

| Tình huống | Cách nghiệm thu trong lab được phép | Bằng chứng cần giữ |
|---|---|---|
| P1 · Quản lý từ máy khác | Sau khi xác nhận [địa chỉ và chứng chỉ Server](server-runtime/README.md#cấu-hình-server-cho-lab-lan-cô-lập) trong lab được phép, từ DB trống, dùng tài khoản phụ huynh đăng nhập trên máy thứ hai, tạo hai hồ sơ và chọn đúng hồ sơ để ghép thiết bị Windows. Kiểm tra mã chỉ dùng một lần, thử truy cập chéo, xuất bản phiên bản chính sách mới. | Bản dựng, cấu hình TLS đã khử bí mật, vai trò từng máy, phiên bản xuất bản và phiên bản thực sự được áp dụng trong 60 giây. [Luồng khởi tạo đã chạy cục bộ](family-onboarding/README.md). |
| P2 · Hết giờ | Trong lịch cho phép, dùng quota 180 giây và 60 giây lưu công việc. Kiểm tra ứng dụng thông thường đã mở và mở mới, kết nối đã có và kết nối mới. Kiểm tra riêng NT6 bằng đích giả lập, Status UI, Dashboard và đường điều khiển. | Mốc monotonic, thông báo, tác động quan sát được, phiên Standard User, kiểm chứng tài khoản ngoài phạm vi và từng trường hợp mạng bên dưới. Dừng nếu không bảo đảm NT6. |
| P2 · Khôi phục từ xa | Khi hết quota, thử UNLOCK và xác nhận vẫn bị giới hạn. Duyệt xin thêm giờ hoặc ADD15 đúng thiết bị trong lịch cho phép. Nếu có khóa thủ công, gỡ riêng bằng UNLOCK. Thử lại ứng dụng và Internet. | ACK, thời gian từ lệnh đến tác động thực dưới 5 giây khi online, quota tăng đúng một lần, bằng chứng đường điều khiển liên tục và cấu hình được khôi phục. |
| P4 · Đối chiếu lịch sử | So sánh hai giao diện với cùng thiết bị, ngày/tuần UTC+7. Đối chiếu thời lượng ứng dụng, số truy vấn miền, lần chặn, yêu cầu và nhật ký. Thử mất mạng, kết nối lại, thu hồi và xóa. | Tách dữ liệu đã đồng bộ và đang chờ. Kiểm tra không ghi trùng, không hồi sinh sau xóa, không suy diễn thời gian web từ DNS. |

P3 là điều kiện chạy lại cả bốn tình huống trên bản cài. Trên từng Windows 10 và 11 x64, ghi phiên bản OS, snapshot, SHA-256 bộ cài, trạng thái trước cài, sau khởi động lại, sau dừng và sau gỡ. So sánh DNS, firewall, chính sách trình duyệt, dịch vụ, tiến trình và quyền truy cập trước/sau, bao gồm thay đổi hợp lệ của quản trị viên. Không quay mã ghép nối, bí mật hay dữ liệu thật. Giữ kết quả có sai lệch trong [sổ bằng chứng](README.md).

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
