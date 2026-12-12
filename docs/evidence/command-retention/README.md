# Biên nhận lệnh và kết nối lại WSS

## Giới hạn lưu lệnh trên Server

Ngày 12-12-2026 UTC, từ [f7dd24a](https://github.com/techeback-ctrl/OpenGuard/commit/f7dd24a9a038bb1f8d14b1e3c4fb59928c1da747), nhánh `codex/ogk-handover-19899db`. T056/T064, T075/T082 và T076/T083 · FR/AC-011, 029, 030 · [danh mục Q4-G](../../../PRIVACY.md#đối-chiếu-lệnh-và-ack-trên-server). macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. Tài khoản tổng hợp, cơ sở dữ liệu tạm, đồng hồ điều khiển được, hai thiết bị và vòng đời ASGI cục bộ.

Trước bản sửa, Server xóa nhật ký F4 nhưng còn giữ lệnh, lần giao và ACK đã mã hóa. Trước lần dọn kế tiếp, dữ liệu quá hạn vẫn đọc được. [Truy vấn có kiểm tra chủ sở hữu](../../../server/audit_store.py) nay chỉ trả lệnh trong khoảng `now − 90 ngày < issued_at ≤ now` trước khi giải mã. [Quy trình dọn](../../../server/retention.py) xóa lần giao, audit liên quan và lệnh trong cùng giao dịch, kể cả lệnh từ máy đã bị thu hồi hoặc thiếu nhật ký từ bản cũ. Thời hạn lệnh vẫn tối đa 5 phút. ACK đến trễ chỉ được đối chiếu trong khoảng lưu nếu xác minh được lần giao và thời điểm áp dụng hợp lệ.

Khi bật sự kiện, [Events](../../../server/events.py) dọn lệnh trong đợt dọn hiện có. [Cấu hình chỉ bật lệnh](../../../server/app.py) dùng cùng bộ lập lịch với [Commands.cleanup](../../../server/commands.py), không đụng tới bảng chưa có trong cấu hình đó. Từng cấu hình chỉ chạy một bộ dọn lúc khởi động và định kỳ, mặc định mỗi 60 giây. Thời gian bất thường có thể khiến bộ dọn hoãn thực hiện. Ranh giới đọc không phụ thuộc lúc chạy đợt dọn.

| Bước với `python -B -m pytest -p no:cacheprovider -q` | Kết quả |
|---|---|
| RED · [test_server_command_retention.py](../../../tests/integration/test_server_command_retention.py) | 12 lỗi trong 0,86 giây. Còn hàng quá hạn, gọi giải mã sau hạn, ACK vẫn trả 200, không chạm tới lỗi xóa có chủ đích và không dọn khi khởi động. |
| GREEN · cùng tệp | 12 đạt trong 1,97 giây. Kiểm tra trước mốc, đúng mốc và sau mốc một microgiây với bốn trạng thái. Dọn lặp an toàn, giữ máy còn hạn. Lỗi SQLite buộc hoàn tác cả ba bảng. Không có khóa ngoại hỏng. Xóa hoạt động không xóa biên nhận còn hạn. |
| Kiểm tra liên quan · `tests/integration/test_server_command_retention.py tests/integration/test_commands.py tests/integration/test_dashboard_commands.py tests/integration/test_requests.py tests/integration/test_audit.py tests/integration/test_deletion.py tests/integration/test_deletion_receipt_lifecycle.py tests/integration/test_retention_lifecycle.py tests/unit/test_retention_scheduler.py tests/contract/test_privacy_inventory.py tests/unit/test_command_retention.py` | 107 đạt trong 27,99 giây. Có HTTPS/WSS loopback, lệnh, audit, yêu cầu, xóa, bộ lập lịch và kiểm kê. |
| Bổ sung · `tests/integration/test_server_command_retention.py tests/contract/test_privacy_inventory.py tests/contract/test_delivery_trace.py` | 36 đạt trong 2,28 giây, gồm ba ca mới về lệnh mất audit, giờ lùi trước thời điểm phát, lệnh dọn ngoài giao dịch hoặc mốc thời gian sai. |
| Cài thử và tĩnh | Wheel ngoại tuyến khớp 174 tệp, hai cảnh báo bỏ qua bytecode với -B. SHA-256 `85408716d41fcc6520d81347f6aa65c255a73ee5c6fc42a7945863bfbf669979`. Sáu tệp Python tối đa 214 dòng/tệp và 33 dòng/hàm. SHA-256 danh sách mã băm theo đường dẫn `848802308db20061d9cebe1d3a465e375f25473093af66622cca04935c1085a4`. |

Hồi quy `-ra --tb=short --show-capture=no` đạt 791 trong 122,18 giây, 0 lỗi, 28 bỏ qua gồm 26 bài Windows và hai bài DNS cần trình duyệt trong Linux cô lập.

**PARTIAL.** Trong khoảng lưu, cùng ID không tạo tác động lần hai. Khi quá hạn nhưng chưa chạy đợt dọn, thử lại ID cũ trả 409. Sau khi đã xóa, yêu cầu mới hợp lệ có cùng UUIDv4 không thể phân biệt với lần dùng đầu tiên chỉ từ ID do bên gửi chọn. Không tự thêm bảng giữ ID vô hạn hoặc đổi giao thức. Chưa kiểm chứng xóa vật lý WAL/SHM và snapshot, đồng hồ qua mọi lần khởi động, tác động Windows hay review độc lập.

## Biên nhận phía Agent

Ngày 13-12-2026 giờ Việt Nam, nhánh `codex/ogk-handover-19899db` từ [c07abc7](https://github.com/techeback-ctrl/OpenGuard/commit/c07abc70589472a44d12ffe7281607789d22b94d). T056/T064, T075/T082, T076/T083 · FR/AC-011, 029, 030 · [L08](../../../PRIVACY.md#l08-commandreceipts), Q2 và Q4-G. Môi trường macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0, SQLite 3.54.1. Chỉ dữ liệu tổng hợp và HTTPS/WSS loopback.

## Tình huống và cách sửa

Agent từng dọn biên nhận trong lúc thực hiện lệnh mới và tính thời hạn từ lúc hết hiệu lực lệnh. Sau thời gian dài ngắt mạng, Agent có thể gửi lại biên nhận mà Server không còn đối chiếu được. Phiên kết nối đóng trước khi Agent nhận lệnh tiếp theo.

[Journal](../../../agent/sync/command_journal.py) dùng thời điểm phát lệnh trong bản ghi đã xác thực để áp dụng giới hạn 90 ngày của metadata đồng bộ, cùng mốc với audit trên Server. Thời hạn thực thi lệnh vẫn tối đa 5 phút và ADD15 hết hiệu lực vào nửa đêm nếu sớm hơn. Biên nhận đã xác nhận được dọn sau thời hạn thực thi. [Kết nối WSS](../../../agent/sync/commands.py) đối chiếu giờ Server đã xác thực trước khi gửi lại. [Bộ dọn định kỳ](../../../agent/sync/retention.py) dùng thời gian Server cộng monotonic từ outbox cùng thiết bị và hồ sơ. [Service](../../../agent/service/runtime.py) dùng chung lifecycle dọn mặc định 60 giây. Không thêm cột hay gọi đồng hồ máy để suy đoán thời gian đã trôi qua sau reboot.

## Kiểm thử

Dùng `python -B -m pytest -p no:cacheprovider -q` với các đối số bên dưới. Nhật ký đã bỏ ID và thông tin phiên.

| Bước | Kết quả |
|---|---|
| RED · `tests/unit/test_command_retention.py tests/integration/test_commands.py::test_reconnect_drops_expired_receipt_before_wss_resume` | 8 lỗi trong 0,86 giây. Một phiên WSS bị ngắt mã 1008 vì gửi lại biên nhận cũ. Năm lỗi về thời hạn, đồng hồ, trường ngoài danh mục, thời điểm hết hạn và phạm vi thiết bị. Hai ca chưa có tham số journal cho scheduler. |
| GREEN · `tests/unit/test_command_retention.py tests/unit/test_command_journal.py tests/unit/test_retention_scheduler.py tests/integration/test_commands.py tests/integration/test_managed_commands.py` | 47 đạt trong 9,86 giây. Phiên WSS mới loại bản ghi quá hạn, giữ trạng thái khóa và nhận UNLOCK mới. Thử ranh giới 90 ngày với clock giả, giữ biên nhận mới hơn 2 microgiây, không cấp lại 900 giây. Trường thừa, sai phạm vi hoặc sai thời điểm hết hạn làm giao dịch rollback. |
| Hồi quy · `-ra --tb=short --show-capture=no` | 611 đạt, 0 lỗi, 28 bỏ qua trong 174,91 giây. 26 ca cần Windows và 2 ca cần trình duyệt DNS trong Linux cô lập. |
| Tĩnh | `git diff --check` đạt. 7 tệp Python, tối đa 271 dòng/tệp và 34 dòng/hàm theo AST. SHA-256 của danh sách `shasum -a 256` xếp theo đường dẫn là `2890b12142a7c0b70962ece4be2cd6c37da930d750e69db686ceca3a9b549f07`. |

**PARTIAL.** Không có giờ tin cậy thì hoãn dọn, không suy đoán thời gian máy tắt. Chưa nghiệm thu xóa vật lý WAL/SHM, các bảng remote_command/command_offer trên Server, Windows Client, hiệu lực khóa ứng dụng và mạng thật hoặc review độc lập. Không thay đổi Server, CI, triển khai, tiêu chí hoặc trạng thái task.
