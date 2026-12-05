# OpenGuard Kids — Decision & approval log

## I-01 — Minh bạch và quyền tham gia
- Date: 2026-12-05 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — chỉ Nguyên tắc I và thiết kế nội bộ Agent.
- Quyết định nguyên văn: “Duyệt nguyên tắc 1, kiến trúc 3 tầng và đáp ứng đề bài giảng viên đưa ra”.
- Baseline: `c6f432ebf1353b6bbfd28221f86a43a49d3d7a56`.
- Giữ 5 thành phần cấp đề bài; Core Service (LocalSystem), Status UI, Child Dashboard (hai tiến trình Standard User thuộc Tray UI Subsystem). Không đổi stack, Server, Dashboard phụ huynh hoặc kho dữ liệu.
- F5 giữ nguyên: không chạy ẩn; mất hiển thị thì dừng thu thập và hạn chế; phục hồi UI công khai có giới hạn; nếu không thể hiển thị Agent tự dừng an toàn. Đóng/lỗi Dashboard không gián đoạn nếu Status UI còn hiển thị và gate an toàn đạt. Không chống gỡ kiểu mã độc, Administrator gỡ bình thường.
- Trace: NT1/NT3/NT4/NT5/F5, FR-001/008, AC-001/008, T007/T009/T018/T020. Không thay đổi ID. Chưa nghiệm thu Windows.
- Rà soát tài liệu: bổ sung câu AC-019/020/036 vào spec từ tiêu chí đã có trong T088–090; không mở rộng scope.
- Open: II–V, Q1–Q5, full Specification/Plan approval, Specify CLI và native acceptance. Không khẳng định giảng viên đã duyệt hoặc sản phẩm đã nghiệm thu. Không code, CI/deploy.

## Constitution approval status
| Principle | Status |
|---|---|
| I. Minh bạch và quyền tham gia | APPROVED (I-01) |
| II. Tối thiểu dữ liệu và quyền riêng tư | PARTIAL — II.7 APPROVED; II.8/II.10 DISCUSSION; còn lại PENDING |
| III. An toàn, đồng ý, quyền hạn tối thiểu | PENDING |
| IV. Kiểm thử trước và bằng chứng trung thực | PENDING |
| V. Kiến trúc đơn giản, module rõ ràng | PENDING |

## II-07 — II.7: Minh bạch thời hạn lưu trữ
- Date: 2026-12-05 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — chỉ II.7, không duyệt toàn bộ Nguyên tắc II.
- Quyết định nguyên văn: “Review Nguyên tắc II: II.7 — Duyệt; II.8 — Tiếp tục thảo luận; II.10 — Tiếp tục thảo luận. Ý kiến: sử dụng Deletion Genểnation để ngăn dữ liệu xuất hiện trở lại thì nó phát sinh nhiều phiên bản dữ liệu đúng ko, làm rõ ưu điểm và nhược điểm? Đề bài yêu cầu DNS chỗ nào mà dẫn đến phân tochs như vậy? Chỉ ghi nhận các nội dung được duyệt, chưa tự phê duyệt toàn bộ Nguyên tắc II.”
- Baseline: `27ab529c1b9a42515135af695e09c7f5cca63ace`.
- Phạm vi II.7: retention tối đa 90 ngày từ ts; hiển thị thời gian còn lại và ngày giờ hết hạn cho parent/child-view; parent được chủ động xóa dữ liệu hoạt động thuộc scope; tự dọn Server/Agent, kiểm tra offline/startup, không sử dụng hoặc gửi sự kiện hết hạn, không gia hạn do đồng bộ trễ. Tính expiry từ ts, giữ schema F3 đúng 7 trường. 
- Trace: F3, FR-029/AC-029/T075/T082; không thêm ID hoặc đánh dấu test PASS.
- II.8 — DISCUSSION: yêu cầu F3 xóa Server/Agent vẫn giữ; Deletion Generation hiện chỉ là ứng viên, không được coi là đã duyệt. Q4 còn mở về đồng bộ, ACK, mất dữ liệu mới offline, backup, quota, audit/consent/receipt.
- II.10 — DISCUSSION: F2 bắt buộc DNS proxy; F3 yêu cầu biểu đồ thời lượng ngày/tuần và top 10 miền, không chỉ định metric xếp hạng miền. Phương án đếm truy vấn DNS, không suy diễn duration từ DNS, là đề xuất kỹ thuật trong Q5, chưa duyệt.
- II.1–II.6, II.9 chưa có quyết định phê duyệt riêng. III–V, Q1–Q5, full Constitution/Specification/Plan, CLI và native acceptance vẫn mở. Không code, CI/deploy.
