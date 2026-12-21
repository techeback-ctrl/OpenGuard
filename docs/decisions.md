# OpenGuard Kids — Decision & approval log

### 21/12/2026 · Từng mục ở hồ sơ trẻ có thể dùng lại chính sách gia đình

Chủ dự án yêu cầu tách rõ hai khu vực trên trang Chính sách, ghi nguồn và cho phép khôi phục từng mục. Phụ huynh xem lại phạm vi và xác nhận trước khi xuất bản. Chấp thuận đưa bản thay đổi vào `main` và triển khai lên `openguardkids.eback.vn`. Giữ bước kiểm tra phiên bản và cơ chế phân phối chính sách đến từng máy.

### 21/12/2026 · Xu hướng sử dụng theo ngày và báo cáo riêng của trẻ

Chủ dự án chọn phương án 1. Báo cáo mặc định tổng hợp cả gia đình, có biểu đồ thời gian theo ngày và thống kê ứng dụng, DNS, lượt chặn. Chọn trẻ để mở báo cáo riêng, sau đó có thể lọc từng thiết bị. Giữ bốn mục trên menu chính và cách cộng thời gian theo máy của Q5.

Chủ dự án cho phép gộp các commit sản phẩm mới vào `main` rồi triển khai máy chủ và web lên `openguardkids.eback.vn`. Lần này bao gồm cả Tổng quan thu gọn và Hồ sơ trẻ đã có trên `main`. Không thay đổi các điều kiện nghiệm thu Windows hoặc phát hành bộ cài.

### 21/12/2026 · Bỏ mục Yêu cầu khỏi menu phụ huynh

Chủ dự án yêu cầu bỏ mục **Yêu cầu** trên thanh điều hướng. Giữ chức năng xem và phản hồi qua Tổng quan, chi tiết máy, chuông thông báo và báo cáo. Phạm vi đưa lên `main` cùng bản Hồ sơ trẻ, chưa triển khai Railway.

### 21/12/2026 · Quản lý máy theo từng hồ sơ trẻ

Chủ dự án duyệt mẫu danh sách theo trẻ, ưu tiên quản lý thiết bị của từng trẻ và thu gọn thao tác ít dùng. Giữ luồng đặt tên máy trước khi tạo mã ghép nối. Chủ dự án chỉ cho phép merge vào `main`, chưa triển khai Railway. Giữ nguyên quy định xác nhận đồng ý, quyền sở hữu và thời hạn mã ghép nối.

### 21/12/2026 · Thu gọn danh sách máy trên Tổng quan

Chủ dự án yêu cầu mặc định thu gọn thiết bị của từng trẻ, hiển thị số máy trực tuyến và ngoại tuyến, cho xem thời gian còn lại của từng máy khi mở nhóm. Phạm vi lần này là merge vào main, chưa triển khai Railway. Giữ nguyên nguồn thời gian của Agent và cách Server xác định máy trực tuyến.

### 21/12/2026 · Tổng quan gia đình và cập nhật tại chỗ

Chủ dự án chọn danh sách theo từng trẻ, hiển thị các máy ngay bên dưới, bỏ hai ô chọn trên trang đầu và xử lý tình trạng tải lại định kỳ. Cho phép merge vào main và triển khai lên openguardkids.eback.vn sau kiểm thử. Chi tiết vẫn gắn với từng máy. Giữ nguyên cách tính giờ của Agent, quyền theo hồ sơ, các điều kiện ẩn dữ liệu khi đổi phiên và giới hạn lưu trữ.

### 21/12/2026 · Thêm và đặt tên thiết bị trước khi ghép

Chủ dự án yêu cầu phụ huynh thêm thiết bị theo hồ sơ và đặt tên trước khi tạo mã, dùng tên trên giao diện về sau, đồng thời cho phép merge vào main và triển khai lên openguardkids.eback.vn. Tên là nhãn do phụ huynh đặt. Hệ thống vẫn dùng UUID cho phân quyền, chính sách, hạn mức, hoạt động và lệnh. Một đăng ký đang chờ chưa có quyền thiết bị. Giữ yêu cầu đồng ý, thời hạn mã và giao thức Windows. [Phạm vi và kiểm thử](evidence/README.md#named-devices).

### 21/12/2026 · Ổn định đồng hồ Windows và kiểm tra thời gian khóa máy

Chủ dự án yêu cầu tránh nhấp nháy khi chờ xác minh, giữ đúng số dư khi khóa Windows và không cấp thêm thời gian. Giao diện chỉ giữ số đo cuối trong tối đa 2 giây cho gián đoạn ngắn. Kênh lấy mẫu tách khỏi tra cứu ứng dụng và lịch, giữ nguyên xác thực và phạm vi phiên. Nếu phản hồi đã xác thực cùng phiên bản chính sách chậm tối đa một nhịp đo so với dự tính, Core có thể bỏ qua hiệu chỉnh lùi và giữ nguyên mốc hợp lệ cùng hạn cũ. Giữ quy tắc Q1-B và Q5, gồm dừng ngay khi khóa hoặc ngủ, dừng từ giây 300 khi máy đang mở nhưng không có thao tác. [Bằng chứng và giới hạn](evidence/windows-stable-quota.md).

### 21/12/2026 · Ứng dụng sau khi hết thời gian và ngoại lệ GitHub

Chủ dự án yêu cầu bỏ danh sách 33 ứng dụng, áp dụng giới hạn sau ân hạn cho mọi cửa sổ ứng dụng thông thường xác minh được trong phiên trẻ, gồm ứng dụng Microsoft Store. Quy tắc **Cho phép** khớp tên tệp và SHA-256 là ngoại lệ cho hạn mức ngày. Không mở khóa thủ công hoặc bỏ lịch. Giữ ngoại lệ an toàn, trình duyệt, công cụ quản trị và OpenGuard. Gửi yêu cầu thu nhỏ khi cửa sổ đang mở hoặc được mở lại, kèm popup đúng nguyên nhân. Không đóng tiến trình tùy ý. AC-022 và kiểm chứng thật còn mở.

DNS Windows áp dụng ngoại lệ giống ChatGPT cho `github.com` và tên miền con. Phụ huynh vẫn có thể chặn riêng. [Bằng chứng và giới hạn](evidence/windows-quota-exceptions.md).

### 20/12/2026 · Vòng đời cửa sổ Trạng thái trên Windows

Owner yêu cầu giữ nút X thu về khay, bỏ tự bật cửa sổ và duy trì quản lý khi biểu tượng bị che. Áp dụng cho T007/T018, T009/T020 và T086. Trạng thái mở, thu nhỏ bằng nút – hoặc đã thu về khay mà Explorer vẫn xác nhận mục OpenGuard đều duy trì phiên sau thông báo ban đầu. Khôi phục mục khay không được kích hoạt cửa sổ. Thông báo chặn dùng thông báo Windows và nội dung trong Trạng thái. Giữ F5 nếu mọi dấu hiệu đều mất, giữ quyền thoát và gỡ của quản trị viên. Không coi riêng tiến trình còn sống là bằng chứng người dùng đã nhận thông báo. Chưa nghiệm thu độc lập.

> **Phạm vi nghiệm thu 16/12/2026** · [OpenGuard Kids trên Railway](final/README.md) · Một máy Windows 11 x64 của trẻ, phụ huynh dùng trình duyệt qua mạng khác, Server trên Railway. Local/LAN phục vụ hồi quy. Chưa triển khai Cloud và chưa đạt C01–C14. Thay yêu cầu hai phiên bản Windows và hai máy LAN cho T086–T087. Giữ nguyên các điều kiện an toàn, phê duyệt deploy và phát hành. Các quyết định cũ được lưu theo thời điểm.

## L01 · Quyền khởi tạo kho một lần ngày 13-12-2026

Owner trả lời “Đồng ý, dùng trạng thái L01 đã mã hóa” cho việc phân biệt thiết bị đang chờ khóa với thiết bị đã mất toàn bộ `runtime/`. Dùng [AGENT.L01.binding_status](../PRIVACY.md#agent-sqlite-columns-in-the-lab) trong dữ liệu xác thực đã mã hóa của Core. Chỉ ghi trạng thái hiện tại. Không thêm lịch sử, dữ liệu trẻ, tệp đánh dấu hoặc quyền của giao diện. Quyết định này không cấp quyền thay đổi cách giao khóa HMAC, khôi phục snapshot cũ, chạy thử trên máy thật hoặc thay đổi nhật ký biệt danh.

[Hợp đồng mở kho](../specs/001-openguard-kids-mvp/contracts/interfaces.md#mở-lại-kho-của-core-trong-lab) yêu cầu tiêu thụ quyền một lần trước khi ghi dữ liệu runtime. Nếu không còn bằng chứng cho phép khởi tạo, giữ nguyên phần dữ liệu còn lại và dừng an toàn. Không suy ra quyền từ việc thiếu thư mục hoặc từ tham số `initialize`.

## T001 / QA06 · Tích hợp công cụ ngày 13-12-2026

[Biên bản kiểm tra](evidence/spec-kit-activation/README.md#tích-hợp-vào-checkout) cập nhật kết quả cài trong thư mục tạm. Đã đưa script, template và skill Codex từ bản 1.4.8 vào nhánh bàn giao. Chọn đường dẫn feature bằng biến môi trường để giữ nguyên hồ sơ hiện có. Không cài workflow, không thay đổi Q1–Q5 hoặc Constitution. T001/QA06 và T087 còn mở cho phần thực thi, đối chiếu cuối và xét duyệt liên quan. Đây là ghi nhận kỹ thuật, không cấp thêm quyền.

## T016/T027, T076/T083 — Bảo vệ nhóm tuổi và người thực hiện trên SQLite Lab, 2026-12-12

Owner cho phép chuẩn bị migration và kiểm thử trên SQLite giả lập, đồng thời yêu cầu ghi lại lý do thay đổi DB để Agent sau tiếp nhận. Phạm vi này giữ nguyên quyền truy cập, lịch sử và điều kiện sở hữu. Không có phê duyệt áp dụng lên dữ liệu thật, thay đổi thời hạn lưu, kích hoạt hạn chế hoặc triển khai.

- **Lý do.** [Kiểm kê tại c649404](evidence/privacy-inventory/README.md) cho thấy `child.age_band` và `audit_entry.actor` dùng TEXT dù [FR-040 và inventory](../PRIVACY.md#server-sqlite-columns-in-the-lab) yêu cầu mã hóa. Người phát lệnh trước đây còn là khóa ngoại dùng để kiểm tra quyền. Lấy chủ sở hữu hiện tại thay cho người phát lệnh sẽ làm sai lịch sử khi thiết bị đổi chủ.
- **Cách xử lý.** Dùng AES-256-GCM cho từng giá trị, ràng buộc bản mã với đúng dòng. Kiểm tra phiên, quyền và quan hệ thiết bị–trẻ–phụ huynh trong SQL rồi xác minh người phát lệnh gốc. Giữ chỉ mục theo trẻ và thời gian. Không tạo chỉ mục tra cứu người phát lệnh dạng rõ. `deletion_receipt_ref.actor` chỉ cần kiểm tra trùng người yêu cầu sau khi nhật ký hết hạn nên lưu HMAC riêng theo biên nhận, trẻ và thế hệ. Không giữ thêm bản sao lịch sử.
- **Cách tiếp quản.** Dùng [biên bản và hướng dẫn nâng cấp](evidence/private-fields/README.md). Các bản 6/7/8 là đầu vào lịch sử. Đích tương ứng là 9/10/11, giữ ba cấu hình độc lập. Giữ nguyên khóa enrollment gốc. Không gán lại `user_version`, sửa DDL lịch sử để lách migration hoặc suy ra người phát lệnh từ chủ hiện tại. Hai liên kết actor không còn là khóa ngoại văn bản. Mọi luồng ghi phải đi qua kiểm tra quyền trong giao dịch. Đánh giá vòng đời tài khoản và xoay khóa vẫn còn mở.

## T001 / QA06 execution update — 2026-12-12

The [isolated v1.4.8 check](evidence/spec-kit-activation/README.md) supersedes the historical DNS blocker for this Mac. Keep the approved Constitution and Q1–Q5 unchanged. Use the existing feature directory explicitly when checking prerequisites. No project skill installation, convergence or gate approval is recorded here.

## Current baseline — 2026-12-08

Constitution v0.1.34, approved design [3a8a3f0](https://github.com/techeback-ctrl/OpenGuard/commit/3a8a3f00db535ac1f1323942fb690995e078f279). This index records existing approvals, not a new ratification.

| Area | Current state |
|---|---|
| I–V/I-01 | Owner RATIFIED — principle/design only |
| II.4 | Instructor confirmation satisfied (Owner attestation) |
| SC01–SC16 / SS03 | Approved; Safe Lock design selected, acceptance pending |
| Q1–Q5 | 42/42 groups approved in design; acceptance dependencies OPEN |
| SP01–SP07 | Spec, Plan, logical model/contracts, tasks/traceability approved in design |
| Inventory | 44 FR, 44 AC, 90 tasks; 41 MUST / 1 SHOULD / 2 BONUS; 0/90 completed |
| P1 | Official Spec Kit activation BLOCKED, not executed per AGENTS.md |
| P2 | Owner authorized unblocked incremental development; T002 partial bootstrap, 0/90 fully completed; see evidence |
| R/S/QA/A | Existing blockers OPEN for affected scope; prior R11 and QA01/QA02/QA08 corrections preserved |
| Gates | G1 CONDITIONAL/BLOCKED; G2/G3 and all product acceptance NOT RUN |

Preserve NT1–NT6, F1–F5, synthetic consented lab, Privacy/Safety/Architecture gates, no OpenAI API key, no Cloud Backup/Restore. No physical/wire freeze or CI/deploy/release authorization. Product development authorized only for the unblocked scope under the existing gates and the increment directive below. Earlier dated decisions preserved verbatim; historical wording superseded only in the approved parts. See [AGENTS.md](../AGENTS.md).


### Owner development directive — 2026-12-08

Owner statement (chat): “tôi phê duyệt dev code, nhưng cần kiểm thử từng chức năng nhỏ và commit lên và có báo cáo đầy đủ trước khi dev chức năng mới”. Authorizes development in the previously proposed unblocked P2.1 scope, not P1 bypass or safety/native enforcement. Each small increment must complete tests, evidence, commit/push verification and Owner-facing report before beginning the next. T002 first partial increment: [receipt](evidence/t002-bootstrap-01/README.md). Existing 44 FR/44 AC/90 task IDs, Constitution v0.1.34, all mandatory gates and independent reviewer authority unchanged. No new requirement or approval of a physical/wire schema. T001/QA06 remain OPEN. No CI/deploy/main changes authorized.

> Historical amendment snapshot (superseded as to status): v0.1.27, SC01–SC16 below. Earlier conflicting decisions are historical.


**Historical controlling status — Constitution v0.1.26 (2026-12-07):** II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). Full Constitution I–V and I-01 remain ratified at principle/design level only. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory. Earlier II.4 conditional/pending wording in historical decisions, clause annotations, mappings and receipts is superseded ONLY for the instructor confirmation condition; all substantive boundaries, mapping rows and remaining blockers are unchanged. Confirmation is reported by Owner, not independently verified with instructor.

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

## Historical Constitution approval status
Historical snapshot: formerly current as of II-4-INSTRUCTOR-CONFIRMATION (2026-12-07), Constitution v0.1.26. Earlier dated review/approval snapshots and verbatim decisions are historical. Prior pending wording about II.9 and whole Principles II–IV is superseded only as to Owner principle/design approval by II-2D-FINAL-RATIFICATION, II-FINAL-RATIFICATION, III-FINAL-RATIFICATION and IV-FINAL-RATIFICATION. Earlier IV-4A–4D receipt claiming valid references did not detect empty/misplaced references; QA01 corrects this specific document defect without rewriting historical decisions. Earlier V-5A–5D individual-approval and prior whole V pending wording are historical, superseded only by V-FINAL-RATIFICATION for principle/design approval. All other decisions, exclusions and gates remain unchanged; current approval follows docs/decisions.md. FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25). II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).  Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Earlier dated review/approval snapshots (including V-FINAL-RATIFICATION and the CP summary), verbatim Owner decisions and earlier validation receipts are historical and retained unchanged; their whole-Constitution pending/not-ratified wording is superseded only by FULL-CONSTITUTION-FINAL-RATIFICATION for principle/design approval. All other conditions, exclusions, technical blockers and execution statuses remain in force.
| Principle | Status |
|---|---|
| I. Minh bạch và quyền tham gia | APPROVED (I-01); full Constitution RATIFIED at principle/design level only |
| II. Tối thiểu dữ liệu và quyền riêng tư | RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (II.1–II.10); II.4 instructor confirmation SATISFIED — Owner attestation; Q1–Q5 OPEN; II.9 prior approval preserved; runtime NOT RUN; full Constitution RATIFIED at principle/design level only |
| III. An toàn, đồng ý, quyền hạn tối thiểu | RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (III.1–III.13 and 3A–3D; III-FINAL-RATIFICATION); technical gates OPEN; runtime NOT RUN; full Constitution RATIFIED at principle/design level only |
| IV. Kiểm thử trước và bằng chứng trung thực | RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (IV.1–IV.16 and 4A–4D; IV-FINAL-RATIFICATION); runtime NOT RUN; full Constitution RATIFIED at principle/design level only |
| V. Kiến trúc đơn giản, module rõ ràng | RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (V.1–V.16 and 5A–5D; V-FINAL-RATIFICATION); V.8/V.16 source <=500 lines/file and <=40 lines/function, small clear functions and reusable UI components; runtime NOT RUN; full Constitution RATIFIED at principle/design level only |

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

## II-10 — II.10: Thống kê DNS cho MVP
- Date: 2026-12-07 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — thống kê theo số truy vấn DNS cho MVP; xác nhận tiêu chí Top 10 tại Q5, chưa đóng Q5.
- Quyết định nguyên văn: “Review Nguyên tắc II: II.8 — Tiếp tục thảo luận; II.10 — Duyệt thống kê theo số truy vấn DNS cho MVP, xác nhận tiêu chí Top 10 tại Q5. Chỉ ghi nhận các nội dung được duyệt.”
- Baseline: `7e42c44467b7d37dbcbe44a755021cdf82a7bfe6`.
- Thống kê số truy vấn DNS quan sát được theo tên miền, phân biệt với thời lượng sử dụng ứng dụng; không suy diễn thời lượng website, lượt truy cập hoặc số trang xem. Giữ schema F3, không bổ sung Browser Extension hay thu thập dữ liệu ngoài phạm vi.
- F2 bắt buộc DNS proxy; F3 yêu cầu Top 10 tên miền nhưng không quy định metric. Xác nhận tiêu chí Top 10 tại Q5; không khẳng định giảng viên đã duyệt.
- Trace: FR-027/AC-027/T073/T080; không thêm ID hoặc test PASS.
- II.7 giữ nguyên; II.8/Deletion Generation chưa duyệt, Q4 mở; II.1–II.6, II.9 và III–V chờ duyệt. Không phê duyệt toàn bộ Constitution/Specification/Plan; không code, CI/deploy.

## II-08 — Hybrid Deletion Generation
- Date: 2026-12-07 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — phương án II.8; Q4 OPEN.
- Quyết định nguyên văn: “chốt. Hybrid Deletion Generation”.
- Baseline: `b0376b9dba0541e4901c0b51218efc67967e7792`.
- Hybrid Deletion Generation: mỗi trẻ có generation hiện hành và deleted_through (mốc xóa UTC do Server xác định); không lưu nhiều phiên bản lịch sử, không thêm trường vào ActivityEvent. Server tăng generation và cập nhật mốc xóa không lùi trong giao dịch xóa. Agent nhận trạng thái mới trước upload, loại dữ liệu trước hoặc tại mốc xóa, chỉ chuyển sự kiện mới được xác minh đáng tin cậy sang lô thế hệ hiện hành. Server kiểm tra độc lập generation, cutoff, thời hạn 90 ngày, scope và idempotency. Dùng mốc giờ Server đã xác thực kết hợp monotonic clock và kiểm tra sai lệch; không chuyển sự kiện nếu không chứng minh được nằm hoàn toàn sau mốc xóa (kể cả khoảng thời lượng vắt qua mốc, reboot, mất anchor hoặc clock rollback). Không cam kết giữ mọi dữ liệu mới khi thời gian không đáng tin. Hiển thị ACK từng thiết bị; chỉ xác nhận hoàn tất khi Server và tất cả Agent liên quan đã xác nhận. Không cho backup/retry làm hồi sinh dữ liệu; chi tiết backup, TTL metadata, audit/consent, quota, phạm vi xóa và protocol/clock tolerance chờ Q4. Không lưu nội dung hoạt động trong metadata chống hồi sinh.
- Trace: F3, FR-029/AC-029/T075/T082 và offline sync FR-012. II.7, II.10 giữ nguyên, Q5 mở. II.1–II.6, II.9 và III–V chưa duyệt; không phê duyệt toàn bộ Constitution. Chưa triển khai hoặc kiểm thử.

## II-2A — Phạm vi thu thập và cấu trúc dữ liệu
- Date: 2026-12-07 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — II.1, toàn bộ đề xuất II.2, II.3.
- Quyết định nguyên văn: “Review 2A — II.1: Duyệt; II.2: Duyệt toàn bộ phương án đề xuất; II.3: Duyệt. Chỉ ghi nhận các nội dung được duyệt, đồng bộ tài liệu GitHub, chưa phê duyệt toàn bộ Nguyên tắc II.”
- Baseline: `a225d4368f9fdafd3777bb0ffb2da4cd0d13caf3`.

II.1: phân loại A (ActivityEvent, tối đa 90 ngày), B (xử lý tức thời: PID, đường dẫn executable chỉ để hash, SHA-256 ứng dụng kiểm tra, trạng thái lock/idle, DNS name đầy đủ chỉ để phân giải/đối chiếu F2; không lưu lịch sử các trường này), C (quản trị: tài khoản, thiết bị, fingerprint digest, policy gồm hash danh sách, audit IP thay đổi luật, metadata đồng bộ/xóa tối thiểu; inventory riêng, TTL chờ Q4). Thu thập tối thiểu ngay tại nguồn, kiểm tra trước lưu cục bộ, upload và ghi server; không dùng bảng phụ để mở rộng theo dõi.

II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo quota hoạt động thiết bị riêng, không cộng thời lượng trùng. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.

II.3: không triển khai đọc nội dung tài liệu/tin nhắn/email, title, full URL, keystroke, screenshot, lịch sử trình duyệt, clipboard, microphone/webcam hoặc giải mã HTTPS để giám sát. Kiểm soát nhiều lớp từ source, privacy boundary, cache, transport, server đến audit; lỗi chỉ log mã lỗi, thời điểm, component và scope tối thiểu; không log nguyên payload, debug/crash dump hoặc backup chứa nội dung bị cấm. Test bằng fixture giả lập và review source/dependencies, DB/cache/log/traffic/backup, không thử trẻ thật.

- Trace: FR-002/007/016/021/026, AC tương ứng và T008/019/033/039/044/049/071/078. 22 case 2A là case thiết kế dưới AC hiện có, không thêm FR/task. Giữ II.7/8/10; II.4–II.6, II.9, III–V, Q1–Q5 chưa duyệt. Không khẳng định giảng viên đã duyệt các diễn giải kỹ thuật; không triển khai hoặc test.

## II-2C — Bảo mật và minh bạch
- Date: 2026-12-07 (Asia/Ho_Chi_Minh).
- Status: APPROVED BY OWNER — toàn bộ phương án II.5.1–II.5.9 và II.6.1–II.6.6.
- Quyết định nguyên văn: “Review 2C — II.5: Duyệt toàn bộ phương án; II.6: Duyệt toàn bộ phương án. Chỉ ghi nhận các nội dung được duyệt, đồng bộ tài liệu GitHub, chưa phê duyệt toàn bộ Nguyên tắc II.”
- Baseline: `70197994bf99ac3fd41ae57cf52bc14db3eafece`.

II.5.1–II.5.9: chọn Argon2id với salt riêng, mật khẩu tối thiểu 10 ký tự, khóa tài khoản 15 phút sau 5 lần sai và rate limit theo IP. Session 12h, cookie HttpOnly/Secure/SameSite=Lax, logout thu hồi phía server, CSRF cho thao tác ghi bằng session. Agent credential độc lập, access 15 phút gắn device_id, thu hồi thiết bị và Refresh Token Rotation: token cũ không dùng lại sau rotation; Server lưu digest/hash, Agent bảo vệ refresh credential bằng DPAPI. TLS 1.2+ với xác minh chứng chỉ và certificate pinning, không fallback không an toàn. AES-256-GCM cho trường nhạy cảm, nonce không lặp với cùng khóa, thư viện chuẩn; khóa Server từ môi trường và khóa Agent bảo vệ DPAPI theo danh tính Service kết hợp ACL, hai khóa độc lập, không hardcode. Không lưu password/token/key thô trong DB server hoặc log/source. Mã hóa subject ứng dụng/miền, định danh cá nhân nhạy cảm, yêu cầu/phản hồi, trường audit nhạy cảm gồm IP; các ID/thời điểm dùng truy vấn vẫn cần bảo vệ ACL/quyền truy cập và mã hóa ổ đĩa nếu có. Giải mã/tổng hợp trong bộ nhớ sau khi kiểm tra scope, không tạo lịch sử plaintext. RBAC parent/child-view/admin + ownership tại tầng truy vấn (IDOR), thiết bị chỉ scope đã ghép; parent quản lý con mình; child-view chỉ xem dữ liệu/chính sách/audit của mình và gửi yêu cầu; admin ứng dụng quản trị theo nhiệm vụ, mặc định không xem lịch sử hoạt động, sửa luật hay xóa dữ liệu. Windows Standard User không được ghi cấu hình/cache ProgramData, SYSTEM/Administrators được ghi, giữ quyền gỡ bình thường. TOTP vẫn BONUS. Không tuyên bố chống được OS Administrator hoặc Server đã bị xâm phạm. Chi tiết key lifecycle, pin rotation, refresh TTL/rotation recovery, xác thực child-view và danh mục field mã hóa chính xác chờ Q4/Plan và II.9.

II.6.1–II.6.6: Shared Report Engine/hợp đồng báo cáo chung cho parent và child-view đúng scope, cùng dữ liệu đã đồng bộ, kỳ báo cáo và múi giờ; khác cách trình bày và quyền thao tác. Child UI thân thiện, xem ngày/tuần, top 10 ứng dụng, top 10 miền theo số truy vấn DNS (II.10, tiêu chí Q5), số lần/lý do chặn, yêu cầu/phản hồi, chính sách và audit gồm actor, ts, IP nguồn thay đổi luật, giá trị cũ/mới. Không thu thập thêm dữ liệu. Khi offline hiển thị rõ last sync và tách dữ liệu cục bộ chưa đồng bộ khỏi snapshot đồng bộ gần nhất; không hứa bằng nhau tức thời; so sánh parity trên cùng dữ liệu hợp lệ đã đồng bộ, hội tụ sau sync thành công. Áp dụng retention II.7 và Hybrid Deletion II.8 trước khi hiển thị/đồng bộ; invalidate/recompute aggregate/cache để không hồi sinh dữ liệu; không giữ plaintext history phục vụ báo cáo. Chi tiết cache, offline scope/xác thực và timezone/multi-device/Top 10 chờ Q4/Q5/Plan.

- 30 case 2C mapped vào AC/task hiện có; không thêm FR/AC/task ID. II.4 và II.9 pending; I và các phần II đã duyệt trước giữ nguyên; III–V, Q1–Q5 vẫn mở. Chưa hiện thực, CI, deploy hoặc native acceptance; không thay thế xác nhận giảng viên.

## II-2B — Discussion update (2026-12-07)
- Status: DISCUSSION ONLY — II.4 chưa được Owner phê duyệt; không thay đổi Constitution v0.1.6 hoặc yêu cầu/AC/task.
- Ý kiến nguyên văn: “gửi dữ liệu đến bên thứ 3 ở đây là một tổ chức khác, còn các điểm cần thiết để triển khai thì bắt buôc phải có như deploy BE lên cloud, lưu database lên các service lưu trữ, phân giải DNS ....”
- Owner yêu cầu tiếp tục thảo luận, chỉ ghi nhận phê duyệt đã có; không ratify toàn bộ II. Baseline: `25e55b3b6344dbd3d6203621b501ad17e30bd12e`.
- Cách hiểu đang thảo luận: phân biệt nhà cung cấp hạ tầng xử lý theo mục đích vận hành OGK với bên nhận dữ liệu để sử dụng cho mục đích độc lập (quảng cáo, analytics hành vi, bán/chia sẻ, huấn luyện AI). Không mặc định cấm cloud hosting/database/storage hoặc phân giải DNS; cũng không mặc định cấp quyền cho mọi nhà cung cấp hay coi họ không phải bên thứ ba.
- Căn cứ đề bài: trang 2 danh mục cấm gửi dữ liệu tới dịch vụ bên thứ ba; trang 3 cho phép LAN hoặc VPS lab, yêu cầu SQLite/WAL + SQLAlchemy; F2 trang 6 yêu cầu DNS proxy. Không có ngoại lệ rõ ràng cho xử lý thuê ngoài, managed DB hoặc public DNS. Cần xác nhận cách hiểu với giảng viên trước khi chọn nhà cung cấp có xử lý dữ liệu và trước nghiệm thu Internet; không tự đổi stack DB.
- Phương án cần review tiếp (chưa duyệt): cloud BE và SQLite trên persistent storage do nhóm kiểm soát; managed DB/storage nếu tương thích stack và phạm vi được xác nhận; DNS upstream cấu hình rõ chỉ phục vụ phân giải, không đính kèm định danh hoặc event history, không fallback ngoài cấu hình; hạn chế telemetry, kiểm soát egress của OGK, mã hóa/phân quyền/retention/hybrid deletion và backup; không làm ảnh hưởng NT6. Lab cô lập dùng cho test, không mặc định là chế độ vận hành duy nhất. Nhà cung cấp, lưu log, retention và xóa bản sao cần review II.9/Q4/Plan; DNS nghiệm thu Q3.
- Giữ nguyên II.1–II.3, II.5–II.8, II.10 MVP đã duyệt (8/10); II.4 và II.9 chưa duyệt, Q1–Q5 mở. Không triển khai, CI hoặc deploy.

## II-2B — Railway deployment review (2026-12-07)
- Status: DISCUSSION ONLY — không phê duyệt II.4, không đổi Constitution v0.1.6.
- Ý kiến nguyên văn: “Cloud sẽ dùng triển khai Source BE và database SQLite và SQLAlchemy triển khai qua railway. đánh giá phương án này có gì mâu thuẫn với đề bài ko”.
- Baseline: `a450337fdedec8bf03109951f22e07bed7b3e41d`.
- Đối chiếu nguồn đề bài trang 1–3, 6–7: Python 3.11+, FastAPI/Uvicorn, SQLite/WAL, SQLAlchemy, LAN hoặc VPS lab; HTTPS/TLS 1.2+, certificate pinning, AES-GCM, retention 90 ngày và xóa cả Server/Agent. Railway PaaS tương thích stack và mô hình server từ xa về kỹ thuật, nhưng đề bài không nêu rõ PaaS/provider processing là ngoại lệ cho danh mục cấm gửi dữ liệu tới dịch vụ bên thứ ba. Xác nhận giảng viên về cách hiểu trước triển khai ngoài lab; chỉ dữ liệu giả lập và môi trường có đồng ý.
- Phương án đang review (chưa duyệt): một Railway service chạy FastAPI/Uvicorn, một persistent volume mount /data, SQLAlchemy URL sqlite:////data/openguard.db, SQLite WAL; DB/WAL/SHM trên cùng volume; migration/runtime init sau mount, không lưu DB trong git/build image/ephemeral filesystem, không public DB. Một replica và ban đầu một Uvicorn worker; kiểm thử contention, transaction, restart/redeploy và idempotency. Railway volumes không hỗ trợ replicas và có downtime khi redeploy; Agent dùng offline queue và hybrid sync. Không bật Serverless/app sleep để hỗ trợ heartbeat 60s và WS command <5s; cần đo latency thực, policy <=60s, không cam kết uptime. DNS proxy vẫn tại Windows, upstream chưa chốt.
- Bảo mật: Railway public edge kết thúc TLS, hỗ trợ TLS 1.2/1.3 và WebSocket; chứng chỉ được thay định kỳ. Cần thiết kế pinning và cập nhật pin xác thực, kiểm thử sai pin/rotation, không bỏ certificate validation/pinning; nếu yêu cầu TLS tới chính OGK process thì cần phương án khác hoặc xác nhận giảng viên về edge. Xác minh IP nguồn tin cậy cho audit/rate limit; AES-256-GCM cấp ứng dụng, khóa trong variables riêng, không log dữ liệu/credential, RBAC, tối thiểu quyền Railway project. Nhà cung cấp vẫn có thể xử lý dữ liệu và dùng subprocessors; DPA không chứng minh đã ký hay bảo mật tuyệt đối. Kiểm kê provider/log/region/access trong II.9/Q4/Plan.
- Backup: Railway volume snapshot có thể gồm SQLite cũ; tài liệu công bố lịch daily giữ 6 ngày, weekly 27 ngày, monthly 89 ngày; restore tạo volume mới và giữ volume cũ. TTL snapshot không tự bảo đảm F3 hoặc xóa ngay theo yêu cầu. Đề xuất không bật backup chứa activity trước khi chốt Q4; nếu dùng cần quản lý bản sao, xóa/expiry, restore fence với deletion watermark/generation không rollback cùng snapshot, kiểm tra WAL/SHM, tuyệt đối không hồi sinh dữ liệu. Không đổi yêu cầu II.7/II.8.
- Tiêu chí đề xuất cho Plan (NOT RUN): deploy/redeploy persistence, WAL/concurrency, TLS/pin rotation, WS latency và heartbeat, mất kết nối/recovery, review provider log và quyền truy cập, xóa 90 ngày/manual + restore không hồi sinh. Không tự đổi stack hay chọn plan/region/domain; chưa tạo Railway project, chưa deploy, chưa chạy CI/test.
- Nguồn kỹ thuật Railway kiểm tra ngày 2026-12-07: https://docs.railway.com/volumes ; https://docs.railway.com/volumes/reference ; https://docs.railway.com/volumes/backups ; https://docs.railway.com/networking/public-networking/specs-and-limits ; https://docs.railway.com/networking/edge-networking ; https://docs.railway.com/deployments/serverless ; https://railway.com/legal/dpa .
- II.4 DISCUSSION, II.9 PENDING; 8/10 nội dung II đã duyệt trước giữ nguyên, Q1–Q5 OPEN.

## II-2B — Certificate pinning clarification (2026-12-07)
- Status: DISCUSSION ONLY — II.4 chưa duyệt; giữ II.5/FR-038 đã duyệt, Constitution v0.1.6.
- Ý kiến nguyên văn: “Certificate Pinning đề bài yêu cầu ntn?”
- Baseline: `982f9b54bf3b46609aa57df5bce8a191defd5d3c`.
- Nguồn đề bài trang 7, F5, Kênh truyền (bản trích xuất dòng 280–282): “TLS 1.2+ (có thể dùng CA tự ký trong môi trường phòng lab); agent ghim chứng chỉ (certificate pinning) và từ chối kết nối khi không khớp.” Đây là yêu cầu bắt buộc đối với Agent; CA tự ký lab tùy chọn; không chỉ định thuật toán, loại pin, rotation, hoặc yêu cầu TLS termination trực tiếp tại tiến trình backend.
- FR-038/AC-038, 2C-08 hiện giữ nguyên: kiểm tra TLS >=1.2, pin đúng/sai, không downgrade hoặc bỏ pin khi lỗi. Không coi TLS/CA validation đơn thuần là pinning.
- Railway docs xác minh ngày 2026-12-07: Public HTTPS edge dùng Let's Encrypt ECDSA, chứng chỉ 90 ngày, tự renew khi còn 30 ngày, không hỗ trợ external SSL certificate ở Public HTTPS Networking; TLS kết thúc tại edge. Không có cam kết giữ nguyên public key qua renewal trong tài liệu đã kiểm tra. Pin leaf fingerprint dễ demo nhưng đổi khi cert đổi; pin SHA-256 SPKI của leaf bền hơn nếu key giữ nguyên, vẫn có thể đổi. Cả hai phải bổ sung vào kiểm tra CA/hostname/hạn chứng chỉ chuẩn, với pin provision qua kênh quản trị đáng tin; không tự học pin mới từ kết nối bị từ chối.
- Đề xuất thảo luận, chưa duyệt: Railway public HTTPS + leaf SHA-256 pin cho lab/MVP, cập nhật có xác thực qua quản trị/Agent release trước hoặc sau rotation; SPKI + backup pin nếu giảng viên chấp nhận và xác minh được key lifecycle. Pin áp dụng trên chính HTTPS/WSS connection trước gửi credential/event. Pin mismatch đóng kết nối, báo lỗi tối thiểu rõ ràng, offline queue và policy theo Q2 đã/chờ duyệt, không fallback HTTP hoặc TLS không pin. Nếu yêu cầu end-to-end TLS tới OGK process hoặc ổn định key do nhóm quản lý, đánh giá TCP Proxy + TLS termination tại ứng dụng/reverse proxy riêng; chưa xác minh khả năng triển khai thực tế, không chọn thêm kiến trúc.
- Kiểm thử đề xuất cho Plan: pin đúng + TLS chuẩn, cert hợp lệ cùng hostname nhưng sai pin (lab CA test), TLS cũ, cert hết hạn/hostname sai, cả REST và WSS, rotation được ủy quyền, offline sync/recovery, không gửi secrets hoặc event khi mismatch. NOT RUN.
- Nguồn ngoài: https://docs.railway.com/networking/public-networking/specs-and-limits ; https://docs.railway.com/networking/domains/working-with-domains ; https://docs.railway.com/networking/edge-networking ; https://docs.railway.com/networking/tcp-proxy ; https://cheatsheetseries.owasp.org/cheatsheets/Pinning_Cheat_Sheet.html .
- II.4 DISCUSSION, II.9 PENDING, 8/10 approved trước giữ nguyên; Q1–Q5 OPEN. Không tạo Railway project/deploy, không hiện thực hoặc kiểm thử.

## II-2B — Cloud Lab infrastructure selection (2026-12-07)
- Status: OWNER SELECTED RAILWAY CLOUD LAB ONLY — II.4 DISCUSSION, II.9 PENDING.
- Quyết định nguyên văn: “sử dụng Railway làm cloud lad” (Cloud Lab).
- Baseline: `9a5eaa81f3a2013ce42f4be88f8ddc3e0a8f1f59`.
- Owner chốt Railway làm Cloud Lab cho OGK-Server (FastAPI/Uvicorn, Python 3.11+, SQLite + WAL + SQLAlchemy, persistent volume). Giữ khả năng chạy Local/LAN bằng cùng source, chỉ khác cấu hình môi trường, để phát triển và nghiệm thu theo đề bài. Railway là PaaS, không phải VPS truyền thống; cần xác nhận giảng viên chấp nhận PaaS thay VPS lab và ranh giới xử lý dữ liệu bên ngoài. Chỉ dữ liệu giả lập trong lab có đồng ý; không deploy production. Phương án kỹ thuật dự kiến: 1 service/replica, volume /data cho SQLite/WAL/SHM, không public DB; xác minh persistence, concurrency, HTTPS/WSS, TLS >=1.2, pinning trên Agent và rotation, heartbeat 60s, policy <=60s, command <5s, reconnect, retention/Hybrid Deletion và backup/restore. Chi tiết cấu hình, chi phí/gói, vùng, domain, provider logs/access, DNS upstream, vòng đời pin và backup chưa được chốt; Q1–Q5 vẫn OPEN. Quyết định chỉ lựa chọn hạ tầng Cloud Lab, không phê duyệt II.4 hoặc II.9, không phê duyệt toàn bộ Constitution/Plan; không tạo project, deploy, CI hoặc chạy test.

## II-2B — Owner approval (2026-12-07)
- Status: APPROVED BY OWNER — II.4.1–II.4.10 theo phương án điều chỉnh, có điều kiện xác nhận giảng viên; Cloud Backup không thuộc MVP.
- Quyết định nguyên văn: “Review 2B — II.4: Duyệt toàn bộ phương án điều chỉnh II.4.1–II.4.10, xác nhận phạm vi hạ tầng với giảng viên. Ý kiến: notes: Cloud Backup khi triển khai sẽ không có chức năng này, người triển khai chịu trách nhiệm.. Chỉ ghi nhận các nội dung được duyệt, đồng bộ tài liệu GitHub, chưa phê duyệt toàn bộ Nguyên tắc II.”
- Baseline: `b82d30f1059400480d9c71dfaa78e6ba82fe2cfd`.

II.4.1–II.4.10: giữ nguyên Danh mục cấm của đề bài (không gửi dữ liệu tới dịch vụ bên thứ ba). Owner duyệt cách diễn giải có điều kiện: phân biệt hạ tầng kỹ thuật cần thiết cho OGK với tổ chức khai thác dữ liệu cho mục đích riêng. Railway Cloud Lab chạy OGK-Server (FastAPI/Uvicorn, Python 3.11+, SQLite WAL + SQLAlchemy trên Persistent Volume); giữ Local/LAN cùng source. DNS Resolver chỉ phục vụ phân giải tên miền được phép qua DNS proxy cục bộ; xử lý chặn trước khi forward, không đính kèm child_id, device_id, fingerprint, lịch sử hoặc credential; không fallback sang upstream ngoài cấu hình. Chỉ truyền dữ liệu tối thiểu cần thiết, dùng đúng mục đích đã xác nhận; không bán/chia sẻ dữ liệu, quảng cáo, analytics hành vi hoặc AI training bên ngoài. GitHub/CI/dependency tooling chỉ source, tài liệu, fixture giả lập và dữ liệu build cần thiết; không gửi lịch sử trẻ/secret. Tài nguyên tĩnh bên ngoài nếu cần phải được kiểm soát, không tracking; ưu tiên đóng gói cục bộ. Kiểm kê provider/luồng dữ liệu, mục đích, quyền, log, retention tại PRIVACY.md (II.9 chưa duyệt). AES-256-GCM, TLS 1.2+, certificate pinning, RBAC, 90 ngày và Hybrid Deletion giữ nguyên. Kiểm soát egress do OGK thực hiện theo allowlist, không mở rộng giám sát toàn máy hoặc ảnh hưởng NT6. Xác minh bằng test và review source, dependency, provider config và lưu lượng lab.

Điều chỉnh Owner về Cloud Backup: KHÔNG tích hợp tính năng Cloud Backup/Restore vào MVP, không có UI/API/lịch tự động sao lưu cloud hoặc tác vụ OGK gọi backup provider. Người triển khai chịu trách nhiệm cấu hình hạ tầng, kiểm tra backup/snapshot tự động của Railway hoặc bản sao do mình tạo, chính sách lưu/xóa, kiểm soát truy cập và phục hồi an toàn. Persistent Volume là lưu trữ chính, không phải tính năng backup. Không tự bật hoặc cấu hình backup chứa activity trong phạm vi OGK. Không miễn trừ II.7/II.8: nếu bản sao/snapshot tồn tại ngoài ứng dụng, không đưa database phục hồi vào hoạt động khi chưa xác minh retention, cutoff/generation hiện hành từ nguồn đáng tin không bị rollback cùng snapshot và không hồi sinh dữ liệu; khi không chứng minh được thì không phục hồi dữ liệu hoạt động cũ. Dùng fixture stale snapshot trong lab để kiểm chứng quy trình/gate, không xây Cloud Backup/Restore. Chi tiết trách nhiệm triển khai, snapshot mặc định/provider, TTL và restore fence vẫn OPEN tại Q4/II.9/Plan; chưa xác minh cấu hình Railway thực tế.

Owner duyệt II.4 có điều kiện xác nhận phạm vi hạ tầng với giảng viên (PaaS thay VPS lab và dữ liệu tối thiểu qua provider/DNS). Không coi Railway/DNS không phải bên thứ ba theo nghĩa tổ chức; không tuyên bố đã được giảng viên chấp nhận. Trước xác nhận, dùng Local/LAN/fixture an toàn cho phần nghiệm thu cần thiết; không tự mở rộng phạm vi xử lý ngoài lab. Chỉ dữ liệu giả lập và môi trường có đồng ý. Provider DNS, pin rotation/TLS termination, gói/vùng/domain, provider log và cấu hình triển khai chưa chốt. Q1–Q5 OPEN. II.9, III–V và toàn bộ Constitution/Plan chưa duyệt; không triển khai/CI/deploy.

- 12 case 2B theo review cuối cùng thay cho danh sách đề xuất 20 case trước đó; điều chỉnh 2B-10 theo phạm vi backup ngoài sản phẩm. Map vào AC/task hiện có; 44 FR, 44 AC, 90 task không đổi. Không phê duyệt toàn bộ II. Không có runtime PASS.

## II-2D — Storage scope clarification (2026-12-07)
- Status: DISCUSSION ONLY — II.9 PENDING, new retention periods not approved.
- Ý kiến nguyên văn: “Mỗi trường đang nói ngữ cảnh hiện tại là railway đúng ko?”; Retention: “Chưa chốt các thời hạn mới, review riêng tại Q4.”
- Baseline: `0422fb94a09338090ae6d0094c0d267c51598603`.
- Review 2D covers the entire OGK system, not only Railway. Owner asks to clarify storage/processing location for each field and explicitly leaves new retention periods to Q4. Proposed inventory refinement (not approved): split server canonical SQLite on Railway persistent volume (or Local/LAN), Windows Agent local SQLite cache/outbox/current policy/quota and DPAPI-protected credentials, RAM-only data, browser session/view state, and external provider processing (Railway edge/variables/logs and configured DNS resolver). Distinguish authoritative record, replicated/cache subset, transient processing, and recipient; do not copy whole server tables to Agent. Parent auth/hash, enrollment, server session and refresh digest are server-side; Agent holds only own scoped credentials and minimal state; ActivityEvent may be both server and local, subject to II.7/II.8; LocalTimeAnchor is agent-local; provider metadata and actual physical persistence remain to verify in Plan/implementation. Exact per-field location/access, deletion propagation, cache TTL, provider logs and all proposed new retention periods remain review items. No new schema, provider choice, retention, or II.9 approval. No Cloud Backup feature; retain existing II.4 conditional approval and II.7/II.8. Q1–Q5 OPEN; Constitution v0.1.7 unchanged, 9/10 II items Owner-approved, no full ratification or deploy/CI/test.

## II-2D.1 — Railway Server Data Inventory approval (2026-12-07)
- Status: PARTIAL REVIEW — 2D.1 A–J APPROVED BY OWNER; quota B selected; II.9 not fully approved.
- Quyết định nguyên văn: “Review 2D.1 — Railway Server Data Inventory. Duyệt các mục: A — 14 thực thể logic; B — ActivityEvent đúng 7 trường; C — Metadata kỹ thuật tối thiểu; D — Kiểm kê cấu trúc lồng nhau; E — Mã hóa và phân quyền; F — Không tạo lịch sử trùng lặp; G — Xóa SQLite và WAL; H — Privacy Quality Gate; I — Không Cloud Backup; J — Retention chờ Q4. Ý kiến: Phương án B — Quota chung theo trẻ. Chưa chốt retention mới, giữ Q4 OPEN. Chỉ ghi nhận nội dung đã duyệt, đồng bộ GitHub, chưa phê duyệt toàn bộ II.9 hoặc Nguyên tắc II.”
- Baseline: `61f0d5439c8dedc6ff15f98e77b442f4414dfa40`.

Review 2D.1 A–J được Owner duyệt về thiết kế inventory Server: (A) giữ 14 thực thể logic Railway/Local-LAN, chưa chốt số bảng vật lý; (B) giữ đúng 7 field/9 type ActivityEvent; (C) đặc tả metadata kỹ thuật tối thiểu có mục đích; (D) kiểm kê từng thuộc tính lồng nhau (policy/consent/receipt); (E) AES-256-GCM cho field nhạy cảm, Argon2id/digest đúng mục đích, RBAC/ownership, không plaintext secret; (F) không tạo lịch sử heartbeat hoặc báo cáo trùng lặp; (G) kiểm soát xóa SQLite, WAL/SHM và dữ liệu phục hồi; (H) Privacy Inventory Quality Gate đối chiếu model, migration, schema, API và PRIVACY.md, fail khi thiếu mục đích/retention/quyền hoặc field chưa duyệt; (I) không phát triển Cloud Backup/Restore, người triển khai chịu trách nhiệm bản sao; (J) không chốt retention mới, Q4 OPEN. Inventory theo vị trí lưu/xử lý, luồng dữ liệu, quyền, bảo vệ và cơ chế xóa. Các tên field vật lý, candidate metadata, lựa chọn SQLAlchemy Core/rowid, pragma secure_delete/checkpoint/VACUUM, TTL và cấu trúc lồng nhau chi tiết vẫn cần Plan/Q4 review, không tự coi đã duyệt triển khai. Không cam kết xóa vật lý tuyệt đối khỏi hạ tầng/snapshot.

Q5 — Owner chọn phương án B: quota chung theo trẻ (một hạn mức ngày thường/cuối tuần cho một Child, chia sẻ giữa tất cả Device đã ghép của Child), thay thế đề xuất quota riêng mỗi thiết bị cho MVP. Đề bài F4 yêu cầu 1 phụ huynh:n trẻ:m thiết bị, F1 hạn mức theo ngày; không quy định phương thức gộp quota, nên đây là quyết định sản phẩm của Owner, không phải yêu cầu nguyên văn giảng viên. Không cấp lại toàn bộ quota chỉ vì đổi máy; không để mỗi thiết bị mặc định có một quota độc lập. Server quản lý phạm vi quota theo child, Agent báo trạng thái sử dụng đúng device; không lưu lịch sử heartbeat hoặc thêm trường ActivityEvent. Chưa chọn cách tính khi dùng đồng thời (tổng device-seconds hay hợp khoảng thời gian), phân bổ/lease/reservation, chống tranh chấp và double debit, quota còn lại khi offline hoặc reconnect, clock rollback/restart, thay đổi policy/cộng giờ, reset theo múi giờ, tương tác xóa hoạt động với quota đang dùng, phạm vi lệnh khóa và ngoại lệ NT6. Q5 vẫn OPEN cho thiết kế kỹ thuật/tiêu chí nghiệm thu và cách tính report nhiều máy/Top 10; Q1/Q2/Q4 liên quan vẫn OPEN. Không cam kết quota chính xác trong offline nhiều thiết bị cho tới khi chốt và kiểm thử giao thức. Không thay đổi 7 trường hoạt động.

Trạng thái lịch sử tại thời điểm duyệt 2D.1 — II.9 PARTIAL REVIEW: chỉ 2D.1 A–J được duyệt; 2D.2 Windows Agent, 2D.3 Transient/Transport, 2D.4 Infrastructure Provider chưa review/duyệt. Không phê duyệt toàn bộ II.9, Nguyên tắc II, III–V, Constitution/Spec/Plan. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab được phép. Không chạy implementation, CI, deploy, test hoặc speckit-analyze.

- 22 cases 2D.1 mapped into existing AC/tasks; no runtime PASS. Q5 proposal A superseded by B, implementation unresolved.

## II-2D.2 — Windows Agent Data Inventory approval (2026-12-07)
- Status: PARTIAL REVIEW — 2D.2 A–J APPROVED BY OWNER; offline cached remaining quota selected; II.9 not fully approved.
- Quyết định nguyên văn: “Review 2D.2 — Windows Agent Data Inventory. Duyệt các mục: A — SQLite Local, Core Service và ACL; B — 12 nhóm dữ liệu logic tối thiểu; C — Device Binding và Policy Cache; D — ActivityEvent và Outbox; E — DPAPI, AES-GCM và IPC; F — Quota chung theo trẻ, giữ Q5 OPEN; G — Retention và Hybrid Deletion Local; H — Báo cáo offline tối thiểu; I — Không lưu dữ liệu cấm hoặc Cloud Backup; J — Privacy Quality Gate, giữ Q4 OPEN. Ý kiến: Quota chung theo trẻ, nếu device offline thì cho phép sử dụng max thời gian con lại dã lưu, chấp nhận trẻ sài ofline nhiều máy quá thừoi hạn. . Chưa chốt retention mới Q4 hoặc thuật toán quota Q5. Chỉ ghi nhận nội dung được duyệt, đồng bộ GitHub, chưa phê duyệt toàn bộ II.9 hoặc Nguyên tắc II.”
- Baseline: `3092bdb2db47f8cd2c1fed5c378ea42d4250b6b9`.

Review 2D.2 A–J được Owner duyệt ở mức thiết kế inventory Agent: (A) Core Service LocalSystem quản lý SQLite trong ProgramData, Status UI/Child Dashboard Standard User nhận dữ liệu qua IPC xác thực và đúng scope, ACL hạn chế đọc/ghi DB/WAL/SHM/secret; giữ I-01, gỡ bình thường; (B) 12 nhóm logic L01–L12, chỉ lưu field/bảng thực sự cần, không chốt số bảng vật lý; (C) device binding tối thiểu, chỉ phiên Windows được phép, cache chính sách hợp lệ gần nhất, xác minh scope/version/integrity, không sao chép toàn bộ history Server; (D) đúng 7 field/9 type ActivityEvent, outbox metadata riêng, tham chiếu ổn định, tránh sao chép payload, retry idempotent; (E) AES-256-GCM cho field nhạy cảm, khóa Agent độc lập với Server, DPAPI theo danh tính Service kết hợp ACL, access token RAM, refresh credential được bảo vệ, IPC đúng phạm vi; (F) quota chung theo trẻ với ngoại lệ offline được chọn bên dưới, thuật toán Q5 OPEN; (G) 90 ngày từ ts, Hybrid Deletion local, đối soát trước upload, transaction xóa/outbox/cache, ACK sau commit, kiểm tra SQLite/WAL/SHM, không cam kết xóa vật lý tuyệt đối; (H) báo cáo offline tối thiểu, phân biệt snapshot đồng bộ và local pending, ưu tiên RAM, report_cache chỉ nếu cần qua restart; (I) không thu/lưu nội dung cấm, không lịch sử heartbeat/quota chi tiết, không Cloud Backup/Restore hoặc replica đầy đủ database Railway; (J) Privacy Inventory Quality Gate kiểm kê field/tệp/config/secret/metadata/schema, 30 case 2D.2, retention mới Q4 OPEN. Tên bảng, đường dẫn, trường ứng viên, Windows user binding cụ thể, IPC, stable event_ref, local journal mode/secure_delete/checkpoint/VACUUM, cấu trúc lồng nhau, khóa/credential lifecycle và TTL còn phải đặc tả và nghiệm thu, không mặc nhiên phê duyệt schema vật lý. Không tuyên bố ngăn OS Administrator hoặc xóa mọi dấu vết SSD/pagefile/snapshot.

Q5 B — OFFLINE CACHED REMAINING QUOTA (Owner selected 2026-12-07, 2D.2): online vẫn quota chung theo Child, không cấp một hạn mức ngày độc lập cho mỗi Device. Khi device offline, cho phép dùng tối đa thời gian quota còn lại hợp lệ đã lưu từ lần xác nhận Server gần nhất cho kỳ quota tương ứng; trừ phần đã dùng cục bộ chưa được tính trong snapshot, không cộng lại cùng phần ngân sách do restart/reconnect lỗi/chuyển offline nhiều lần hoặc clock rollback. Đây là giới hạn sử dụng cục bộ dựa trên snapshot, không phải phần quota được Server giữ chỗ độc quyền. Owner CHẤP NHẬN tổng thời gian nhiều máy offline có thể vượt quota chung do cùng snapshot hoặc snapshot khác thời điểm; không yêu cầu reservation/lease chỉ để ngăn overrun trong trạng thái offline. Ví dụ minh họa: 90 phút/ngày, Server đã xác nhận dùng 70, hai máy cùng lưu còn 20; mỗi máy có thể dùng tối đa 20 offline, nếu sử dụng lần lượt thì tổng 110 phút, vượt 20. Phải hiển thị offline/last sync và không coi snapshot là số dư chung live. Khi kết nối lại phải xác thực Server, đối soát quota và dữ liệu hợp lệ, phản ánh thời gian thực đã dùng theo semantics Q5, không ghi trùng hoặc tự cấp lại quota; không âm thầm bỏ thời gian vượt để làm đẹp số liệu. Không tự chốt xử lý phần vượt, khấu trừ sang ngày sau, cách khóa/cảnh báo khi hết quota, reset qua ngày, trường hợp không có snapshot hợp lệ, đồng thời device-seconds vs union, đồng bộ/đối soát/atomicity, thay đổi luật/cộng giờ hay tương tác xóa lịch sử. Các mục này Q5/Q1/Q2/Q4 OPEN. Ngoại lệ offline không nới lỏng policy expiry Q2, NT6, I-01, TTL 90 ngày, Hybrid Deletion hoặc quyền scope. Không thêm trường ActivityEvent. Đây là lựa chọn sản phẩm của Owner, không phải yêu cầu nguyên văn đề bài; xác nhận với giảng viên nếu ảnh hưởng nghiệm thu.

Trạng thái lịch sử tại thời điểm duyệt 2D.2 — II.9 PARTIAL: 2D.1 và 2D.2 A–J đã được Owner duyệt; 2D.3 Transient/Transport và 2D.4 Infrastructure Provider còn pending. Không phê duyệt toàn bộ II.9, Nguyên tắc II, III–V, Constitution/Spec/Plan. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab được phép. Không thực hiện implementation, CI, deploy, test hoặc speckit-analyze.

- 30 cases 2D.2 mapped into existing AC/tasks; case 22 explicitly permits offline aggregate overrun within each cached limit. No runtime PASS.

## II-2D.3 — Transient & Transport Data Inventory approval (2026-12-07)
- Status: PARTIAL REVIEW — 2D.3 A–J APPROVED BY OWNER; 2D.4 pending; II.9 not fully approved.
- Quyết định nguyên văn: “Review 2D.3 — Transient & Transport Data Inventory. Duyệt các mục: A — RAM và dữ liệu tạm thời; B — IPC và quyền truy cập; C — DNS Proxy và quyền riêng tư; D — HTTPS/WSS và Certificate Pinning; E — Authentication, Enrollment và Token; F — Heartbeat, quota chung và ngoại lệ offline; G — Policy, Command và ACK; H — ActivityEvent, Outbox và Hybrid Deletion; I — Report, Audit, Browser và Logs; J — Privacy Quality Gate, giữ Q4/Q5 OPEN. Giữ Q4/Q5 OPEN, chưa chốt schema payload vật lý. Chỉ ghi nhận nội dung được duyệt, đồng bộ GitHub, chưa phê duyệt toàn bộ II.9 hoặc Nguyên tắc II.”
- Baseline: `a78635bd507492646133a0d83f2759848b2c1eb8`.

Review 2D.3 A–J được Owner duyệt ở mức nguyên tắc và inventory giao tiếp: (A) dữ liệu RAM tối thiểu theo mục đích, không tạo lịch sử từ PID/path/hash/idle/session/full DNS qname hoặc debug dump; (B) IPC xác thực theo danh tính/phiên Windows, đúng binding, allowlist thao tác, không tiết lộ bí mật, không tin scope tự khai; ưu tiên đánh giá Named Pipe có ACL nhưng chưa chọn giao thức; giữ visibility gate I-01; (C) DNS proxy cục bộ, lọc trước khi forward, resolver đã cấu hình, không đính kèm định danh OGK hoặc metadata không cần thiết, không fallback trái phạm vi, chỉ ghi nhận ActivityEvent DNS khi có căn cứ phạm vi trẻ; quy kết DNS theo phiên và upstream còn cần nghiệm thu Q3/Plan/2D.4; không đọc nội dung tìm kiếm hay giải mã HTTPS để giám sát; (D) TLS >=1.2, CA/hostname/hạn chứng chỉ và pinning trên chính HTTPS/WSS connection trước khi gửi credential/payload, reject mismatch, không downgrade/tự học pin mới; (E) auth/enrollment/refresh theo yêu cầu F5 và II.5, code 8 ký tự/10 phút, consent, fingerprint tối thiểu, token riêng Agent, rotation, no raw secrets in logs/Server DB; (F) heartbeat 60 giây và quota chung theo trẻ, giữ ngoại lệ offline cached remaining đã duyệt, chỉ trạng thái hiện hành, không lưu lịch sử heartbeat; (G) policy version/scope/integrity, remote command allowlist lock/unlock/add15, ACK thực tế, chống replay/expiry, kiểm tra hết hạn/thu hồi credential trên WSS, không cộng giờ trùng; (H) ActivityEvent đúng 7 field/9 type, batch envelope riêng, retry idempotent, Hybrid Deletion đối soát trước upload và ACK sau local commit; (I) request/report/audit đúng scope, structured request, minh bạch hai chiều, browser session/CSRF, không lưu secret/activity trong Web Storage/IndexedDB/service worker cache, no-store phản hồi nhạy cảm, dọn UI khi logout, log/error sanitize; (J) Privacy Quality Gate cho RAM/IPC/API/transport/browser/logs và field lồng nhau, 30 case 2D.3 theo review, Q4/Q5 OPEN.

Phê duyệt inventory/ngữ nghĩa, KHÔNG đóng băng JSON/OpenAPI/IPC message schema, tên trường vật lý, loại token, endpoint mới, HTTP error cụ thể, Named Pipe vs localhost, fingerprint, policy signing key/rotation, WSS re-auth protocol, DNS attribution/upstream, batch ACK semantics, clock proof, retry window, cache/log TTL, quota checkpoint/reconcile/đồng thời/reset hoặc cách xử lý phần vượt. Mọi ứng viên metadata chỉ triển khai nếu cần thiết và kiểm kê purpose/location/recipient/access/protection/retention/deletion; không thêm trường/type ActivityEvent. 2D.2 cached remaining quota giữ nguyên: mỗi thiết bị offline chỉ dùng số dư hợp lệ đã lưu trừ usage local chưa tính, chấp nhận tổng vượt do nhiều máy offline, không tái cấp số dư do restart/lùi đồng hồ; Q1/Q2/NT6/visibility/retention/Hybrid không bị nới lỏng. Không cam kết RAM không bao giờ xuất hiện trong pagefile/crash dump hoặc xóa tuyệt đối dữ liệu do trình duyệt/OS/người dùng tự lưu. Phạm vi hạ tầng và xác nhận giảng viên tại II.4 vẫn là điều kiện; provider thực tế review 2D.4. Không mở rộng phạm vi thu thập, theo dõi ẩn hoặc thực thi lệnh tùy ý.

Trạng thái lịch sử tại thời điểm duyệt 2D.3 — II.9 PARTIAL: 2D.1–2D.3 A–J đã được Owner duyệt; chỉ 2D.4 Infrastructure Provider còn pending trong các nhóm review. II.9 và toàn bộ Nguyên tắc II chưa được phê duyệt; III–V/Constitution/Spec/Plan chưa ratify toàn bộ. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab có đồng ý. Không implementation, CI, deploy, test hoặc speckit-analyze.

- 30 cases 2D.3 mapped to existing AC/tasks; NOT RUN. 2D.2 offline quota behavior unchanged; no new retention or payload schema approved.

## II-2D.4 — Infrastructure Provider Inventory approval (2026-12-07)
- Status: 2D.4 A–J APPROVED WITH E OUT OF SCOPE — final II.9 approval pending.
- Quyết định nguyên văn: “Review 2D.4 — Infrastructure Provider Inventory. Duyệt các mục: A — Railway Compute và Cloud Lab; B — SQLite Persistent Volume; C — Variables và quản lý khóa; D — Railway Edge, TLS và Pinning; E — Railway Logs và retention của provider; F — Không Cloud Backup, trách nhiệm người triển khai; G — DNS Resolver, chưa chọn nhà cung cấp; H — TLS Certificate Authority; I — GitHub, Actions và Package Registry; J — Provider Quality Gate, giữ Q4/Q5 OPEN. Ý kiến: Không cần quan tâm đến "E — Railway Logs và retention của provider". Giữ Q4/Q5 OPEN. Chỉ ghi nhận nội dung được duyệt, đồng bộ GitHub, chưa tự phê duyệt toàn bộ II.9 hoặc Nguyên tắc II.”
- Baseline: `01858047580611825edc0239780a7bc60af14178`.

Owner duyệt Review 2D.4 A–J với điều chỉnh phạm vi E theo ý kiến nguyên văn. (A) Railway Cloud Lab (FastAPI/Uvicorn, cùng source Local/LAN, dữ liệu giả lập, không public DB); (B) SQLite + SQLAlchemy trên Persistent Volume, bảo vệ DB/WAL/SHM, kiểm tra persistence/redeploy và retention/Hybrid Deletion; (C) biến môi trường cho khóa Server, ưu tiên đánh giá Sealed Variables, không hardcode/ghi log/đưa khóa vào SQLite, Git hoặc build image, kiểm soát quyền runtime/deploy và rotation; (D) Railway Edge kết thúc TLS tại endpoint public, Agent xác minh TLS>=1.2/CA/hostname/expiry/pin trên HTTPS/WSS thực tế, không coi Edge TLS là bằng chứng mã hóa end-to-end tới FastAPI, audit IP từ proxy tin cậy, rotation chờ Plan; (E) điều chỉnh ngoài phạm vi như bên dưới; (F) không Cloud Backup/Restore UI/API/job, người triển khai chịu trách nhiệm bản sao/snapshot và restore gate; (G) DNS Resolver chỉ nhận truy vấn được phép cần phân giải, không đính kèm định danh OGK hoặc dữ liệu dư thừa, không fallback trái phạm vi, chưa chọn resolver/upstream, kiểm tra NT6/SafeSearch/Q3; (H) CA nhận metadata cấp chứng chỉ, dùng tên miền chung không chứa định danh trẻ, CT logs và thời hạn CA là đặc tính hạ tầng, pin rotation chưa chốt; (I) GitHub private, Actions và registry chỉ source/tài liệu/build/fixture giả lập, quyền tối thiểu, không secret hoặc dữ liệu hoạt động thật trong Git/log/cache/artifact, dependency có version/hash phù hợp, không telemetry trái phép; (J) inventory provider và luồng dữ liệu, phân định trách nhiệm, Quality Gate, Q4/Q5 OPEN. Không tự chọn gói/vùng/domain Railway, DNS provider, TTL, khóa/token/pin rotation, cơ chế quota, hoặc thêm dịch vụ ngoài phạm vi.

Điều chỉnh E — Railway Logs và retention của provider: Owner ghi rõ “Không cần quan tâm đến \"E — Railway Logs và retention của provider\"”. Ghi nhận E là OUT OF SCOPE theo ý kiến Owner: không đưa quản trị, giám sát, cấu hình, đo thời hạn lưu, hoặc yêu cầu kiểm thử retention nội bộ Railway Logs thành chức năng hay gate nghiệm thu riêng của OGK; không chọn gói dựa trên retention log, không yêu cầu chứng minh xóa log do provider tự sinh. Chỉ giữ ghi chú minh bạch rằng provider có thể xử lý metadata/log theo chính sách riêng, không tuyên bố không có log hoặc đã xóa vật lý. Điều chỉnh này KHÔNG bãi bỏ II.1–II.8, NT2/F3/F4/F5, 2D.1–2D.3, hoặc nghĩa vụ không phát tán dữ liệu cấm: OGK vẫn sanitize stdout/stderr/build log/error, không ghi raw request/response, credential/key, activity/report/audit vào log vận hành; AuditEntry nghiệp vụ F4 giữ nguyên; giảm dữ liệu nhạy cảm trong URL/header và kiểm soát lookup do Backend tạo. Không triển khai log forwarding bên thứ ba. Các biện pháp kiểm soát dữ liệu do OGK phát sinh thuộc scope sản phẩm, không phải quản lý log của Railway. Case 2D.4-15 và -16 chỉ kiểm tra phần dữ liệu/log/lưu lượng do OGK kiểm soát; case 2D.4-17 loại khỏi nghiệm thu (OUT OF SCOPE, không PASS). Case 2B-08 và các yêu cầu log trước đây được hiểu theo phạm vi OGK kiểm soát, không yêu cầu kiểm chứng TTL hoặc truy xuất log nội bộ Railway. Retention dữ liệu nghiệp vụ 90 ngày và các TTL Q4 khác không đổi.

Cloud Backup vẫn không thuộc MVP. Persistent Volume là lưu trữ chính. Không tự bật backup chứa activity hoặc tạo backup service. Người triển khai chịu trách nhiệm bản sao hạ tầng, quyền, retention/xóa và restore gate; chỉ đưa database phục hồi vào hoạt động khi xác minh generation/cutoff hiện hành từ nguồn tin cậy không rollback cùng snapshot, áp dụng retention và chống hồi sinh; không chứng minh được thì không phục hồi activity cũ. Test bằng stale synthetic fixture, không xây tính năng restore. Không cam kết xóa vật lý tuyệt đối khỏi provider/SSD/bản sao.

Trạng thái lịch sử tại thời điểm duyệt 2D.4 — II.9 PARTIAL: 2D.1–2D.4 đã hoàn tất review từng nhóm và Owner duyệt phạm vi A–J (2D.4 E ngoài phạm vi theo Owner); chờ vòng tổng kết/phê duyệt II.9 riêng. KHÔNG tự phê duyệt toàn bộ II.9, Nguyên tắc II, III–V hoặc Constitution/Spec/Plan. Q1–Q5 OPEN, II.4 vẫn có điều kiện xác nhận giảng viên (PaaS/DNS và phạm vi hạ tầng). Chỉ dữ liệu giả lập trong lab có đồng ý. Chưa xác minh Railway Project/gói/vùng/domain/backup/permissions hoặc DNS provider thực tế; GitHub private đã xác minh, Actions permissions/cache chưa xác minh. Không implementation, CI, deploy, test hoặc speckit-analyze.

- 30 case IDs retained: 29 applicable NOT RUN, 2D.4-17 OUT OF SCOPE. 2D.4-15/-16 restricted to OGK-controlled data. No runtime PASS. No final II.9 ratification.


## II-2D-FINAL — Owner tiếp tục thảo luận (2026-12-07)
- Status: DISCUSSION OPEN — FINAL II.9 NOT APPROVED. Không phê duyệt toàn bộ Nguyên tắc II.
- Quyết định nguyên văn của Owner: “Final Privacy Inventory Review — II.9: Tiếp tục thảo luận, chưa duyệt. Giữ Q1–Q5 OPEN, không chốt schema vật lý, không Cloud Backup, Railway Logs ngoài phạm vi. Chỉ ghi nhận nội dung được duyệt, đồng bộ GitHub, chưa tự phê duyệt toàn bộ Nguyên tắc II.”
- Baseline review: `65a09bd98e3d0068e1f948e50d920dfe17243f4f`; Constitution v0.1.11 giữ nguyên.
- Giữ phê duyệt trước đây của bốn nhóm 2D.1–2D.4; mục 2D.4 E (Railway Logs và retention của provider) OUT OF SCOPE, không thay đổi bảo vệ log do OGK kiểm soát. II.4 vẫn có điều kiện xác nhận giảng viên. Quota chung theo trẻ và ngoại lệ offline đã duyệt tại 2D.1/2D.2 giữ nguyên. Retention ActivityEvent tối đa 90 ngày từ ts và Hybrid Deletion giữ nguyên; không Cloud Backup/Restore.
- Final review ghi nhận 44 FR, 44 AC, 90 task chưa hoàn thành; 112 case ID 2D.1–2D.4, 111 áp dụng NOT RUN và 1 OUT OF SCOPE (2D.4-17). Đây là kiểm tra liên kết tài liệu, không phải speckit-analyze hoặc runtime PASS.
- Các điều khoản II.9.1–II.9.10 tổng hợp, đề xuất chuẩn hóa PRIVACY.md, xử lý C01–C06 (mâu thuẫn câu chữ/phạm vi/traceability), tối giản trường ứng viên và các khoảng trống M01–M13 trong Final Review vẫn là nội dung thảo luận, chưa được Owner phê duyệt; không áp dụng các thay đổi thiết kế/tài liệu đó trong commit này.
- Q1–Q5 OPEN; không chốt schema vật lý, payload, thuật toán quota, TTL mới hay lựa chọn provider mới. Chỉ bổ sung biên bản quyết định chưa duyệt; không sửa Constitution, PRIVACY.md, Spec, Plan, Data Model, API Contracts, Tasks hoặc Traceability. Không triển khai, chạy test, CI, deploy hay thay đổi main.

## II-2D-FINAL-C — C01–C06 Owner approval and document alignment (2026-12-07)
- Status: C01–C06 APPROVED BY OWNER — documentation corrections only. Final II.9 remains DISCUSSION OPEN / NOT APPROVED.
- Quyết định nguyên văn: “Final Review II.9 — C01–C06: Duyệt các mục: C01 — Thống nhất phạm vi nhà cung cấp bên thứ ba; C02 — Loại quản lý Railway Logs khỏi phạm vi; C03 — Chuẩn hóa trạng thái phê duyệt lịch sử; C04 — Phân biệt retention đã duyệt và Q4; C05 — Thống nhất quyền tối thiểu của Admin; C06 — Bổ sung liên kết kiểm thử NT6. Thực hiện chỉnh sửa các mục đã duyệt và đồng bộ GitHub. Giữ Q1–Q5 OPEN, không chốt schema vật lý, không Cloud Backup, Railway Logs ngoài phạm vi, chưa phê duyệt toàn bộ II.9 hoặc Nguyên tắc II.”
- Baseline: `a96c592c7810667485c467aa3057e23782383b64`; Constitution v0.1.12 (chỉ chỉnh sửa tài liệu đã duyệt).

| ID | Phạm vi chỉnh sửa đã duyệt |
|---|---|
| C01 | Dẫn chiếu II.4 từ Constitution, PRIVACY.md và Plan; giữ nguyên yêu cầu đề bài và điều kiện xác nhận giảng viên. |
| C02 | AC-007, 2B-08 và T008 giới hạn log/dữ liệu do OGK kiểm soát; 2D.4-17 OUT OF SCOPE, không phải PASS. |
| C03 | Các snapshot trạng thái cũ được gắn nhãn lịch sử; bảng trạng thái đầu tài liệu này là nguồn trạng thái hiện hành. Không xóa hoặc thay nội dung quyết định nguyên văn. |
| C04 | ActivityEvent 90 ngày từ ts đã duyệt II.7; Q4 cho TTL khác và chi tiết xóa. |
| C05 | Quyền tối thiểu admin ứng dụng theo II.5/FR-041 nhất quán ở PRIVACY.md, Data Model, API Contracts và AC-041/T011; không cấp quyền mới. |
| C06 | Case 2D.4-22 giữ AC-023/T045 và bổ sung AC-006/T030, không tạo FR/AC/task/case ID mới. |

II.9 PARTIAL — bốn nhóm 2D.1–2D.4 đã được duyệt (2D.4 E ngoài phạm vi), C01–C06 đã duyệt và đồng bộ tài liệu; II.9 tổng thể vẫn DISCUSSION OPEN, chưa phê duyệt. Q1–Q5 OPEN; II.4 có điều kiện xác nhận giảng viên; không Cloud Backup/Restore; không chốt schema vật lý, payload hoặc thuật toán quota. Nguyên tắc II chưa được tổng duyệt; III–V chờ review.

- Các trường dư thừa, M01–M13, chuẩn hóa toàn bộ canonical inventory và phê duyệt tổng thể II.9.1–II.9.10 còn chờ thảo luận riêng; không thực hiện trong commit này. Giữ toàn bộ quyết định quota chung và ngoại lệ offline, Hybrid Deletion, ActivityEvent 7 trường/9 type, dữ liệu giả lập lab, không Cloud Backup. Không thay đổi cấu hình Railway/GitHub Actions, không triển khai, chạy test, CI/deploy hoặc speckit-analyze.

## II-2D-FINAL-DM — Data Minimization approval (2026-12-07)
- Status: DM01–DM08 APPROVED BY OWNER — design-level classification only. Final II.9 remains DISCUSSION OPEN / NOT APPROVED.
- Quyết định nguyên văn: “Final Review II.9 — Data Minimization: Duyệt các mục: DM01 — Phân loại trường Server; DM02 — Phân loại trường Agent; DM03 — Loại 4 trường X khỏi MVP mặc định; DM04 — RAM, credential, IPC và DNS tối thiểu; DM05 — Tối giản Transport/API; DM06 — Report, Cache và Outbox tối thiểu; DM07 — Metadata ứng viên chờ Q4/Q5/Plan; DM08 — Kiểm soát trường dữ liệu mới. Chỉ cập nhật nội dung được duyệt và đồng bộ GitHub. Giữ Q1–Q5 OPEN, chưa chốt schema vật lý, không Cloud Backup, Railway Logs ngoài phạm vi, chưa phê duyệt toàn bộ II.9 hoặc Nguyên tắc II.”
- Baseline: `851b8228902ddb5ca78a4d9212a5dc6b7ed63b4f`; Constitution v0.1.13.

| ID | Approved scope |
|---|---|
| DM01 | 80 Server rows classified K69/C6/M5/X0. |
| DM02 | 88 Agent rows classified K47/C28/M9/X4. |
| DM03 | Four X fields excluded from default MVP; no physical deletion; re-review if needed. |
| DM04 | Minimal RAM/credential/IPC/DNS/common metadata; correct processing boundaries. |
| DM05 | All 19 API groups classified; no frozen payload schema. |
| DM06 | Report computation, conditional caches, stable Outbox references where safe. |
| DM07 | Additional candidates remain conditional on Q4/Q5/Plan and mandatory semantics. |
| DM08 | No field implemented without justified purpose, protection, access, retention and applicable approval; AC-030/T076/T083. |

DM01–DM08 APPROVED BY OWNER (2026-12-07), design-level data minimization only. K = necessary semantic information/function at its permitted processing/storage location, not a separate physical column mandate; C = conditional, implement only with demonstrated need and approved design; M = merge/derive where safe, preserve required function, scope, evidence and transaction/retry invariants; X = exclude from default MVP, retain inventory decision history; K/C = composite entry with required core and optional metadata. Classification does not alter existing purposes/access/encryption/retention, approve a new physical field or payload schema, or waive mandatory requirements. 426 inventory rows classified by occurrence (80 Server, 88 Agent, 18 outside SQLite, 61 RAM/IPC/DNS/common protocol, 165 API, 14 browser/log); not unique physical columns. Server K69/C6/M5/X0; Agent K47/C28/M9/X4. Combined 168: K116/C34/M14/X4; 52 conditional/merge/exclusion candidates (30.95% design opportunity, not promised column reduction).

Exclude L01.enrolled_at, L06.allocation_id, L06.allocated_sec and L06.allocation_expires_at from default MVP. Keep rows as X for traceability, not required schema; reintroduction requires documented need and Owner review (allocation only if Q5 later justifies it; no mandatory reservation to prevent accepted aggregate offline overrun). Keep Server consent evidence and quota snapshot validity metadata. Keep exact 7 ActivityEvent fields and 9 types. K/C/M cannot expand collection/privilege or silently remove needed auth/revocation, dedup, ACK, time proof, quota, policy, F4 audit or NT6 safety. Preserve explicit child/device ownership, binding across re-enrollment, actual durable commit evidence and per-device deletion ACK. Deriving identity from authenticated credential does not omit scope checks. Derive server status only when actual durable outcome is provable. CSRF still required for applicable browser writes; login CSRF mechanism pending Plan. C for safe_subject/device association cannot remove required context of mistaken-block requests. Child/parent transparency unchanged.

DM06: Shared Report Engine computes required report fields from valid source in RAM when needed; no separate parent/child report histories or heartbeat history. Compute expiry/countdown from ts+90 days; report aggregations still use Q5 semantics, not DNS visit/time. L12 durable ReportCache conditional on justified offline restart need and expiry/generation validation; L09 request cache conditional on offline use, preserve pending requests and actual ACK. PolicyCache current valid policy only; local re-verification must not extend last authenticated sync/offline validity. Outbox references preferred over duplicate JSON only with stable refs, immutable retry content, transactional deletion and crash consistency. Keep current quota separate from activity history as a design concern, Q4/Q5 interaction unresolved. Cached remaining offline behavior unchanged: each device uses at most valid cached balance minus locally used unaccounted time, accept total multi-device offline overrun, no repeated allowance after restart or rollback. Warning/grace still satisfy F1/Q1; not frozen. Current time anchor only, no historical anchors. Keep F4 source IP, actor, time, old/new values; no activity/secret copy in operational logs.

II.9 subreviews 2D.1–2D.4, C01–C06 and DM01–DM08 approved separately; FINAL II.9 remains DISCUSSION OPEN / NOT APPROVED. M01–M13, canonical restructuring of PRIVACY.md, final Quality Gate review and overall II.9/Principle II ratification pending. Q1–Q5 OPEN; no physical schema, JSON/OpenAPI/IPC, TTL, resolver, key/pin rotation or quota algorithm selected. II.4 instructor confirmation conditional; synthetic consented lab only. No Cloud Backup/Restore; 2D.4 E Railway Logs/provider retention OUT OF SCOPE, preserve OGK-generated log sanitation, F4 audit and 90 days from ts. No implementation, test, CI, deployment or official speckit-analyze.

- PRIVACY.md annotated per row, 426 occurrences. No new FR/AC/tasks or runtime case IDs; no test run. C01–C06 remains unchanged; M01–M13 and canonical restructuring not yet approved.

## II-2D-FINAL-M — M01–M13 approved design directions (2026-12-07)
- Status: M01–M13 APPROVED BY OWNER — directions only; detailed technical gates remain open.
- Quyết định nguyên văn: “Final Review II.9 — M01–M13: Duyệt các phương án đề xuất tại: M01 — Trạng thái xác thực và Rate Limit tối thiểu; M02 — Child-view qua Agent, Admin riêng; M03 — Enrollment ràng buộc Parent–Child; M04 — Trạng thái quota chung, chưa chọn thuật toán Q5; M05 — Rotation nghiêm ngặt và phục hồi xác thực; M06 — Outbox dùng tham chiếu ổn định; M07 — Mốc thời gian tin cậy và loại bỏ bảo thủ; M08 — Deletion ACK từng thiết bị; M09 — Cấu trúc lồng nhau có kiểu và allowlist; M10 — ChildRequest có cấu trúc; M11 — Tính expiry và countdown từ ts; M12 — API quản lý trẻ, thiết bị tối thiểu; M13 — Encrypted Value và Migration Metadata. Chỉ cập nhật nội dung đã duyệt và đồng bộ GitHub. Giữ Q1–Q5 OPEN, chưa chốt schema vật lý, không Cloud Backup, Railway Logs ngoài phạm vi, chưa phê duyệt toàn bộ II.9 hoặc Nguyên tắc II.”
- Baseline: `0f46d9ba8fbf71e638111ef1d70ec75748695291`; Constitution v0.1.14.

| ID | Topic | Approved direction and constraints | Still open |
|---|---|---|---|
| M01 | Trạng thái xác thực và Rate Limit tối thiểu | B — trạng thái anti-abuse tối thiểu bền vững qua restart, không lịch sử từng lần đăng nhập. Ứng viên failed_attempts, lock_until, IP rate-limit key (đánh giá keyed digest thay IP thô), request_count/window_state. Cập nhật nguyên tử, khóa 15 phút sau 5 lần sai; không password thô. IP nguồn AuditEntry F4 giữ nguyên. | Q4/Plan: cấu trúc, threshold/window/reset, retention/cleanup, digest; chưa chốt schema. |
| M02 | Child-view qua Agent, Admin riêng | B — Windows binding xác thực, IPC phân quyền, Core trung gian; không mặc định tài khoản/mật khẩu riêng cho trẻ. Backend kiểm tra child scope và quyền thao tác, không tin device_id tự khai hoặc coi credential thiết bị là quyền parent; không lộ credential UI. Admin danh tính riêng theo nhiệm vụ, mặc định không đọc/sửa/xóa dữ liệu trẻ; phân biệt đặc quyền OS/hạ tầng, giữ I-01. | Q4/Plan: identity/session/credential Child-view, IPC, cấp/thu hồi Admin và quyền chi tiết. |
| M03 | Enrollment ràng buộc Parent–Child | B — mã ràng buộc parent xác thực và child sở hữu khi tạo; 8 ký tự, 10 phút, dùng một lần, giao dịch chống dùng đồng thời. Fingerprint tối thiểu; consent actor/target/scope/timestamp cần giữ, notice_version có điều kiện. Không thu CCCD/ảnh giấy tờ/địa chỉ nhà. Mã và consent khác vòng đời; mã hết hạn không mặc nhiên xóa consent. | Q4/Plan: consent retention/withdrawal, biểu diễn chứng cứ, binding/fingerprint. |
| M04 | Trạng thái quota chung, chưa chọn thuật toán Q5 | B cấp kiến trúc — trạng thái quota hiện hành theo Child và usage theo Device, không mặc định tính từ ActivityEvent còn tồn tại. Quota chung, mỗi thiết bị offline chỉ dùng số dư hợp lệ đã lưu trừ usage local chưa tính; chấp nhận tổng vượt offline; không cấp lại snapshot do restart/reconnect lỗi/rollback. Không mặc định reservation/lease, giữ ba allocation X. Heartbeat 60 giây không tự bảo đảm cap online tuyệt đối; đối soát không trùng hoặc che thời gian vượt. | Q1/Q2/Q4/Q5: device-seconds vs union intervals, checkpoint/atomicity/concurrency, reset/múi giờ, snapshot validity, offline qua ngày, cộng giờ, xử lý vượt, report và xóa; KHÔNG chọn thuật toán, TTL, khóa/ân hạn hay schema. |
| M05 | Rotation nghiêm ngặt và phục hồi xác thực | B — không dùng lại refresh token đã vô hiệu; mất phản hồi rotation ưu tiên xác thực lại có phép phụ huynh. Server digest/device binding/validity/revocation, quan hệ rotation tối thiểu nếu cần; không token thô; Agent DPAPI, access token RAM. Không tự đổi trẻ hoặc hồi sinh dữ liệu. Access 15 phút; kiểm tra hết hạn/thu hồi trên HTTPS/WSS. | Q4/Plan: refresh TTL, replay/window, metadata token cũ, recovery/re-enrollment protocol/lifecycle; không chọn token format. |
| M06 | Outbox dùng tham chiếu ổn định | B — ưu tiên event_ref kỹ thuật cục bộ bền vững, không sao chép payload, không hash nội dung làm định danh duy nhất cho hai event giống nhau; không dựa mặc định rowid ẩn có thể đổi khi VACUUM. Tái tạo đúng lô retry, không tái sử dụng key với nội dung khác, xóa ref cùng nguồn, crash/ACK nhất quán; ActivityEvent đúng 7 field/9 type, envelope riêng. | Q4/Plan: ref vật lý, ACK toàn lô/từng phần, retry window, immutable batch/deletion race; khóa vật lý bổ sung nếu cần phải đối chiếu giảng viên trước khi chốt; không duyệt cột thứ tám. |
| M07 | Mốc thời gian tin cậy và loại bỏ bảo thủ | B — authenticated Server time anchor + monotonic reference + boot/validity context, uncertainty nếu cần; không lịch sử anchor. Chỉ chuyển dữ liệu chứng minh nằm hoàn toàn sau cutoff; loại trước/tại cutoff hoặc không chứng minh được (reboot, mất anchor, rollback, vắt cutoff). Không mặc định ts-duration_sec là toàn khoảng vì duration loại idle/lock. Server kiểm tra độc lập scope/generation/cutoff/retention/idempotency; monotonic metadata không bảo đảm chống Agent bị xâm phạm. | Q4/Plan: ngữ nghĩa ts, phân đoạn, tolerance, anchor validity/proof, envelope/lifecycle; không thêm ActivityEvent field/type. |
| M08 | Deletion ACK từng thiết bị | B — Deletion Receipt theo scope/generation/cutoff và ACK từng thiết bị liên quan, không chỉ online. ACK sau local commit; hoàn tất khi Server và mọi Agent liên quan xác nhận. Revoke/gỡ/offline không tự coi đã xóa; ACK generation cũ không mặc nhiên xác nhận generation mới. Metadata tối thiểu, không activity history/Cloud Backup. | Q4: tập thiết bị, nhiều yêu cầu xóa, ACK recovery, máy mất liên lạc, lifecycle/retention, nested vs relation. |
| M09 | Cấu trúc lồng nhau có kiểu và allowlist | B cấp contract — typed/allowlisted quota, lịch 7×48, app name/hash/action, domain/subdomain/action, category (6 nhóm, >=200 mục, mặc định 6–11 tuổi), SafeSearch, NT6, consent, audit, deletion ACK. Không arbitrary JSON/trường cấm. Audit chỉ phần thay đổi nếu đủ actor/time/IP/old/new F4; policy hiện hành vẫn giải thích ai đặt luật khi audit hết hạn, không kéo dài toàn bộ audit vì mục đích đó. Giữ integrity/version/scope. | Q4/Q5/Plan: nested types/optionalities, canonical serialization/storage, key/version, nguồn gốc luật, TTL; không chọn JSON column hay bảng. |
| M10 | ChildRequest có cấu trúc | B — extra-time và mistaken-block, trạng thái và phản hồi trẻ xem được; request_kind/status/response cần thiết, safe_subject theo loại báo chặn nhầm, reason_code có cấu trúc, requested_minutes/approved_minutes theo chức năng, client_request_id nếu retry offline. Không mặc định free text/attachments/full URL; phản hồi đủ rõ, không tự cấp giờ/chấp thuận. Không tự mở rộng thu thập subdomain. | Q3/Q4/Q5/Plan: normalized subject, vocabulary, số phút, grant idempotency, offline cache/retry, retention; schema/route chưa chốt. |
| M11 | Tính expiry và countdown từ ts | B — expiry từ ts hợp lệ + 90 ngày đã duyệt II.7; countdown lúc xem, parity hai vai trò; không expires_at thứ tám, upload không gia hạn. Lọc khỏi report/sync khi hết hạn dù cleanup chưa chạy; xóa tự động Server/Agent, offline/startup. earliest_source_expiry có điều kiện nếu cache cần; generation/cutoff giữ nguyên. | Q4/Q5/Plan: ts/clock, cadence cleanup và metadata khác, múi giờ hiển thị; không TTL mới. |
| M12 | API quản lý trẻ, thiết bị tối thiểu | B — parent list/tạo/chỉnh hồ sơ tối thiểu đúng sở hữu; list thiết bị, tạo mã ghép, xem trạng thái, revoke, xóa activity đúng scope. Child-view chỉ view được phép; không thêm quyền Admin. Không generic CRUD ActivityEvent/Credential/AuditEntry/DeletionState. Phân biệt xóa activity, revoke device, xóa hồ sơ; revoke offline không bảo đảm xóa local. Chưa triển khai xóa hẳn hồ sơ trước Q4. | Q2/Q4/Plan: lifecycle hồ sơ/thiết bị, revoke/ACK/offline, quyền chi tiết/endpoint/payload/TTL; không đặt API vật lý. |
| M13 | Encrypted Value và Migration Metadata | B ưu tiên đánh giá — packed encrypted value theo trường, nonce/ciphertext/tag/format-version, key reference nếu cần; chưa chọn encoding/cột. AES-256-GCM nonce không lặp cùng khóa, đánh giá AAD gắn scope/field chống tráo ciphertext. Server key env, Agent DPAPI+ACL độc lập, không hardcode/plaintext fallback. Một nguồn schema/migration version mỗi DB; migration không plaintext, thêm field chưa duyệt, phá ref hay hồi sinh. | Q4/Plan: AAD/encoding/key reference/rotation, migration framework/metadata/schema; ưu tiên đánh giá, không chốt cơ chế. |

M01–M13 APPROVED BY OWNER at design-direction level only; detailed resolution remains gated by Q1–Q5/Plan. II.9 remains DISCUSSION OPEN / NOT APPROVED, whole Principle II not ratified; canonical PRIVACY.md restructuring and final Privacy Quality Gate review remain pending. All Q1–Q5 rows unchanged. No physical schema, payload/endpoint freeze, quota algorithm, new retention, DNS provider, rotation format, IPC mechanism or migration framework selected. C01–C06 and DM01–DM08 unchanged, four X excluded from default MVP. Preserve 7 ActivityEvent fields/9 types, II.7 90 days from ts, II.8 Hybrid, approved shared quota/offline exception, NT6/I-01, least privilege and synthetic consented lab. II.4 instructor confirmation pending; no Cloud Backup/Restore; Railway provider Logs/retention OUT OF SCOPE, preserve OGK-owned log sanitation and F4 audit. No implementation, runtime test, CI/deploy or official speckit-analyze.

- 13 direction-to-existing-AC/task mappings; no new FR/AC/task or 2D case IDs. Verification NOT RUN.

## II-2D-FINAL-CP — Canonical PRIVACY.md approval (2026-12-07)
- Status: CP01–CP08 APPROVED BY OWNER — canonical document organization only.
- Quyết định nguyên văn: “Final Review II.9 — Canonical PRIVACY.md: Duyệt các mục: CP01 — Cấu trúc 10 phần; CP02 — Bảo toàn 426 dòng và 11 nhóm hạ tầng; CP03 — Chuẩn hóa bảng và định danh inventory; CP04 — Hợp nhất nội dung trùng lặp; CP05 — Tích hợp các quyết định đã duyệt; CP06 — Tập trung Security, Access và Lifecycle; CP07 — Nguồn tài liệu chính thức và traceability; CP08 — Kiểm tra bảo toàn trước–sau. Thực hiện chuẩn hóa nội dung đã duyệt, kiểm tra bảo toàn trước–sau và đồng bộ GitHub. Giữ đủ 426 dòng inventory, 11 nhóm hạ tầng, 15 nhóm metadata ứng viên, các quyết định C01–C06, DM01–DM08 và M01–M13. Giữ Q1–Q5 OPEN, không chốt schema vật lý, không Cloud Backup, Railway Logs ngoài phạm vi, chưa tự phê duyệt toàn bộ II.9 hoặc Nguyên tắc II.”
- Baseline: `9633709624d5c015c162795d69133cc96e7507b9`; Constitution v0.1.15.

| ID | Approved scope |
|---|---|
| CP01 | 10-section canonical structure |
| CP02 | 426 rows, 11 INF, 15 DM07 groups, 13 M directions preserved |
| CP03 | Stable document-only IDs and inherited context |
| CP04 | Consolidation with history/legacy crosswalk |
| CP05 | Integrate prior approved C/DM/M decisions |
| CP06 | Security/access/lifecycle centralized |
| CP07 | Authority and existing traceability |
| CP08 | 16 static before/after preservation checks |

Arithmetic correction (CP-QA03): the earlier summary stated C=78, but original row-by-row counts are C=80 (6+28+6+6+30+4); K297+C80+M37+X4+K/C8=426. This corrects the reported aggregate only. No field classification changed.

CP01–CP08 APPROVED BY OWNER — document organization and preservation only. 2D.1–2D.4 (E excluded), C01–C06, DM01–DM08, M01–M13 design directions remain approved separately. FINAL II.9 DISCUSSION OPEN / NOT APPROVED; Principle II and III–V not fully ratified. Q1–Q5 OPEN; no physical schema, wire schema/endpoint, new TTL, DNS provider, pin/key/token mechanism or quota algorithm selected. II.4 conditional on instructor confirmation; synthetic consented lab only. No Cloud Backup/Restore; Railway Logs/provider retention OUT OF SCOPE, OGK-owned log sanitation and F4 audit unchanged. No implementation, runtime tests, CI/deploy or official speckit-analyze.

See [PRIVACY.md](../PRIVACY.md) and [draft-validation.md](draft-validation.md).

## II-2D-FINAL-PQG — Privacy Quality Gate design approval (2026-12-07)
- Status: PQG01–PQG12 APPROVED BY OWNER — framework design only.
- Quyết định nguyên văn: “Final Review II.9 — Privacy Quality Gate: Duyệt các mục: PQG01 — Kiến trúc ba cấp kiểm soát; PQG02 — Design Gate và Q1–Q5; PQG03 — Implementation Gate; PQG04 — Kiểm tra tự động và canary; PQG05 — Auth, quyền truy cập, mã hóa, TLS, ACL; PQG06 — Retention và Hybrid Deletion; PQG07 — Quota chung và ngoại lệ offline; PQG08 — Minh bạch, an toàn và Lab; PQG09 — Infrastructure Gate; PQG10 — Kiểm tra thủ công và bằng chứng; PQG11 — Hard Gate và chặn release; PQG12 — Change Control, TDD và Regression. Ghi nhận các tiêu chí và cơ chế kiểm soát được duyệt, đồng bộ GitHub. Chỉ phê duyệt thiết kế Quality Gate, chưa đánh dấu test runtime PASS. Giữ Q1–Q5 OPEN, chưa chốt schema vật lý, không Cloud Backup, Railway Logs ngoài phạm vi, chưa triển khai CI/deploy, chưa tự phê duyệt toàn bộ II.9 hoặc Nguyên tắc II.”
- Baseline: `a15829251f30721342c9b0eee586062f4b372360`; Constitution v0.1.16.

| ID | Approved topic | Approved direction |
|---|---|---|
| PQG01 | Kiến trúc ba cấp kiểm soát | G1 Design before dependent implementation; G2 Implementation checks actual code/storage/transport; G3 Acceptance on authorized lab and candidate build before release. Gate PASS is scoped, evidence-bound and not an authorization to run CI/deploy/release; separate Owner authorization required. |
| PQG02 | Design Gate và Q1–Q5 | DG01–DG10; map every intended datum to inventory, justify necessity, lifecycle, scope, protection, flow, threat model, NT1–NT6/I-01, existing traceability and resolve applicable open gates. Independent research/design may continue; do not implement unresolved dependent behavior. |
| PQG03 | Implementation Gate | IG01–IG12; bidirectional semantic mapping between actual data and approved inventory, including nested fields, models, migrations, actual SQLite schema, files, HTTP/WSS/IPC, config, browser, secrets, dependencies and egress. Preserve mandatory information and safe derived/merged representation; no physical schema freeze. |
| PQG04 | Kiểm tra tự động và canary | Use proposed pytest suites and local checks; synthetic forbidden-content/title/secret markers; inspect actual allowed processing and forbidden persistence/egress, including SQLite/WAL/SHM, files, payloads, browser and OGK logs. Combine static review and runtime checks; not proof of absolute absence of leakage. |
| PQG05 | Auth, quyền truy cập, mã hóa, TLS, ACL | Verify approved Argon2id, password/lock/rate limit, session/CSRF, enrollment, device rotation/revoke, query-level ownership, Admin minimum rights, AES-256-GCM, DPAPI/ACL, authenticated IPC and actual endpoint TLS 1.2+ pinning before sensitive transmission. Native Windows evidence required for native protections. |
| PQG06 | Retention và Hybrid Deletion | 90 days from ts, derived expiry/countdown, no prolongation on upload. Server and Agent expiry and deletion, cache/outbox invalidation, generation/cutoff, trusted time, independent Server checks, retry and per-device ACK after local commit. No stale resurrection or false completion; operator stale snapshot fixture only. Other TTLs and details Q4 open. |
| PQG07 | Quota chung và ngoại lệ offline | Shared child quota; each offline device may use its valid cached balance minus unaccounted local usage; aggregate multi-device offline overrun accepted. No budget reset on restart/reconnect/rollback; no default reservation. No algorithm for concurrency/reset/reconcile/grants/deletion chosen; Q1/Q2/Q4/Q5 remain open. |
| PQG08 | Minh bạch, an toàn và Lab | NT1–NT6/I-01, three Agent processes as approved; no hidden monitoring or anti-removal. Status UI loss stops collection/restriction, bounded public recovery, self-stop if visibility cannot be restored. Child parity and requests/explanations; synthetic consented fixtures, no actual emergency calls or real child testing. OS lock blocked until Q1 safety proven. |
| PQG09 | Infrastructure Gate | INF-01–INF-11, instructor confirmation for Railway/DNS, primary volume, keys/edge/CA/egress, GitHub/Actions/registry scope, operator copies/restore fence. INF-05 provider log retention excluded, 2D.4-17 OUT OF SCOPE—not PASS. No Cloud Backup/Restore feature or provider log gate; OGK outputs and F4 audit in scope. |
| PQG10 | Kiểm tra thủ công và bằng chứng | Manual review of purpose, threat model, access semantics, visibility/NT6, provider scope, deletion and lab consent; evidence bound to commit/build, inventory, FR/AC/task/case, environment, scope, expected/actual, sanitized artifacts, status and actual reviewer decision; self-review not independent review. |
| PQG11 | Hard Gate và chặn release | 100% actual applicable data mapped and applicable mandatory checks executed/passed; zero unapproved/X fields, detected privacy violations, failed mandatory tests or unresolved applicable blockers. FAIL/BLOCKED/NOT RUN prevent promotion of affected scope; OUT OF SCOPE only if explicitly approved, never PASS. No score averaging or skipping a required test to obtain release approval. |
| PQG12 | Change Control, TDD và Regression | Propose privacy impact before implementation; inventory/threat model/test and scope approval before adding fields; align Data Model/contracts/spec/tasks/traceability; T076 RED shows violation, T083 GREEN re-runs actual implementation; regression on affected changes, migration/dependency/provider; stop and remediate violations. Local checks first; CI/deploy separately authorized. |

PQG01–PQG12 APPROVED BY OWNER — quality gate design only; NOT a PASS of G1/G2/G3, AC-030, T076/T083 or any product test. 2D.1–2D.4 (E excluded), C01–C06, DM01–DM08, M01–M13 directions and CP01–CP08 remain approved separately. FINAL II.9 DISCUSSION OPEN / NOT APPROVED; whole Principle II and III–V not ratified. Q1–Q5 OPEN; no physical schema, wire schema/endpoint, new TTL, DNS provider, pin/key/token mechanism, migration framework or quota algorithm selected. II.4 conditional on instructor confirmation; synthetic consented lab only. No Cloud Backup/Restore; Railway Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit unchanged. No implementation, runtime test, CI/deploy, release or official speckit-analyze authorized or performed in this review.

Detailed controls and thresholds: [PRIVACY.md section 10](../PRIVACY.md#10-quality-gate-and-traceability). Existing FR-030/AC-030/T076/T083 and all original mappings retained; no new runtime case IDs.

## II-2D-FINAL-RATIFICATION — II.9.1–II.9.10 (2026-12-07)

II.9.1–II.9.10 APPROVED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07, II-2D-FINAL-RATIFICATION). Whole Principle II and Constitution NOT RATIFIED; II.4 conditional on instructor confirmation; Q1–Q5 OPEN. No physical/wire schema, new TTL, provider or quota algorithm freeze; no Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit remain. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083 and 111 applicable 2D cases NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime test, official speckit-analyze, CI/deploy/release authorized.

| Điều khoản | Nội dung |
|---|---|
| II.9.1 — Privacy Inventory bắt buộc | Kiểm kê mọi dữ liệu OGK thu thập, lưu trữ, xử lý và truyền tải. |
| II.9.2 — Canonical PRIVACY.md | Nguồn inventory chính thức; không thay thế đề bài, Constitution hoặc quyết định Owner. |
| II.9.3 — ActivityEvent 7 trường/9 loại | Đúng 7 trường/9 loại F3; metadata kỹ thuật không mở rộng ActivityEvent. |
| II.9.4 — Data Minimization | Áp dụng K/C/M/X/K-C, bốn X loại khỏi MVP mặc định; trường mới phải được duyệt. |
| II.9.5 — Security và Access Control | Giữ II.5, quyền tối thiểu, mã hóa và kiểm soát xuyên Server–Agent–Transport. |
| II.9.6 — Retention và Hybrid Deletion | Giữ II.7 90 ngày từ ts, II.8 Hybrid Deletion, ACK từng thiết bị, chống hồi sinh; Q4 OPEN. |
| II.9.7 — Infrastructure Scope | II.4 có điều kiện giảng viên; không Cloud Backup/Restore; Railway Logs nội bộ ngoài phạm vi; giữ OGK log sanitation và F4 audit. |
| II.9.8 — Privacy Quality Gate | G1/G2/G3 và Hard Gate theo PQG01–PQG12; phê duyệt thiết kế không phải PASS. |
| II.9.9 — Change Control và Traceability | Change Control, TDD, Regression, Traceability, bằng chứng trung thực; review trước hiện thực. |
| II.9.10 — Giới hạn phê duyệt thiết kế | Chốt các gate phụ thuộc trước hiện thực; không đồng nghĩa nghiệm thu, CI/deploy/release. |

Preserve 2D.1–2D.4 (E excluded), C01–C06, DM01–DM08, M01–M13, CP01–CP08, PQG01–PQG12; shared quota/cached offline exception, 426 inventory rows, 11 INF, 15 DM07 groups, NT1–NT6/I-01, consented synthetic lab. R01–R12 remain instructor/Q/Plan/runtime/evidence dependencies; no waiver. F3 offline deletion simultaneity and scope Q4; NT6 Q1, offline policy Q2, DNS Q3, quota/report Q5, event refs/crypto/restore fence/environment evidence still gated. No new FR/AC/task/case IDs.

Baseline: `df2327f271895fcffd6c3a9d35f3137950de81a6`; Constitution v0.1.17 draft.

Owner decision (verbatim):

> Final Ratification — II.9: Tôi phê duyệt ở cấp nguyên tắc và thiết kế các mục:
> II.9.1 — Privacy Inventory bắt buộc
> II.9.2 — Canonical PRIVACY.md
> II.9.3 — ActivityEvent 7 trường/9 loại
> II.9.4 — Data Minimization
> II.9.5 — Security và Access Control
> II.9.6 — Retention và Hybrid Deletion
> II.9.7 — Infrastructure Scope
> II.9.8 — Privacy Quality Gate
> II.9.9 — Change Control và Traceability
> II.9.10 — Giới hạn phê duyệt thiết kế
> Phê duyệt chính thức II.9 ở cấp nguyên tắc và thiết kế.
> Ý kiến bổ sung: Không
> Giữ Q1–Q5 OPEN, II.4 có điều kiện, chưa chốt schema vật lý, không Cloud Backup, Railway Logs ngoài phạm vi. Không đánh dấu runtime PASS, không CI/deploy, không phê duyệt toàn bộ Nguyên tắc II. Cập nhật tài liệu và đồng bộ GitHub theo đúng phạm vi được duyệt.

## II-FINAL-RATIFICATION — Principle II (2026-12-07)

PRINCIPLE II (II.1–II.10) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; II-FINAL-RATIFICATION); II.4 remains CONDITIONAL on instructor confirmation. II.9.1–II.9.10 prior approval preserved. Q1–Q5 OPEN; III–V and whole Constitution NOT RATIFIED; Specification/Plan not approved as a whole. No physical/wire schema, new TTL, provider, mechanism or quota algorithm freeze. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit remain mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083 and 111 applicable 2D cases NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime test, official speckit-analyze, CI/deploy/release authorized.

| Điều khoản | Phạm vi phê duyệt giữ nguyên |
|---|---|
| II.1 | A/B/C và tối thiểu hóa tại nguồn. |
| II.2 | ActivityEvent đúng 7 trường/9 loại F3, metadata riêng. |
| II.3 | Danh mục cấm; không giám sát ẩn; lab giả lập có đồng ý. |
| II.4 | CONDITIONAL — giảng viên xác nhận Railway/PaaS và DNS; giữ Local/LAN; không Cloud Backup; Railway Logs nội bộ ngoài phạm vi, OGK log và F4 audit giữ nguyên. |
| II.5 | Bảo mật, RBAC/ownership, quyền tối thiểu, mã hóa theo thiết kế đã duyệt. |
| II.6 | Minh bạch hai chiều, parity đúng scope/kỳ/dữ liệu hợp lệ; offline báo trạng thái. |
| II.7 | ActivityEvent tối đa 90 ngày từ ts, không gia hạn do sync; xóa cả Server/Agent. |
| II.8 | Hybrid Deletion generation/cutoff, ACK từng thiết bị; không hồi sinh. |
| II.9 | II.9.1–II.9.10, Canonical PRIVACY.md, K/C/M/X/K-C, Privacy Quality Gate, Change Control và traceability. |
| II.10 | DNS query count MVP, không suy diễn lượt truy cập/thời lượng website; Q3/Q5 mở. |

Nguyên tắc II NON-NEGOTIABLE: không đánh đổi quyền riêng tư để đạt KPI, không miễn trừ yêu cầu giảng viên. Giữ nguyên mọi phê duyệt II-07/08/10, II-2A/B/C, II-2D, C/DM/M/CP/PQG và II-2D-FINAL-RATIFICATION. Không thay đổi FR/AC/task/case, schema, inventory hoặc test result.

Baseline: `127782dc312d19fc485b91b747f610dfc3a17cce`; Constitution v0.1.18 draft.

Owner decision (verbatim):

> Final Ratification — Principle II: Tôi phê duyệt chính thức toàn bộ Nguyên tắc II (II.1–II.10) ở cấp nguyên tắc và thiết kế.
> Ý kiến bổ sung: Không
> Giữ II.4 có điều kiện xác nhận giảng viên, Q1–Q5 OPEN, không Cloud Backup, Railway Logs nội bộ ngoài phạm vi, không chốt schema vật lý, không runtime PASS, không triển khai hoặc CI/deploy, không phê duyệt Nguyên tắc III–V hoặc toàn bộ Constitution. Ghi nhận quyết định, chuẩn hóa các trạng thái tài liệu còn cũ và đồng bộ GitHub theo đúng phạm vi được duyệt.

### Retained dependencies from final review

| ID | Gate | Vấn đề còn giữ |
|---|---|---|
| R01 | II.4/giảng viên | Railway/PaaS và DNS bên thứ ba; không miễn trừ Danh mục cấm. |
| R02 | Q4/giảng viên | F3 xóa đồng thời Server/Agent khi offline; pending đến ACK thật. |
| R03 | Q5/giảng viên nếu ảnh hưởng nghiệm thu | Quota chung, ngoại lệ tổng nhiều máy offline có thể vượt; thuật toán/tiêu chí còn mở. |
| R04 | Q1 | Khóa máy/ân hạn không làm mất NT6. |
| R05 | Q2 | Policy cache expiry và an toàn offline. |
| R06 | Q3 | DNS attribution, resolver, domain và fixture. |
| R07 | Q4 | Retention audit/consent/credential/metadata và phạm vi xóa; không mở lại 90 ngày ActivityEvent. |
| R08 | Q4/Plan | Event reference/Outbox và biểu diễn vật lý không mở rộng F3. |
| R09 | Q4/Plan | Restore fence độc lập, operator-managed copies; không Cloud Backup. |
| R10 | Plan/G3 | TLS Edge/pin rotation, key lifecycle, native Windows và cấu hình thực. |
| R11 | Documentation | Chuẩn hóa trạng thái hiện hành; phân biệt lịch sử, không sửa quyết định nguyên văn. |
| R12 | PQG10/G3 | Reviewer độc lập và bằng chứng runtime chưa có. |

R11: current-status wording aligned and historical snapshots distinguished. R01–R10/R12 remain unresolved and block affected scope. Q1–Q5 OPEN, II.4 conditional; no full G1 PASS or implementation/acceptance. Preserve 426 inventory rows, 11 INF, four X exclusions, 15 DM07 groups, 13 M and 12 PQG mappings, 44 FR/44 AC/90 unchecked tasks/112 2D cases. No Cloud Backup/Restore; Railway internal log management/retention excluded; OGK log and F4 audit mandatory. Whole Constitution/III–V/Specification/Plan not ratified. No CI/deploy or OpenAI API key.

## III-3A–3D — Owner approval of III.1–III.13 (2026-12-07)

III.1–III.13 (Review 3A–3D) APPROVED BY OWNER — principle and design directions only; whole Principle III NOT RATIFIED, pending separate Final Ratification; IV–V and whole Constitution NOT RATIFIED.

Baseline `ad19941af07de5ada052e3f07fd01f6fa9a8bb65`; Constitution v0.1.19 draft.

Owner decision (verbatim):

> Review Nguyên tắc III: Tôi phê duyệt ở cấp nguyên tắc và định hướng thiết kế các mục:
> III.1 — Phạm vi sử dụng được phép
> III.2 — Enrollment & Consent
> III.3 — Thu hồi sự đồng ý và kết thúc quản lý
> III.4 — Safety Override — NT6
> III.5 — Khóa máy và giới hạn thời gian an toàn
> III.6 — Chặn ứng dụng và DNS an toàn
> III.7 — Hành vi an toàn khi offline hoặc gặp lỗi
> III.8 — Phân quyền Windows Service và UI
> III.9 — IPC và ranh giới người dùng
> III.10 — Giới hạn quyền điều khiển từ xa
> III.11 — Kiểm soát vòng đời Status UI
> III.12 — Stop & Uninstall
> III.13 — Safe Recovery & Safety Gate
> Các mục chưa chọn tiếp tục thảo luận.
> Ý kiến bổ sung: Không
> Giữ nguyên I–II, II.4 có điều kiện, Q1–Q5 OPEN, không Cloud Backup, Railway Logs nội bộ ngoài phạm vi. Chỉ ghi nhận nội dung đã duyệt và đồng bộ GitHub; chưa phê duyệt tổng thể Nguyên tắc III, chưa chốt kỹ thuật phụ thuộc, không triển khai hoặc CI/deploy.

**III.1 — Phạm vi sử dụng được phép (3A).** Chỉ lab Windows 10/11 x64 được đồng ý, dữ liệu/tài khoản giả và người trưởng thành đóng vai; không thử trẻ thật, thiết bị chưa được phép hoặc triển khai cho người dùng cuối trong đồ án. Agent chưa enrollment không thu thập/áp hạn chế; chỉ hoạt động đúng thiết bị, Windows identity/session được cấp quyền, sau khi consent, visibility, policy và safety gate hợp lệ; không mặc định quản lý mọi tài khoản.

**III.2 — Enrollment & Consent (3A).** Giữ M03: parent xác thực, chọn child thuộc ownership; thông báo mục đích, dữ liệu, quyền, retention và phạm vi. Mã 8 ký tự, 10 phút, một lần, ràng buộc parent/child, chống dùng đồng thời; fingerprint tối thiểu. Ghi consent actor/target/scope/timestamp cần thiết, notice_version có điều kiện; không CCCD, ảnh giấy tờ, địa chỉ nhà; không chốt schema hoặc TTL mới. Enrollment là bằng chứng kỹ thuật, không tự khẳng định tuân thủ pháp lý. Q4/Plan còn mở.

**III.3 — Thu hồi sự đồng ý và kết thúc quản lý (3A).** Phân biệt xóa activity (II.7/II.8), revoke device, rút consent và gỡ Agent. Khi nhận quyết định hợp lệ chấm dứt quyền quản lý, dừng thu thập/hạn chế và giải phóng cấu hình do OGK quản lý an toàn; không tự tái enrollment. Offline không tuyên bố đã dừng mọi máy trước xác nhận hợp lệ. Hiệu lực offline/expiry thuộc Q2; consent, dữ liệu còn lại, ACK và lifecycle Q4; không đóng Q2/Q4.

**III.4 — Safety Override — NT6 (3B).** NT6 ưu tiên tuyệt đối: cổng trường học/tài nguyên giáo dục thuộc phạm vi miễn chặn, 111 và dịch vụ khẩn cấp; không hạn chế đường tiếp cận khẩn cấp của OS. Thứ tự: an toàn NT6, điều kiện vận hành hợp lệ, lệnh xác thực đúng scope, quota/lịch/app/DNS theo policy. Từ chối hoặc bỏ qua phần policy vi phạm và giải thích; parent không được tắt ngoại lệ bắt buộc. Không gọi thật dịch vụ khẩn cấp khi test.

**III.5 — Khóa máy và giới hạn thời gian an toàn (3B).** Duyệt định hướng C: chỉ sử dụng cơ chế hạn chế/khóa đã chứng minh bảo toàn NT6; nếu không đạt đồng thời F1/NT6 thì BLOCKED, xin giảng viên xác nhận cách demo tương đương nếu cần. Không chọn OS lock, UI restriction hay cơ chế kết hợp cụ thể. Giữ quota demo 3 phút, 10/5/1 phút, ân hạn 60 giây, lịch 7×48 và <=5 giây ngoài lịch; command <5 giây online. Q1/Q5 mở; không đánh dấu KPI đạt.

**III.6 — Chặn ứng dụng và DNS an toàn (3B).** Chỉ đối tượng ứng dụng thuộc phạm vi được quản lý; loại tiến trình hệ thống quan trọng, công cụ quản trị và session khác khỏi phạm vi hạn chế. F2 tên + SHA-256, kết thúc tiến trình bị chặn trong tập hợp hợp lệ và thông báo lý do; không âm thầm hạ MUST bằng câu 'khi thích hợp', chi tiết cần review trước hiện thực. DNS 127.0.0.1:53, SafeSearch, ngoại lệ NT6, >=48/50 miền an toàn và 0/20 giáo dục; không dùng nội dung người lớn, không giải mã HTTPS. Q3/Plan: attribution và phạm vi DNS; II.4 conditional.

**III.7 — Hành vi an toàn khi offline hoặc gặp lỗi (3B).** Cache hợp lệ tiếp tục theo offline đã duyệt; hết hạn theo Q2 OPEN (72h/fail-open là đề xuất, chưa chốt). Từ chối policy sai toàn vẹn hoặc TLS/pin sai, không fallback không an toàn; scope không xác minh được thì không thu thập/hạn chế ngoài phạm vi. Nếu không bảo toàn NT6 thì không áp dụng hạn chế gây mất an toàn; mất hiển thị theo I-01. Không reset/cấp lại quota offline; Q2/Q5 giữ nguyên.

**III.8 — Phân quyền Windows Service và UI (3C).** Giữ I-01 và đề bài: Core Service LocalSystem, Status UI và Child Dashboard Standard User độc lập trong session; chỉ chức năng cần đặc quyền đặt trong Core Service; không cấp quyền admin cho UI/trẻ. ProgramData ACL SYSTEM/Administrators ghi; không làm suy yếu quyền quản trị hợp lệ; không tuyên bố chống OS Administrator.

**III.9 — IPC và ranh giới người dùng (3C).** IPC cục bộ có xác thực, đúng identity/session/scope và operation allowlist. Không tin localhost mặc định, không đọc file/DB tùy ý hoặc thực thi lệnh OS qua IPC, không log token. Named Pipe là hướng ưu tiên đánh giá, chưa chốt so với HTTP 127.0.0.1 + local token; protocol, identity và schema chờ Q4/Plan.

**III.10 — Giới hạn quyền điều khiển từ xa (3C).** Chỉ lệnh nghiệp vụ lock (Q1/safety), unlock, add15 (Q5), policy đúng scope/version/integrity; không arbitrary shell, remote screen, file read hoặc cài phần mềm từ xa. Xác thực/authorize, chống replay/duplicate, xác nhận áp dụng thực tế trước báo thành công; lệnh hợp lệ không ghi đè NT6.

**III.11 — Kiểm soát vòng đời Status UI (3D).** Giữ I-01: đóng/crash Dashboard không gián đoạn khi Status UI hiển thị và gate đạt. Mất hiển thị dừng thu thập/hạn chế; phục hồi UI công khai có giới hạn; nếu không thể hiển thị, Agent tự dừng an toàn theo F5. Chỉ resume sau xác nhận hiển thị và gate; tồn tại process không chứng minh icon hiển thị. Chưa chốt cơ chế Windows thực tế.

**III.12 — Stop & Uninstall (3D).** Administrator hợp lệ được dừng Service/gỡ Agent và khôi phục bình thường; Standard User xem trạng thái, đóng Dashboard, gửi yêu cầu; parent chỉ đúng quyền. Không rootkit, ẩn service, vô hiệu hóa Task Manager, chống gỡ kiểu mã độc hoặc tự cài/kích hoạt lại sau gỡ. Khôi phục thay đổi do OGK tạo (ví dụ DNS) an toàn, không ghi đè tùy tiện thay đổi hợp lệ của admin. Cache/consent/credential lifecycle II.7/II.8/Q4; không coi uninstall là ACK xóa.

**III.13 — Safe Recovery & Safety Gate (3D).** SCM Recovery chỉ phục hồi công khai khi hợp lệ; startup/recovery kiểm tra lại gate; không biến safe stop F5 hay admin stop thành quản lý ẩn, không tự enrollment lại. Điều kiện bắt buộc áp dụng cho chức năng sắp bật: consent/scope, device/Windows binding, icon thực sự hiển thị, policy/credential hợp lệ theo offline đã duyệt, NT6, quyền/IPC và đường dừng/khôi phục an toàn. Không thay thế PQG II.9; Safety Gate và PQG cùng phải đạt. Chưa nghiệm thu native; fail/blocked/not run chặn scope phụ thuộc.

All 13 selected; no additional comments. Preserve I-01, II-2D-FINAL-RATIFICATION and II-FINAL-RATIFICATION verbatim. No new FR/AC/task/case IDs or inventory rows. The existing AC/tasks are linked to design checks in Traceability. The F2 wording issue, lock/NT6 and timing, offline consent, DNS scope, IPC/Windows and recovery details remain for Q1–Q5/Plan/Final Review. No full Principle III approval.

I–II prior approvals preserved; II.4 conditional on instructor confirmation; Q1–Q5 OPEN; no Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, IPC mechanism, DNS provider, lock implementation or quota algorithm selected. No activation, runtime PASS, implementation, CI/deploy/release or official speckit-analyze authorized. All safety and privacy gates remain applicable; dependent scope BLOCKED until resolved.

## III-FINAL-RATIFICATION — Principle III (2026-12-07)

PRINCIPLE III (III.1–III.13 and Review 3A–3D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; III-FINAL-RATIFICATION); IV–V and whole Constitution NOT RATIFIED.

Baseline `6b9f80db3ea9e7384453cd085f967957d7371ea2`; Constitution v0.1.20 draft.

Owner decision (verbatim):

> Final Ratification — Principle III: Tôi phê duyệt chính thức toàn bộ Nguyên tắc III (III.1–III.13 và Review 3A–3D) ở cấp nguyên tắc và thiết kế.
> Ý kiến bổ sung: Không
> Giữ nguyên I–II, II.4 có điều kiện xác nhận giảng viên, Q1–Q5 OPEN, các blocker R/S còn lại, không Cloud Backup, Railway Logs nội bộ ngoài phạm vi. Không chốt cơ chế kỹ thuật phụ thuộc, không runtime PASS, không triển khai hoặc CI/deploy, không phê duyệt Nguyên tắc IV–V hoặc toàn bộ Constitution. Ghi nhận quyết định, chuẩn hóa tài liệu và đồng bộ GitHub theo đúng phạm vi đã duyệt.

### Retained scope

- Review 3A: III.1–III.3 (consent and authorized scope).
- Review 3B: III.4–III.7 (NT6, safety, lock, scoped app/DNS and offline behavior).
- Review 3C: III.8–III.10 (least privilege, IPC, remote command allowlist).
- Review 3D: III.11–III.13 (visibility, stop/uninstall, safe recovery/Safety Gate).

All 13 earlier approved clause texts preserved verbatim, now ratified as a whole at principle/design level only. No change to I–II, original lecturer requirements, FR/AC, cases, tasks, data inventory or technical mechanism. Preserve R01–R10/R12, R11 historical/current wording alignment, and all S blockers. R and S may overlap but do not replace each other.

### Retained safety blockers

| ID | Gate | Blocker giữ nguyên | Status |
|---|---|---|---|
| S01 | Q2/Q4 | Thu hồi consent khi Agent offline; không báo dừng/xóa hoàn tất giả. | OPEN — affected scope blocked |
| S02 | Q1 | Khóa Windows và đường tiếp cận NT6; khóa chưa chứng minh an toàn bị chặn. | OPEN — affected scope blocked |
| S03 | Q1/Q5 | Quota 3 phút, ân hạn 60 giây, lịch 5 giây, quota chung và command timing. | OPEN — affected scope blocked |
| S04 | Spec/Plan | FR-022 dùng 'khi thích hợp'; làm rõ F2 MUST kết thúc tiến trình ứng dụng hợp lệ bị chặn, thông báo lý do, không hạ yêu cầu hoặc mở rộng scope. FR-022/AC-022 chưa sửa tại ratification. | OPEN — affected scope blocked |
| S05 | Q3/Plan | DNS toàn thiết bị so với authorized session; không quy kết truy vấn ngoài phạm vi. | OPEN — affected scope blocked |
| S06 | Q2 | Policy expiry, fail-open/fail-closed, thời hạn offline authorization; access token expiry khác policy expiry. | OPEN — affected scope blocked |
| S07 | Q4/Plan | IPC identity/session/operation, impersonation và quyền tối thiểu; chưa chọn Named Pipe/HTTP. | OPEN — affected scope blocked |
| S08 | Plan/Q5 | Remote command replay, duplicate, ACK kết quả thực thi; giữ NT6 và giới hạn lệnh. | OPEN — affected scope blocked |
| S09 | Windows Lab | Xác minh icon thực sự hiển thị, session switch/logoff/lock/Explorer; process/heartbeat không đủ. | OPEN — affected scope blocked |
| S10 | Plan/Windows Lab | Stop/uninstall, khôi phục DNS và cấu hình OGK không ghi đè admin hoặc mất kết nối. | OPEN — affected scope blocked |
| S11 | Windows Lab | SCM recovery khác safe stop và admin stop; không quản lý ẩn, không tự cài/ghép lại. | OPEN — affected scope blocked |
| S12 | G1–G3/PQG10 | Bằng chứng Safety Gate/PQG và reviewer độc lập; kiểm thử native Windows chưa có. | OPEN — affected scope blocked |

Final review notes — not new normative IDs or tests: SG01–SG07 are proposed audit labels for the existing seven III.13 conditions (consent/scope; device/Windows binding; visibility; policy/credential; NT6; rights/IPC; safe stop/recovery). SG05/OS lock is BLOCKED Q1; all other labels NOT RUN. Suggested additional existing-AC links for later review: III.3→AC-013; III.6→AC-024; III.7→AC-001/006/014/018; III.10→AC-032; III.12→AC-029; III.13→AC-009/041/042. These are review follow-ups, not newly approved case IDs, not changes to existing 13 mapping rows. No final mechanism or test result approved.

I–II approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope, R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC implementation, DNS provider, mechanism or quota algorithm freeze. Safety Gate and Privacy Quality Gate both mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083, 111 applicable 2D cases and 13 III mapping rows NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No activation, implementation, official speckit-analyze, runtime PASS, CI/deploy/release authorized. IV–V, whole Constitution, Specification and Plan not approved as a whole.

## IV-4A–4D — Owner approval of IV.1–IV.16 (2026-12-07)

IV.1–IV.16 (Review 4A–4D) APPROVED BY OWNER — principle and design directions only; whole Principle IV NOT RATIFIED, pending separate Final Ratification; V and whole Constitution NOT RATIFIED.

Baseline `93a740df7cd2a24d2543ee0bd1a0952b06651e21`; Constitution v0.1.21 draft.

Owner decision (verbatim):

> Review Nguyên tắc IV: Tôi phê duyệt ở cấp nguyên tắc và định hướng thiết kế các mục:
> IV.1 — Requirement và AC trước khi viết code
> IV.2 — RED — Kiểm chứng hành vi chưa đạt
> IV.3 — GREEN và REFACTOR
> IV.4 — Change Control và kiểm soát phiên bản
> IV.5 — Phân tầng kiểm thử
> IV.6 — Lab Safety và tính xác thực môi trường
> IV.7 — Negative Testing, Security và Fault Injection
> IV.8 — Kiểm thử định lượng theo đề bài
> IV.9 — Traceability hai chiều
> IV.10 — Evidence Receipt chuẩn hóa
> IV.11 — Quy tắc trạng thái kiểm thử
> IV.12 — Reviewer độc lập và tính trung thực
> IV.13 — Quality Gate và điều kiện nghiệm thu
> IV.14 — Regression và Defect Management
> IV.15 — Spec Kit Convergence
> IV.16 — Acceptance, Release và quyền Owner
> Các mục chưa chọn tiếp tục thảo luận.
> Ý kiến bổ sung: Không
> Giữ nguyên I–III, II.4 có điều kiện xác nhận giảng viên, Q1–Q5 OPEN và các blocker R/S còn lại, không Cloud Backup, Railway Logs nội bộ ngoài phạm vi. Chỉ ghi nhận nội dung đã duyệt và đồng bộ GitHub; chưa phê duyệt tổng thể Nguyên tắc IV, chưa phê duyệt V hoặc toàn bộ Constitution, không runtime PASS, không triển khai hoặc CI/deploy.

**IV.1 — Requirement và AC trước khi viết code (4A).** Mỗi MUST phải có nguồn đề bài, FR, AC có expected result, test và task truy xuất được trước hiện thực. Không hạ MUST để PASS; phần phụ thuộc yêu cầu chưa rõ/mâu thuẫn, Q1–Q5 hoặc gate chưa đạt phải BLOCKED. Không tự chốt hành vi kỹ thuật.

**IV.2 — RED — Kiểm chứng hành vi chưa đạt (4A).** Viết và chạy test trước khi hiện thực hành vi; lưu bằng chứng RED thất bại đúng assertion/hành vi cần kiểm tra, không chấp nhận lỗi setup, syntax, dependency, collection, skip hoặc test chưa chạy là RED hợp lệ. RED không phải PASS chức năng. Native RED chỉ chạy trong lab được phép và đúng safety gate; không kích hoạt hành vi nguy hiểm để tạo RED.

**IV.3 — GREEN và REFACTOR (4A).** Hiện thực đúng requirement sau RED; chạy lại test RED và test liên quan ở GREEN; refactor không đổi hành vi đã duyệt và phải regression. Không hardcode fixture, bỏ assertion, thay expected để che FAIL; thay test do requirement thay đổi cần quyết định và lịch sử. T076/T083 phải kiểm tra ứng dụng thực, không chỉ sự tồn tại của PRIVACY.md.

**IV.4 — Change Control và kiểm soát phiên bản (4A).** Đánh giá tác động requirement/schema/quyền/hạn chế/dependency/provider/AC; cập nhật đồng bộ Spec, Plan, Data Model, Contracts, Tasks, Traceability, inventory, threat model và test khi áp dụng theo PQG12. Chủ thể có thẩm quyền duyệt thay đổi scope trước hiện thực; thay đổi yêu cầu nghiệm thu phải có giảng viên khi cần. Giữ evidence cũ lịch sử, không tự áp dụng cho build mới.

**IV.5 — Phân tầng kiểm thử (4B).** Tách Unit (logic), Contract (schema/API/inventory), Integration (Server/SQLite/sync/RBAC), Windows Lab (OS/service/UI/IPC/ACL/DPAPI/DNS/NT6/lifecycle); E2E phối hợp nhiều tầng theo AC, không bắt buộc thư mục/framework mới. Mock không thay native; không chốt tỷ lệ test/code coverage.

**IV.6 — Lab Safety và tính xác thực môi trường (4B).** Local/Local LAN Python và server cho unit/contract/integration; Windows 10 và 11 x64 VM cho native; browser responsive theo AC; Railway chỉ sau II.4 và quyền deploy riêng. Lab đồng ý, người lớn role-play, dữ liệu giả lập, quyền gỡ và phương án khôi phục; không trẻ thật, dữ liệu cá nhân, nội dung người lớn hay gọi thật dịch vụ khẩn cấp. Snapshot VM lab không là Cloud Backup/Restore; giữ restore fence II.8/Q4. Kiểm chứng thực tế service, icon, ACL, DPAPI, IPC, SCM, TLS endpoint phù hợp; mock không đủ.

**IV.7 — Negative Testing, Security và Fault Injection (4B).** Positive/negative tests tại ranh giới: enrollment invalid/expired/reused, scope/RBAC, crypto/tamper/missing key, TLS/pin, policy integrity/version, offline/retry/duplicate/expiry, Hybrid deletion/race/stale/ACK, quota/clock, crash/reboot/visibility/admin stop. Canary giả kiểm tra actual data sinks: SQLite/WAL/SHM, cache/outbox, HTTP/WSS/IPC, browser và OGK-controlled logs. Không quản lý Railway internal Logs; không khẳng định không có lỗ hổng/rò rỉ tuyệt đối. Fault injection chỉ trong lab hợp lệ và gate áp dụng.

**IV.8 — Kiểm thử định lượng theo đề bài (4B).** Giữ F1 sai số tuyệt đối <=30s/giờ, không tính khóa/idle quá 5 phút, lịch 7×48 và <=5s, quota demo 3 phút, cảnh báo 10/5/1 phút, ân hạn 60s; F4 policy <=60s và lệnh online <5s; F2 >=48/50 miền thử chặn, 0/20 giáo dục, 6 nhóm >=200 mục, SafeSearch; F3 retention tối đa 90 ngày từ ts. Chốt phương pháp đo, fixture, điểm bắt đầu/kết thúc, số lần lặp, điều kiện mạng và sai số trước nghiệm thu; không loại thất bại để cải thiện số. Q1–Q5 OPEN; không chốt denominator, clock/quota semantics hoặc cơ chế khóa.

**IV.9 — Traceability hai chiều (4C).** FR→AC→planned test→RED/GREEN tasks→receipt và chiều ngược lại. Bảo toàn 44 primary FR/AC, 90 tasks, 2A–2D, M01–M13, PQG01–PQG12 và 13 III links. 100% MUST traceable không phải 100% code coverage hay runtime PASS; không tạo ID mới chỉ do phê duyệt này.

**IV.10 — Evidence Receipt chuẩn hóa (4C).** Receipt ghi FR/AC/task/case khi áp dụng, test/layer, commit, build/artifact SHA-256 nếu áp dụng, thời điểm, OS/build/VM và fixture version, command/steps, expected/actual, status, sanitized log/artifact link và reviewer/decision. Hash chỉ nhận diện/toàn vẹn artifact, không chứng minh test chạy. Không dữ liệu trẻ thật, nội dung cấm, URL đầy đủ hoặc bí mật; metadata mới nếu cần phải review II.9/Change Control. Mẫu receipt là tài liệu, không phải receipt thực thi.

**IV.11 — Quy tắc trạng thái kiểm thử (4C).** PASS chỉ khi đã chạy, đạt đúng tiêu chí và đủ evidence; FAIL đã chạy không đạt; BLOCKED vì điều kiện/môi trường/evidence chưa đủ; NOT RUN chưa thực hiện; OUT OF SCOPE chỉ theo phê duyệt và không PASS; PASS — DOC ONLY không phải runtime PASS. Giữ kết quả gốc skip/xfail/error/thiếu evidence, không tính acceptance đạt. 2D.4-17 tiếp tục OUT OF SCOPE — NOT PASS.

**IV.12 — Reviewer độc lập và tính trung thực (4C).** Nhóm ba sinh viên có thể luân phiên Developer/Reviewer/Integrator; chưa phân công cá nhân. Self-review không phải independent review theo PQG10. AI chỉ hỗ trợ code/test/analysis, không giả chữ ký, phê duyệt giảng viên hoặc reviewer con người. 27 checklist reviewer-owned chỉ được tick bởi người có quyền thực sự; R12/S12 còn mở.

**IV.13 — Quality Gate và điều kiện nghiệm thu (4D).** Không tạo gate thay PQG/Safety Gate. G1 thiết kế trước hiện thực phụ thuộc, TDD, G2 kiểm tra actual implementation, G3 nghiệm thu bản ứng viên lab, reviewer và Owner quyết định riêng. 100% MUST traceable và nghiệm thu đạt, 100% applicable mandatory checks executed/passed; 0 mandatory FAIL/NOT RUN, unapproved/X fields, privacy/safety violation chưa xử lý hoặc blocker áp dụng chưa giải quyết. FAIL/BLOCKED/NOT RUN chặn phạm vi liên quan; không bình quân điểm hoặc dùng increment PASS thay full MVP. Không tự chấp nhận bỏ test bắt buộc.

**IV.14 — Regression và Defect Management (4D).** Lưu FAIL, nguyên nhân và FR/AC tác động; regression test tái hiện lỗi, sửa theo phạm vi, chạy lại test lỗi/phụ thuộc/full candidate regression và reviewer xác nhận trước đóng. Severity Critical (an toàn/giám sát ẩn/vượt quyền), High (quota/deletion), Medium (nghiệp vụ/UI), Low (trình bày) là phân loại đề xuất được duyệt về định hướng; không thay mức MUST, lỗi Low làm fail AC bắt buộc vẫn chặn AC. T086 giữ nguyên.

**IV.15 — Spec Kit Convergence (4D).** Đối chiếu Constitution/Spec/Plan/Tasks/implementation/evidence, tìm missing/extra/inconsistent/out-of-date, xử lý findings và regression, trình Owner quyết định mở. T001/T087 chưa chạy; xác minh lệnh và khả năng phiên bản Spec Kit thật trước dùng; không gọi script kiểm tra tài liệu là official speckit-analyze/converge. Lặp đến đạt hoặc báo blocker trung thực, không hạ yêu cầu.

**IV.16 — Acceptance, Release và quyền Owner (4D).** Phân biệt phê duyệt Constitution, Spec, Plan, implementation complete, QA acceptance, Owner acceptance và deployment/release authorization. Không suy diễn quyền qua các cấp; SHOULD/BONUS T088–T090 chỉ sau mọi MUST đạt. Không tự chạy CI, deploy Railway hoặc release khi có QA PASS; cần quyền riêng. IV.1–IV.16 chỉ phê duyệt riêng, chưa ratify tổng thể IV/V/Constitution.

All 16 selected, no additional comments. Keep R/S blocker rows verbatim. S04 FR-022/AC-022 wording remains OPEN; no change to FR/AC. Quickstart 2B provider-log wording aligned with existing E/C02 exclusion (OGK-controlled output remains). Evidence Ledger conventions extended with unfilled template only. Proposed reviewer allocation, severity classification, receipt layout and mappings are design directions, not actual assignment/approval/evidence. No new FR/AC/task/case or inventory ID. 16 planned governance mapping rows added. No full IV approval.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope; R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, lock/IPC mechanism, DNS provider, quota algorithm, new tool or framework selection. Safety Gate and PQG both mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned review mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole IV, V, Constitution, Specification and Plan not approved as a whole.

## IV-FINAL-RATIFICATION — Principle IV (2026-12-07)

PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); V and whole Constitution NOT RATIFIED.

Baseline `08e2976f9929c723ee8b5ff17de50e9d8c48eafd`; Constitution v0.1.22 draft.

Owner decision (verbatim):

> Final Ratification — Principle IV: Tôi phê duyệt chính thức toàn bộ Nguyên tắc IV (IV.1–IV.16 và Review 4A–4D) ở cấp nguyên tắc và thiết kế.
> Ý kiến bổ sung: Không
> Yêu cầu sửa và xác minh QA01–QA02, chuẩn hóa chú thích trạng thái QA08, bảo lưu các QA blocker còn lại. Khôi phục 16 mapping IV có tham chiếu hợp lệ và đúng ngữ nghĩa, không tạo FR/AC/task/case ID mới. Giữ nguyên I–III, II.4 có điều kiện xác nhận giảng viên, Q1–Q5 OPEN, blocker R/S, không Cloud Backup, Railway Logs nội bộ ngoài phạm vi. Không runtime PASS, không chốt kỹ thuật phụ thuộc, không triển khai hoặc CI/deploy, không phê duyệt V hoặc toàn bộ Constitution. Chỉ hoàn tất ghi nhận ratification và đồng bộ GitHub sau khi kiểm tra bảo toàn và sửa lỗi tài liệu thành công.

Retained scope: 4A IV.1–IV.4 TDD; 4B IV.5–IV.8 test strategy/safe lab; 4C IV.9–IV.12 traceability/evidence; 4D IV.13–IV.16 acceptance/convergence. All 16 clause texts and prior approvals retained verbatim. No normative FR/AC/task/case ID added. QA01–QA02 and QA08 completed at document level only, conditional on successful preservation and correction verification before branch update.

| Review finding | Issue | Disposition | Verification/dependency |
|---|---|---|---|
| QA01 | 16 IV mappings malformed (reference column held verification text; verification column undefined). | Corrected — DOC ONLY | Restored intended reference sets and original verification text, checked structure and semantic correspondence; NOT RUN unchanged. |
| QA02 | Blank receipt heading was inline. | Corrected — DOC ONLY | Standalone Markdown heading; template unchanged and empty. |
| QA03 | KPI measurement protocol, fixtures, repetitions, conditions. | OPEN — affected scope blocked | Q1–Q5/Plan; no threshold or protocol changed. |
| QA04 | No native test/evidence. | OPEN — affected scope blocked | Windows Lab. |
| QA05 | No independent reviewer assignment/acceptance. | OPEN — affected scope blocked | PQG10/R12/S12. |
| QA06 | [CLI and checkout integration verified](evidence/spec-kit-activation/README.md#tích-hợp-vào-checkout). Final analysis, convergence and review pending. | OPEN — affected scope blocked | T001/T087. |
| QA07 | FR-022 wording versus F2 MUST. | OPEN — affected scope blocked | S04/Spec/Plan; FR-022 and AC-022 unchanged. |
| QA08 | AC-030 contains historical 'final II.9 not approved'. | Annotated — DOC ONLY | Adjacent explicit current-status note, original AC exact; AC-030/T076/T083 NOT RUN. |

Prior IV-4A–4D document validation had a false-negative reference completeness check: missing references produced zero unknown IDs. Preserve its history, but supersede the mapping-quality assertion with corrected verification in docs/draft-validation.md. No claim of independent human acceptance.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12 and QA03–QA07 remain unresolved for affected scope; R11 prior status alignment preserved. QA01/QA02/QA08 document corrections only, not acceptance or blocker closure for runtime. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, DNS provider, quota algorithm, new tool/framework or KPI measurement protocol selected. Safety Gate and PQG mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. V, whole Constitution, Specification and Plan not approved as a whole.

## V-5A–5D — Owner approval of V.1–V.16 (2026-12-07)

V.1–V.16 (Review 5A–5D) APPROVED BY OWNER — principle and design directions only; whole Principle V NOT RATIFIED, pending separate Final Ratification; whole Constitution NOT RATIFIED.

Baseline `636c4b81f7d09d2e490c944834a78b9adad170dc`; Constitution v0.1.23 draft.

Owner decision (verbatim):

> Review Nguyên tắc V: Tôi phê duyệt ở cấp nguyên tắc và định hướng thiết kế các mục:
> V.1 — Bảo toàn kiến trúc tổng thể theo đề bài
> V.2 — Giữ công nghệ phù hợp với đề bài
> V.3 — Modular Monolith thay vì Microservices
> V.4 — Ranh giới trách nhiệm và nguồn dữ liệu có thẩm quyền
> V.5 — Phân rã module OGK-Agent
> V.6 — Phân rã module OGK-Server
> V.7 — Dependency Rules và tách domain khỏi adapter
> V.8 — Shared modules và quy chuẩn tổ chức code
> V.9 — Contract-first và ranh giới giao tiếp
> V.10 — Data Ownership và Privacy Boundary
> V.11 — Transaction, Offline và tính nhất quán
> V.12 — Shared Report Engine
> V.13 — Quản lý cấu hình và dependency
> V.14 — Database Migration và vòng đời vận hành
> V.15 — Khả năng bảo trì và quan sát vận hành
> V.16 — Architecture Quality Gate và kiểm soát độ phức tạp
> Các mục chưa chọn tiếp tục thảo luận.
> Ý kiến bổ sung: file không quá 500 dòng, hàm không quá 40 dòng, tách hàm ra thành các hàm nhỏ clear logic, tácg UI thành các widget nhỏ để dễ quản sát dùng lại
> Giữ nguyên I–IV, I-01, II.4 có điều kiện xác nhận giảng viên, Q1–Q5 OPEN, các blocker R/S và QA03–QA07, không Cloud Backup, Railway Logs nội bộ ngoài phạm vi. Chỉ ghi nhận nội dung đã duyệt và đồng bộ GitHub sau khi kiểm tra bảo toàn và mapping đầy đủ đúng ngữ nghĩa. Chưa phê duyệt tổng thể Nguyên tắc V hoặc toàn bộ Constitution, chưa duyệt Specification/Plan tổng thể, không chốt kỹ thuật phụ thuộc, không runtime PASS, không triển khai hoặc CI/deploy.

**V.1 — Bảo toàn kiến trúc tổng thể theo đề bài (5A).** Giữ 5 thành phần cấp đề bài: OGK-Agent Service, Tray UI Subsystem, OGK-Server, Parent Dashboard, kho dữ liệu cục bộ. I-01 giữ Core Service LocalSystem và hai tiến trình Standard User độc lập Status UI/Child Dashboard; Server SQLite nội bộ. IPC xác thực, quyền tối thiểu, visibility, NT6, safe stop/recovery giữ nguyên; không thêm tiến trình đặc quyền hoặc đổi kiến trúc I-01.

**V.2 — Giữ công nghệ phù hợp với đề bài (5A).** Python 3.11+, Windows 10/11 x64, pywin32/psutil, FastAPI/Uvicorn, SQLite/SQLAlchemy WAL phía Server, HTTPS TLS 1.2+ và WebSocket theo đề. Jinja2+HTMX đề xuất, React nhẹ được phép; toolkit tray, Named Pipe/HTTP, Alembic và pytest theo Plan hiện có, chưa chọn mới/chốt. Ít dependency, phù hợp 3 người/7 tuần.

**V.3 — Modular Monolith thay vì Microservices (5A).** Một monorepo Python theo Plan; OGK-Server là một ứng dụng modular monolith, module nghiệp vụ có boundary và transaction phù hợp, không chia thành microservices độc lập hoặc truy cập tắt dữ liệu. Agent/Server vẫn giao tiếp mạng. Không thêm Redis/Kafka/RabbitMQ/Kubernetes/API Gateway hay hạ tầng riêng nếu chưa chứng minh cần thiết và phê duyệt.

**V.4 — Ranh giới trách nhiệm và nguồn dữ liệu có thẩm quyền (5A).** Server có thẩm quyền identity/consent/ownership/policy phát hành/quota chung/deletion generation; Core Service chịu trách nhiệm runtime cục bộ, đo usage, áp dụng policy hợp lệ, cache; Status UI minh bạch, Child Dashboard báo cáo/yêu cầu, Parent Dashboard qua Server; Shared chỉ hợp đồng/logic thuần. UI không sửa DB hoặc gọi đặc quyền trực tiếp; Agent offline không tự phát hành policy/cấp lại quota. Phân biệt trạng thái xác nhận, local pending và authority; Q2/Q4/Q5 mở.

**V.5 — Phân rã module OGK-Agent (5B).** Giữ bảy nhóm trách nhiệm theo Plan: service/ (runtime, composition/lifecycle/gate); tray/ (status, dashboard, warning/explanation/request); time/ (usage/quota/schedule/clock); policy/ (verify/safety/app/domain); dns/ (proxy/SafeSearch); sync/ (heartbeat/command/outbox/deletion); storage/ (cache/crypto/persistence). time không trực tiếp điều khiển UI; policy đúng safety; DNS không mở rộng thu thập; sync không bypass deletion/quota; storage không mở rộng schema. Module không đồng nghĩa tiến trình; vị trí file chi tiết chờ Plan.

**V.6 — Phân rã module OGK-Server (5B).** 11 nhóm trách nhiệm logic, không bắt buộc 11 thư mục/dịch vụ: Auth & Session; Ownership & Enrollment; Device Authentication; Policy & Quota; Commands & Requests; Events & Synchronization; Reports; Audit; Retention & Deletion; Persistence & Crypto; Web Presentation. Qua use case/authorized query/transaction phù hợp; reports không bypass ownership, commands không tự cộng quota, auth không mặc nhiên đọc activity. Shared report semantics và quyền tối thiểu.

**V.7 — Dependency Rules và tách domain khỏi adapter (5B).** Phân lớp nhẹ: presentation/entry points gọi application/use case; use case dựa vào domain/interface; adapter OS/network/DB/clock hiện thực interface và nối tại composition root. Domain không import Windows/UI/network cụ thể; Agent không import Server internals và ngược lại, Shared không phụ thuộc Agent/Server; không vòng phụ thuộc. Giữ T004 interface OS/clock/transport, không chọn DI framework. Mock không thay native.

**V.8 — Shared modules và quy chuẩn tổ chức code (5B).** Shared chỉ chứa hợp đồng/logic thuần thực sự dùng chung: interfaces, events, policy, safety, reporting theo task hiện có; không utils tổng hợp, không nhân bản quy tắc, không global mutable state tùy tiện, không abstraction dư thừa. Một trách nhiệm chính, tên rõ, type hint ở boundary, tách I/O. Quy chuẩn bổ sung bắt buộc của Owner: mỗi file mã nguồn không quá 500 dòng (<=500), mỗi hàm/method không quá 40 dòng (<=40); tách hàm lớn thành các hàm nhỏ có trách nhiệm và logic rõ ràng; tách UI thành widget/component/template partial nhỏ, dễ quan sát, kiểm thử và tái sử dụng, phù hợp toolkit được chọn sau. Phạm vi diễn giải của coding standard: source do nhóm viết/bảo trì, gồm code ứng dụng, test/helper và code UI/template; không áp vào tài liệu Markdown/inventory, fixture dữ liệu, generated/vendor artifacts. Cách đếm dòng, nhận diện generated/vendor và cách kiểm tra sẽ đặc tả tại Plan, chưa chọn lint tool. Không tách cơ học để lách giới hạn, thay đổi hành vi hoặc bypass gate. Ngoại lệ nếu thật sự cần phải trình Owner qua Change Control, không tự miễn trừ. Chưa có source để đo, chưa nghiệm thu.

**V.9 — Contract-first và ranh giới giao tiếp (5C).** Đặc tả actor/scope/input/output/error/test trước hiện thực: Parent Dashboard HTTPS/session/CSRF/ownership; Agent HTTPS/WSS/device identity/version; UI-Service IPC xác thực đúng Windows session; Core-local storage ACL/crypto; Server-DB authorized query/transaction. 18 route/operation hiện tại là draft; heartbeat/policy/commands/events và M12 Child/Device cần hoàn thiện Q4/Q5/Plan; không chốt endpoint/payload/IPC vật lý.

**V.10 — Data Ownership và Privacy Boundary (5C).** Minimize từ source, strict validation tại local persist/upload/server insert, đúng scope, retention và crypto. Giữ 426 inventory rows, 14 thực thể logic Server, 12 nhóm Agent, 7 key/9 type ActivityEvent; metadata riêng; không đồng nhất nhóm logic với bảng/cột vật lý. Module chịu trách nhiệm toàn vòng đời, không thêm data sink/field/cache/log ngoài II.9. Giữ bốn X exclusions.

**V.11 — Transaction, Offline và tính nhất quán (5C).** Bảo toàn single-use enrollment, policy revision/audit transaction, refresh rotation, idempotent batch/grant, deletion generation/cutoff nhất quán ingest và ACK sau commit. Khi reconnect xác minh scope, policy/consent và deletion trước upload; không hồi sinh data, không lấy ActivityEvent history làm nguồn quota duy nhất. Q5 B quota chung theo child; offline mỗi máy dùng số dư hợp lệ trừ usage local chưa tính, chấp nhận aggregate overrun; không mặc định lease/reservation, không reset/regrant. Thứ tự logic không freeze protocol; Q1–Q5/Plan OPEN về concurrency, reconcile, clock, ACK và transaction boundary vật lý.

**V.12 — Shared Report Engine (5C).** Kế thừa II.6: cùng report semantics trên cùng synchronized valid data, scope, kỳ và timezone; UI khác quyền/thể hiện; local pending tách snapshot last-sync, không hứa parity tức thời; filter retention/deletion, invalidate/recompute cache. Không sao chép toàn bộ history Server hoặc tạo report microservice. II.10 DNS observed query count, không suy diễn duration/visit/pageview; Q4/Q5 multi-device/cache/Top10 mở.

**V.13 — Quản lý cấu hình và dependency (5D).** Một source Local/LAN và Cloud Lab conditional; config đúng quyền, secret ngoài source, policy versioned, retention theo phê duyệt, resolver Q3/II.4, dependency có version và review mục đích/rủi ro. Không debug/env flag bypass auth/TLS pin/NT6/PQG/Safety Gate; không thêm provider hay deploy trước instructor/Owner riêng.

**V.14 — Database Migration và vòng đời vận hành (5D).** Một nguồn quản lý schema/migration version mỗi DB; thay đổi field qua II.9, test contract/migration, bảo toàn crypto/key, event_ref/idempotency và deletion fence. M13 encrypted value/migration metadata chỉ định hướng; chưa chọn encoding/Alembic/schema. Rollback version ứng dụng không mặc nhiên restore dữ liệu cũ; snapshot lab cần fence, không Cloud Backup/Restore. Stop/uninstall giải phóng cấu hình OGK an toàn, không ghi đè admin.

**V.15 — Khả năng bảo trì và quan sát vận hành (5D).** Structured errors không echo nhạy cảm; log kỹ thuật tối thiểu đúng inventory/scope, F4 Audit riêng; active/offline/blocked minh bạch, không suy từ process alive; adapter testable, documentation module/contracts/dependency, packaging giữ I-01/quyền admin. Không analytics/crash reporting bên thứ ba hoặc behavioral telemetry. Railway internal Logs ngoài scope; OGK sanitation/audit bắt buộc.

**V.16 — Architecture Quality Gate và kiểm soát độ phức tạp (5D).** Tích hợp review kiến trúc vào G1/G2/G3, PQG và Safety Gate: AQ01 stack/I-01, AQ02 responsibility, AQ03 no cycles/bypass, AQ04 domain/adapter, AQ05 scoped contracts, AQ06 inventory data flow, AQ07 safety/lifecycle, AQ08 transaction/retry/deletion, AQ09 traceability/test layer, AQ10 complexity/scope và coding standard V.8. AQ labels là review checklist, không test-case/FR/task ID hoặc gate thay thế. Đánh giá trước Plan, trong code và trước acceptance; complexity change có requirement, lý do, impact dữ liệu/an toàn/test/bảo trì/7 tuần và quyền duyệt. MUST trước SHOULD/BONUS; không tạo architecture cho scope chưa phép. Không tự waive V.8; chưa kiểm thử/đo.

All 16 selected; additional mandatory code organization constraints in V.8/V.16. Source includes tests and UI; Markdown/inventory and generated/vendor/data artifacts not counted as source (scope interpretation; counting protocol pending Plan; no runtime exception). No new tooling, FR/AC/task/case ID or physical schema. A01–A10 retain architecture follow-ups of existing R/S/QA and Q/Plan gates; AQ01–AQ10 review labels integrated into existing gates, not new mandatory test IDs. No full V approval.

| Review finding | Gate | Retained design dependency | Status |
|---|---|---|---|
| A01 | Plan/Windows Lab | Toolkit Status UI/Child Dashboard và packaging. | OPEN — affected scope pending |
| A02 | S07/Q4/Plan | Named Pipe hay HTTP localhost. | OPEN — affected scope pending |
| A03 | Q4/Contracts | Child-view authentication và Child/Device M12 routes. | OPEN — affected scope pending |
| A04 | Q5 | Policy và quota chung nhiều thiết bị. | OPEN — affected scope pending |
| A05 | Q4/Q5 | Transaction boundary, event_ref và deletion race. | OPEN — affected scope pending |
| A06 | Q3/S05 | DNS toàn máy so với authorized Windows session. | OPEN — affected scope pending |
| A07 | Q4/Plan | Schema/migration/encryption format/key lifecycle. | OPEN — affected scope pending |
| A08 | II.4/R10 | TLS Edge, provider và Local/LAN tương thích. | OPEN — affected scope pending |
| A09 | Plan/T002/T004 | Cách đếm dòng và kiểm tra dependency/source/UI modularity; ngưỡng 500/40 đã duyệt, chưa chọn công cụ. | OPEN — affected scope pending |
| A10 | Q4/Q5 | Shared report format/cache/multi-device aggregation. | OPEN — affected scope pending |

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, lint tool or measurement protocol selected. Safety Gate and PQG mandatory; architecture review integrates with existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole V, Constitution, Specification and Plan not approved as a whole.

## V-FINAL-RATIFICATION — Principle V (2026-12-07)

PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); whole Constitution NOT RATIFIED, pending separate Full Constitution Final Ratification.

Baseline `20f12c5f3211e2164655c0064aa41bc972abc679`; Constitution v0.1.24 draft.

Owner decision (verbatim):

> Final Ratification — Principle V: Tôi phê duyệt chính thức toàn bộ Nguyên tắc V (V.1–V.16 và Review 5A–5D) ở cấp nguyên tắc và thiết kế, bao gồm quy chuẩn bắt buộc file mã nguồn không quá 500 dòng, hàm/method không quá 40 dòng, tách hàm nhỏ clear logic, UI widget/component nhỏ dễ quan sát và tái sử dụng.
> Ý kiến bổ sung: Không
> Giữ nguyên I–IV, I-01, II.4 có điều kiện xác nhận giảng viên, Q1–Q5 OPEN, các blocker R/S/QA/A, không Cloud Backup, Railway Logs nội bộ ngoài phạm vi. Ghi nhận các phát hiện tổng duyệt và mapping bổ sung dưới dạng follow-up thiết kế, chưa chốt kỹ thuật phụ thuộc hoặc công cụ đếm dòng. Không tạo FR/AC/task/case ID mới, không runtime PASS, không triển khai hoặc CI/deploy, chưa phê duyệt Specification/Plan hoặc toàn bộ Constitution. Ghi nhận quyết định, chuẩn hóa trạng thái tài liệu và đồng bộ GitHub sau khi kiểm tra bảo toàn và tính đầy đủ ngữ nghĩa mapping.

All V.1–V.16 and reviews 5A–5D ratified as a whole at principle/design level only. All 16 clause texts unchanged. Mandatory V.8/V.16: authored/maintained source file <=500 lines; function/method <=40 lines; split large functions into small, clear responsibilities; small reusable, inspectable and testable UI widget/component/template partials. No mechanical evasion, behavior change, bypass or self-waiver. Preserve V.8 scope interpretation (application, test/helper and UI source; not Markdown/inventory, data fixture or generated/vendor artifact); A09/Plan must settle exact counting/exclusion recognition and verification tooling before implementation; no method or tool chosen and no code measurements performed.

Final design review follow-ups: (1) preserve five lecturer components and three Agent processes, not extra services; A01/A02 native/UI/IPC decisions pending. (2) SQLite WAL does not resolve concurrency/deletion races; A04/A05/Q4/Q5 open. (3) `PUT /policy/{device_id}` is a draft operation, not a device-independent quota authority: later define Child-wide versus Device-specific scope, version/fanout, authorization, Q5 shared quota, no new endpoint/payload selected. Child-view and M12 details A03/Q4/Contracts open. (4) Heartbeat 60s is not an absolute online quota guarantee; preserve selected Q5 B offline exception, no reset/regrant on deletion or restart, no reservation/lease choice. (5) Shared report parity only for same valid synchronized data/scope/period/timezone; local pending/freshness separate; Top10 DNS query count and multi-device aggregation unresolved A10/Q4/Q5. (6) V.8/V.16 coding constraints mandatory, never trade away validation/safety/transaction to meet limits; examples of UI widget decomposition and physical line counting are non-normative, A09 pending. (7) AQ01–AQ10 remain integrated with existing G1/G2/G3/PQG/Safety Gate, all NOT RUN, not a new gate or runtime result. No independent human reviewer signoff.

Supplemental design traceability links (existing IDs only; four rows enriched, all NOT RUN):

- V.5: AC-006, AC-013, AC-024 — NT6 safety, policy cache expiry Q2, DNS category coverage Q3; map existing requirements, no mechanism selected. NOT RUN.
- V.9: AC-037, AC-038, AC-039 — Session/CSRF, TLS/pin and scoped device credential/rotation contracts; A02/A03/A08 remain OPEN. NOT RUN.
- V.11: AC-011, AC-013 — Command acceptance/ACK and policy expiry behavior, Q1/Q2/Q5; do not choose offline or reconciliation algorithm. NOT RUN.
- V.12: T073, T074, T075, T080, T081, T082 — Existing RED/GREEN pairs for AC-027 Top 10/DNS metrics, AC-028 child report freshness, AC-029 retention/deletion filtering and parity; Q4/Q5 still OPEN. NOT RUN.

A01–A10, R/S/QA rows retained exactly. No new FR/AC/task/case ID or authority to implement. Separate Full Constitution Final Ratification is still required.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing gates, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole Constitution, Specification and Plan remain NOT RATIFIED/NOT APPROVED.

## FULL-CONSTITUTION-FINAL-RATIFICATION — Whole Constitution (2026-12-07)

FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25).

Approved baseline: `9707cdc549b1a8576e7abd81fdd73edded5e0fa6` (Constitution v0.1.24). Version v0.1.25 records the Owner approval and document status alignment only; no principle or technical requirement is changed. Preserve I-01, II.1–II.10 (II.4 conditional), II.9.1–II.9.10, III.1–III.13, IV.1–IV.16, V.1–V.16 and their prior approvals. Mandatory V.8/V.16 source <=500 lines/file, <=40 lines/function or method, small clear functions and small reusable UI components; A09/Plan counting and verification tooling still OPEN.

II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

Owner decision (verbatim):

> Final Ratification — Full Constitution OpenGuard Kids: Tôi chính thức phê duyệt toàn bộ Nguyên tắc I–V và I-01 của Constitution v0.1.24 tại commit 9707cdc ở cấp nguyên tắc và thiết kế. Giữ II.4 có điều kiện, Q1–Q5 OPEN, toàn bộ blocker R/S/QA/A và Quality Gates. Đồng bộ hồ sơ, tăng phiên bản Constitution, kiểm tra tính nhất quán và commit GitHub. Chưa phê duyệt Specification/Plan, chưa chốt kỹ thuật phụ thuộc, không triển khai code hoặc CI/deploy.

Ratification does not replace instructor approval or authorize implementation. Source assignment and all prior decisions remain authoritative; no FR/AC/task/case/inventory/control ID or mapping is changed. The next review is Q1–Q5, separately approved.

## II-4-INSTRUCTOR-CONFIRMATION (2026-12-07)

II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).

Baseline: `611e3cbab5a91605b725049854978d07037c28a6` (v0.1.25). v0.1.26 records satisfaction of the instructor-confirmation condition only. Railway PaaS/Persistent Volume may replace VPS Lab; external DNS Resolver may receive only permitted minimal DNS queries after local filtering, without attached child/device IDs, credentials or activity history. Existing synthetic consented lab scope, third-party data prohibition outside the approved boundary, encryption, retention and egress restrictions remain. No direct instructor correspondence was supplied; provenance is Owner attestation. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory.

Owner decision (verbatim):

> Tôi xác nhận giảng viên đã đồng ý cả hai phương án. Gỡ điều kiện II.4, đồng bộ hồ sơ, tăng phiên bản Constitution và commit GitHub. Giữ nguyên Q1–Q5 và các blocker khác.

## Q1-A — Owner decision (2026-12-07)

Owner selected option C: quota exhaustion starts a fixed 60-second grace period for saving work; safe restriction follows expiry. For a 180-second quota, grace begins at 180 seconds and restriction at 240 seconds. Grace does not increase granted quota; restart, reconnect or clock rollback must not renew it. NT6 always takes precedence. No configurable or 300-second grace approved. Instructor confirmation of the interpretation of 'lock on time' remains pending; schedule and immediate remote command grace semantics remain Q1-E/F review items. Q1-A design direction approved conditionally; Q1–Q5 remain OPEN, all R/S/QA/A blockers and quality gates unchanged. No OS lock mechanism, quota algorithm or technical schema selected; no implementation, CI/deploy or runtime PASS. Constitution v0.1.26 unchanged. Existing FR-006/014/017, AC-006/014/017 and T030/T036/T031/T037/T034/T040 remain unchanged and NOT RUN.

Owner final clarification: “giữ 60s bám sát đê”.

## Q1-B — Owner approval (2026-12-07)

All six review items approved at design/acceptance-criteria level only; no exclusions or additional Owner comments. Baseline 5ddf23dc7e82ccf2b4ca16dda37b638c08f2380f; Constitution v0.1.26 unchanged.

- Q1-B01 Active Session Accounting: managed Windows session, foreground application and elapsed time since last input; no separate background process time or duplicate device time; no keystroke content, screenshots or window titles.
- Q1-B02 Idle Threshold: count first 300 seconds since last input while otherwise eligible; stop at 300 seconds, no retrospective refund; resume on input only when policy permits.
- Q1-B03 Time Source: monotonic elapsed time plus trusted-time cross-check; calendar time for schedule/day classification; clock rollback must not increase quota, renew grace or improperly reset period. Trusted-time protocol, reboot persistence/checkpoint and shared quota algorithm remain Q4/Q5/Plan dependencies. Record minimal technical anomaly, no new ActivityEvent type or field.
- Q1-B04 Warning System: remaining quota thresholds 10/5/1 minutes; omit thresholds already passed at initial short quota, no repeated unchanged warnings; if sync crosses multiple thresholds show current relevant warning only; valid extra time re-arms applicable thresholds. Fixed 60-second grace per Q1-A; no third-party personal activity notifications.
- Q1-B05 Windows Lifecycle: no quota accrual while locked, sleeping, hibernating, shut down, idle at threshold or outside managed account scope; no separate background process accrual. Grace countdown separate, no extra quota deduction; restricted time not counted as locked usage. NT6 exempt resource accounting remains Q1-D; grace behavior during sleep/recovery remains Q1-G and must not renew grace.
- Q1-B06 Acceptance Criteria: 60-minute stopwatch comparison absolute error <=30 seconds including lock/idle; idle 10 minutes counts first five only if otherwise eligible; lock 10 minutes and sleep 30 minutes excluded; rollback three hours does not increase quota; restart preserves accrued usage; no duplicate process accounting on one device; 15-minute quota warns at 10/5/1, 3-minute quota at 1; grace 60 seconds. Existing FR-016/017/018, AC-016/017/018 and T033/T039, T034/T040, T035/T041 preserved; all tests NOT RUN. No new normative IDs.

Q1-A instructor confirmation of lock-on-time interpretation still pending. Q1-C through Q1-H remain OPEN; Q1–Q5 OPEN; all R/S/QA/A blockers and Privacy/Safety/Architecture Quality Gates preserved. No physical/wire schema, Windows API, trusted-time protocol, quota algorithm or implementation selected. No code, CI/deploy, release, official Spec Kit execution or runtime PASS authorized.


## SC01–SC16 — Owner approval (2026-12-07), Constitution v0.1.27
SC01: No seven-week/three-student design constraint; original assignment unchanged.
SC02: Independent daily quota per managed device replaces Q5 B shared child quota and its offline aggregate-overrun semantics. Parent configures device quota; ADD15 targets selected authorized device. Two devices with 90 minutes each allow 180 device-minutes. Offline uses valid local remaining quota; no regrant on reboot/reconnect/rollback. No shared-budget lease/reservation. Q5 remains OPEN for reset/timezone, persistence, policy changes, reporting and acceptance; instructor interpretation if needed.
SC03: Monotonic time, durable local quota, authenticated server time cross-check; no separate time infrastructure.
SC04: DNS proxy, SafeSearch, six categories/200 entries, 48/50 and 0/20 education, DoH appendix, NT6 and scope retained; no general firewall/custom driver by default.
SC05: Simplify deletion only after Q4 validation; retain generation AND deleted_through, anti-resurrection, ACK and all current invariants. No schema change or loss of valid post-cutoff data authorized.
SC06: Periodic cleanup and expiry checks; 90 days from event ts.
SC07: Shared reporting module, SQL where appropriate, scoped in-memory aggregation for encrypted fields; DNS query counts unchanged.
SC08–09: Standard auth/crypto libraries, existing F5/II.5 controls, simple credential/pin lifecycle; HMAC candidate only.
SC10–11: Shared checklist and equivalent test evidence with full assertions and mapping; retain every privacy/safety/architecture criterion, hard gates, TDD and independent native QA.
SC12–16: Constitution normative rules; Decision Log history; Spec/Plan requirements/design; Data Model/Contracts/PRIVACY authoritative respective domains; Tasks/Traceability/Evidence retain IDs and mappings. Reduce duplicate prose only after semantic equivalence check.
SS03 unresolved; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07, A01–A10 unresolved; R11/QA01/QA02/QA08 corrections preserved. G1 CONDITIONAL/BLOCKED; G2/G3 NOT RUN. All MUST/SHOULD/BONUS, NT1–NT6, I-01, 500/40, UI modularity, II.4 boundaries retained. Spec/Plan NOT APPROVED. No schema, TTL, provider, lock, IPC or protocol freeze. No code/CI/deploy. Earlier conflicting shared-quota and staffing constraints superseded; dependent draft rows require reconciliation, not acceptance.


## Semantic reconciliation — SC01–SC16
SC02 current behavior: independent device quota, selected-device ADD15, valid local offline balance, no regrant. Historical Q5 B retained for audit only. Q1–Q5 OPEN, SS03 unresolved, blockers and gates unchanged. Structural checks preserve 88 FR/AC definitions, 90 task IDs and table row counts in edited inventory/traceability. Full semantic equivalence and deduplication not yet demonstrated; no runtime acceptance.


## Q1-C / SS03 — Owner-selected Safe Lock (2026-12-07)
LOCK restricts ordinary applications and Internet; UNLOCK removes only Safe Lock restrictions, not Windows session authentication. Reuse LocalSystem Core Service, psutil/pywin32 process detection and termination (not guaranteed pre-execution blocking), OGK-owned scoped Windows Defender Firewall rules and DNS Proxy. Preserve WSS, NT6 school/emergency access, visible Status UI and Child Dashboard. No adapter disable, custom driver, VPN or credential bypass. Termination risks unsaved data; unlock does not restore terminated processes. Preserve normal policy and unrelated firewall rules; ACK verified state only. Grace 60s, schedule <=5s, urgent online commands <5s. Q3 must resolve DNS bypass/cache/direct IP/existing connections and scope. Q1-E/F/G design approved by subsequent Q1-D–H decision; dependent acceptance remains open; instructor equivalence and quota/grace interpretation pending. Q1–Q5 OPEN, all R/S/QA/A blockers and gates retained, runtime NOT RUN. Design selection only; no code/CI/deploy.


## Q1-D–H — Owner approval (2026-12-07)
All D01–D03, E01–E03, F01–F05, G01–G04 and H01–H12 approved at design level, without amendments. Q1-A–H design decisions complete; Q1 remains OPEN for instructor equivalence/grace interpretation, dependent Q2–Q5 and runtime acceptance. SS03 design selected, acceptance pending.
- D: permanent NT6 school/111/emergency/OS safety exceptions; Status UI, Child Dashboard and authenticated server channel preserved. Shared logical exception policy across App Controller, Firewall and DNS; reject conflicting restrictions, no false success; safety > valid operation > authorized command > schedule > quota > app/DNS policy. No real emergency calls in lab.
- E: 7×48 half-hour schedule, local evaluation every second, effective restriction <=5s outside allowed slot, no grace for schedule; auto release only if schedule permits, quota available and no manual lock. Quota grace 60s does not delay schedule lock. Timezone/reset Q5.
- F: LOCK immediate manual restriction, no grace; UNLOCK clears manual lock only, does not override schedule/quota; ADD15 targets selected device, releases quota restriction only if other conditions permit. WSS urgent commands <5s online, authenticated ownership, deduplication, ACK verified effective state; offline not reported applied, heartbeat 60s fallback. Expiry/auth details Q2/Q4. No Windows credential bypass.
- G: reuse SQLite logical quota/grace/manual lock/policy/receipt state, no physical schema freeze. Valid cache offline; restart reevaluates, sleep/hibernate excludes usage and never renews grace. SCM public recovery subject to gates; dashboard crash alone not interruption; loss of actual icon visibility stops collection/restriction, bounded public recovery then safe stop; admin stop respected. Only OGK-owned firewall rules removed/reconciled, preserve unrelated rules; crash persistence of rules requires native verification. No shutdown/logoff for F1; process termination risks unsaved data, particularly immediate/schedule lock. Expiry Q2.
- H: reuse existing AC/tasks/traceability and gates, no new IDs. H01 quota 3min (AC-014); H02 warnings 10/5/1 and H03 grace 60s (AC-017); H04 schedule <=5s (AC-015); H05 error <=30s/hour (AC-016); H06 rollback 3h (AC-018); H07–09 LOCK/UNLOCK/ADD15 <5s online, correct target and no duplicate (AC-011); H10 NT6 (AC-006); H11 recovery no regrant (AC-014); H12 actual application/network restriction F1/F2/Q1/Q3. Native tests integrated into implementation, all NOT RUN. Preserve all R/S/QA/A blockers, PQG/Safety/AQ, Q1–Q5 OPEN, G1 conditional/blocked, G2/G3 NOT RUN. No code/CI/deploy or Spec/Plan approval.


## Q2-A–G — Owner approved design (2026-12-07)
All groups approved without amendments. Cache expires 72h after authenticated policy confirmation; fail-open removes only OGK restrictions, stops new activity collection and notifies. Reboot/rollback never renews expiry; uncertain validity safe stop. Valid offline cache enforces quota/schedule/Safe Lock/NT6, buffers events and requests, shows cached/local reports. Urgent LOCK/UNLOCK/ADD15 pending commands expire after 5 minutes, ordered and deduplicated; no false applied status, reconcile lost ACK. Reconnect authenticates TLS/pin/token, checks consent/revocation/deletion before upload, validates latest policy, reevaluates restrictions and valid commands, syncs eligible batches, resumes WSS/60s heartbeat. SQLite outbox, durable commit before ACK, delete queue only after valid ACK, 90-day retention and 7 fields/9 types unchanged. Reject tampered policy and unsafe TLS fallback; offline token expiry subject to valid authorized cache; I-01/F5 and NT6 preserved. Existing AC-010/012/013 and linked gates cover expiry, restart, offline quota, duplicate batch, stale command, reconnect, revocation and NT6. All NOT RUN. Q2 design complete, acceptance OPEN; Q1–Q5 OPEN, all R/S/QA/A blockers retained; Q4/Q5 time/revocation/deletion details pending. No physical schema freeze, code/CI/deploy or Spec/Plan approval.


## Q3-A–H — Owner approved design (2026-12-07)
All eight groups approved without amendments. A: Python dnslib DNS proxy 127.0.0.1:53 UDP/TCP, Windows Defender Firewall, Core Service, SQLite/in-memory lookup, configured resolver only; no VPN/kernel driver/HTTPS interception. B: NT6 > parent deny > parent allow > category > default; normalize case/trailing dot/IDN, exact or label-boundary subdomain match, REFUSED locally with visible explanation, never forward blocked queries. C: >=200 unique entries across six categories; age 6–11 defaults allow education/entertainment/unclassified, deny social/games/age-inappropriate; parent configurable except NT6. D: Safe Lock managed-app termination, scoped OGK firewall, DNS exception allowlist, managed Microsoft Edge URLBlocklist/URLAllowlist; other browsers restricted unless equivalent; preserve server/NT6 and unrelated admin rules, restore ordinary policy on unlock. E: standard-user scope, managed browser Secure DNS disabled, restrict unauthorized DNS/DoT, refresh cache on policy change, address direct IP/IPv6/existing connections/VPN via scoped controls; no absolute bypass claim or admin resistance. Broad firewall deny must not override safety exceptions. F: Google/Bing supported SafeSearch DNS rewrite, no HTTPS decryption or search terms. G: transient full domain for filtering, registrable domain only for F3, no URL/content/keywords/upstream identifiers or inferred website duration; single managed child account lab, no attribution of unknown/system/admin/other-session DNS; no unauthorized whole-machine restriction. H: >=48/50 predefined safe blocked fixtures, 0/20 separate education fixtures, >=200 six categories; appendix 60 is source not denominator; Wireshark/nslookup/browser/firewall/WSS evidence, reuse AC-006/011/023–025 and existing mappings/gates. Edge dynamic policy latency, existing connections, per-account scope, DNS attribution and school dependencies require native verification; all NOT RUN. Q3 design complete, acceptance OPEN; Q1–Q5 OPEN, R/S/QA/A blockers retained, G1 conditional/blocked G2/G3 NOT RUN. No physical schema freeze, code/CI/deploy or Spec/Plan approval.


## Q4-A–J — Owner approved design (2026-12-07)
All ten groups approved without amendments. A: Argon2id (argon2-cffi), unique salt, password >=10, 5 failures/15min lock, IP/account rate limit, server session 12h, HttpOnly Secure SameSite=Lax, CSRF, logout revocation, PyOTP TOTP bonus. B: single-use 8-character pairing 10min, consent, UUID device ID, installation identity digest, random opaque tokens stored as digest server-side, access 15min, refresh 30 days from issue/rotation, old token invalidated, DPAPI/ACL, revocation. C: parent/child-view/admin scoped ownership at query layer; admin no default activity access or policy/delete rights; Windows admin distinct. D: HTTPS/WSS TLS1.2+ hostname and certificate pinning, heartbeat60, per-device independent HMAC-SHA256 key, canonical scoped/versioned policy, constant-time verification, reject tampering/rollback. E: cryptography AES-256-GCM unique nonce per key, server env keys, Agent DPAPI+ACL, authorized in-memory decrypt, key versions and safe migration, trusted current/backup TLS pins, no custom PKI/KMS. F: pywin32 Named Pipe with ACL, client identity/session and operation allowlist; status/report/request only, no direct unlock/quota/file/shell, no UI elevation. G: activity/requests/audit/sync metadata <=90 days, report cache no longer than source, consent active management+90 days, deletion receipt 90 days after completion, account/device/current policy lifecycle; token validity distinct from minimal revocation/replay metadata. H: generation plus deleted_through cutoff, server delete then per-device local/cache/outbox deletion ACK, offline pending not complete, preserve verifiable post-cutoff data, quarantine unverifiable data without silently deleting legitimate out-of-scope data, minimal tombstone while stale upload possible, deletion never regrants quota. I: revoke server credentials immediately, offline cache max72h per Q2, stop and remove OGK restrictions upon receipt, I-01 visibility, legitimate admin stop/uninstall, restore OGK changes only, new enrollment/consent after reinstall, uninstall not deletion ACK. J: existing PQG/Safety/AQ and FR/AC/tasks cover auth/session/token/IDOR/CSRF/HMAC/version/TLS/IPC/retention/deletion/revocation/uninstall; NOT RUN. Physical schema, IPC wire format, refresh lost ACK, Railway pin rotation, reboot time and concurrent deletion details pending Plan/implementation. Q4 design complete, acceptance OPEN; Q1–Q5 OPEN, all R/S/QA/A blockers retained, G1 conditional/blocked G2/G3 NOT RUN; no code/CI/deploy or Spec/Plan approval.


## Q5-A–I — Owner approval and clarification design completion (2026-12-07)
All nine groups approved without amendments. A: independent per-device quota, no distributed shared balance. B: weekday/weekend limits, reset once at midnight policy time, no carryover, policy changes preserve consumed time, zero quota restricts ordinary use with NT6. C: fixed Asia/Ho_Chi_Minh UTC+7 for schedule/report/reset, UTC timestamps, monotonic duration and authenticated server time; no reset when new day cannot be trusted after reboot, no separate time server. D: Q1-B accounting unchanged, foreground only, first 300s idle counted, lock/sleep/hibernate/Safe Lock/grace/out-of-scope excluded, SQLite operational counters separate from activity, checkpoint <=5s and at transitions; crash loss/no regrant must be tested. E: SHOULD group quota, one group per app, count once in total and corresponding group, group exhaustion restricts that group only, unlimited group still subject to total except NT6. F: ADD15 and approved requests/reward BONUS target selected device, deduplicate by command receipt, expire end of current day, no override of schedule/manual lock or automatic group grant. G: shared SQL reporting module, day UTC+7/week Monday–Sunday, top10 apps sum valid duration_sec, top10 domains count observed domain_query only, blocked_app/domain counts, requests and responses, child/device filter, ties by name, concurrent device minutes summed not person elapsed time. H: parent/child parity same synchronized scope/period/data, offline cache and last sync, pending separately, 90-day expiry and Q4 deletion, operational quota not reset or used to reconstruct deleted history. I: reuse AC-014/016/018–020/027–029 and existing tasks/gates for independent quota, reset, reboot, rollback, <=30s/hour, duplicate grants, groups, rankings, parity, deletion/retention. All NOT RUN. Q1–Q5 design decisions complete (42 groups); acceptance/dependencies remain OPEN, including instructor equivalence/grace and per-device interpretation, native Windows/network safety, trusted time/crash recovery, physical schema and security/deletion protocol details. All R/S/QA/A blockers retained, G1 conditional/blocked G2/G3 NOT RUN. Clarification design approval recorded; Specification and Plan separately pending Owner approval. No code/CI/deploy or CLI activation.


## Final Specification & Plan — Owner approval (2026-12-08)
SP01–SP07 approved without amendments against Constitution v0.1.33 and commit 3b459db: Specification (44 FR, 44 AC, five stories, 41 MUST/1 SHOULD/2 BONUS), Plan, logical Data Model, Interface Contracts, 90 Tasks and bidirectional Traceability, existing Privacy/Safety/Architecture gates, Railway and Local/LAN scope. All Q1–Q5 design decisions retained. Approval is design-level and supersedes earlier pending Owner approval labels only; no physical schema/wire freeze or runtime acceptance. All R/S/QA/A blockers and Q1–Q5 acceptance dependencies remain OPEN; G1 conditional/blocked, G2/G3 NOT RUN. No code/CI/deploy. Next P1 Official Spec Kit Activation; not yet executed.

## Cấp khóa riêng và Core installer — ứng viên sau 8948a94

Yêu cầu Owner trong phiên tiếp theo: “Device Key Provisioning & Trusted Core Installer Closure” — hoàn thiện chuyển giao HMAC riêng từng thiết bị, DPAPI/ACL, bộ cài Core Service, SCM, khởi động, phục hồi và gỡ bình thường. Đây là hướng triển khai được yêu cầu, không tự ghi Owner đã duyệt chi tiết giao thức hoặc nghiệm thu.

Lựa chọn kỹ thuật ứng viên: tái sử dụng HTTPS đã pin và bearer token đang hợp lệ, chỉ bật endpoint cấp khóa trong LAN rõ ràng; không truyền master key, không thêm KMS hoặc trường ActivityEvent. Lưu một khóa xác minh riêng trong bản mã AES-GCM của credential_state, khóa mã hóa được DPAPI bảo vệ. Không đổi khóa đang dùng hoặc cấp khóa cho trạng thái claimed thiếu khóa. Giữ callback cũ cho fixture. Giữ L01; marker first-start cố định trong root cài đặt bảo vệ quyền tạo vault ban đầu khi mất cả thư mục state, không thay thế L01. Chọn manual demand-start, một crash-restart giới hạn rồi no action, disable trước normal removal để ngăn restart đã xếp hàng, không force kill, không auto-start/reboot/command recovery. Gỡ chỉ SCM record đúng bản cài, không tự xóa dữ liệu hoặc Python do admin chuẩn bị. Cần kiểm chứng trên Windows Client được phép, review vòng đời khóa và xử lý thu hồi/xóa riêng. Không tự đóng gate hay thay đổi phạm vi synthetic.


### 2026-12-21 · Chính sách gia đình và hồ sơ trẻ

Theo yêu cầu của Owner, một gia đình có một bản chung. Thiết lập riêng theo hồ sơ trẻ được ưu tiên khi trùng quy tắc, áp dụng cả trên máy ghép sau này. Khi chuyển đổi, dùng bản được cập nhật gần nhất trong các máy đủ điều kiện của trẻ. Lịch và hạn mức dùng cùng cấu hình trên các máy của trẻ. Số phút đã dùng và thời gian cộng thêm vẫn tính riêng trên từng máy theo Q5. Giữ nguyên NT6, quyền sở hữu, đồng ý và chữ ký cho từng thiết bị. [Phạm vi kiểm thử](evidence/family-policy.md).
