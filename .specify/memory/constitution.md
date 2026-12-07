# OpenGuard Kids Constitution

**Version**: 0.1.3 (Draft — I approved, II.7 and II.10 MVP approved) | **Ratified**: Chưa duyệt toàn bộ; I đã duyệt, II duyệt một phần (II.7, II.10 MVP), III–V chờ review | **Last Amended**: 2026-12-07

## Core Principles

### I. Minh bạch và quyền tham gia (NON-NEGOTIABLE)
NT1, NT3, NT4, NT5: Agent luôn hiển thị và thông báo; không chạy quản lý ẩn. Trẻ có thể xin thêm giờ, báo chặn nhầm, nhận phản hồi, xem lý do và người đặt luật, xem cùng báo cáo và lịch sử thay đổi luật. Nếu không thể hiển thị UI, dừng chức năng quản lý an toàn. Không đánh đổi minh bạch để đạt KPI.

**I-01 — Owner phê duyệt 2026-12-05** ([biên bản](../../docs/decisions.md)): giữ nguyên kiến trúc tổng thể theo đề bài; phân rã nội bộ OGK-Agent thành Core Service (LocalSystem), Status UI và Child Dashboard (hai tiến trình Standard User trong phiên người dùng, thuộc Tray UI Subsystem). Đóng/lỗi Child Dashboard không gián đoạn quản lý khi Status UI vẫn hiển thị và gate an toàn đạt. Khi mất khả năng hiển thị biểu tượng, dừng thu thập hoạt động và hạn chế; phục hồi UI công khai có giới hạn; nếu không thể hiển thị thì Agent tự dừng an toàn theo F5. Chỉ tiếp tục quản lý khi biểu tượng và trạng thái minh bạch được xác nhận trở lại. Không vô hiệu hóa công cụ quản trị, không chống gỡ kiểu mã độc; Administrator được gỡ bình thường. Phê duyệt thiết kế, chưa nghiệm thu Windows.

### II. Tối thiểu dữ liệu và quyền riêng tư (NON-NEGOTIABLE)
NT2: chỉ siêu dữ liệu được đề bài cho phép; tuyệt đối không đọc nội dung tin nhắn/email/tài liệu, URL đầy đủ, tiêu đề cửa sổ, nội dung gõ phím, ảnh màn hình. Không truyền dữ liệu hoạt động cho bên thứ ba. PRIVACY.md phải đối chiếu mọi trường; retention 90 ngày cho dữ liệu hoạt động; xóa server/agent và không hồi sinh khi đồng bộ.

**II-07 — Owner phê duyệt II.7 ngày 2026-12-05** ([biên bản](../../docs/decisions.md)): thời hạn dữ liệu hoạt động tối đa 90 ngày tính từ `ts` phát sinh, không gia hạn khi đồng bộ trễ. Parent và child-view thấy thời gian còn lại và ngày giờ hết hạn; phụ huynh có quyền chủ động xóa dữ liệu hoạt động của trẻ thuộc phạm vi quản lý. Server và Agent tự dọn dữ liệu hết hạn, Agent kiểm tra khi offline và khi khởi động lại; dữ liệu hết hạn không được đưa vào báo cáo hay gửi lên server. Không thêm trường hết hạn vào ActivityEvent; tính từ `ts`. Đây là phạm vi phê duyệt II.7. II.8 (giao thức xóa đồng bộ/chống hồi sinh, Deletion Generation) tiếp tục thảo luận. Yêu cầu F3 vẫn bắt buộc.

**II-10 — Owner phê duyệt ngày 2026-12-07** ([biên bản](../../docs/decisions.md)): MVP thống kê tên miền theo số truy vấn DNS quan sát được, tách biệt với thời lượng sử dụng ứng dụng; không suy diễn thời lượng website, lượt truy cập hoặc số trang xem từ truy vấn DNS. Giữ schema F3 và phạm vi dữ liệu đã quy định; không bổ sung Browser Extension. Tiêu chí Top 10 tên miền cần xác nhận tại Q5; Q5 vẫn mở. II.8 và các nội dung II khác chưa được Owner duyệt.

### III. An toàn, đồng ý, quyền hạn tối thiểu (NON-NEGOTIABLE)
NT6: tài nguyên giáo dục được miễn chặn, 111 và dịch vụ khẩn cấp phải luôn tiếp cận được. Không ẩn dịch vụ/tiến trình, rootkit, chống gỡ kiểu mã độc, hoặc thử trên trẻ thật. Thực nghiệm chỉ trên lab có sự đồng ý, tài khoản chuẩn và dữ liệu giả. Người quản trị lab được gỡ bình thường. Mọi tính năng hạn chế phải vượt qua kiểm tra an toàn trước khi chạy thực tế. Nếu chưa xác định được cách bảo toàn tiếp cận khẩn cấp, không bật chức năng khóa hệ điều hành.

### IV. Kiểm thử trước và bằng chứng trung thực
Mỗi MUST có AC, test và task truy xuất được. Viết test thất bại trước khi hiện thực; unit/contract/integration/Windows lab tách riêng. Mock không được tính là nghiệm thu native. Chỉ PASS khi có kết quả thực tế, môi trường, commit và bằng chứng đã loại dữ liệu nhạy cảm. Không gọi thật tổng đài khẩn cấp khi test.

### V. Kiến trúc đơn giản, module rõ ràng
Giữ Python 3.11+, Windows 10/11 x64, FastAPI, SQLite/SQLAlchemy và kiến trúc service/tray/server theo đề bài. Tách domain logic và adapter OS/network; hàm ngắn, file theo trách nhiệm. Không thêm microservices, cloud bên thứ ba hoặc tính năng ngoài đề khi chưa có lý do.

## Development Workflow
Constitution -> Specify -> Clarify -> Plan -> Checklist -> Tasks -> Analyze -> Implement -> Converge -> review nghiệm thu. Mọi gate an toàn/riêng tư là bắt buộc. MUST trước SHOULD/BONUS. Không OpenAI API key. Không tự kích hoạt CI/deploy hoặc bật cơ chế hạn chế trên máy thật ngoài lab. Nhánh riêng và review trước merge.

## Governance
Đề bài gốc là nguồn sự thật. Mọi quyết định chưa có trong đề bài phải được gắn đề xuất và duyệt bởi nhóm/giảng viên nếu ảnh hưởng nghiệm thu. Khi thay đổi scope, cập nhật spec, plan, tasks, test và ma trận truy xuất cùng nhau. Không tự đánh dấu checklist reviewer. Nguyên tắc I đã được Owner duyệt; Nguyên tắc II chỉ duyệt II.7 và II.10 cho MVP (Q5 còn mở); các nội dung còn lại của II, III–V và toàn bộ Constitution còn chờ phê duyệt. Không thay thế quyết định của giảng viên nếu có thay đổi yêu cầu nghiệm thu.
