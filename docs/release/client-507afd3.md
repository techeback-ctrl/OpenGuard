# Nghiệm thu Windows Client tại 507afd3 — 16/12/2026

> **Hồ sơ Lab lịch sử** · [OpenGuard Kids trên Railway](../final/README.md) · Tài liệu dưới đây mô tả bản cũ hoặc quy trình LAN riêng. Đợt nghiệm thu Cloud dùng duy nhất Windows 11 x64 và bảng C01–C14 trong tài liệu liên kết.

**Chưa đủ điều kiện phát hành.** Đã xác minh gói Lab. Chưa có biên bản chạy trên Client Windows 10/11 hoặc LAN hai máy. Mỗi hệ điều hành có 14 ca độc lập trong [bảng kết quả](client-results-507afd3.csv). Không lấy kết quả trên Windows Server để điền vào bảng.

## Kiểm tra gói trước khi cài

Tải [ZIP gốc từ Actions](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49693352209/artifacts/16951717145) trước 08 giờ 32 phút ngày 30/12/2026 giờ Việt Nam. Mã nguồn [507afd3](https://github.com/techeback-ctrl/OpenGuard/commit/507afd3cd38e4a913b9151d7643ad7cbc523b980). Tệp có 86.805.324 byte. Từ thư mục gốc của nhánh chứa công cụ, dùng Python tin cậy trên máy chuẩn bị.

```powershell
python -I tools/release/client_delivery_check.py .\OpenGuard-Windows-Lab-patched-3.13.18-candidate.zip
if ($LASTEXITCODE -ne 0) { throw 'Stop before installation' }
```

Công cụ chỉ đọc ZIP. Đã kiểm tra đủ 13 tệp, 4 ZIP con, hai thành phần Core/UI, revision và thông tin runtime. Bản trong ZIP ghi nhầm 3.13.17 trong CLIENT-LAN-ACCEPTANCE.md. RUNTIME-PROVENANCE.json và kiểm tra runtime của CI xác nhận 3.13.18 x64. Không sửa tệp trong gói. Setup chưa ký. Cờ production_release_allowed vẫn false.

| Đối tượng | SHA-256 |
|---|---|
| ZIP gốc | `8b0a5af3241de440b594c008388fb82f9406a74cafc5a1aeb2d20d5186a14aae` |
| SHA256SUMS | `75e7d811065b592046af8b47422bc2a3b186526b28aa63aaa0b64fb0dc2fb52c` |
| Core-Setup.ps1 | `865a4e115cb52e58ba43c242188bc618ce8b0ee4eeef6dba33cfb5dbfe5b0aae` |
| OpenGuard-Server.zip | `074ff89fd0329b9a9c241366a499463dd52afb346cee91cdb5a5137cb42b37da` |
| OpenGuard-Kids-Setup.exe | `c7a5d20979868c784bb335a4dac48e4167e5336d69337a45c2a66534e79acf1d` |

## Bằng chứng hiện có

- [Windows delivery](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49693352209/job/153072759318) xác minh bộ cài, staging, kiểm thử HTTPS Server và từ chối cài Core trên Windows Server.
- [LAN cô lập](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49693352209/job/153072380823) kiểm tra hai namespace Linux, HTTPS/WSS, HMAC, ACK giả lập, báo cáo và nối lại đường truyền.
- Linux CPython 3.13.5, pytest 9.2.0. Lượt gộp đầu ngừng tiến triển và đã bị ngắt, chưa rõ nguyên nhân. Chạy tách nhóm đạt 207 unit và 94 integration. Lượt gộp có giới hạn thời gian đạt 301 PASS, bỏ qua đúng một ca thay đổi cấu hình mạng Windows Client. Không bỏ điều kiện bảo vệ.
- Bộ cài không tự kích hoạt công cụ đổi DNS và firewall trong tools/windows_client_network.py. Không dùng kết quả kiểm tra hợp đồng để kết luận chặn toàn máy hay chặn Direct IP, DoH, DoT.

## Trình tự tại Lab

1. Dùng máy chủ riêng và lần lượt hai Client x64 trên mạng riêng cô lập, có snapshot và đường dừng thủ công. Ghi build, mã snapshot và cấu hình mạng ban đầu trong hồ sơ cục bộ. Dùng hồ sơ tổng hợp.
2. Theo [hướng dẫn cài đặt](integrated-setup.md) và [tiêu chí C01–C14](client-lan-acceptance.md). Kiểm tra chứng chỉ, quyền Standard User và sự đồng ý trước khi ghép. Dừng nếu sai mã băm, sai máy, mất NT6 hoặc không khôi phục được cấu hình.
3. Với C05 đo riêng LOCK, UNLOCK, ADD15 từ lúc nhận đến hiệu lực thực tế, mỗi lệnh dưới 5.000 ms. Đối chiếu ACK và số phút cộng. Với C06–C07 ghi rõ từng ứng dụng và giao thức đã đo trong phạm vi Lab, cả trước và sau mở khóa. Nếu thiếu bằng chứng giữ NOT RUN hoặc ghi FAIL khi hành vi sai.
4. Ghi thời lượng bằng giây, tham chiếu bằng chứng đã lọc, kết quả rollback và biên bản đánh giá độc lập. Không lưu khóa, token, SID, DB hay dữ liệu trẻ em vào bảng. C14 cần video thực tế và người đánh giá độc lập.
