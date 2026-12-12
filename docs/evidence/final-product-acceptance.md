# Final product acceptance — T086/T087

Owner direction: consolidate client-only checks at final product acceptance while continuing independent implementation. This is not a release approval.

## Bốn tình huống cần quay trên bản cài thực

Mốc đối chiếu [19899db](https://github.com/techeback-ctrl/OpenGuard/commit/19899db436e8704865558cf16673744a8773107c). Bốn giai đoạn bàn giao của Owner gom các task hiện có. Giữ nguyên lộ trình P0–P8 trong hồ sơ thiết kế. Tất cả các dòng sau còn **NOT RUN trên Windows Client**.

| Tình huống | Cách nghiệm thu trong lab được phép | Bằng chứng cần giữ |
|---|---|---|
| P1 · Quản lý từ máy khác | Từ DB trống, dùng tài khoản phụ huynh đăng nhập trên máy thứ hai, tạo hai hồ sơ và chọn đúng hồ sơ để ghép thiết bị Windows. Kiểm tra mã chỉ dùng một lần, thử truy cập chéo, xuất bản phiên bản chính sách mới. | Bản dựng, cấu hình TLS đã khử bí mật, vai trò từng máy, phiên bản xuất bản và phiên bản thực sự được áp dụng trong 60 giây. [Luồng khởi tạo đã chạy cục bộ](family-onboarding/README.md). |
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
