# Mất mạng khi làm mới phiên Agent

Ngày 13-12-2026 giờ Việt Nam, nhánh `codex/ogk-handover-19899db` từ [7b40cd0](https://github.com/techeback-ctrl/OpenGuard/commit/7b40cd0d23b03842360fc9735861a35a5d6bb727). Q2, Q4 và Q5, T031/T037, T057/T065, T058/T066, FR/AC-012, 013 và 014. macOS 26.6 arm64 25G72, Python 3.14.5, SQLite 3.54.1, pytest 9.2.0. Không thay đổi mạng của máy.

Trước đây Agent xóa mốc chính sách đã xác thực khi đến lần làm mới access token sau 780 giây mà Server không liên lạc được. Một phản hồi heartbeat đến muộn sau khi bị từ chối phiên cũng có thể tạo lại mốc. [Bộ quản lý phiên](../../../agent/sync/credentials.py) nay phân biệt lỗi mạng nhận diện được của phiên đã xác thực với lỗi kho khóa, chứng chỉ, dữ liệu trả về hoặc từ chối của Server. Chỉ [bộ đếm đúng thiết bị và trẻ](../../../agent/time/managed_quota.py) được dùng tiếp mốc cũ. Không giữ token để gọi lại. [Giá trị đối chiếu trong RAM](../../../PRIVACY.md#runtime-supplement--agent-product-pairing-and-credential-storage-2026-12-12-lab-candidate) chỉ dùng để xử lý từ chối đến muộn.

## Dữ liệu và kết quả

[19 ca mới](../../../tests/unit/test_quota_refresh_outage.py) dùng đồng hồ, tín hiệu phiên hiển thị, kho cấp token và đường truyền giả lập. Dùng mã thực cho chữ ký, kiểm tra policy, phân quyền theo phạm vi, đếm quota và giao dịch SQLite. Thời gian cấp phiên bắt đầu ở giây 0, lần xác thực chính sách ở giây 5 trong bài ranh giới. Giả lập mất mạng ở giây 780, 781, 790 và 900. Chỉ có ba lần thử làm mới, không dùng lại access token. Còn hiệu lực ở 72 giờ trừ một microgiây từ mốc chính sách. Đúng 72 giờ, ngừng thu thập và hạn chế, DNS về safe_stop, số dư không thay đổi thêm. Khi kết nối hợp lệ trở lại, heartbeat mới xác nhận mốc mới và giữ số giây đã dùng.

Dùng `python -B -m pytest -p no:cacheprovider -q` với `--tb=short --show-capture=no`. Nhóm liên quan gồm `tests/unit/test_quota_refresh_outage.py tests/unit/test_managed_quota.py tests/unit/test_native_quota.py tests/unit/test_quota_engine.py tests/integration/test_agent_credentials.py tests/integration/test_managed_commands.py tests/integration/test_server_runtime.py tests/contract/test_agent_inventory.py`.

| Bước | Kết quả |
|---|---|
| RED · tệp mới | 5 lỗi và 8 đạt trong 0,34 giây. Mất mốc khi refresh gián đoạn và không hủy được heartbeat đang chờ khi mất quyền. |
| GREEN · nhóm liên quan | 89 đạt trong 17,24 giây, gồm HTTPS/WSS loopback và refresh thật trong các bài tích hợp hiện có. |
| RED bổ sung · tệp mới | 4 lỗi và 15 đạt trong 1,32 giây. Lỗi thiếu tệp, quyền đọc hoặc lỗi I/O không rõ nguyên nhân bị xem như mất mạng. Ngắt kết nối HTTP giữa chừng lại làm mất mốc. |
| GREEN · nhóm liên quan | 95 đạt trong 16,90 giây. Kiểm tra riêng TLS, vault, scope, khởi động lại, đồng hồ lùi, từ chối đến trễ và thu hồi quyền. |
| Hồi quy · `-ra` | 645 đạt, 0 lỗi và 28 bỏ qua trong 190,61 giây. 26 ca cần Windows và 2 ca cần trình duyệt Linux cô lập. |
| Đóng gói | [Cài wheel ngoại tuyến](../wheel-install/README.md) khớp 171 tệp. SHA-256 `be9e733635bfe4dd01109520b58b816c2fa97ad900f3a155e24693207bd31ee9`. Hai cảnh báo bỏ qua bytecode do -B. |
| Tĩnh | `git diff --check` đạt. Ba tệp Python, tối đa 214 dòng/tệp và 25 dòng/hàm theo AST. SHA-256 danh sách `shasum -a 256` theo đường dẫn là `2cd52f7b1d37635a5f3ad996451a545b960c55550ff172f6676bbe73515bdd4e`. |

**PARTIAL.** Chưa có kiểm thử thực tế 72 giờ, mất Internet trên Windows 10/11, phục hồi mốc qua reboot, truy cập NT6, thông báo trên máy thật hoặc review độc lập. Không đóng task, chạy CI hay triển khai.
