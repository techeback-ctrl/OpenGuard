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
| II. Tối thiểu dữ liệu và quyền riêng tư | PENDING |
| III. An toàn, đồng ý, quyền hạn tối thiểu | PENDING |
| IV. Kiểm thử trước và bằng chứng trung thực | PENDING |
| V. Kiến trúc đơn giản, module rõ ràng | PENDING |
