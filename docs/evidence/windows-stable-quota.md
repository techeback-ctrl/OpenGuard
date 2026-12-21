# Đồng hồ Windows khi nhận mẫu chậm và khi khóa máy

Ngày 21/12/2026, UTC+7. Windows 11 x64 build 22631, Python 3.13.18. Nhánh `codex/windows-stable-quota` từ `origin/main` tại `3e08e72`, kế thừa hai thay đổi `b4ba904` và `f4970b3` của bộ cài đang kiểm tra. Phạm vi US2, T031/T037, T033–T035, T039–T041, T086, FR/AC-014 và 016–018. Dữ liệu giả lập, kho SQLite tạm, không sửa bản cài hay DNS hệ điều hành.

## Phạm vi thay đổi

- Status UI chỉ lưu số đã in tối đa 2 giây khi kết quả gián đoạn và ghi rõ đang xác minh. Sự kiện mất phiên hoặc từ chối chính sách xóa số ngay. Không chuyển số hiển thị cho bộ thực thi, popup, yêu cầu cấp giờ hay ACK. Nhãn phiên bản gần nhất chỉ dùng khi cùng PID, thiết bị, phiên hoạt động và kết nối đã xác nhận.
- Kênh `-quota` dành cho quan sát. Kênh `-app-policy` nhận tra cứu ứng dụng và lịch bằng cùng ràng buộc tài khoản, phiên và PID. Hai đầu cập nhật cùng bộ cài. Truy vấn chính sách của ứng dụng và DNS đọc ngoài khóa lấy mẫu. Kiểm tra lại mốc giờ, phiên bản, phạm vi và hạn ban đầu. Khi có mẫu mới xen vào, đọc lại một lần nếu còn hợp lệ.
- Nếu giờ xác thực đang tiến và cùng chính sách trễ tối đa một nhịp 200 ms so với dự tính, chỉ bỏ qua hiệu chỉnh lùi khi mốc cũ còn hiệu lực, không có bất thường và đủ mốc bền vững. Không kéo dài hạn 72 giờ hoặc thay đổi cơ chế đặt trước từng giây, hạn quan sát 900 ms, lịch và ân hạn.

## Kết quả

| Kiểm tra | Quan sát |
| --- | --- |
| RED | [test_stable_quota.py](../../tests/unit/test_stable_quota.py) ban đầu 9 lỗi, 7 đạt. Sau khi tách IPC, bổ sung 4 ca đọc ứng dụng và DNS chậm, cả 4 lỗi do luồng đo chờ quá 1 giây. |
| GREEN | `pytest -q tests/unit/test_stable_quota.py` đạt 28/28 sau khi bổ sung các ca khóa máy. Mô phỏng hạn mức 180 giây, 4 phản hồi chậm 100 ms, ân hạn đúng 60 giây một lần và hạn chế từ giây 240. |
| Khóa, nghỉ, ngủ | Mỗi lần khóa 600 giây theo thông báo phiên Windows, tín hiệu màn hình khóa hoặc cả hai đều giữ nguyên số dư 179 giây. Mở khóa chưa có hoạt động vẫn 179, dùng tiếp còn 178. Ngủ 1.800 giây phải có xác nhận mới trước khi đếm. Để máy mở 600 giây không thao tác chỉ tính 300 giây đầu theo Q1-B, thao tác lại mới tính giây 301. |
| Hồi quy | `pytest -q -ra` trên 82 tệp, 1.090 đạt, 3 bỏ qua trong 262,29 giây. 3 ca thay tệp khi gỡ trong test_setup_sharing.py được loại theo điều kiện khóa tệp độc quyền của Windows. Lượt này chứa 20 ca ổn định ban đầu, 8 ca bổ sung đã chạy trong nhóm 28 ở trên. Hai lỗi đối chiếu định dạng bản ghi trong test_service_binding đã được sửa đúng kiểu tên thao tác trước lượt hồi quy. |
| Windows | [quota_stability_smoke.py](../../tests/lab/quota_stability_smoke.py) với hai Named Pipe thật cùng tiến trình và Tk ẩn. Đủ 10/10 mẫu khi tra cứu ứng dụng bị giữ lại, không mất số lúc thiếu một mẫu, xóa ngay khi phiên ngừng. |

## Đo thời gian thực

Bài đo bổ sung trên máy Windows chạy trong tiến trình riêng bằng Tk ẩn, hai Named Pipe ngẫu nhiên, SQLite tạm, tín hiệu hoạt động và khóa mô phỏng, phản hồi máy chủ giả lập trễ 100 ms ở lần thứ hai. Truy vấn ứng dụng và DNS đọc chính sách đồng thời. Không chạy lệnh khóa máy thật.

- Trong 64 giây, khóa từ giây 8 đến giây 18. Lượt đầu nhận 300 mẫu và 420 cặp truy vấn, không quan sát thấy mất số khi đang dùng. Bộ đếm giữ nguyên 9 giây đã dùng lúc khóa và lúc mở. Tổng ghi 56 giây cho khoảng 54 giây mở máy, vượt tiêu chí chẩn đoán ban đầu ±1 giây cho toàn lượt. Không coi chỉ tiêu này là đạt.
- Lần đầu gắn bộ ghi chẩn đoán bị sai số tham số của hàm kiểm tra, không có số đo hợp lệ. Sau khi sửa bộ ghi, lặp lại 64 giây, 300 mẫu, 435 cặp truy vấn, không mất số khi dùng và không trừ trong lúc khóa. Có 56 giây riêng biệt có mẫu hoạt động. Đoạn trước khóa chạm các giây 0–8, đoạn sau mở chạm các giây 18–64. Các lần ghi đầu và cuối tương ứng 0,335–8,125 và 18,202–64,042 giây. Core đặt trước từng giây có hoạt động, kể cả hai phần giây ở ranh giới mỗi đoạn. Không trừ trùng hoặc truy thu lúc mở khóa.
- Kiểm tra độc lập trong hai đoạn bằng [quota_timing.py](../../tests/integration/quota_timing.py). Đồng hồ đo 6,005 và 43,997 giây, bộ đếm tăng 6 và 44. Sai lệch tính cả thời gian đọc dưới 0,005 giây mỗi đoạn. Giữ cách tính giây hiện có và mốc ân hạn tuyệt đối. Không cộng dồn qua ngày mới.

Chưa thử Win+L, ngủ và phục hồi thật trên máy trẻ đã ghép nối. Chưa chạy CI, cài đặt tại chỗ hoặc triển khai máy chủ. Nghiệm thu Windows Client, kiểm tra sai số dài hạn và đánh giá độc lập còn mở.
