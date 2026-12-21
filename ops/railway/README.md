# Railway Cloud Lab

Chỉ dùng tài khoản và sự kiện giả lập. Nghiệm thu Windows qua Internet và các mục C01–C14 vẫn đang mở.

## Tên miền web ngày 21/12/2026

- Dịch vụ `openguard-server` trong môi trường `openguard-lab` nhận [openguardkids.eback.vn](https://openguardkids.eback.vn/) trên cùng cổng nội bộ 8080 với [tên miền Railway](https://openguard-server-openguard-lab.up.railway.app/). Đường dẫn `/` chuyển đến `/ui/parent`. Nếu thiếu phiên hợp lệ, Dashboard chuyển đến `/ui/login`.
- Giữ `OGK_CLOUD_HOST=openguard-server-openguard-lab.up.railway.app` cho thiết bị đã ghép và đặt `OGK_CLOUD_ALIAS=openguardkids.eback.vn`. Biến thứ hai là tùy chọn, chỉ nhận một tên DNS chính xác. Khi có `Origin` dạng HTTPS, tên miền phải trùng với `Host` của chính yêu cầu đó. Cookie đăng nhập chỉ áp dụng cho từng tên miền. Không đổi địa chỉ hay chứng chỉ đã ghim của Agent.
- Cloudflare dùng CNAME `openguardkids` trỏ đến `j50r8ulu.up.railway.app` ở chế độ DNS only và TXT `_railway-verify.openguardkids` theo giá trị Railway cấp. Nếu tạo lại tên miền, đối chiếu lại cả hai giá trị trên Railway. Kiểm tra chứng chỉ, `/health` và đăng nhập trên cả hai địa chỉ. Nếu cần ngừng dùng tên miền phụ, gỡ biến phụ và triển khai lại trước khi gỡ các bản ghi tương ứng và liên kết tên miền trên Railway.

## Bản triển khai ngày 20/12/2026

Ngày 20/12, Railway chạy Server từ commit `9b75a073b28f5ce843a2d0216850ef43a36987e0` trong `backcommission / openguard-lab / openguard-server`. [Bản triển khai ngày 20/12](https://railway.com/project/2d9d3cb6-d02a-4fab-9bb6-5dfee8f41a6a/service/50cabfe9-0542-459a-a41f-1d13fdba9a7b?id=ecfc5de6-da6c-4c3a-9ac8-7b8256ac204d)

- Tên miền Railway cung cấp HTTPS trên cổng 443. `/health` trả `200` với TLS 1.2 và 1.3. Tài khoản phụ huynh tổng hợp đã đăng nhập được. Kết nối WebSocket thiếu token trả `403`. [Đăng nhập](https://openguard-server-openguard-lab.up.railway.app/ui/login) · [Kiểm tra sức khỏe](https://openguard-server-openguard-lab.up.railway.app/health)
- Một volume tại `/data` chứa `ogk/family.db`, owner `10001:10001` và mode `0600`. Sau khi tắt khởi tạo một lần, Railway đã triển khai lại cùng image và Server mở lại cơ sở dữ liệu trên volume. Image có digest `sha256:5551df342ae9909c9e04d2d2bfc7c28da7182bd7c76d49190e62aafc7ef6c659`.
- Railway kết thúc TLS ở biên và chuyển tiếp yêu cầu tới Nginx cổng 8080. Nginx và Uvicorn cùng chạy dưới UID 10001 trong một container. Uvicorn chỉ lắng nghe ở loopback và giới hạn proxy tin cậy ở `127.0.0.1/32`. Cấu hình này dựa vào environment cô lập chỉ chứa một service và chỉ dùng HTTPS ingress. [Cách Railway cô lập mạng](https://docs.railway.com/networking/private-networking/how-it-works) · [Header của public ingress](https://docs.railway.com/networking/public-networking/specs-and-limits)
- Build Linux amd64 cài từ các lock bắt buộc mã băm. Đợt kiểm tra đối chiếu 23 mã băm wheel của 22 gói trên PyPI. OSV trả về 0 advisory cho tập phiên bản này vào ngày triển khai.

## Cấu hình khi tạo Cloud Lab mới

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
