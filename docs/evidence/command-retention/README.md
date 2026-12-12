# Biên nhận lệnh và kết nối lại WSS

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
