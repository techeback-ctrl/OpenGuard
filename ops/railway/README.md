# Railway Cloud Lab — chuẩn bị ngoại tuyến

Chưa triển khai. Giữ chế độ LAN hiện có. Chỉ dùng tài khoản và sự kiện giả lập. Không đưa dữ liệu trẻ thật lên dịch vụ. Chưa đủ điều kiện phát hành.

## Phần đã chuẩn bị

- Build từ gốc kho với Dockerfile tại ops/railway/Dockerfile, Linux amd64, Python 3.13. Chỉ định tệp này khi được phép triển khai. Kiểm tra digest ảnh nền, phiên bản Python và phụ thuộc trước khi dùng. Một instance, một worker. Không bật deploy tự động.
- Server đọc PORT nội bộ từ 1024 đến 65535. OGK_CLOUD_HOST là tên DNS chữ thường, không kèm giao thức, đường dẫn hay cổng. Chỉ đưa HTTPS/WSS 443 ra ngoài.
- OGK_EDGE_CIDRS là danh sách CIDR của proxy trực tiếp đã xác minh, phân tách bằng dấu phẩy. Không cho phép toàn mạng. Phải chứng minh mạng này chỉ chứa proxy tin cậy và proxy ghi đè X-Real-IP cùng X-Forwarded-Proto. Nếu chưa xác định được, giữ dịch vụ đóng. Không tin X-Forwarded-For. Kiểm tra Host, Origin, nâng cấp WSS, IP nguồn và log trên hạ tầng thật trước khi mở cho người thử.
- Cấp volume riêng hỗ trợ khóa SQLite và WAL qua RAILWAY_VOLUME_MOUNT_PATH. Mount phải ghi được bởi UID 10001. Dữ liệu ở ogk/family.db dưới mount. Không dùng thư mục tạm. Xác minh quyền, chính sách lưu log và snapshot trước khi chạy.
- Cấp độc lập bảy biến OGK_<NAME>_KEY bằng kho bí mật, mỗi biến 32 byte ngẫu nhiên dạng 64 ký tự hex. NAME gồm ENROLLMENT, CONSENT, PARENT_AUTH, POLICY_STORAGE, POLICY_SIGNING, COMMAND_STORAGE, EVENT_STORAGE. Không thay các khóa của DB đã có hoặc ghi vào repo.

## Khi có quyền triển khai riêng

Trên đúng volume đã gắn, chạy một lần python -m server.cloud init trước khi phục vụ, sau đó python -m server.cloud check. Không dùng bước build để tạo DB. Tạo tài khoản tổng hợp trong terminal bảo vệ bằng python -m tools.provision_parent --db <đường-dẫn-đầy-đủ>. Chạy python -m server.cloud serve. Kiểm tra GET /health qua tên miền đã cấu hình, không hạ kiểm tra Host cho probe. Thử khởi động lại với cùng volume và cùng khóa. Nếu startup thất bại thì dừng, giữ nguyên volume và không tự tạo lại DB.

Core Windows dùng cấu trúc core.json của Lab với version 2, host trùng OGK_CLOUD_HOST, port 443. Phiên bản 1 chỉ dành cho IPv4 LAN riêng. Quản trị viên kiểm chứng và cung cấp ca.pem, server.pem (leaf cùng intermediate theo thứ tự), SHA-256 leaf DER và tùy chọn server-next.pem cùng pin thứ hai. Cả hai chuỗi phải còn hạn và cùng gốc tin cậy. Kho thông tin đăng nhập ràng buộc với host, port và cả tập pin. Không sửa tập pin tại chỗ hoặc tái dùng vault LAN. Cần xác minh khả năng lấy chứng chỉ kế tiếp, quy trình đổi tập pin và khôi phục trước khi sử dụng Internet dài hạn.

## Bằng chứng cần bổ sung

Chạy C01–C14 theo [bản Final](../../docs/final/README.md). Kiểm thử proxy và volume hiện mô phỏng, phần TLS và WSS chạy thật trên loopback. Đo thời gian LOCK, UNLOCK và ADD15 trên Windows 11, kiểm tra quyền sở hữu, ngoại lệ NT6, mất kết nối, khôi phục và xóa dữ liệu. Không coi ACK giả lập là tác động hệ điều hành.

Tham khảo [Railway networking](https://docs.railway.com/networking/public-networking/specs-and-limits) và [Volumes](https://docs.railway.com/volumes).
