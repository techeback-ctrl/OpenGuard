# PRIVACY.md — Canonical Privacy Data Inventory

## 21/12/2026 · Báo cáo gia đình trên Dashboard

T061/T069, T073/T080 · FR/AC-043, 027 · Q4/Q5. Máy chủ xác minh phiên phụ huynh, mã CSRF, quyền sở hữu hồ sơ và quan hệ giữa máy với hồ sơ trước khi tổng hợp. Báo cáo chỉ đọc các sự kiện còn hiệu lực sau mốc xóa của từng trẻ. Mỗi hàng phân bổ gồm mã trẻ, mã máy và số giây theo ngày. Trình duyệt đối chiếu tên từ danh sách máy đã xác thực. Chỉ hiển thị bảng xếp hạng trong phạm vi đã chọn.

Không thêm trường vào ActivityEvent, không lưu bảng tổng hợp riêng và không gửi dữ liệu cho dịch vụ biểu đồ bên ngoài. Không dùng bộ đếm hạn mức để tạo lại lịch sử. Số truy vấn DNS không được quy đổi thành thời gian xem web. Xem [hợp đồng báo cáo](specs/001-openguard-kids-mvp/contracts/interfaces.md).

## Yêu cầu cho phép ứng dụng từ Agent

Khi Core trả quyết định chặn ứng dụng thông thường trong phiên quản lý, Core giữ tạm tối đa 16 tên tệp kèm SHA-256 trong RAM. Mỗi mục chỉ dùng được trong 30 giây từ lần chặn gần nhất, cùng phiên hiển thị. Core dọn mỗi giây và khi dừng. Nếu cùng tên có nhiều mã thì Core không chọn thay người dùng.

Khi trẻ gửi yêu cầu ứng dụng, Core có thể kèm `app_sha256` qua HTTPS đã xác thực tại `POST /device/requests`. Không thêm trường vào ActivityEvent, bản lưu thử lại hay biểu mẫu trẻ. Server chỉ nhận trường này từ thiết bị ghép nối đúng phạm vi. Mã nằm trong `ChildRequest.safe_subject` đã mã hóa khi chờ quyết định, chịu cùng giới hạn xóa và lưu trữ của yêu cầu (tối đa 90 ngày). Khi duyệt hoặc từ chối, Server loại mã khỏi yêu cầu trong cùng giao dịch. Quy tắc đã xuất bản và kiểm toán tuân theo vòng đời hiện có. Không gửi đường dẫn, không đưa mã lên trang yêu cầu hoặc biên nhận công khai.

## 21/12/2026 · Đồng hồ trên Dashboard phụ huynh

Với tín hiệu hợp lệ, Server giữ trong bộ nhớ số giây còn lại và một cờ cho biết Agent có đang tính thời gian hay không. Cờ này lấy từ trạng thái hiện có trong heartbeat. Chỉ trang của phụ huynh có quyền với thiết bị nhận các giá trị đó cùng thời điểm nhận tín hiệu và thời hạn hiển thị. Trình duyệt ước tính tại chỗ, dừng khi Agent báo nhàn rỗi hoặc khóa máy và bỏ số cũ khi mất hiệu lực, đến 00:00 giờ Việt Nam hoặc khi thiết bị ngoại tuyến. Không ghi lịch sử heartbeat, thêm trường vào ActivityEvent hoặc lưu số ước tính vào thiết bị. Quyết định hạn mức vẫn ở Agent.

## 21/12/2026 · Phạm vi đo hoạt động Windows cho báo cáo

- Khi cửa sổ trạng thái hoặc biểu tượng hiển thị, phiên mở và chưa đủ 300 giây nhàn rỗi, Status UI có thể gửi thêm `foreground_pid` trong mẫu qua Named Pipe của phiên đã xác thực. Core kiểm tra SID, phiên, quyền và thời điểm tạo tiến trình. PID và đường dẫn chỉ dùng trong RAM. Tên tệp thực thi hợp lệ là nhãn báo cáo, không cấp quyền chặn hay miễn trừ ứng dụng. Không đọc tiêu đề, phím hoặc nội dung.
- Khi tuyến DNS Windows đang hoạt động, Core đối chiếu tạm thời đầu cuối loopback với bảng socket của Windows, PID và token trước và sau xử lý. Bỏ qua nếu không rõ chủ sở hữu, nhiều kết quả, sai người dùng, phiên hoặc quyền. Không lưu bảng socket, địa chỉ, cổng hay PID. Dịch vụ DNS trung gian dùng chung không chứng minh được nguồn. Tên đầy đủ chỉ phục vụ phân giải và chuẩn hóa trong RAM. Chỉ tên miền đăng ký theo danh sách hậu tố cục bộ đi vào sự kiện. Danh sách miền giả lập vẫn giới hạn riêng.
- Quyền thu thập, chính sách đã xác minh, thời gian tin cậy, phạm vi thiết bị, thế hệ xóa và kiểm tra trước khi ghi vẫn bắt buộc. Dùng lại bảy trường ActivityEvent, hàng đợi và kho mã hóa, giới hạn 90 ngày từ thời điểm sự kiện. Không thêm nơi nhận. [Kiểm thử và giới hạn](docs/evidence/windows-report-events.md) chỉ dùng dữ liệu lab.

## Đồng bộ chính sách và xác nhận áp dụng

Server gửi phiên bản, mã thiết bị và mã hồ sơ qua WSS đã xác thực. Agent đối chiếu phạm vi, tải chính sách có chữ ký qua HTTPS và trả phiên bản cùng kết quả. Server kiểm tra lại quyền quản lý và phiên bản hiện hành trước khi ghi nhận. Không gửi nội dung chính sách qua WSS.

SQLite lưu tối đa một dòng `policy_delivery` cho mỗi thiết bị, gồm mã thiết bị, phiên bản, thời điểm bắt đầu xuất bản nếu có, kết quả và thời điểm nhận phản hồi. Khi đổi phiên bản hoặc thu hồi thiết bị, Server xóa dòng cũ. Bộ dọn định kỳ xóa mốc xuất bản và phản hồi sau tối đa 90 ngày tính riêng theo từng mốc. Không tạo lịch sử heartbeat hay loại ActivityEvent mới.

Chỉ phụ huynh có phiên hợp lệ và quyền quản lý thiết bị mới đọc được trạng thái đồng bộ, phiên bản, giờ xác nhận và độ trễ qua HTTPS. Trang chỉ giữ trạng thái trong bộ nhớ. Cửa sổ Trạng thái dùng phiên bản đã xác minh từ Core. Nút **Đã biết** chỉ đóng thông báo cục bộ, không ghi nhận hành vi của trẻ hoặc gửi ACK thay Agent. **Góc của em → Lịch sử** tiếp tục đọc nhật ký thay đổi theo phạm vi và thời hạn hiện có.

## Chọn ứng dụng trên thiết bị Windows

Khi phụ huynh yêu cầu danh sách, Trạng thái đọc siêu dữ liệu lối tắt trong menu Start của tài khoản Standard User đang được quản lý và phần menu dùng chung của Windows. Với ứng dụng Microsoft Store, Trạng thái đối chiếu mã ứng dụng từ AppsFolder với tệp AppxManifest.xml của gói đã cài. Mã gói và vị trí thư mục chỉ dùng cục bộ. Trạng thái giữ tạm tên hiển thị, mã lựa chọn ngẫu nhiên và đường dẫn cục bộ trong RAM tối đa 120 giây. Server đối chiếu quyền sở hữu và đồng ý khi tiếp nhận và trả kết quả. Danh sách truyền qua Server chỉ có tên hiển thị và mã lựa chọn. Dashboard xóa danh sách khi hết hạn, chuyển thẻ, rời trang hoặc mất mạng.

Trạng thái đọc tệp chương trình cục bộ để tính mã băm của đúng mục phụ huynh chọn. Phản hồi xác minh chỉ chứa tên tệp và mã băm. Kho chính sách nhận hai giá trị này trong quy tắc ứng dụng khi phụ huynh xuất bản. [Kiểm thử](docs/evidence/application-picker/README.md).

Khi có phiên quản lý hợp lệ, Trạng thái hỏi Core qua ống quota về tên tệp thực thi của cửa sổ đang dùng. Khi còn giờ, chỉ tính SHA-256 nếu có quy tắc chặn cùng tên. Khi bị giới hạn, Agent xét cả cửa sổ ứng dụng đang hiển thị phía sau, xác minh tài khoản, phiên và tệp chạy trước khi đối chiếu ngoại lệ. Agent chỉ giữ tạm trong RAM thông tin kiểm tra tối đa 16 tệp trong 3 giây, không lưu quyết định hạn chế. Core xác minh lại chính sách trước khi trả quyết định. Không gửi PID, đường dẫn, tiêu đề cửa sổ hoặc danh sách tiến trình lên Server. Nút báo chặn nhầm trong Trạng thái hiện tối đa 30 giây. Chỉ khi trẻ bấm gửi, yêu cầu ứng dụng mới dùng luồng có sẵn của Góc của em, với tên tệp chuẩn hóa và không kèm mã băm. Chuông web chỉ đọc tóm tắt trong phạm vi phụ huynh. Không thêm kho lưu, thời hạn lưu lịch sử hoặc loại ActivityEvent.

## Kiểm tra DNS của máy thử

[Phép so sánh trong Lab](tools/windows_lab_dns.py) chỉ phục vụ nghiệm thu trên máy Windows đã được phép. Chỉ số giao diện, họ địa chỉ và danh sách máy chủ DNS đi qua đường ống cục bộ từ PowerShell đến tiến trình kiểm thử. Dữ liệu thô chỉ dùng trong RAM khi đọc, không ghi ra tệp hoặc chuyển tới Agent, Server hay bên ngoài. Mỗi lần thử dùng khóa ngẫu nhiên riêng để so sánh HMAC theo hai họ địa chỉ. Bỏ tham chiếu đến khóa và dấu so sánh khi kết thúc. Không cam kết xóa vật lý bộ nhớ hoặc nhật ký do hệ điều hành quản lý.

Đầu ra của phép đo chỉ gồm mốc, trạng thái và họ IP nếu khác. Không lưu địa chỉ, chỉ số, khóa, dấu so sánh hay lỗi thô vào biên bản. Không phân giải tên, gán hoạt động cho tài khoản, tạo ActivityEvent, thay đổi thời hạn lưu hay mở rộng dữ liệu sản phẩm. [Đường thử trên Client](docs/lab-safety.md#đối-chiếu-dns-trong-phiên-cài-và-gỡ) và bài phục hồi SCM có quyền thực thi riêng.

## Đối chiếu khóa trước khi ghi hoạt động

Trong [giao dịch nhận lô](server/events.py) và [giao dịch ghi hoạt động của yêu cầu](server/request_activity.py), Server chỉ kiểm tra dữ liệu của thiết bị và trẻ sau khi xác minh quyền, đồng ý và mốc xóa. Đối chiếu một ActivityEvent mới nhất còn hạn để tránh ghi trùng khi khóa xác định lô thay đổi. Nếu có subject, dùng AES-GCM xác thực với các trường liên kết trong RAM rồi bỏ ngay kết quả. Nếu subject rỗng, dùng lại HMAC của nội dung trong event_key_receipt. Không trả nội dung cho bên gửi, không ghi log, không thêm mã nhận dạng khóa, cột, bản sao lịch sử, thời hạn hoặc bên nhận. [Kiểm thử đổi nhầm khóa](docs/evidence/offline-event-sync/README.md#đối-chiếu-khóa-trước-khi-ghi-hoạt-động) chưa bao quát mọi đường ghi, kho trống hoặc luân chuyển khóa.

## Biên nhận đồng ý đã dùng

Theo Q4-G/I, giữ biên nhận trong thời gian quản lý và 90 ngày sau khi kết thúc. [Lịch dọn Server](server/retention_scheduler.py) gọi [giao dịch dọn](server/retention.py) khi khởi động và định kỳ. Chỉ xóa cặp enrollment và enrollment_binding của thiết bị đã thu hồi, có mốc thời gian hợp lệ và duy nhất một liên kết đúng chủ, đúng trẻ. Giữ lại nếu còn bản ghi F4 thu hồi mới hơn chưa hết hạn. Không giải mã biên nhận khi dọn, không tạo bảng hoặc trường mới. Thiết bị, dữ liệu thu hồi và trạng thái xóa chờ vẫn theo vòng đời riêng.

[Kiểm thử và giới hạn](docs/evidence/device-enrollment/README.md#dọn-biên-nhận-đồng-ý-sau-thu-hồi) áp dụng trên các quan hệ SQLite còn nguyên vẹn. Chưa xác minh tráo liên kết giữa hai máy cùng hồ sơ, xóa vật lý khỏi WAL hoặc bản chụp. Không dùng hạn 10 phút của mã để suy ra thời hạn lưu bản ghi chưa ghép.

## Thu hồi quyền từng thiết bị

[Thu hồi từ Dashboard](docs/evidence/device-enrollment/README.md#thu-hồi-thiết-bị-từ-dashboard) cập nhật trạng thái thiết bị và mốc thu hồi thông tin xác thực. Server bỏ digest truy cập, xóa mã web chờ và vô hiệu hóa phiên trẻ gắn với thiết bị. Giữ liên kết ghép và biên nhận đồng ý theo vòng đời hiện hành. Không chuyển trạng thái xóa hoặc tạo ACK, không sửa dữ liệu ở thiết bị khác.

Trong AuditEntry đã có, loại hiển thị `revocation` dùng phạm vi trẻ và thiết bị, thời điểm UTC, người thực hiện, IP nguồn và thay đổi trạng thái active sang revoked. Mã hóa trường định danh người thực hiện, IP và hai giá trị trạng thái, loại khỏi lịch sử khi hết hạn 90 ngày. Không ghi mã ghép máy, thông tin xác thực hay định danh phần cứng vào nhật ký. Không thêm cột hay loại ActivityEvent. Xem [đường ghi](server/device_revocation.py) và [đường đọc](server/audit.py).

## Quyền điều khiển sau khi ghép thiết bị

Server kiểm tra [danh tính và biên nhận đồng ý](server/device_auth.py) trong cùng giao dịch trước khi cập nhật hiện diện, trả lệnh chờ, phiên bản hoặc chính sách, giao lệnh và nhận ACK lệnh. Phụ huynh cần đúng quyền sở hữu và biên nhận còn hợp lệ để đọc, sửa chính sách hoặc phát lệnh. Mất liên kết hoặc xác thực biên nhận thất bại sẽ chặn quản lý. Việc đọc lịch sử lệnh của chính người phát vẫn tuân theo phạm vi và thời hạn hiện hành. [Xác nhận xóa](server/deletion.py) đã cam kết trên máy vẫn có thể đối chiếu bằng token còn hiệu lực cho đúng thiết bị, trẻ, thế hệ và mốc xóa. Không tạo thêm trường, loại sự kiện hoặc thời hạn lưu. [Kết quả kiểm thử cục bộ](docs/evidence/device-enrollment/README.md#quyền-điều-khiển-trong-phiên-đang-mở).

## Quyền đọc sau khi ghép thiết bị

Khi [cấp và đổi mã web của trẻ](server/child_web.py), đọc báo cáo, yêu cầu hoặc nhật ký bằng phiên trẻ hay thiết bị, Server xác minh [biên nhận đồng ý](server/enrollment.py) cùng giao dịch với việc kiểm tra danh tính. Phiên web dùng liên kết của đúng thiết bị đã cấp phiên. Thiết bị khác cùng hồ sơ còn hợp lệ không thể thay thế liên kết này. Dữ liệu nghiệp vụ chỉ được giải mã sau khi kiểm tra quyền. Vẫn cho phép đăng xuất phiên còn đúng danh tính khi mất biên nhận. [Bằng chứng cục bộ](docs/evidence/device-enrollment/README.md#quyền-đọc-của-trẻ-và-thiết-bị) không thêm trường, người nhận hoặc thay đổi thời hạn lưu.

## Đối chiếu lệnh và ACK trên Server

Theo Q4-G, [lệnh, lần giao và ACK](docs/evidence/command-retention/README.md#giới-hạn-lưu-lệnh-trên-server) cùng hết hạn sau 90 ngày tính từ `issued_at`. Lần gửi lại hoặc xác nhận muộn không gia hạn. Lọc trước khi giải mã, dọn theo giao dịch khi khởi động và định kỳ. Giao dịch xóa hoạt động của trẻ không làm mất lệnh và audit còn hạn. Không giữ thêm ID hoặc bản sao sau khi dọn. Chưa bảo đảm phát hiện việc tái sử dụng UUID sau khi xóa bản ghi, chưa kiểm chứng xóa vật lý trong WAL và snapshot.

## Khởi chạy Server trong Lab

[Server cục bộ](docs/evidence/server-runtime/README.md) nhận bảy khóa độc lập qua môi trường của tiến trình. Khóa gốc ký chính sách chỉ dùng trên Server để dẫn xuất HMAC theo UUID thiết bị. Bộ kiểm thử mô phỏng bên xác minh trong cùng phạm vi lab. Không truyền khóa gốc qua API. Không thêm cột, loại sự kiện, thời hạn hoặc bên nhận dữ liệu. Chỉ chấp nhận hai miền sự kiện tổng hợp `school.test` và `game.test`. Tắt access log và log tiến trình Python của CLI, giữ nhật ký F4 trong DB. Chưa chứng minh tính liên tục của bộ khóa khi thay môi trường, cấp khóa bí mật cho Windows, luân chuyển và khôi phục khóa.

## Final Integration Closure — runtime metadata checkpoint
- All nine ActivityEvent types have scoped Lab producers: seven existing observation producers plus authoritative request/approval transaction events. No additional fields, observation scope or raw activity. No event before valid policy, denial, identical retry, failed commit or historical backfill. Server-only business types cannot be forged in device batch.
- Child web: explicit enrolled-device handoff; one random 256-bit ticket per device, digest only, 120s, no URL token or reusable Agent credential crosses the UI. Transient visible code, no logging/persistence in Tray. Atomic redeem and separate signed CSRF challenge; session digest/device/child/owner binding, maximum 12h, secure cookie, scope rechecked, rotation/logout/owner revocation. Expired/revoked child session metadata cleaned by scheduler. Parent revoke applies to outstanding sessions/tickets, not indefinite device disable. Existing old unbound child sessions invalidated on migration.
- DeletionReceiptRef: keyed digest of receipt ID, actor, child and generation, no activity payload or duplicate F4 values. Pending until all required durable ACKs, completed receipts/refs/ACKs removed at confirmed_at + 90d. Existing minimal generation/cutoff retained to prevent stale upload. AuditEntry remains 90d from occurrence. Generation-bound confirmation rejects stale retries. Legacy refs can be reconstructed only from verifiable still-retained audit; no recovery of expired historical IDs. See [implementation/evidence](docs/evidence/activity-audit-integration/README.md#final-integration-closure--implementation-checkpoint-2026-12-12). No independent privacy or production acceptance claim.

## Activity/Audit runtime integration checkpoint
- Exact ActivityEvent seven fields/nine type allowlist and existing encrypted storage retained. In-memory observation state only: approved ordinary app name, policy ID, generation, trusted/monotonic start and last sample, collection floor, warning/restricted transition state; segment <=60 seconds, discard on untrusted scope/time. No raw PID/path/hash/title, keyboard, content, full URL or real browsing collection. DNS attribution restricted to explicitly owned synthetic ingress and exact approved registered domain.
- Audit history decrypts existing F4 fields only after owner/child/device scope check, direct peer IP, read-only, no duplicate persisted history. Audit output limited to 90-day retention and existing authorized scope; browser no-store and visibility/offline clearing; native read-only pinned HTTPS IPC and bounded response. Child session and deletion-receipt lookup lifecycle remain open for review.
- [Evidence and limits](docs/evidence/activity-audit-integration/README.md). No approval of actual child monitoring, no added data purpose, no third-party transfer; final independent privacy gate remains open.

## Runtime supplement — Agent product pairing and credential storage (2026-12-12, Lab candidate)

Theo Q4-D/E, [bộ pin đã cấp trước](docs/evidence/windows-agent-integration/README.md#đổi-chứng-chỉ-trong-cặp-đã-cấp-trước) thuộc `AGENT.OUTSIDE.trusted_pin_set`. Cấu hình riêng của Core trong Lab chứa một hoặc hai SHA-256 của chứng chỉ máy chủ. Không đưa pin qua IPC, không học pin từ mạng. Hệ thống dùng địa chỉ, cổng và toàn bộ tập tin cậy làm dữ liệu xác thực bổ sung cho AES-GCM của kho thông tin ghép nối. Không thêm cột, trường ActivityEvent, tệp lưu lịch sử hoặc bên nhận dữ liệu. Thay thành viên trong tập khiến kho hiện có không mở được. Chưa thử quy trình chuyển đổi kho và loại bỏ pin cũ trên Windows.

Khi [mất mạng giữa lần làm mới phiên](docs/evidence/offline-refresh/README.md), Core xóa access token khỏi bộ cấp phiên. Core chỉ giữ trong RAM một giá trị SHA-256 của token vừa gián đoạn để nhận biết phản hồi từ chối đến muộn. Xóa giá trị khi làm mới thành công, mất tin cậy hoặc kết thúc tiến trình. Giá trị này không dùng để xác thực hay gia hạn chính sách, không ghi ra DB, log hoặc IPC. Quyền thu thập và hạn chế vẫn phụ thuộc mốc chính sách đã xác minh, phạm vi và hiển thị.

Existing enrollment/Device/DeviceCredential purposes retained. [Receipt](docs/evidence/windows-agent-integration/README.md). No ActivityEvent expansion or hardware fingerprint collection. Core vault contains a random 32-byte pseudonymous installation fingerprint, existing device/child IDs and refresh credential, AES-GCM encrypted with an independent DPAPI-protected key and private ACL, bound to configured TLS origin/pin. Access credential and rotation deadline only in core memory. Pairing code exists transiently in UI and exact setup IPC, cleared on submit; no plaintext file, log or command-line credential. Setup IPC returns only state, paired flag, device ID, runtime phase, heartbeat status, confirmed policy revision, reason and DNS listener readiness. No credential, SID history, app path, browsing, contents or new activity events. No browser/Tray storage of tokens; operator normal uninstall/approved state cleanup and future credential revocation/re-pair lifecycle remain final gates. Scope and worker failure release visible quota restriction; no hidden monitoring.


## Runtime supplement — ChildRequest (2026-12-12, Lab candidate)

Existing NT3/F3 ChildRequest schema and Q4-G (requests/audit <=90 days) retained. [Receipt](docs/evidence/child-request-approval/README.md). No ActivityEvent expansion. Request ID UUID, scope from existing session/device identity, requested/decided times UTC, kind and status, encrypted safe_subject {type,value} and response {decision,expected_version,effect}. Effect only existing command UUID or published policy revision, no new sensitive content. UI reads current derived effect status; not a new persisted field. Request audit uses existing actor/child/device/time and encrypted source IP/old-new values with request-scoped AAD. No free text, attachments, paths/full URL, raw credentials or new logging. Subject restricted to .exe basename, a preapproved synthetic registered domain, or an explicitly reported public registrable domain validated against the local PSL. No subdomain, full URL or browsing collection. Real public domain request subjects remain in encrypted ChildRequest only; override_granted uses a null subject outside the still-restricted synthetic ActivityEvent allowlist. No ActivityEvent schema or allowlist expansion. Request list reads are authenticated, paginated at 100 rows and no-store. 90-day read/decision bound and independent scheduler purge requests from requested_at and request-specific audit from timestamp. Existing business record lifecycle/other audit cleanup and final independent review remain. Device-side request provider uses existing pinned credentials exclusively in core; request IPC allowlist with same SID/session/PID checks, UI never obtains token. In the initial Lab version the retry payload lived only in memory. The [ProductRuntime retry](docs/evidence/child-request-approval/README.md#khôi-phục-yêu-cầu-chưa-xác-nhận) now uses one encrypted L09 slot. An authenticated read can return the original structured fields or an empty retry value. Resubmission is explicit and uses only the original UUID over the same IPC operation. No browser storage. Only explicit parent grant creates effect; no direct child unlock or policy modification.


Dashboard request notifications use the existing request ID, profile ID, kind, status and creation time, scoped to the authenticated parent. Opening the notification list marks the displayed IDs after a CSRF-bound request. Read state uses the existing parent and request identifiers in Server RAM, expires with the source request and resets on Server restart. The browser renders the summary in memory under `no-store`.

## Runtime inventory supplement — parent authentication (2026-12-12, Lab candidate)

Parent authentication follows existing F5 Parent/Session purposes and scope. [Implementation receipt](docs/evidence/parent-authentication/README.md). No F3/ActivityEvent fields added; no login/credential data in Agent, activity history, reports, browser storage or logs. These are security/account state only; operator key management and final review remain open.

| Runtime field/state | Purpose and protection | Access / lifecycle |
|---|---|---|
| Parent.login_identifier (existing) | HMAC-SHA256 of normalized ASCII login identifier, independent operator-provided auth key | Server only; account lifecycle, no plaintext identifier stored |
| Parent.password_hash (existing) | Argon2id v19 with random independent salt, bounded profile; plaintext processed only for provisioning or verification | Server only; account lifecycle; no password logs or persistence |
| Parent.lock_until (existing) | Current 15-minute lock state after fifth consecutive failure | Server only; reset on first subsequent valid processing after expiry or successful login; no history |
| ParentLoginState.parent_id | Scope current failure counter to parent account | Server only, foreign key; delete on account removal |
| ParentLoginState.failed_count | Current consecutive failures 1–4; no individual attempt timestamps/IP history | Server only; delete on successful login or fifth failure, durable across restart; account lifecycle |
| Ephemeral IP limiter | HMAC of canonical direct peer IP, count and 60s monotonic window; global 60 / IP 20 | Process memory only, at most 60 identities; cleared on next window or process stop; no raw IP persistence |
| Auth key and dummy password hash | Separate 32-byte operator key for lookup/limiter/challenge domains; dummy Argon2id hash equalizes unknown-account verification | Server secret/process memory; no exposure to Agent/UI/log; rotation/recovery at final acceptance |
| Pre-login challenge | Random nonce, expiry, HMAC form token; Secure/HttpOnly/SameSite=Lax cookie, exact HTTPS Origin | Browser + Server transient; 10min expiry or clear on success; no DB or browser storage |
| Session.session_id_digest / identity / expires_at / revoked_at (existing) | 32-byte opaque random token in Secure/HttpOnly/Lax cookie; only digest persisted, 12h server lifetime, owner-scoped logout/revoke | Server authorization; browser cookie only; expired/revoked cannot authorize, metadata cleanup per existing account/session lifecycle |
| Native auth form Origin / credentials | Validate same-origin and bounded form in memory; no request body logging or cross-origin referrer | Server transient, clear on completion; no extra persisted fields |

These decisions are scoped to the explicitly enabled authentication Lab; no production deployment or new activity retention policy approved.


> **CURRENT BASELINE — Constitution v0.1.34 · 2026-12-08 (design only).** [Decision Log: current status](docs/decisions.md#current-baseline--2026-12-08). Approved design commit [3a8a3f0](https://github.com/techeback-ctrl/OpenGuard/commit/3a8a3f00db535ac1f1323942fb690995e078f279). I–V/I-01, SC01–SC16, Q1–Q5 design (42/42 groups), SP01–SP07 approved; II.4 instructor confirmation satisfied by Owner attestation; SS03 Safe Lock design selected. 44 FR / 44 AC / 90 tasks (41 MUST, 1 SHOULD, 2 BONUS); 0/90 completed. Q1–Q5 acceptance dependencies and R/S/QA/A blockers OPEN; G1 CONDITIONAL/BLOCKED for dependent scope, G2/G3 and product acceptance NOT RUN. P1 official Spec Kit activation BLOCKED/not executed. No new physical/wire freeze, implementation/CI/deploy/release authorization. Historical snapshots apply only where not superseded; do not reopen approved decisions. [Handover](AGENTS.md) · [Integrator plan](specs/001-openguard-kids-mvp/plan.md#integration-execution-order).

> **Historical amendment snapshot (superseded as to status) v0.1.27 (SC01–SC16):** See [Owner decision](https://github.com/techeback-ctrl/OpenGuard/blob/001-openguard-kids-mvp/docs/decisions.md). Independent daily quota per managed device replaces shared-child quota, including offline semantics; ADD15 targets selected authorized device; no regrant. Earlier conflicting draft rows require reconciliation before approval. No staffing/time design constraint. Retain generation and cutoff pending Q4, all inventory and controls, Q1–Q5 OPEN, SS03 unresolved, blockers and gates unchanged. No schema or protocol freeze. Spec/Plan NOT APPROVED.


**Historical controlling status — Constitution v0.1.26 (2026-12-07):** II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). Full Constitution I–V and I-01 remain ratified at principle/design level only. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory. Earlier II.4 conditional/pending wording in historical decisions, clause annotations, mappings and receipts is superseded ONLY for the instructor confirmation condition; all substantive boundaries, mapping rows and remaining blockers are unchanged. Confirmation is reported by Owner, not independently verified with instructor.

## 1. Document Control and Scope

| Attribute | Current state |
|---|---|
| Project | OpenGuard Kids |
| Document status | Canonical inventory approved; full Constitution ratified at principle/design scope only; II.4 instructor confirmation satisfied; not implemented |
| Constitution | v0.1.34; I–V/I-01 ratified and Q1–Q5 design approved; II.4 instructor confirmation satisfied (Owner attestation); acceptance dependencies OPEN |
| Historical inventory baseline (current design baseline 3a8a3f0) | [9633709](https://github.com/techeback-ctrl/OpenGuard/blob/9633709624d5c015c162795d69133cc96e7507b9/PRIVACY.md) |
| Owner approval | FULL-CONSTITUTION-FINAL-RATIFICATION; II.1–II.10 and II.9.1–II.9.10 prior approvals and all subreviews preserved; II.4 instructor confirmation satisfied |
| Clarifications | Q1–Q5 design APPROVED; acceptance dependencies OPEN — [clarifications.md](specs/001-openguard-kids-mvp/clarifications.md) |
| II.4 | Instructor confirmation satisfied — Owner attestation |
| Cloud Backup | Outside MVP |
| Railway Logs | Provider management/retention OUT OF SCOPE; OGK log/audit remain |
| Quality Gate | PQG01–PQG12 design approved; actual G1 overall not accepted, G2/G3 NOT RUN |
| Runtime acceptance | NOT RUN |
| Decisions | [docs/decisions.md](docs/decisions.md) |
| Source | [Assignment](docs/source/MoTa_Doan_QLyViecSuDungPCCuaTre.extracted.md), [Constitution](.specify/memory/constitution.md) |

**Historical approval snapshot (superseded only as to later principle/design ratification):** CP01–CP08 APPROVED BY OWNER — document organization and preservation only. 2D.1–2D.4 (E excluded), C01–C06, DM01–DM08, M01–M13 design directions remain approved separately. II.9 APPROVED BY OWNER — PRINCIPLE AND DESIGN ONLY; Principles II and III ratified by Owner at principle/design level (II.4 conditional); IV–V and whole Constitution not ratified. Q1–Q5 OPEN; no physical schema, wire schema/endpoint, new TTL, DNS provider, pin/key/token mechanism or quota algorithm selected. II.4 conditional on instructor confirmation; synthetic consented lab only. No Cloud Backup/Restore; Railway Logs/provider retention OUT OF SCOPE, OGK-owned log sanitation and F4 audit unchanged. No implementation, runtime tests, CI/deploy or official speckit-analyze.

Chỉ dữ liệu giả lập trong môi trường lab có đồng ý. Không thu nội dung, URL đầy đủ, tiêu đề cửa sổ, phím gõ hoặc ảnh màn hình. Giữ nguyên Danh mục cấm của đề bài về gửi dữ liệu tới bên thứ ba. II.4/II-2B chỉ ghi nhận cách diễn giải của Owner cho hạ tầng cần thiết, giới hạn mục đích và dữ liệu theo inventory INF-01–11; Railway Cloud Lab/PaaS và DNS Resolver vẫn phải được giảng viên xác nhận phạm vi trước triển khai. Không phát tán dữ liệu ngoài phạm vi được phép; không quảng cáo, analytics, AI API hoặc telemetry khai thác dữ liệu trẻ. GitHub/Actions/package registry chỉ phục vụ source/build/test giả lập, CA chỉ metadata chứng chỉ; không gửi ActivityEvent đến các dịch vụ đó. Không thay đổi yêu cầu gốc hoặc tự coi hạ tầng đã được giảng viên duyệt. Retention ActivityEvent tối đa 90 ngày tính từ `ts` phát sinh đã được Owner duyệt tại II.7, không gia hạn khi đồng bộ. Q4 chỉ còn mở về retention/vòng đời các dữ liệu khác và chi tiết cơ chế xóa/metadata; thời hạn hiệu lực credential/session/code/lock đã quy định không đồng nghĩa TTL lưu bản ghi. Không chốt thêm TTL. Bảng dưới đây là inventory logic, không phải cam kết tuân thủ pháp lý hoặc bằng chứng xóa đã chạy. Trạng thái hiện hành theo [docs/decisions.md](docs/decisions.md): Nguyên tắc II (II.1–II.10) đã ratify cấp nguyên tắc/thiết kế, II.4 có điều kiện; II.9.1–II.9.10 giữ nguyên; C01–C06, DM01–DM08, định hướng M01–M13, CP01–CP08 và thiết kế PQG01–PQG12 đã duyệt; chi tiết Q1–Q5/Plan còn mở. Railway Logs/retention nội bộ ngoài phạm vi; bảo vệ log do OGK tạo và AuditEntry giữ nguyên.

**Current approval (2026-12-07):** PRINCIPLE II (II.1–II.10) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; II-FINAL-RATIFICATION); II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). II.9.1–II.9.10 prior approval preserved. Q1–Q5 OPEN; PRINCIPLE III (III.1–III.13 and Review 3A–3D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; III-FINAL-RATIFICATION); PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.26). Specification/Plan not approved as a whole. No physical/wire schema, new TTL, provider, mechanism or quota algorithm freeze. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit remain mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083 and 111 applicable 2D cases NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime test, official speckit-analyze, CI/deploy/release authorized. II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).  Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

Earlier dated review/approval snapshots and verbatim decisions are historical. Prior pending/unapproved wording about II.9, whole II and whole III is superseded only as to Owner principle/design approval by II-2D-FINAL-RATIFICATION, II-FINAL-RATIFICATION, III-3A–3D and III-FINAL-RATIFICATION. All prior decisions, dependencies and exclusions remain unchanged; current approval follows docs/decisions.md. Earlier pending wording for individual IV clauses and whole IV is superseded only as to principle/design approval by IV-4A–4D and IV-FINAL-RATIFICATION; all technical conditions and NOT RUN statuses remain. Earlier pending wording for V clauses and whole V in all dated review/approval sections is historical, superseded only as to principle/design approval by V-5A–5D and V-FINAL-RATIFICATION. I–IV approvals and all technical conditions, exclusions and NOT RUN statuses remain. FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25). Earlier dated review/approval snapshots (including V-FINAL-RATIFICATION and the CP summary), verbatim Owner decisions and earlier validation receipts are historical and retained unchanged; their whole-Constitution pending/not-ratified wording is superseded only by FULL-CONSTITUTION-FINAL-RATIFICATION for principle/design approval. All other conditions, exclusions, technical blockers and execution statuses remain in force.

### Contents
1. [Document Control and Scope](#1-document-control-and-scope)
2. [Privacy Principles and Data Boundaries](#2-privacy-principles-and-data-boundaries)
3. [Server Data Inventory](#3-server-data-inventory)
4. [Windows Agent Data Inventory](#4-windows-agent-data-inventory)
5. [Transient and Transport Inventory](#5-transient-and-transport-inventory)
6. [Infrastructure Provider Inventory](#6-infrastructure-provider-inventory)
7. [Security and Access Control](#7-security-and-access-control)
8. [Retention and Lifecycle](#8-retention-and-lifecycle)
9. [Design Decisions and Open Gates](#9-design-decisions-and-open-gates)
10. [Quality Gate and Traceability](#10-quality-gate-and-traceability)

### Source authority (CP07)
Đề bài là nguồn yêu cầu gốc; Constitution là nguyên tắc; docs/decisions.md là quyết định Owner và lịch sử; clarifications.md là nguồn trạng thái Q1–Q5. PRIVACY.md là nguồn inventory hiện hành, không thay thế các nguồn trên. [Data Model](specs/001-openguard-kids-mvp/data-model.md), [API Contracts](specs/001-openguard-kids-mvp/contracts/interfaces.md), [Specification](specs/001-openguard-kids-mvp/spec.md), [Plan](specs/001-openguard-kids-mvp/plan.md), [Tasks](specs/001-openguard-kids-mvp/tasks.md) và [Traceability](specs/001-openguard-kids-mvp/traceability.md) giữ vai trò riêng và tham chiếu inventory. Nếu có mâu thuẫn, review trước khi thay đổi; không tự diễn giải. Lịch sử nguyên văn ở baseline và decisions; bằng chứng bảo toàn ở [docs/draft-validation.md](docs/draft-validation.md).

## 2. Privacy Principles and Data Boundaries

### Source minimization and exact ActivityEvent contract

II.1: phân loại A (ActivityEvent, tối đa 90 ngày), B (xử lý tức thời: PID, đường dẫn executable chỉ để hash, SHA-256 ứng dụng kiểm tra, trạng thái lock/idle, DNS name đầy đủ chỉ để phân giải/đối chiếu F2; không lưu lịch sử các trường này), C (quản trị: tài khoản, thiết bị, fingerprint digest, policy gồm hash danh sách, audit IP thay đổi luật, metadata đồng bộ/xóa tối thiểu; inventory riêng, TTL chờ Q4). Thu thập tối thiểu ngay tại nguồn, kiểm tra trước lưu cục bộ, upload và ghi server; không dùng bảng phụ để mở rộng theo dõi.

II.2: đúng 7 trường, 9 loại sự kiện F3; Pydantic strict schema Agent/Server, reject trường lạ, sai kiểu, type lạ, subject URL/path, duration âm. UTC datetime, ID chuỗi/UUID, subject/duration_sec nullable khi không áp dụng nhưng đủ 7 keys. app_start/app_stop là phiên sử dụng foreground, không phải vòng đời process; app_stop chứa duration giây thực đo bằng monotonic clock, loại lock/idle >5 phút, không tính process nền; đo usage cục bộ theo thiết bị cho quota độc lập theo thiết bị (SC02), không đếm trùng sự kiện; Q5 OPEN. Xác định foreground PID và idle trong phiên người dùng (không đọc title, phím hoặc nội dung); Core Service xử lý qua IPC đã xác thực, gate hiển thị I-01. DNS proxy xử lý tên miền con cho policy, báo cáo chỉ lưu registrable domain theo Public Suffix List cục bộ (không gửi dữ liệu ra ngoài để chuẩn hóa); domain_query không có duration, giữ II.10. Cách diễn giải tên miền cấp hai cần đối chiếu giảng viên nếu khác. Hybrid metadata ngoài ActivityEvent; không thêm field/type.

Exactly 7 logical and wire fields: `ts`, `device_id`, `child_id`, `type`, `subject`, `duration_sec`, `policy_id`.

Exactly 9 types (F3): `app_start`, `app_stop`, `domain_query`, `blocked_app`, `blocked_domain`, `quota_warning`, `locked`, `unlock_request`, `override_granted`.

Clock rollback is not a tenth event type; use approved minimal technical log. Preserve I-01, NT6, ordinary uninstall; no hidden monitoring/rootkit/anti-removal/arbitrary commands. No real child tests or actual emergency calls.

II.3: không triển khai đọc nội dung tài liệu/tin nhắn/email, title, full URL, keystroke, screenshot, lịch sử trình duyệt, clipboard, microphone/webcam hoặc giải mã HTTPS để giám sát. Kiểm soát nhiều lớp từ source, privacy boundary, cache, transport, server đến audit; lỗi chỉ log mã lỗi, thời điểm, component và scope tối thiểu; không log nguyên payload, debug/crash dump hoặc backup chứa nội dung bị cấm. Test bằng fixture giả lập và review source/dependencies, DB/cache/log/traffic/backup, không thử trẻ thật.

### Data minimization and inventory identity (DM01–DM08, CP03)

DM01–DM08 APPROVED BY OWNER (2026-12-07), design-level data minimization only. K = necessary semantic information/function at its permitted processing/storage location, not a separate physical column mandate; C = conditional, implement only with demonstrated need and approved design; M = merge/derive where safe, preserve required function, scope, evidence and transaction/retry invariants; X = exclude from default MVP, retain inventory decision history; K/C = composite entry with required core and optional metadata. Classification does not alter existing purposes/access/encryption/retention, approve a new physical field or payload schema, or waive mandatory requirements. 426 inventory rows classified by occurrence (80 Server, 88 Agent, 18 outside SQLite, 61 RAM/IPC/DNS/common protocol, 165 API, 14 browser/log); not unique physical columns. Server K69/C6/M5/X0; Agent K47/C28/M9/X4. Combined 168: K116/C34/M14/X4; 52 conditional/merge/exclusion candidates (30.95% design opportunity, not promised column reduction).

Exclude L01.enrolled_at, L06.allocation_id, L06.allocated_sec and L06.allocation_expires_at from default MVP. Keep rows as X for traceability, not required schema; reintroduction requires documented need and Owner review (allocation only if Q5 later justifies it; no shared-budget reservation required under SC02). Keep Server consent evidence and quota snapshot validity metadata. Keep exact 7 ActivityEvent fields and 9 types. K/C/M cannot expand collection/privilege or silently remove needed auth/revocation, dedup, ACK, time proof, quota, policy, F4 audit or NT6 safety. Preserve explicit child/device ownership, binding across re-enrollment, actual durable commit evidence and per-device deletion ACK. Deriving identity from authenticated credential does not omit scope checks. Derive server status only when actual durable outcome is provable. CSRF still required for applicable browser writes; login CSRF mechanism pending Plan. C for safe_subject/device association cannot remove required context of mistaken-block requests. Child/parent transparency unchanged.

DM classification column in the following tables is authoritative for this design decision; existing inventory rows and security/lifecycle descriptions retained. Composite K/C: required operation/scope or credential, optional pagination/filter/reason/version as relevant; common idempotency key K for event batch, C for other operations if needed. API M response fields may still be required on the wire, computed rather than persisted.

Inventory ID is a document-only key, not a database/payload field. Keys use location/group/field (API additionally uses direction); punctuation is normalized to underscores without changing source field names. Examples: `SERVER.ActivityEvent.ts`, `AGENT.L03.ts`, `AGENT.L06.allocation_id`, `API.POST_heartbeat.request.quota_used_sec`. Every row inherits its group/route processing/storage, flow, recipient/access, protection, retention/deletion and decision references; field-specific constraints take precedence. Required semantic attributes: field, purpose, processing/storage, flow, protection, access, retention, deletion, DM disposition, decision/gate. Retain group context with each row; an open gate is not permission to implement.

### Inventory coverage
| Location | Rows | Required | Conditional | Merge/derive | Excluded | Composite |
|---|---:|---:|---:|---:|---:|---:|
| Server (14 groups) | 80 | 69 | 6 | 5 | 0 | 0 |
| Agent (12 groups) | 88 | 47 | 28 | 9 | 4 | 0 |
| Outside SQLite | 18 | 11 | 6 | 1 | 0 | 0 |
| RAM/IPC/DNS/HTTPS-WSS | 61 | 50 | 6 | 1 | 0 | 4 |
| API (19 groups) | 165 | 111 | 30 | 20 | 0 | 4 |
| Browser/OGK log | 14 | 9 | 4 | 1 | 0 | 0 |
| Total | 426 | 297 | 80 | 37 | 4 | 8 |

Arithmetic correction (CP-QA03): the earlier summary stated C=78, but original row-by-row counts are C=80 (6+28+6+6+30+4); K297+C80+M37+X4+K/C8=426. This corrects the reported aggregate only. No field classification changed.

11 INF groups, 15 DM07 candidate groups and 13 M directions are additional, not part of 426 occurrences.

## 3. Server Data Inventory

Review 2D.1 A–J được Owner duyệt về thiết kế inventory Server: (A) giữ 14 thực thể logic Railway/Local-LAN, chưa chốt số bảng vật lý; (B) giữ đúng 7 field/9 type ActivityEvent; (C) đặc tả metadata kỹ thuật tối thiểu có mục đích; (D) kiểm kê từng thuộc tính lồng nhau (policy/consent/receipt); (E) AES-256-GCM cho field nhạy cảm, Argon2id/digest đúng mục đích, RBAC/ownership, không plaintext secret; (F) không tạo lịch sử heartbeat hoặc báo cáo trùng lặp; (G) kiểm soát xóa SQLite, WAL/SHM và dữ liệu phục hồi; (H) Privacy Inventory Quality Gate đối chiếu model, migration, schema, API và PRIVACY.md, fail khi thiếu mục đích/retention/quyền hoặc field chưa duyệt; (I) không phát triển Cloud Backup/Restore, người triển khai chịu trách nhiệm bản sao; (J) không chốt retention mới, Q4 OPEN. Inventory theo vị trí lưu/xử lý, luồng dữ liệu, quyền, bảo vệ và cơ chế xóa. Các tên field vật lý, candidate metadata, lựa chọn SQLAlchemy Core/rowid, pragma secure_delete/checkpoint/VACUUM, TTL và cấu trúc lồng nhau chi tiết vẫn cần Plan/Q4 review, không tự coi đã duyệt triển khai. Không cam kết xóa vật lý tuyệt đối khỏi hạ tầng/snapshot.

Storage location for all fields below: Backend SQLite on Railway persistent volume or equivalent LAN lab; processing by authorized Backend component. P/C access only through API in own scope; A only scoped protocol fields, never database access. Flow and deletion/retention rules are specified per entity below. ACL includes application ownership/RBAC and infrastructure access restriction; not a guarantee against infrastructure administrators. No new TTL approved. Each row is a logical field, nested children require additional inventory before implementation. The following refines earlier grouped table without approving physical schema. S=authorized Server; P=parent; C=child-view; A=paired Agent.

Decision references: C01/C04/C05; DM01/DM03/DM06/DM07/DM08; M01/M03/M04/M05/M06/M08/M09/M10/M11/M12/M13. See sections 7–10.

### Parent — F4/F5
Flow: Dashboard auth → S; no Agent copy. Retention/deletion: Account lifecycle/Q4; revoke sessions before account cleanup.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.Parent.id` | `id` | internal account ID | ACL | S,P | Entity lifecycle above; Q4 | K |
| `SERVER.Parent.login_identifier` | `login_identifier` | lookup/authenticate | ACL; ENC if personal, lookup design pending | S,P | Entity lifecycle above; Q4 | K |
| `SERVER.Parent.password_hash` | `password_hash` | verify password | Argon2id | S only | Entity lifecycle above; Q4 | K |
| `SERVER.Parent.role` | `role` | RBAC | ACL | S,P | Entity lifecycle above; Q4 | K |
| `SERVER.Parent.lock_until` | `lock_until` | temporary account lock | ACL | S only | 15 min lock; cleanup Q4 | K |

### Child — NT2/F2/F4
Flow: Parent → S; A only minimum scoped policy/profile. Retention/deletion: Profile lifecycle and deletion Q4; activity deletion is separate.

The [M12 Lab form](docs/evidence/family-onboarding/README.md) accepts a synthetic alias and only the 6–11 test band. The server sets the Vietnam calendar. A random form UUID is used transiently with the authenticated parent and a purpose-separated MAC to derive the opaque child ID for retries. No raw form UUID or extra lookup is stored. Alias ciphertext is bound to parent and child. Age band ciphertext is bound to child. Only the scoped HTML view decrypts the label, with no alias in the inventory JSON or audit. The profile-level F4 entry records absence → created, direct peer IP, issuer, time and scope under the existing audit retention. No ActivityEvent is generated.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.Child.id` | `id` | child scope | ACL | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.Child.parent_id` | `parent_id` | ownership | ACL | S | Entity lifecycle above; Q4 | K |
| `SERVER.Child.display_alias` | `display_alias` | dashboard label | ENC | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.Child.age_band` | `age_band` | age-based policy | ENC | S,P,C | Entity lifecycle above; Q4 | C |
| `SERVER.Child.timezone` | `timezone` | quota/report calendar | ACL | S,P,C,A as needed | Entity lifecycle above; Q4 | C |

### Device — 2.3/F4/F5
Flow: A enrollment/heartbeat → S; P/C current status. Retention/deletion: Revoke before cleanup; lifecycle/Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.Device.device_id` | `device_id` | device identity | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.Device.child_id` | `child_id` | owning child | ACL | S,P,A own | Entity lifecycle above; Q4 | K |
| `SERVER.Device.fingerprint_digest` | `fingerprint_digest` | pairing identity comparison | keyed digest candidate; no raw hardware history | S | Entity lifecycle above; Q4 | K |
| `SERVER.Device.status` | `status` | current device state | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.Device.last_seen` | `last_seen` | latest connection only | ACL | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.Device.policy_version` | `policy_version` | current applied revision | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.Device.registration_id` | `registration_id` | bind a named pending device to an enrollment, becomes its device ID on success | UUID, scoped ownership | S,P own before pairing | Pending until cancelled or paired, then device lifecycle | K |
| `SERVER.Device.display_name` | `display_name` | current parent-supplied label, never inferred from the PC | AES-GCM, separated key and parent/child/registration AAD | S,P own and C within paired request and audit views | Replaced on rename, removed on pending cancellation or end of device lifecycle | K |

The label is a nickname of up to 40 characters. Use synthetic labels in the Lab. No Windows hostname, new hardware information, name history, name in URLs, application logs, device credentials, raw audit records, ActivityEvent or device API. The browser receives scoped labels in no-store HTML. The server uses the authenticated child scope when rendering child request and audit pages. Pending labels are visible only to their owning parent.

### Enrollment — 2.3
Flow: P creates code; A submits; S verifies. Retention/deletion: Code validity 10 min; cleanup/consent TTL Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.Enrollment.code_digest` | `code_digest` | verify pairing code | keyed digest candidate; rate limit | S | 10 min code validity; cleanup Q4 | K |
| `SERVER.Enrollment.parent_id` | `parent_id` | issuer ownership | ACL | S | 10 min code validity; cleanup Q4 | K |
| `SERVER.Enrollment.expires_at` | `expires_at` | expiration check | ACL | S | 10 min code validity; cleanup Q4 | K |
| `SERVER.Enrollment.consumed_at` | `consumed_at` | one-time use | ACL | S | 10 min code validity; cleanup Q4 | M |
| `SERVER.Enrollment.consent_receipt` | `consent_receipt` | consent evidence | ENC | S,P scoped | Entity lifecycle above; Q4 | K |

### Session — F5
Flow: Browser cookie ↔ S; no digest exposure. Retention/deletion: Validity 12 h; logout revoke; cleanup Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.Session.session_id_digest` | `session_id_digest` | verify session | digest | S | 12h session validity; cleanup Q4 | K |
| `SERVER.Session.identity` | `identity` | session scope | ACL | S | 12h session validity; cleanup Q4 | K |
| `SERVER.Session.expires_at` | `expires_at` | expiration | ACL | S | 12h session validity; cleanup Q4 | K |
| `SERVER.Session.revoked_at` | `revoked_at` | revocation | ACL | S | 12h session validity; cleanup Q4 | M |

### DeviceCredential — F5
Flow: A refresh credential over pinned TLS; S digest. Retention/deletion: Access validity 15 min; refresh TTL/revocation cleanup Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.DeviceCredential.device_id` | `device_id` | bind credential | ACL | S | Entity lifecycle above; Q4 | K |
| `SERVER.DeviceCredential.refresh_digest` | `refresh_digest` | verify refresh credential | digest | S | Entity lifecycle above; Q4 | K |
| `SERVER.DeviceCredential.expiry` | `expiry` | refresh validity | ACL | S | Entity lifecycle above; Q4 | K |
| `SERVER.DeviceCredential.revoked_at` | `revoked_at` | reject revoked | ACL | S | Entity lifecycle above; Q4 | K |

### PolicyVersion — F1/F2/F4
Flow: P edits → S; scoped A receives verified revision. Retention/deletion: Keep active policy; old revision references/TTL Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.PolicyVersion.policy_id` | `policy_id` | policy identity | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.PolicyVersion.scope` | `scope` | target ownership | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.PolicyVersion.version` | `version` | revision ordering | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.PolicyVersion.quota` | `quota` | child-wide shared weekday/weekend limit | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.PolicyVersion.schedule` | `schedule` | weekly 7×48 schedule | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.PolicyVersion.rules` | `rules` | app/domain rules | ENC | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.PolicyVersion.safety_constraints` | `safety_constraints` | NT6 exceptions | ACL/ENC if sensitive | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.PolicyVersion.integrity_marker` | `integrity_marker` | verify policy authenticity | ACL; signing secret outside DB | S,A own | Entity lifecycle above; Q4 | K |

### ActivityEvent — F3
Flow: A → S; P/C derived scoped reports. Retention/deletion: 90 days from ts; manual Hybrid Deletion; filter report/sync.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.ActivityEvent.ts` | `ts` | event UTC time | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete | K |
| `SERVER.ActivityEvent.device_id` | `device_id` | source device | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete | K |
| `SERVER.ActivityEvent.child_id` | `child_id` | child scope | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete | K |
| `SERVER.ActivityEvent.type` | `type` | nine allowed types | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete | K |
| `SERVER.ActivityEvent.subject` | `subject` | app or normalized domain | ENC | S,P,C,A own scope | 90 days from ts; Hybrid delete | K |
| `SERVER.ActivityEvent.duration_sec` | `duration_sec` | measured usage if app_stop | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete | K |
| `SERVER.ActivityEvent.policy_id` | `policy_id` | applied policy explanation | ACL | S,P,C,A own scope | 90 days from ts; Hybrid delete | K |

### EventBatchReceipt — 2.3/II.8
Flow: A batch envelope → S transactional ingest/ACK. Retention/deletion: Until retry impossible; Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.EventBatchReceipt.device_id` | `device_id` | device scope | ACL | S | Entity lifecycle above; Q4 | K |
| `SERVER.EventBatchReceipt.idempotency_key_digest` | `idempotency_key_digest` | deduplicate batch | digest | S | Entity lifecycle above; Q4 | K |
| `SERVER.EventBatchReceipt.deletion_generation` | `deletion_generation` | reject stale batch | ACL | S | Entity lifecycle above; Q4 | K |
| `SERVER.EventBatchReceipt.receipt_status` | `receipt_status` | ingest result | ACL | S | Entity lifecycle above; Q4 | M |

### ChildRequest — NT3/F3
Flow: C/A structured request → S; P response. Retention/deletion: Q4 scope and TTL including pending.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.ChildRequest.id` | `id` | request ID | ACL | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.ChildRequest.child_id` | `child_id` | request scope | ACL | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.ChildRequest.device_id` | `device_id` | related device | ACL | S,P,C | Entity lifecycle above; Q4 | C |
| `SERVER.ChildRequest.kind` | `kind` | request type | ACL | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.ChildRequest.safe_subject` | `safe_subject` | safe app/domain if applicable | ENC | S,P,C | Entity lifecycle above; Q4 | C |
| `SERVER.ChildRequest.status` | `status` | pending/decision | ACL | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.ChildRequest.response` | `response` | parent response | ENC | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.ChildRequest.timestamps` | `timestamps` | request/decision time; nested fields pending | ACL | S,P,C | Entity lifecycle above; Q4 | K |

### RemoteCommand — 2.3/F4
Flow: P → S → A scoped command and ACK. Retention/deletion: Expiry/anti-replay cleanup Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.RemoteCommand.command_id` | `command_id` | dedup command | ACL | S,A own | Entity lifecycle above; Q4 | K |
| `SERVER.RemoteCommand.device_id` | `device_id` | target | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.RemoteCommand.kind` | `kind` | fixed allowed action | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.RemoteCommand.approved_payload` | `approved_payload` | allowlisted parameters | ACL/ENC if sensitive | S,A own | Entity lifecycle above; Q4 | C |
| `SERVER.RemoteCommand.issued_at` | `issued_at` | issue time | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.RemoteCommand.expires_at` | `expires_at` | reject stale command | ACL | S,A own | Entity lifecycle above; Q4 | K |
| `SERVER.RemoteCommand.status` | `status` | execution state | ACL | S,P,C,A own | Entity lifecycle above; Q4 | K |
| `SERVER.RemoteCommand.ack` | `ack` | actual execution result | ACL | S,A own | Entity lifecycle above; Q4 | M |

### AuditEntry — F4/NT5
Flow: S records changes; P/C scope. Retention/deletion: Audit TTL/deletion Q4; no copies of activity or secrets.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.AuditEntry.audit_id` | `audit_id` | record ID | ACL | S | Entity lifecycle above; Q4 | C |
| `SERVER.AuditEntry.actor` | `actor` | who changed policy | ENC | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.AuditEntry.target_scope` | `target_scope` | affected child/device | ACL | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.AuditEntry.timestamp` | `timestamp` | change time | ACL | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.AuditEntry.source_ip` | `source_ip` | trusted proxy source IP for change | ENC | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.AuditEntry.old_values` | `old_values` | prior policy values | ENC | S,P,C | Entity lifecycle above; Q4 | K |
| `SERVER.AuditEntry.new_values` | `new_values` | new policy values | ENC | S,P,C | Entity lifecycle above; Q4 | K |

### DeletionState — II.8
Flow: S authoritative → A scoped sync. Retention/deletion: Keep while needed to prevent resurrection; Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.DeletionState.child_id` | `child_id` | delete scope | ACL | S,A own | Entity lifecycle above; Q4 | K |
| `SERVER.DeletionState.current_generation` | `current_generation` | current sync generation | ACL | S,A own | Entity lifecycle above; Q4 | K |
| `SERVER.DeletionState.deleted_through` | `deleted_through` | UTC deletion cutoff | ACL | S,A own | Entity lifecycle above; Q4 | K |

### DeletionReceipt — II.8
Flow: P request → S → A ACK; P status. Retention/deletion: Pending until all relevant ACK; completed cleanup Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `SERVER.DeletionReceipt.scope` | `scope` | deletion scope | ACL | S,P | Entity lifecycle above; Q4 | K |
| `SERVER.DeletionReceipt.generation` | `generation` | receipt generation | ACL | S | Entity lifecycle above; Q4 | K |
| `SERVER.DeletionReceipt.deleted_through` | `deleted_through` | cutoff | ACL | S,P | Entity lifecycle above; Q4 | K |
| `SERVER.DeletionReceipt.server_status` | `server_status` | server deletion result | ACL | S,P | Entity lifecycle above; Q4 | M |
| `SERVER.DeletionReceipt.agent_ack` | `agent_ack` | per-device ACK; structure pending | ACL | S,P,A own ACK only | Entity lifecycle above; Q4 | K |
| `SERVER.DeletionReceipt.timestamps` | `timestamps` | request/confirmation times; nested fields pending | ACL | S,P | Entity lifecycle above; Q4 | K |

### Server SQLite columns in the Lab

This crosswalk records the protected Lab schemas 9 (enrollment), 10 (parent authentication) and 11 (activity). They replace 6, 7 and 8 respectively. The first column still gives the migration that introduced each table. Read each column against `SERVER.<entity>.<field>` above. An arrow identifies a differently named logical field. “metadata” marks supporting storage whose purpose is explained in that row. It adds no ActivityEvent fields. The [contract test](tests/contract/test_privacy_inventory.py) compares names and storage types on fresh databases, upgrades and reopen. Column coverage does not establish encryption, retention compliance or approval of the physical design.

Only the Server opens these databases. S denotes its authorized components, P the owning parent, C the scoped child view and A the bound device. P, C and A receive only data allowed by the field rules above and the applicable scoped operation. Digests, password hashes, encrypted values and internal retry or binding records stay on S. Times use UTC microseconds. Durations below distinguish credential validity from physical removal. Open findings follow the table.

| Since | SQLite table | Entity | Columns and SQLite storage types | Purpose and protection | Access | Lifecycle |
|---|---|---|---|---|---|---|
| 1 | `parent` | Parent | `id TEXT`, `login_identifier BLOB`, `password_hash TEXT`, `role TEXT`, `lock_until INTEGER` | Account lookup by keyed digest, Argon2id verification, role and temporary lock | S, P for own profile | Account lifetime. Lock lasts 15 minutes and clears on subsequent processing |
| 1 | `child` | Child | `id TEXT`, `parent_id TEXT`, `display_alias BLOB`, `age_band BLOB`, `timezone TEXT` | Ownership, protected alias slot, child-bound AES-GCM age band and report calendar | S, scoped P and C | Profile lifetime, separate from activity deletion |
| 1 | `device` | Device | `device_id TEXT`, `child_id TEXT`, `fingerprint_digest BLOB`, `status TEXT`, `last_seen INTEGER`, `policy_version INTEGER` | Installation HMAC, child scope, latest presence and policy revision. No heartbeat history | S, scoped P/C/A status | Device lifetime with revocation checks |
| 1 | `policy_version` | PolicyVersion | `policy_id TEXT`, `device_id TEXT → scope`, `child_id TEXT → scope`, `version INTEGER`, `quota TEXT`, `schedule TEXT`, `rules BLOB`, `safety_constraints BLOB`, `integrity_marker BLOB` | Per-device quota and schedule, encrypted rules and safety constraints, signed revision | S, P, scoped C/A | Active policy and referenced revisions. Historical cleanup review open |
| 1 | `activity_event` | ActivityEvent | `ts INTEGER`, `device_id TEXT`, `child_id TEXT`, `type TEXT`, `subject BLOB`, `duration_sec INTEGER`, `policy_id TEXT` | Seven F3 fields with encrypted non-null subject. No website duration | S, scoped reports for P/C/A | At most 90 days from ts, earlier on scoped deletion |
| 1 | `deletion_state` | DeletionState | `child_id TEXT`, `current_generation INTEGER`, `deleted_through INTEGER` | Monotonic generation and UTC cutoff prevent stale uploads | S, paired A | Minimal tombstone while resurrection is possible |
| 1 | `event_batch_receipt` | EventBatchReceipt | `device_id TEXT`, `idempotency_key_digest BLOB`, `deletion_generation INTEGER`, `receipt_status TEXT` | Scoped deduplication by keyed batch digest and durable outcome | S | Current batches expire with detail or scoped deletion. Legacy detail gaps require review |
| 2 | `enrollment` | Enrollment | `code_digest BLOB`, `parent_id TEXT`, `expires_at INTEGER`, `consumed_at INTEGER`, `consent_receipt BLOB` | HMAC pairing code, ownership, single use and encrypted consent evidence | S, P for scoped consent | Code valid 10 minutes. Consumed consent covers active management plus 90 days. Scheduled cleanup for verified management end. Unused code records still open |
| 2 | `session` | Session | `session_id_digest BLOB`, `parent_id TEXT → identity`, `child_id TEXT → identity`, `expires_at INTEGER`, `revoked_at INTEGER` | Browser session digest and exactly one role scope | S | Valid up to 12 hours, immediately invalid on revocation. Child rows purged on expiry or revocation. Parent cleanup open |
| 2 | `device_credential` | DeviceCredential | `device_id TEXT`, `refresh_digest BLOB`, `expiry INTEGER`, `revoked_at INTEGER` | Refresh digest, rotation and device revocation | S | Refresh validity 30 days from issuance or the latest successful rotation. Failed attempts do not extend it. Device lifecycle and residual revocation evidence require review |
| 2 | `child_request` | ChildRequest | `id TEXT`, `child_id TEXT`, `device_id TEXT`, `kind TEXT`, `safe_subject BLOB`, `status TEXT`, `response BLOB`, `requested_at INTEGER → timestamps`, `decided_at INTEGER → timestamps` | Bind a request to its device, encrypt the mistaken-block subject and response, track the decision | S, scoped P/C/A | Up to 90 days from request, including pending requests |
| 2 | `remote_command` | RemoteCommand | `command_id TEXT`, `device_id TEXT`, `kind TEXT`, `approved_payload BLOB`, `issued_at INTEGER`, `expires_at INTEGER`, `status TEXT`, `ack BLOB` | Idempotent dispatch. Payload constrained to NULL. ACK encrypted separately from audit | S, P status, target A | Pending at most five minutes, ADD15 also ends at local midnight. Command and ACK expire 90 days from issued_at |
| 2 | `audit_entry` | AuditEntry | `audit_id TEXT`, `actor BLOB`, `child_id TEXT → target_scope`, `device_id TEXT → target_scope`, `timestamp INTEGER`, `source_ip BLOB`, `old_values BLOB`, `new_values BLOB` | F4 change ID and scope. AES-GCM for the original issuer, direct peer IP and old/new values | S, scoped P/C, A for own view | Up to 90 days from change |
| 2 | `deletion_receipt` | DeletionReceipt | `child_id TEXT → scope`, `generation INTEGER`, `deleted_through INTEGER`, `server_status TEXT`, `requested_at INTEGER → timestamps`, `confirmed_at INTEGER → timestamps` | Track server deletion and actual completion across devices | S, P status | Pending until all required ACKs, then 90 days |
| 2 | `deletion_ack` | DeletionReceipt | `child_id TEXT → scope`, `generation INTEGER`, `device_id TEXT → agent_ack`, `ack_at INTEGER → agent_ack` | Freeze the target set and timestamp durable per-device erasure | S, P status, A own ACK | Same lifetime as corresponding receipt |
| 3 | `device_access` | DeviceCredential | `digest BLOB → metadata`, `device_id TEXT`, `expiry INTEGER → metadata` | Verify current access token by digest and deadline independently of refresh | S | Valid 15 minutes. Replaced on rotation. Expired-row cleanup open |
| 4 | `enrollment_binding` | Enrollment | `code_digest BLOB`, `child_id TEXT → metadata`, `pending_consent BLOB → consent_receipt`, `device_id TEXT → metadata` | Bind the code to the selected child. On consumption move encrypted consent to enrollment and bind the new device | S | Pending for the 10-minute validity window, then unusable. Consumed binding removed with its consent after management ends + 90 days. Unconsumed cleanup open |
| 6 | `device_registration` | Device | `registration_id TEXT`, `child_id TEXT`, `display_name BLOB`, `code_digest BLOB → metadata`, `device_id TEXT` | Additive startup table for all protected configurations from enrollment level 6. Encrypted nickname, pending enrollment digest reference or paired device reference | S, scoped P and paired C as above | Reissue invalidates prior code. Cancellation drops the pending row and code. On pairing, clear the digest reference and retain the label with the device |
| 5 | `command_offer` | RemoteCommand | `command_id TEXT`, `offered_at INTEGER → metadata` | First dispatch time bounds permissible ACKs and distinguishes uncertain delivery | S | Purged with command 90 days from issued_at, irrespective of offered_at |
| 6 | `event_batch_detail` | EventBatchReceipt | `device_id TEXT`, `idempotency_key_digest BLOB`, `payload_digest BLOB → metadata`, `accepted_count INTEGER → metadata`, `expires_at INTEGER → metadata` | HMAC and count detect conflicting retries without retaining another payload. Deadline bounds retry evidence | S | Earliest event ts plus 90 days or earlier scoped deletion |
| 6 | `event_key_receipt` | EventBatchReceipt | `device_id TEXT`, `event_key_digest BLOB → metadata`, `payload_digest BLOB → metadata`, `expires_at INTEGER → metadata` | Keyed event and payload digests detect retries across batches. Deadline bounds deduplication | S | Event ts plus 90 days or earlier scoped deletion |
| 7 | `parent_login_state` | Parent | `parent_id TEXT → id`, `failed_count INTEGER → metadata` | Current consecutive failures for account lockout, no attempt list | S | Clear on success, fifth failure or account removal |
| 8 | `deletion_receipt_ref` | DeletionReceipt | `receipt_digest BLOB → metadata`, `actor BLOB → metadata`, `child_id TEXT → scope`, `generation INTEGER` | Keyed lookup and a receipt-specific HMAC verify the issuer after audit expires | S | Cascades with the deletion receipt |
| 8 | `child_web_ticket` | Session | `ticket_digest BLOB → metadata`, `device_id TEXT → metadata`, `child_id TEXT → identity`, `parent_id TEXT → identity`, `expires_at INTEGER → metadata` | One-time ticket digest, issuer scope and expiry for device-to-browser handoff | S | Valid for 120 seconds, removed on use, replacement, parent revocation or expiry cleanup |
| 8 | `child_web_binding` | Session | `session_digest BLOB → session_id_digest`, `device_id TEXT → metadata`, `child_id TEXT → identity`, `parent_id TEXT → identity` | Recheck owner and live device on child session access | S | Cascades with the child session |
| 8 | `policy_delivery` | PolicyVersion | `device_id TEXT → scope`, `version INTEGER`, `published_us INTEGER → metadata`, `result TEXT → metadata`, `received_us INTEGER → metadata` | Current policy delivery receipt in the full Lab configuration, also used when policy delivery is enabled separately | S, scoped P sees delivery state | Clear on revision change or revocation. Purge publication and receipt timestamps separately within 90 days |

**Field protection, FR-030 and FR-040.** The [Lab migration](server/private_schema.py) retains the original issuer even when the child's owner has changed. [Server keys](server/crypto.py) derive from the externally supplied enrollment secret with separate HMAC-SHA256 labels for the two AES-256-GCM fields and the receipt proof. Each encryption uses a fresh 96-bit random nonce. Age is bound to the child. Issuer is bound to audit ID, child, device (including null) and UTC timestamp. The issuer proof binds receipt digest, child, generation and original issuer. No plaintext issuer index or duplicate history is created. Parent and child scope IDs remain visible for authorized joins. Protect the whole database and keep the original secret across restarts. The [migration receipt](docs/evidence/private-fields/README.md) details residual risks. Conditional age necessity, operator key lifecycle, SQLAlchemy mapping, full sink coverage, cleanup, native storage and independent review remain open.

## 4. Windows Agent Data Inventory

Review 2D.2 A–J được Owner duyệt ở mức thiết kế inventory Agent: (A) Core Service LocalSystem quản lý SQLite trong ProgramData, Status UI/Child Dashboard Standard User nhận dữ liệu qua IPC xác thực và đúng scope, ACL hạn chế đọc/ghi DB/WAL/SHM/secret; giữ I-01, gỡ bình thường; (B) 12 nhóm logic L01–L12, chỉ lưu field/bảng thực sự cần, không chốt số bảng vật lý; (C) device binding tối thiểu, chỉ phiên Windows được phép, cache chính sách hợp lệ gần nhất, xác minh scope/version/integrity, không sao chép toàn bộ history Server; (D) đúng 7 field/9 type ActivityEvent, outbox metadata riêng, tham chiếu ổn định, tránh sao chép payload, retry idempotent; (E) AES-256-GCM cho field nhạy cảm, khóa Agent độc lập với Server, DPAPI theo danh tính Service kết hợp ACL, access token RAM, refresh credential được bảo vệ, IPC đúng phạm vi; (F) quota độc lập theo thiết bị với số dư offline hợp lệ, thuật toán Q5 OPEN; (G) 90 ngày từ ts, Hybrid Deletion local, đối soát trước upload, transaction xóa/outbox/cache, ACK sau commit, kiểm tra SQLite/WAL/SHM, không cam kết xóa vật lý tuyệt đối; (H) báo cáo offline tối thiểu, phân biệt snapshot đồng bộ và local pending, ưu tiên RAM, report_cache chỉ nếu cần qua restart; (I) không thu/lưu nội dung cấm, không lịch sử heartbeat/quota chi tiết, không Cloud Backup/Restore hoặc replica đầy đủ database Railway; (J) Privacy Inventory Quality Gate kiểm kê field/tệp/config/secret/metadata/schema, 30 case 2D.2, retention mới Q4 OPEN. Tên bảng, đường dẫn, trường ứng viên, Windows user binding cụ thể, IPC, stable event_ref, local journal mode/secure_delete/checkpoint/VACUUM, cấu trúc lồng nhau, khóa/credential lifecycle và TTL còn phải đặc tả và nghiệm thu, không mặc nhiên phê duyệt schema vật lý. Không tuyên bố ngăn OS Administrator hoặc xóa mọi dấu vết SSD/pagefile/snapshot.

All fields below are reviewed candidates for authorized Core Service processing, not a frozen physical schema. Storage location as specified per group, under ACL-protected ProgramData if persistent. Standard User cannot directly read/write private DB/secret; Child-view receives only authorized business data via scoped IPC; no secret or raw DB exposure. ENC=AES-256-GCM; ACL=Windows and business scope. No new TTL approved; retention/deletion and flow given per group and inherited by each field. Optional fields need justification and may be omitted. L03 retention is max 90 days from ts, not necessarily keep local after ACK.

Decision references: C04/C05; DM02/DM03/DM04/DM06/DM07/DM08; M02/M04/M05/M06/M07/M08/M09/M10/M11/M13. Quota/offline rule in section 8. X rows for traceability only.

### L01 DeviceBinding
Storage: SQLite. Flow: Enrollment/authorized binding -> local; send only scoped identity as required. Retention/deletion: Revoke/re-pair: invalidate old scope/credentials; cleanup Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L01.device_id` | `device_id` | paired device identity | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L01.child_id` | `child_id` | authorized child scope | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L01.binding_status` | `binding_status` | current binding, including one-time runtime initialization state | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L01.policy_verification_key` | `policy_key` | optional first provision of one device HMAC verification key; preserve across restart | ENC (AES-256-GCM under DPAPI-protected vault key), ACL | Core only; Server derives and delivers to authenticated device, never UI | Current device binding; no history, replacement rejected; explicit authorized revoke/uninstall cleanup remains a separate check | K in opted-in provisioning mode |
| `AGENT.L01.enrolled_at` | `enrolled_at` | binding completion if needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | X — excluded from default MVP; retained for decision traceability |
| `AGENT.L01.display_alias` | `display_alias` | minimal child label if needed | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L01.windows_user_binding` | `windows_user_binding` | limit collection to authorized Windows identity/session; local only; exact identifier pending | ENC/ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |

### L02 PolicyCache
Storage: SQLite. Flow: Authenticated Server policy -> Agent; UI scoped explanation via IPC. Retention/deletion: Replace with verified current policy; expiry Q2; cleanup Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L02.policy_id` | `policy_id` | policy identity | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L02.version` | `version` | verify revision | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L02.scope` | `scope` | verify child/device | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L02.quota` | `quota` | per-device weekday/weekend budget | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L02.schedule` | `schedule` | weekly 7×48 cells | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L02.app_rules` | `app_rules` | allow/block app rules | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L02.domain_rules` | `domain_rules` | domain/subdomain rules | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L02.safety_constraints` | `safety_constraints` | education/emergency exceptions | ACL/ENC if sensitive | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L02.integrity_marker` | `integrity_marker` | verify integrity/signature | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L02.last_verified_at` | `last_verified_at` | latest successful verification | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | M |
| `AGENT.L02.last_authenticated_sync_at` | `last_authenticated_sync_at` | latest authenticated sync for offline expiry | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |

### L03 ActivityEvent
Storage: SQLite. Flow: Authorized local collection -> strict schema -> encrypted persist -> outbox -> pinned Server; own scoped views. Retention/deletion: 90 days from ts maximum; Hybrid cutoff/expiry and cache invalidation; post-ACK local retention Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L03.ts` | `ts` | UTC event time | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache | K |
| `AGENT.L03.device_id` | `device_id` | source device | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache | K |
| `AGENT.L03.child_id` | `child_id` | child scope | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache | K |
| `AGENT.L03.type` | `type` | nine approved types | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache | K |
| `AGENT.L03.subject` | `subject` | app or normalized domain; no URL/path | ENC | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache | K |
| `AGENT.L03.duration_sec` | `duration_sec` | actual app usage only where applicable | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache | K |
| `AGENT.L03.policy_id` | `policy_id` | applied policy | ACL | Core Service; only approved scoped views/protocol | 90 days max from ts; Hybrid; Q4 local cache | K |

### L04 OutboxBatch
Storage: SQLite. Flow: Local batch envelope -> Server ACK; no duplicate payload. Retention/deletion: Dedupe/retry lifecycle; invalidate old generation and safely rebuild; Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L04.batch_id` | `batch_id` | local batch identity | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | M |
| `AGENT.L04.idempotency_key` | `idempotency_key` | stable retry identity | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L04.deletion_generation` | `deletion_generation` | reject stale generation | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L04.status` | `status` | pending/send/ACK state | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L04.created_at` | `created_at` | batch lifecycle | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L04.retry_count` | `retry_count` | bounded retry if needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L04.next_retry_at` | `next_retry_at` | retry scheduling if needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L04.payload_digest` | `payload_digest` | optional payload consistency check | digest with appropriate protection | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |

### L05 OutboxEventRefs
Storage: SQLite. Flow: Local refs reconstruct approved immutable batch; no content duplication. Retention/deletion: Remove refs with batch/event deletion transaction; Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L05.batch_id` | `batch_id` | batch reference | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L05.event_ref` | `event_ref` | stable technical local row reference; mechanism pending; not eighth logical ActivityEvent field | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L05.sequence` | `sequence` | optional stable ordering | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |

### L06 QuotaState
Storage: SQLite. Flow: Local usage -> authenticated Server reconcile/heartbeat; latest Server balance -> local UI. Retention/deletion: Current period only; no heartbeat history; reset/deletion/TTL Q4/Q5.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L06.child_id` | `child_id` | child ownership scope, not a shared budget | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | M |
| `AGENT.L06.device_id` | `device_id` | measurement source | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | M |
| `AGENT.L06.quota_period` | `quota_period` | quota period binding | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L06.local_used_sec` | `local_used_sec` | local measurement; track usage not accounted by snapshot, exact algorithm pending | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L06.last_confirmed_remaining_sec` | `last_confirmed_remaining_sec` | last valid cached remaining balance, offline cap | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L06.last_quota_sync_at` | `last_quota_sync_at` | snapshot freshness | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L06.policy_version` | `policy_version` | associated policy | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L06.warning_state` | `warning_state` | avoid duplicate warnings | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | M |
| `AGENT.L06.grace_state` | `grace_state` | grace state per Q1 | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L06.allocation_id` | `allocation_id` | conditional only if later algorithm needs it; no mandatory reservation | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | X — excluded from default MVP; retained for decision traceability |
| `AGENT.L06.allocated_sec` | `allocated_sec` | conditional allocation size; not required by offline rule | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | X — excluded from default MVP; retained for decision traceability |
| `AGENT.L06.allocation_expires_at` | `allocation_expires_at` | conditional allocation expiry; not required by offline rule | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | X — excluded from default MVP; retained for decision traceability |

### L07 LocalTimeAnchor
Storage: SQLite or protected local state. Flow: Authenticated Server time -> Agent; minimum proof in transport if necessary. Retention/deletion: Replace invalid anchors; no history; Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L07.server_time_utc` | `server_time_utc` | authenticated UTC reference | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L07.monotonic_reference` | `monotonic_reference` | elapsed time reference | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L07.boot_context` | `boot_context` | invalidate across reboot as needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L07.validity_context` | `validity_context` | trust context | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L07.clock_uncertainty` | `clock_uncertainty` | optional uncertainty proof | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |

### L08 CommandReceipts
Storage: SQLite. Flow: Scoped authenticated WS command -> local apply/ACK. Retention/deletion: Keep until replay/ACK risk resolved; Q4.

Trong [Agent Lab](docs/evidence/command-retention/README.md), sau khi Server xác nhận, biên nhận được dọn khi hết cửa sổ thực thi. Biên nhận mất ACK chỉ được đối chiếu trong giới hạn 90 ngày của metadata đồng bộ, tính từ `issued_at` của lệnh cùng nhật ký F4. Kiểm tra trước khi gửi lại và theo lịch dọn. Dùng mốc Server đã xác thực, dừng dọn theo thời gian khi thiếu mốc tin cậy. Không thay đổi hiệu lực quota, khóa thủ công hay thời gian được phép thực thi lệnh. Cần xác minh riêng khâu xóa vật lý trên Server và thiết bị sau thời gian dài tắt máy.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L08.command_id` | `command_id` | command identity and dedupe | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L08.kind` | `kind` | lock/unlock/add15 allowlist | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L08.status` | `status` | actual processing result | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L08.expires_at` | `expires_at` | reject stale commands | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L08.applied_at` | `applied_at` | confirmed apply time | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L08.ack_status` | `ack_status` | ACK pending/sent | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |

### L09 RequestCache
Storage: SQLite if needed. Flow: Child structured request -> Server; scoped parent response -> UI. Retention/deletion: Pending/decided cache scope and deletion Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L09.local_request_id` | `local_request_id` | offline request identity | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L09.server_request_id` | `server_request_id` | match server request | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L09.child_id` | `child_id` | request scope | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | M |
| `AGENT.L09.device_id` | `device_id` | source device | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | M |
| `AGENT.L09.kind` | `kind` | allowed request type | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L09.safe_subject` | `safe_subject` | app/domain if needed | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L09.reason_code` | `reason_code` | structured reason if needed | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L09.status` | `status` | pending/decision | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L09.response` | `response` | parent response | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L09.created_at` | `created_at` | request time | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L09.decided_at` | `decided_at` | decision time | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L09.sync_state` | `sync_state` | actual sync status | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | M |

### L10 DeletionState
Storage: SQLite. Flow: Server authoritative generation/cutoff -> local reconciliation before upload. Retention/deletion: Keep while needed to prevent resurrection; Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L10.child_id` | `child_id` | deletion scope | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L10.current_generation` | `current_generation` | current accepted generation | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L10.deleted_through` | `deleted_through` | cutoff | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L10.last_reconciled_at` | `last_reconciled_at` | latest completed reconcile if needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |

### L11 DeletionACK
Storage: SQLite or combined L10. Flow: Local transaction commit -> retry ACK to Server. Retention/deletion: Keep pending ACK; completed cleanup Q4.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L11.receipt_ref` | `receipt_ref` | receipt linkage if needed | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L11.generation` | `generation` | applied generation | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L11.deleted_through` | `deleted_through` | applied cutoff | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L11.local_commit_status` | `local_commit_status` | actual local commit | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | M |
| `AGENT.L11.ack_status` | `ack_status` | pending/sent | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | K |
| `AGENT.L11.completed_at` | `completed_at` | local completion time | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |

### L12 ReportCache
Storage: RAM preferred; optional encrypted SQLite if needed. Flow: Scoped Server snapshot/local pending -> child UI; no full history. Retention/deletion: Invalidate on expiry/deletion/scope change; cache TTL Q4; Q5 aggregation.

| Inventory ID | Field | Purpose | Protection | Access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.L12.child_id` | `child_id` | report scope | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L12.report_kind` | `report_kind` | allowed view type | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L12.period_start` | `period_start` | report period start | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L12.period_end` | `period_end` | report period end | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L12.snapshot_payload` | `snapshot_payload` | minimum report data if needed; nested inventory before use | ENC | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L12.last_sync_at` | `last_sync_at` | freshness | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L12.deletion_generation` | `deletion_generation` | invalidate stale generation | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |
| `AGENT.L12.earliest_source_expiry` | `earliest_source_expiry` | invalidate aggregates with expired sources | ACL | Core Service; only approved scoped views/protocol | Group lifecycle; Q4 | C |

### Agent SQLite columns in the Lab

Khi mở lại, Core [kiểm tra tính đầy đủ của kho](docs/evidence/windows-agent-integration/README.md#mở-lại-kho-khi-thiếu-dữ-liệu) trước khi chạy đồng bộ. Với lô chờ, đọc metadata đã xác thực và kiểm tra khóa hàng còn tồn tại bằng `SELECT 1`. Bước kiểm tra này không giải mã nội dung sự kiện. [L01 đã được Owner duyệt](docs/decisions.md#l01--quyền-khởi-tạo-kho-một-lần-ngày-13-12-2026) lưu trạng thái hiện tại trong bản mã hiện có. Không thêm tệp, cột, mốc thời gian hoặc lịch sử. Giá trị `unpaired` là chưa ghép, `pending` là đã ghép và còn quyền tạo kho, `claimed` là đã dùng quyền. Trạng thái này không xác nhận tình trạng thu hồi phía Server. Không đưa nó vào IPC, ActivityEvent, log hoặc yêu cầu mạng. Bản cũ đã ghép chưa có trường này chỉ được mở lại kho gốc. [Kiểm thử L01](tests/integration/test_runtime_binding.py).

Đường dẫn tương đối từ thư mục riêng của ProductRuntime. [Kiểm tra các kho đang mở](tests/contract/test_agent_inventory.py) dùng SQLite thật với lớp Windows và phản hồi ghép nối giả lập. Chỉ Core Service được thao tác trực tiếp. Mỗi cột `sealed` dùng AES-256-GCM, các cột còn lại cần ACL trên DB, WAL và SHM. Tên nhóm là tham chiếu tới mục đích đã duyệt. Bảng này mô tả những gì có trong mã, không phê duyệt trường mới.

| Tệp | Bảng | Nhóm | Cột và kiểu | Mục đích và nội dung bên trong | Bảo vệ và quyền truy cập | Vòng đời |
|---|---|---|---|---|---|---|
| `credentials/credentials.db` | `credential_state` | L01 | `slot INTEGER`, `sealed BLOB` | Một fingerprint ngẫu nhiên, binding_status và record rỗng hoặc device_id, child_id, refresh_token; tùy chọn policy_key riêng trong chế độ cấp khóa đã bật. Không lưu access token | Core, khóa credential-vault, ràng buộc host, port và pin | Khi ghép, cấp quyền khởi tạo đúng một lần. Đổi refresh token giữ nguyên trạng thái. Xóa khi gỡ và thu hồi trên máy thực còn mở |
| `runtime/quota/policy.db` | `current_policy` | L02 | `slot INTEGER`, `version INTEGER`, `sealed BLOB` | Một chính sách gồm policy_id, version, scope, quota, schedule, app_rules, domain_rules, safety_constraints, integrity_marker | Core, khóa quota-policy, kiểm tra HMAC và phiên bản | Thay bằng bản mới đã xác minh. Chỉ dùng khi mốc xác thực còn hiệu lực dưới 72 giờ |
| `runtime/quota/command.db` | `lab_command_state` | L06, L08 | `slot INTEGER`, `sealed BLOB` | manual_locked, bonus_sec, day, last_issued, last_time để giữ hiệu lực lệnh và ngăn cấp lại | Core, khóa quota-journal, phạm vi thiết bị và trẻ | Một trạng thái hiện tại, thưởng chỉ hiệu lực trong ngày. Không dựng lại lịch sử |
| `runtime/quota/command.db` | `lab_command_receipt` | L08 | `command_id TEXT`, `expires_at INTEGER`, `sealed BLOB`, `confirmed INTEGER` | Cặp command và receipt của [hợp đồng lệnh](shared/commands.py). Kiểm tra UUID, hạn, thiết bị và tác động | Core, khóa quota-journal, ràng buộc ID lệnh | Dọn bản đã xác nhận khi hết hạn, bản chờ tối đa 90 ngày từ issued_at khi xác định được giờ. Xem L08 |
| `runtime/quota/command.db` | `lab_quota_state` | L06, L07 | `slot INTEGER`, `sealed BLOB` | day, used_sec, floor_us, paid_second, grace_until, last_remaining, clock_anomaly. Tránh tính trùng giây và lặp cảnh báo | Core, khóa quota-journal, mục đích mã hóa riêng | Bộ đếm theo ngày từng máy. Không cấp lại khi xóa lịch sử. Mốc chống lùi giữ qua đổi ngày |
| `runtime/outbox.db` | `sync_state` | L07, L10, L11 | `slot INTEGER`, `sealed BLOB` | Trạng thái ban đầu rỗng, sau đó device_id, child_id, server_time_utc, current_generation, deleted_through. Suy ra ACK từ trạng thái đã commit | Core, khóa activity, ràng buộc thiết bị và trẻ | Một trạng thái hiện hành, bảo vệ trước retry cũ. Đối soát khi kết nối lại |
| `runtime/outbox.db` | `outbox_event` | L03, L05, L10 | `event_key TEXT`, `ts INTEGER`, `interval_start INTEGER`, `sealed BLOB` | Mảng gồm sự kiện đúng bảy trường và mốc đầu khoảng. event_key và interval_start phục vụ chống trùng và xóa, tách khỏi ActivityEvent | Core, khóa activity, xác thực cả khóa hàng và hai mốc | Xóa sau ACK hợp lệ, khi xóa đúng phạm vi hoặc khi đủ 90 ngày từ ts |
| `runtime/outbox.db` | `pending_batch` | L04, L05, L10 | `slot INTEGER`, `sealed BLOB` | Một mảng gồm idempotency_key, deletion_generation và danh sách UUID sự kiện theo thứ tự. Không sao chép nội dung | Core, khóa activity, kiểm tra generation hiện tại, giới hạn và tính duy nhất | Xóa khi ACK, thay generation hoặc mất sự kiện do dọn. Lô hỏng không được gửi |
| `runtime/outbox.db` | `pending_request` | L09 | `slot INTEGER`, `sealed BLOB` | Một chỗ chứa null hoặc mốc tạo và bốn trường request_id, kind, subject_type, subject. Dùng chung UUID ở Core và Server. Có bản ghi khác null nghĩa là chưa có xác nhận. Không giữ phản hồi | Core, khóa activity, AAD pending_request riêng với thiết bị và trẻ. Chỉ hiển thị sau GET đã xác thực | Xóa khi có xác nhận khớp, từ chối dứt điểm do sai dữ liệu hay xung đột hoặc đủ 90 ngày kể từ lúc lưu ban đầu. Không gia hạn khi thử lại |
| `runtime/outbox.db` | `retention_floor` | L07, L10 | `slot INTEGER`, `sealed BLOB` | Một số nguyên là thời điểm dọn tin cậy cao nhất, ngăn hồi sinh hàng cũ | Core, khóa activity, mục đích mã hóa riêng | Chỉ tăng, không dùng để xác nhận thời gian đã trôi qua khi tắt máy |

Các tệp khóa riêng của cấu hình Lab là `credentials/credential-vault.dpapi`, `runtime/activity.dpapi`, `runtime/quota/quota-journal.dpapi` và `runtime/quota/quota-policy.dpapi`. Khóa xác minh chính sách theo callback cũ vẫn được hỗ trợ. Chế độ cấp khóa mới chỉ lấy một khóa dẫn xuất riêng qua HTTPS/pin sau ghép và đồng ý; lưu cùng bản mã credential_state hiện có, không thêm tệp khóa HMAC. Luân chuyển khóa, xóa vật lý và nghiệm thu LocalSystem trên Client vẫn mở. Hàng Refresh Token ở mục tiếp theo mô tả yêu cầu bảo vệ. Trong bản Lab, DPAPI bảo vệ khóa mã hóa của credential_state, không tạo thêm bản sao refresh token rời.

L09 đáp ứng nhu cầu giữ yêu cầu đã gửi từ Dashboard qua gián đoạn mạng hoặc khởi động lại. Hai trường subject_type và subject là safe_subject có cấu trúc. AAD dùng chung phạm vi của kho. PRAGMA user_version của outbox chuyển từ 0 sang 1 trong giao dịch tạo bảng, không chứa định danh hoặc nội dung yêu cầu. Không có bảng L12. Mốc chính sách xác thực và tham chiếu monotonic còn ở RAM. last_remaining là số dư cục bộ phục vụ cảnh báo, không chứng minh số dư được Server xác nhận. Chưa nghiệm thu khôi phục mốc giờ sau reboot, bảo vệ SID, DPAPI và ACL, xóa vật lý, cấu hình ngoài SQLite hay toàn bộ API/IPC. [Phạm vi phép đo](docs/evidence/privacy-inventory/README.md).

### Outside SQLite — reviewed storage/security/config

**Ứng viên Core installer và cấp khóa riêng.** Theo yêu cầu Owner tiếp tục Device Key Provisioning & Trusted Core Installer Closure, Server LAN bật rõ `--provision-policy-keys`. GET `/device/policy-key` dùng bearer token hiện hành; xác nhận trạng thái active, hạn và đồng ý trong giao dịch, suy ra device/child từ token. Chỉ trả ba trường device_id, child_id và policy_key (hex khóa dẫn xuất riêng) trong phản hồi HTTPS no-store; không nhận target/query/body/cookie/origin, không truyền master key. Agent xác minh TLS/pin, scope, định dạng và token còn hiệu lực trước khi commit. Không lưu plaintext, không thay khóa, không log/IPC/ActivityEvent. Thu hồi chặn cấp khóa và xác thực mới; khóa đã giao không thể thu hồi vật lý từ RAM/kho cũ. Không mở rộng thời hạn offline hoặc cho phép dùng policy khi mất quyền. Lựa chọn lưu cùng bản mã hiện có không đổi schema, không thay 7 field/9 type.

Tệp `core.json` trong thư mục chỉ SYSTEM/Administrators: phiên bản cấu hình, tên Service Lab, IP/cổng Server, pin công khai, SID/session Windows được cấp, miền synthetic và cổng DNS tùy chọn. Không có mã ghép, token, khóa, lệnh tùy ý hoặc đường dẫn do Standard User cung cấp. `core-stage.json` là receipt nguồn và hash gói, chỉ metadata build; `.ogk-core-first-start` là marker cố định không chứa ID hoặc thời gian, chỉ tạo một lần bởi SYSTEM để từ chối dựng lại vault đã mất. Không lưu lịch sử cài đặt. Gỡ SCM bình thường không xóa các tệp bảo vệ này hoặc dữ liệu; quản trị viên xử lý thu hồi và dọn theo quy trình riêng. Không coi uninstall là deletion ACK. Nghiệm thu cấp quyền thực trên Client, vòng đời khóa và review độc lập còn mở.


[Kiểm tra cấu hình Lab](docs/evidence/windows-agent-integration/README.md#kiểm-tra-cấu-hình-core-trước-khi-ghép) dùng các mục Server, tập pin, tham chiếu CA và DNS dưới đây. Core đọc có giới hạn tệp chứng chỉ công khai tại chỗ, không sao chép vào kho hay chuyển cho giao diện. Không đưa mã ghép, đường dẫn, nội dung PEM hoặc danh sách miền vào thông báo lỗi. Giữ nguyên thời hạn, điều kiện đồng ý và quyền quản trị tệp. Cần kiểm tra quyền trên máy Windows.

[Đối chiếu Server ngoại tuyến](docs/evidence/windows-agent-integration/README.md#đối-chiếu-server-ngoại-tuyến) dùng bản công khai do quản trị viên cấp và dữ liệu nhập tạm ở cửa sổ riêng của Standard User. Không đọc cấu hình bảo vệ của Service, không ghi thay đổi, không thu mã ghép hoặc lấy khóa riêng. Các trường biểu mẫu còn trong phiên cửa sổ đến khi sửa hoặc đóng. Chỉ hiển thị kết quả chung. Lệnh chẩn đoán tùy chọn dùng đối số công khai có thể xuất hiện trong danh sách tiến trình, không đưa dữ liệu bí mật vào đối số. Không thêm trường lưu trữ hoặc API.

| Inventory ID | Data | Storage | Purpose | Protection/access | Retention/deletion | DM classification |
|---|---|---|---|---|---|---|
| `AGENT.OUTSIDE.Refresh_Token` | Refresh Token | DPAPI-protected credential blob | renew device auth | Service identity DPAPI + ACL; Core only | Q4 rotation/expiry/revoke | K |
| `AGENT.OUTSIDE.Access_Token` | Access Token | RAM | pinned HTTPS/WSS auth | Core only, no plaintext disk/log | 15 min validity; discard on revoke/expiry | K |
| `AGENT.OUTSIDE.Agent_AES_key` | Agent AES key | DPAPI-protected key blob | local field encryption | separate from Server; Core only | key lifecycle Q4/Plan | K |
| `AGENT.OUTSIDE.Key_ID_if_needed` | Key ID if needed | security metadata | choose key | ACL; Core only | Q4/Plan | C |
| `AGENT.OUTSIDE.Policy_verification_key` | Policy verification key | protected config | verify policy | ACL if public; protect secret if HMAC; exact integrity design pending | Q4/Plan rotation | K |
| `AGENT.OUTSIDE.Pairing_code` | Pairing code | RAM | enrollment | scoped transient processing | 10 min validity; no durable history | K |
| `AGENT.OUTSIDE.IPC_credential_if_needed` | IPC credential if needed | RAM or protected storage | authenticate IPC | scoped component, ACL/DPAPI if secret | Q4/Plan | C |
| `AGENT.OUTSIDE.server_base_url` | server_base_url | config | allowed endpoint | ACL; Core | replace authorized config | K |
| `AGENT.OUTSIDE.trusted_pin_set` | trusted_pin_set | config | authenticate server | ACL; Core | authorized rotation/Plan | K |
| `AGENT.OUTSIDE.pinset_version_optional` | pinset_version (optional) | config | pin update version | ACL | rotation/Plan | C |
| `AGENT.OUTSIDE.trusted_ca_reference_if_lab` | trusted_ca_reference (if lab) | config | certificate trust | ACL | replace authorized config | C |
| `AGENT.OUTSIDE.dns_upstream` | dns_upstream | config | configured resolver | ACL | Q3/Plan | K |
| `AGENT.OUTSIDE.schema_version` | schema_version | migration/config metadata | schema compatibility | ACL | current version; Q4 | M |
| `AGENT.OUTSIDE.log_timestamp` | log timestamp | protected local log | technical error time | ACL; authorized operator | Q4 | K |
| `AGENT.OUTSIDE.log_component` | log component | protected local log | error origin | ACL; authorized operator | Q4 | K |
| `AGENT.OUTSIDE.log_error_code` | log error_code | protected local log | classify errors | ACL; authorized operator | Q4 | K |
| `AGENT.OUTSIDE.log_severity_optional` | log severity (optional) | protected local log | prioritize error | ACL; authorized operator | Q4 | C |
| `AGENT.OUTSIDE.log_scope_minimum_if_needed` | log scope (minimum if needed) | protected local log | locate technical issue | ACL; authorized operator | Q4 | C |

Suggested layout: ProgramData/OpenGuardKids/{data/agent.db and related WAL/SHM if used, security/credentials.dpapi and keys.dpapi, config/agent.json and trusted-pins.json, logs/agent.log}. Names are not frozen; ACL includes parent directory and all temp/sidecar files. No raw credentials or activity in logs. Transient PID/executable path/hash/idle/lock/full DNS qname, decrypted report data and access token not deliberately persisted; 2D.3 reviewed/approved at design level; no guarantees about OS pagefile/crash dumps. SQLite physical identifiers, encryption metadata and nested cache payloads need review before adding. No Cloud Backup/Restore feature. Operator copies obey existing restore gate.

## 5. Transient and Transport Inventory

Review 2D.3 A–J được Owner duyệt ở mức nguyên tắc và inventory giao tiếp: (A) dữ liệu RAM tối thiểu theo mục đích, không tạo lịch sử từ PID/path/hash/idle/session/full DNS qname hoặc debug dump; (B) IPC xác thực theo danh tính/phiên Windows, đúng binding, allowlist thao tác, không tiết lộ bí mật, không tin scope tự khai; ưu tiên đánh giá Named Pipe có ACL nhưng chưa chọn giao thức; giữ visibility gate I-01; (C) DNS proxy cục bộ, lọc trước khi forward, resolver đã cấu hình, không đính kèm định danh OGK hoặc metadata không cần thiết, không fallback trái phạm vi, chỉ ghi nhận ActivityEvent DNS khi có căn cứ phạm vi trẻ; quy kết DNS theo phiên và upstream còn cần nghiệm thu Q3/Plan/2D.4; không đọc nội dung tìm kiếm hay giải mã HTTPS để giám sát; (D) TLS >=1.2, CA/hostname/hạn chứng chỉ và pinning trên chính HTTPS/WSS connection trước khi gửi credential/payload, reject mismatch, không downgrade/tự học pin mới; (E) auth/enrollment/refresh theo yêu cầu F5 và II.5, code 8 ký tự/10 phút, consent, fingerprint tối thiểu, token riêng Agent, rotation, no raw secrets in logs/Server DB; (F) heartbeat 60 giây và quota chung theo trẻ, giữ ngoại lệ offline cached remaining đã duyệt, chỉ trạng thái hiện hành, không lưu lịch sử heartbeat; (G) policy version/scope/integrity, remote command allowlist lock/unlock/add15, ACK thực tế, chống replay/expiry, kiểm tra hết hạn/thu hồi credential trên WSS, không cộng giờ trùng; (H) ActivityEvent đúng 7 field/9 type, batch envelope riêng, retry idempotent, Hybrid Deletion đối soát trước upload và ACK sau local commit; (I) request/report/audit đúng scope, structured request, minh bạch hai chiều, browser session/CSRF, không lưu secret/activity trong Web Storage/IndexedDB/service worker cache, no-store phản hồi nhạy cảm, dọn UI khi logout, log/error sanitize; (J) Privacy Quality Gate cho RAM/IPC/API/transport/browser/logs và field lồng nhau, 30 case 2D.3 theo review, Q4/Q5 OPEN.

Phê duyệt inventory/ngữ nghĩa, KHÔNG đóng băng JSON/OpenAPI/IPC message schema, tên trường vật lý, loại token, endpoint mới, HTTP error cụ thể, Named Pipe vs localhost, fingerprint, policy signing key/rotation, WSS re-auth protocol, DNS attribution/upstream, batch ACK semantics, clock proof, retry window, cache/log TTL, quota checkpoint/reconcile/đồng thời/reset hoặc cách xử lý phần vượt. Mọi ứng viên metadata chỉ triển khai nếu cần thiết và kiểm kê purpose/location/recipient/access/protection/retention/deletion; không thêm trường/type ActivityEvent. 2D.2 cached remaining quota giữ nguyên: mỗi thiết bị offline chỉ dùng số dư hợp lệ đã lưu trừ usage local chưa tính, không có ngân sách chung do nhiều máy offline, không tái cấp số dư do restart/lùi đồng hồ; Q1/Q2/NT6/visibility/retention/Hybrid không bị nới lỏng. Không cam kết RAM không bao giờ xuất hiện trong pagefile/crash dump hoặc xóa tuyệt đối dữ liệu do trình duyệt/OS/người dùng tự lưu. Phạm vi hạ tầng và xác nhận giảng viên tại II.4 vẫn là điều kiện; provider thực tế review 2D.4. Không mở rộng phạm vi thu thập, theo dõi ẩn hoặc thực thi lệnh tùy ý.

The field names below are candidates, not frozen wire schema. For each field the group specifies processing location, authorized recipient, lifecycle and protection; exact optionality/types and nested field inventory to be validated in Plan. No deliberate durable storage of RAM-only data. Persistent fields refer to already reviewed Server/Agent inventory; new persistence/TTL requires Q4 and field review. Logs never store raw payloads. Provider-side retention remains 2D.4.

Decision references: C01/C02/C05/C06; DM04/DM05/DM06/DM08; M01–M13 where applicable. Group/route context applies to each row; no new persistence inferred from wire fields.

### RAM — Windows measurement

Trên [ba kênh của Core LAN](docs/evidence/windows-agent-integration/README.md#vòng-đời-service-với-core-lan), Core dùng token của bên gọi để kiểm tra SID, phiên và loại tài khoản như giao diện Standard User. Chỉ xét nhóm Administrators để từ chối cả token đã lọc quyền. Đóng token, kết thúc mạo danh trước khi xử lý yêu cầu. Không gửi danh sách nhóm, SID hay số phiên tới Server, không ghi lịch sử hoặc trả các giá trị này về IPC.
Authorized Status UI/Core Service; RAM during measurement only; raw values not sent to Railway.

| Inventory ID | Field/data | Purpose | Protection / storage boundary | DM classification |
|---|---|---|---|---|
| `TRANSIENT.RAM_WINDOWS.foreground_pid` | `foreground_pid` | identify current foreground app | RAM; scoped IPC | K |
| `TRANSIENT.RAM_WINDOWS.process_name` | `process_name` | recognize app; only allowed normalized subject may enter events | RAM | K |
| `TRANSIENT.RAM_WINDOWS.executable_path` | `executable_path` | locate executable for F2 check | RAM; never transmit history | K |
| `TRANSIENT.RAM_WINDOWS.executable_sha256` | `executable_sha256` | match rule hash | RAM; approved rule hash is separate policy data | K |
| `TRANSIENT.RAM_WINDOWS.Windows_session_id` | `Windows session_id` | identify authorized session | OS context; RAM | K |
| `TRANSIENT.RAM_WINDOWS.Windows_User_SID` | `Windows User SID` | verify binding | OS context; no Railway upload by default | K |
| `TRANSIENT.RAM_WINDOWS.idle_duration` | `idle_duration` | exclude idle time | RAM | K |
| `TRANSIENT.RAM_WINDOWS.is_locked` | `is_locked` | exclude lock time | RAM; heartbeat may expose minimum status | K |
| `TRANSIENT.RAM_WINDOWS.monotonic_time` | `monotonic_time` | measure elapsed time; minimal proof only if Q4/Q5 needs it | RAM; no history | K |

### RAM — DNS and secrets
Only authorized processing components; no raw log/dump; deliberate persistence limited to earlier approved inventory.

| Inventory ID | Field/data | Purpose | Protection / storage boundary | DM classification |
|---|---|---|---|---|
| `TRANSIENT.RAM_DNS_SECRETS.DNS_QNAME` | `DNS QNAME` | filter and resolve | transient DNS processing | K |
| `TRANSIENT.RAM_DNS_SECRETS.DNS_response` | `DNS response` | return resolution | transient or DNS TTL cache if needed | K |
| `TRANSIENT.RAM_DNS_SECRETS.Access_Token` | `Access Token` | authenticate Agent API/WSS | Core RAM; 15 min validity; pinned channel only | K |
| `TRANSIENT.RAM_DNS_SECRETS.decrypted_Refresh_Token` | `decrypted Refresh Token` | refresh session | Core RAM during refresh; DPAPI blob separately | K |
| `TRANSIENT.RAM_DNS_SECRETS.decrypted_AES_Key` | `decrypted AES Key` | field encryption/decryption | authorized Core RAM; never transmit | K |
| `TRANSIENT.RAM_DNS_SECRETS.decrypted_report_data` | `decrypted report data` | scoped compute/display | RAM; optional approved cache separate | K |
| `TRANSIENT.RAM_DNS_SECRETS.password` | `password` | authenticate parent | browser/server temporary; Argon2id hash only persisted | K |
| `TRANSIENT.RAM_DNS_SECRETS.Pairing_Code` | `Pairing Code` | enrollment | temporary; validity 10 min; digest on Server | K |

### IPC Status UI → Core
Authenticated local Windows session, purpose-bound messages; RAM; no independent history.

| Inventory ID | Field/data | Purpose | Protection / storage boundary | DM classification |
|---|---|---|---|---|
| `IPC.STATUS_TO_CORE.message_type` | `message_type` | allowlisted operation | IPC validation | K |
| `IPC.STATUS_TO_CORE.request_id` | `request_id` | correlate request/response | IPC; optional | C |
| `IPC.STATUS_TO_CORE.protocol_version` | `protocol_version` | compatibility | IPC | C |
| `IPC.STATUS_TO_CORE.foreground_pid` | `foreground_pid` | foreground measurement | RAM only | K |
| `IPC.STATUS_TO_CORE.idle_duration_sec` | `idle_duration_sec` | idle measurement | RAM only | K |
| `IPC.STATUS_TO_CORE.ui_state` | `ui_state` | visibility gate input, not proof alone | RAM | K |
| `IPC.STATUS_TO_CORE.ipc_sequence` | `ipc_sequence` | optional stale/replay detection | minimal state; Q4/Plan | C |

### IPC Core → Status UI
Authenticated scoped UI only; view state in RAM.

| Inventory ID | Field/data | Purpose | Protection / storage boundary | DM classification |
|---|---|---|---|---|
| `IPC.CORE_TO_STATUS.agent_status` | `agent_status` | transparent Agent state | scoped IPC | K |
| `IPC.CORE_TO_STATUS.connection_status` | `connection_status` | online/offline | scoped IPC | K |
| `IPC.CORE_TO_STATUS.policy_version` | `policy_version` | current policy | scoped IPC | C |
| `IPC.CORE_TO_STATUS.remaining_sec` | `remaining_sec` | remaining permitted time | scoped IPC | K |
| `IPC.CORE_TO_STATUS.quota_source` | `quota_source` | distinguish confirmed/cache offline | scoped IPC | K |
| `IPC.CORE_TO_STATUS.last_sync_at` | `last_sync_at` | freshness | scoped IPC | K |
| `IPC.CORE_TO_STATUS.warning_code` | `warning_code` | quota warning | scoped IPC | K |
| `IPC.CORE_TO_STATUS.grace_remaining_sec` | `grace_remaining_sec` | grace state Q1 | scoped IPC | M |
| `IPC.CORE_TO_STATUS.restriction_reason` | `restriction_reason` | explain action | scoped IPC | K |
| `IPC.CORE_TO_STATUS.policy_actor_label` | `policy_actor_label` | identify policy setter | scoped IPC | K |

### IPC Child Dashboard ↔ Core
Authenticated child-view/binding; scope derived by Core, not arbitrary client child_id; RAM view or approved L09/L12 cache.

| Inventory ID | Field/data | Purpose | Protection / storage boundary | DM classification |
|---|---|---|---|---|
| `IPC.CHILD_DASHBOARD.get_status` | `get_status` | current state; no caller scope override | allowlisted IPC | K |
| `IPC.CHILD_DASHBOARD.get_report_period` | `get_report: period` | scoped report request/response | allowlisted IPC | K |
| `IPC.CHILD_DASHBOARD.get_policy` | `get_policy` | own policy view | allowlisted IPC | K |
| `IPC.CHILD_DASHBOARD.get_audit_period_page` | `get_audit: period/page` | own audit view | allowlisted IPC | K/C |
| `IPC.CHILD_DASHBOARD.get_requests_status_page` | `get_requests: status/page` | own requests | allowlisted IPC | K/C |
| `IPC.CHILD_DASHBOARD.submit_request_kind_safe_subject_reason_code` | `submit_request: kind/safe_subject/reason_code` | structured child request | allowlisted IPC; exact fields pending | K/C |

### DNS protocol
Local DNS Proxy and configured resolver only for allowed queries; transient/cache TTL; provider processing reviewed 2D.4.

| Inventory ID | Field/data | Purpose | Protection / storage boundary | DM classification |
|---|---|---|---|---|
| `TRANSPORT.DNS.Transaction_ID` | `Transaction ID` | match DNS response | transient | K |
| `TRANSPORT.DNS.DNS_flags` | `DNS flags` | protocol operation | transient | K |
| `TRANSPORT.DNS.QNAME` | `QNAME` | resolve/filter domain/subdomain | no raw activity history; only normalized domain in permitted ActivityEvent | K |
| `TRANSPORT.DNS.QTYPE` | `QTYPE` | record type | transient | K |
| `TRANSPORT.DNS.QCLASS` | `QCLASS` | query class | transient | K |
| `TRANSPORT.DNS.source_IP` | `source IP` | network transport | transient; external resolver can observe source | K |
| `TRANSPORT.DNS.source_port` | `source port` | network transport | transient | K |
| `TRANSPORT.DNS.response_code` | `response code` | resolution result | transient | K |
| `TRANSPORT.DNS.answer_records` | `answer records` | return resolution/SafeSearch mapping | transient or TTL cache | K |
| `TRANSPORT.DNS.TTL` | `TTL` | bound resolution cache | DNS TTL, not activity retention | K |
| `TRANSPORT.DNS.EDNS_options` | `EDNS options` | necessary protocol options only | minimize optional identifying metadata | C |

### HTTPS/WSS common metadata
Authorized Agent/Server or browser/Server; TLS, scoped access; no raw secrets in log; provider edge exposure 2D.4.

| Inventory ID | Field/data | Purpose | Protection / storage boundary | DM classification |
|---|---|---|---|---|
| `TRANSPORT.HTTPS_WSS.HTTP_method` | `HTTP method` | route operation | TLS | K |
| `TRANSPORT.HTTPS_WSS.request_path` | `request path` | routing | TLS; no secrets/activity contents in URL | K |
| `TRANSPORT.HTTPS_WSS.Content_Type` | `Content-Type` | validate format | allowlist | K |
| `TRANSPORT.HTTPS_WSS.Authorization` | `Authorization` | Agent authentication | pinned TLS, no log | K |
| `TRANSPORT.HTTPS_WSS.Cookie` | `Cookie` | browser session | Secure/HttpOnly/SameSite=Lax | K |
| `TRANSPORT.HTTPS_WSS.CSRF_token` | `CSRF token` | protect session writes | validate; no log | K |
| `TRANSPORT.HTTPS_WSS.Request_ID` | `Request ID` | correlate error/operation if needed | random non-identifying ID; log TTL Q4 | C |
| `TRANSPORT.HTTPS_WSS.Idempotency_key` | `Idempotency key` | dedup operation | scoped; Q4 retry lifetime | K/C |
| `TRANSPORT.HTTPS_WSS.TLS_certificate` | `TLS certificate` | validate Server | CA/hostname/expiry + Agent pin | K |
| `TRANSPORT.HTTPS_WSS.HTTP_status_code` | `HTTP status code` | sanitized outcome | no secret echo | K |

### Reviewed API and transport field candidates
All routes below refine existing interface design, not new/frozen APIs. Server derives authentication and authorization from credentials/ownership, not client claims. Sensitive payloads transient except approved scoped persistence in 2D.1/2D.2; field TTL and nested structures subject to Q4/Plan. No token/password/body echo in URL/log/error. Browser writes CSRF protected, Agent HTTPS/WSS pinned. Optional fields must be justified or removed.

#### POST /auth/login
Parent browser → Server; temporary password/TOTP; Argon2id; server session digest; response cookie; 12h validity, cleanup Q4.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.POST_auth_login.request.login_identifier` | request | `login_identifier` | account lookup | K |
| `API.POST_auth_login.request.password` | request | `password` | authenticate; RAM only | K |
| `API.POST_auth_login.request.CSRF_token` | request | `CSRF token` | protect login via appropriate pre-auth/session flow | C |
| `API.POST_auth_login.request.TOTP_code_optional_BONUS` | request | `TOTP code (optional BONUS)` | 2FA | C |
| `API.POST_auth_login.response.Session_ID_cookie` | response | `Session ID cookie` | authenticate subsequent browser requests | K |
| `API.POST_auth_login.response.expires_at_if_needed` | response | `expires_at (if needed)` | show expiry | M |

#### POST /auth/logout
Parent/child-view → Server; CSRF; revoke session then clear UI/cookie; cleanup Q4.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.POST_auth_logout.request.Session_cookie` | request | `Session cookie` | identify current session | K |
| `API.POST_auth_logout.request.CSRF_token` | request | `CSRF token` | protect write | K |
| `API.POST_auth_logout.response.status` | response | `status` | revocation result | K |
| `API.POST_auth_logout.response.expired_cookie` | response | `expired cookie` | clear session | K |

#### POST /parent/devices, /parent/devices/rename, /parent/devices/cancel

Owning parent session over HTTPS with CSRF. Creation sends `child_id` and `name` and returns only `registration_id`. Rename sends `device_id` and `name`. Cancellation sends only `registration_id`. No code or credential is created by these operations. Names follow the Device inventory above.

#### POST /enroll/code
Authorized parent → Server; code 8 characters/10 min; consent retention Q4.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.POST_enroll_code.request.child_id` | request | `child_id` | selected owned child | K |
| `API.POST_enroll_code.request.registration_id` | request | `registration_id` | pending device of that child | K |
| `API.POST_enroll_code.request.consent_confirmation` | request | `consent_confirmation` | record consent | K |
| `API.POST_enroll_code.request.notice_version_if_needed` | request | `notice_version (if needed)` | consent context | C |
| `API.POST_enroll_code.request.CSRF_token` | request | `CSRF token` | protect write | K |
| `API.POST_enroll_code.response.pairing_code` | response | `pairing_code` | temporary enrollment code | K |
| `API.POST_enroll_code.response.expires_at` | response | `expires_at` | code validity | K |

#### POST /enroll
Agent → pinned Server; fingerprint minimum; no raw code persistence; token storage per 2D.1/2D.2.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.POST_enroll.request.pairing_code` | request | `pairing_code` | verify one-time code | K |
| `API.POST_enroll.request.device_fingerprint` | request | `device_fingerprint` | pair device; exact components pending | K |
| `API.POST_enroll.response.device_id` | response | `device_id` | binding | K |
| `API.POST_enroll.response.child_id_if_needed` | response | `child_id (if needed)` | child scope | M |
| `API.POST_enroll.response.access_token` | response | `access_token` | authenticate; RAM | K |
| `API.POST_enroll.response.refresh_token` | response | `refresh_token` | renew; Agent DPAPI | K |
| `API.POST_enroll.response.expires_in` | response | `expires_in` | 15 min access validity | M |

#### POST /auth/device/refresh
Agent ↔ pinned Server; server digest only; rotate refresh token, reject old; lost-response recovery Q4.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.POST_auth_device_refresh.request.refresh_token` | request | `refresh_token` | renew session | K |
| `API.POST_auth_device_refresh.request.device_id_if_needed` | request | `device_id (if needed)` | check token binding | M |
| `API.POST_auth_device_refresh.response.access_token` | response | `access_token` | new access | K |
| `API.POST_auth_device_refresh.response.refresh_token` | response | `refresh_token` | rotated refresh | K |
| `API.POST_auth_device_refresh.response.expires_in` | response | `expires_in` | access lifetime | M |

#### POST /heartbeat
Agent ↔ Server each 60s online; only current state; quota scope Child; Q5 exact checkpoints pending, no history.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.POST_heartbeat.request.device_id_if_needed` | request | `device_id (if needed)` | check identity against credential | M |
| `API.POST_heartbeat.request.status` | request | `status` | current Agent state | K |
| `API.POST_heartbeat.request.policy_version` | request | `policy_version` | applied revision | K |
| `API.POST_heartbeat.request.quota_period` | request | `quota_period` | current period | K |
| `API.POST_heartbeat.request.quota_used_sec` | request | `quota_used_sec` | usage to reconcile | K |
| `API.POST_heartbeat.request.remaining_sec` | request, optional | `remaining_sec` | Current device balance including applied credits for the owning parent. One in-memory snapshot per device, replaced on heartbeat, displayed only while online on matching UTC+7 day and policy version. No activity history or grant authority. | K |
| `API.POST_heartbeat.request.usage_checkpoint_if_needed` | request | `usage_checkpoint (if needed)` | unaccounted usage boundary | C |
| `API.POST_heartbeat.request.heartbeat_id_if_needed` | request | `heartbeat_id (if needed)` | detect duplicate/stale state | C |
| `API.POST_heartbeat.response.server_time_utc` | response | `server_time_utc` | authenticated time anchor | K |
| `API.POST_heartbeat.response.latest_policy_version` | response | `latest_policy_version` | policy update notification | K |
| `API.POST_heartbeat.response.pending_commands` | response | `pending_commands` | scoped command summaries | K |
| `API.POST_heartbeat.response.quota_period` | response | `quota_period` | confirmed period | K |
| `API.POST_heartbeat.response.remaining_sec` | response | `remaining_sec` | confirmed shared balance | K |
| `API.POST_heartbeat.response.acknowledged_usage_checkpoint_if_needed` | response | `acknowledged_usage_checkpoint (if needed)` | identify accounted usage | C |
| `API.POST_heartbeat.response.current_generation` | response | `current_generation` | deletion generation | K |
| `API.POST_heartbeat.response.deleted_through` | response | `deleted_through` | deletion cutoff | K |

Trong [Lab hiện hành](specs/001-openguard-kids-mvp/contracts/interfaces.md#heartbeat-trong-lab--fr-010), pending_commands là danh sách tạm thời chỉ có command_id, kind, expires_at từ RemoteCommand đã kiểm tra theo người phát, thiết bị và hồ sơ. Không có payload, nội dung nhật ký hay token. Core chỉ xác thực và đọc trong RAM, không ghi lịch sử heartbeat hoặc nhân bản biên nhận. Chỉ WSS có quyền giao lệnh. Các trường quota và xóa trong bảng thiết kế chưa được trả qua heartbeat này.

#### GET /policy
Authenticated Agent ↔ Server; verified version/scope/integrity; cache only authorized policy; expiry Q2/cleanup Q4.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.GET_policy.request.device_credential_version_if_needed` | request | `device credential / version (if needed)` | derive scope and retrieve policy | K/C |
| `API.GET_policy.response.policy_id` | response | `policy_id` | policy identity | K |
| `API.GET_policy.response.version` | response | `version` | revision | K |
| `API.GET_policy.response.scope` | response | `scope` | child/device binding | K |
| `API.GET_policy.response.quota_weekday_sec` | response | `quota.weekday_sec` | weekday shared limit | K |
| `API.GET_policy.response.quota_weekend_sec` | response | `quota.weekend_sec` | weekend shared limit | K |
| `API.GET_policy.response.schedule` | response | `schedule` | 7x48 schedule | K |
| `API.GET_policy.response.app_rules_name` | response | `app_rules[].name` | app identity | K |
| `API.GET_policy.response.app_rules_sha256` | response | `app_rules[].sha256` | rule executable hash | K |
| `API.GET_policy.response.app_rules_action` | response | `app_rules[].action` | allow/block | K |
| `API.GET_policy.response.domain_rules_domain` | response | `domain_rules[].domain` | domain rule | K |
| `API.GET_policy.response.domain_rules_include_subdomains` | response | `domain_rules[].include_subdomains` | subdomain scope | K |
| `API.GET_policy.response.domain_rules_action` | response | `domain_rules[].action` | allow/block | K |
| `API.GET_policy.response.category_rules` | response | `category_rules` | categories; nested inventory pending | K |
| `API.GET_policy.response.safesearch` | response | `safesearch` | SafeSearch; nested inventory pending | K |
| `API.GET_policy.response.safety_constraints` | response | `safety_constraints` | NT6; nested inventory pending | K |
| `API.GET_policy.response.integrity_marker` | response | `integrity_marker` | HMAC/signature | K |
| `API.GET_policy.response.key_id_if_needed` | response | `key_id (if needed)` | verification key reference | C |

#### PUT /policy/{device_id}
Parent browser → Server; CSRF and ownership; revision-bound change; audit transaction; Q5 quota Child scope.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.PUT_policy_device_id.request.device_id_route` | request | `device_id (route)` | authorized policy target; cannot create independent quota | K |
| `API.PUT_policy_device_id.request.expected_version` | request | `expected_version` | optimistic revision check | K |
| `API.PUT_policy_device_id.request.allowed_policy_configuration` | request | `allowed policy configuration` | same scoped policy fields; only editable properties | K |
| `API.PUT_policy_device_id.request.CSRF_token` | request | `CSRF token` | protect write | K |
| `API.PUT_policy_device_id.response.new_version_result` | response | `new version/result` | confirm accepted revision | K |

#### POST /commands
Parent browser → Server; CSRF, authorization, fixed commands; actual ACK separate; Q1/Q5 semantics.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.POST_commands.request.device_id_or_approved_scope` | request | `device_id or approved scope` | authorized command target | K |
| `API.POST_commands.request.kind` | request | `kind` | lock/unlock/add15 only | K |
| `API.POST_commands.request.allowed_parameters_if_needed` | request | `allowed parameters (if needed)` | bounded command inputs | C |
| `API.POST_commands.request.CSRF_token` | request | `CSRF token` | protect write | K |
| `API.POST_commands.response.command_id` | response | `command_id` | track command | K |
| `API.POST_commands.response.status` | response | `status` | acceptance, not execution | K |

#### WS /commands
Pinned TLS; authenticated Agent; revoke/expire access on long-lived connection; replay/expiry checks; ACK scoped, not arbitrary commands.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.WS_commands.Server_Agent.message_type` | Server→Agent | `message_type` | command/notification kind | K |
| `API.WS_commands.Server_Agent.command_id` | Server→Agent | `command_id` | dedup | K |
| `API.WS_commands.Server_Agent.device_id_if_needed` | Server→Agent | `device_id (if needed)` | verify scope | M |
| `API.WS_commands.Server_Agent.kind` | Server→Agent | `kind` | allowlisted command | K |
| `API.WS_commands.Server_Agent.issued_at` | Server→Agent | `issued_at` | issuance | K |
| `API.WS_commands.Server_Agent.expires_at` | Server→Agent | `expires_at` | reject stale | K |
| `API.WS_commands.Server_Agent.approved_payload` | Server→Agent | `approved_payload` | bounded inputs | C |
| `API.WS_commands.Server_Agent.policy_version_if_needed` | Server→Agent | `policy_version (if needed)` | revision context | C |
| `API.WS_commands.Agent_Server.command_id` | Agent→Server | `command_id` | match ACK | K |
| `API.WS_commands.Agent_Server.status` | Agent→Server | `status` | applied/rejected/expired | K |
| `API.WS_commands.Agent_Server.applied_at` | Agent→Server | `applied_at` | actual execution time | C |
| `API.WS_commands.Agent_Server.error_code_if_needed` | Agent→Server | `error_code (if needed)` | sanitized error | C |

#### POST /events
Agent → pinned Server; strict 7-field/9-type ActivityEvent; scope derived from credential; retention 90d; Hybrid; batch metadata Q4.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.POST_events.envelope.idempotency_key` | envelope | `idempotency_key` | stable batch retry identity | K |
| `API.POST_events.envelope.deletion_generation` | envelope | `deletion_generation` | current generation check | K |
| `API.POST_events.envelope.reconciliation_context_if_needed` | envelope | `reconciliation_context (if needed)` | minimal trusted-time proof Q4; nested inventory pending | C |
| `API.POST_events.event.ts` | event | `ts` | UTC event time | K |
| `API.POST_events.event.device_id` | event | `device_id` | match authenticated device | K |
| `API.POST_events.event.child_id` | event | `child_id` | match bound child | K |
| `API.POST_events.event.type` | event | `type` | nine approved event types | K |
| `API.POST_events.event.subject` | event | `subject` | allowed normalized app/domain or null | K |
| `API.POST_events.event.duration_sec` | event | `duration_sec` | measured nonnegative seconds or null | K |
| `API.POST_events.event.policy_id` | event | `policy_id` | applied policy | K |
| `API.POST_events.response.receipt_status` | response | `receipt_status` | ingest result | K |
| `API.POST_events.response.idempotency_key_or_receipt_reference` | response | `idempotency_key or receipt reference` | batch correspondence | M |
| `API.POST_events.response.accepted_count_if_needed` | response | `accepted_count (if needed)` | accepted count; ACK semantics pending | C |
| `API.POST_events.response.error_code_if_any` | response | `error_code (if any)` | sanitized rejection | C |
| `API.POST_events.response.current_generation_if_needed` | response | `current_generation (if needed)` | reconcile stale state | C |

#### POST /children/{id}/delete-data
Parent browser → Server; CSRF/ownership; explicit confirmation; no false completion.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.POST_children_id_delete_data.request.child_id_route` | request | `child_id (route)` | deletion scope | K |
| `API.POST_children_id_delete_data.request.confirmation` | request | `confirmation` | explicit delete action | K |
| `API.POST_children_id_delete_data.request.CSRF_token` | request | `CSRF token` | protect write | K |
| `API.POST_children_id_delete_data.request.idempotency_key_if_needed` | request | `idempotency key (if needed)` | avoid duplicate request | C |
| `API.POST_children_id_delete_data.response.receipt_status` | response | `receipt/status` | server deletion and pending Agent ACK | K |

#### Hybrid deletion synchronization (route pending)
Server ↔ pinned Agent; get authenticated generation/cutoff before upload; ACK after commit; Q4 exact protocol.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.Hybrid_deletion_synchronization_route_pending.Server_Agent.child_id` | Server→Agent | `child_id` | scope | K |
| `API.Hybrid_deletion_synchronization_route_pending.Server_Agent.current_generation` | Server→Agent | `current_generation` | current generation | K |
| `API.Hybrid_deletion_synchronization_route_pending.Server_Agent.deleted_through` | Server→Agent | `deleted_through` | UTC cutoff | K |
| `API.Hybrid_deletion_synchronization_route_pending.Server_Agent.receipt_ref_if_needed` | Server→Agent | `receipt_ref (if needed)` | receipt linkage | C |
| `API.Hybrid_deletion_synchronization_route_pending.Agent_Server.generation` | Agent→Server | `generation` | applied generation | K |
| `API.Hybrid_deletion_synchronization_route_pending.Agent_Server.deleted_through` | Agent→Server | `deleted_through` | applied cutoff | K |
| `API.Hybrid_deletion_synchronization_route_pending.Agent_Server.device_id_if_needed` | Agent→Server | `device_id (if needed)` | ACK device | M |
| `API.Hybrid_deletion_synchronization_route_pending.Agent_Server.local_commit_status` | Agent→Server | `local_commit_status` | actual deletion commit result | K |
| `API.Hybrid_deletion_synchronization_route_pending.Agent_Server.receipt_ref_if_needed` | Agent→Server | `receipt_ref (if needed)` | match receipt | C |
| `API.Hybrid_deletion_synchronization_route_pending.Agent_Server.completed_at` | Agent→Server | `completed_at` | completion time | C |

#### GET /deletions/{id}
Parent browser → Server; scoped status, no deleted activity.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.GET_deletions_id.request.id_route` | request | `id (route)` | authorized receipt | K |
| `API.GET_deletions_id.response.scope` | response | `scope` | deletion target | K |
| `API.GET_deletions_id.response.generation` | response | `generation` | deletion generation | K |
| `API.GET_deletions_id.response.deleted_through` | response | `deleted_through` | cutoff | K |
| `API.GET_deletions_id.response.server_status` | response | `server_status` | server result | M |
| `API.GET_deletions_id.response.per_device_ACK` | response | `per-device ACK` | confirmed/pending devices; nested fields pending | K |

#### POST /requests
Authorized child-view/device → Server; structured inputs; CSRF for browser writes; Q4 retention.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.POST_requests.request.request_kind` | request | `request_kind` | extra time/mistaken block | K |
| `API.POST_requests.request.safe_subject_if_needed` | request | `safe_subject (if needed)` | related app/domain | C |
| `API.POST_requests.request.reason_code_if_needed` | request | `reason_code (if needed)` | structured reason | C |
| `API.POST_requests.request.requested_minutes_if_needed` | request | `requested_minutes (if needed)` | requested time | C |
| `API.POST_requests.request.client_request_id_if_needed` | request | `client_request_id (if needed)` | offline retry dedup | C |
| `API.POST_requests.response.request_ID_status` | response | `request ID/status` | actual server acceptance | K |

#### GET /requests
Scoped parent/child-view; pagination/status filter; no unneeded free-text collection; Q4 retention.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.GET_requests.request.own_scope_page_status_filter` | request | `own scope/page/status filter` | bounded query | K/C |
| `API.GET_requests.response.request_id` | response | `request_id` | request identity | K |
| `API.GET_requests.response.kind` | response | `kind` | type | K |
| `API.GET_requests.response.safe_subject` | response | `safe_subject` | related app/domain | C |
| `API.GET_requests.response.reason_code_if_any` | response | `reason_code (if any)` | structured reason | C |
| `API.GET_requests.response.status` | response | `status` | pending/granted/denied | K |
| `API.GET_requests.response.response` | response | `response` | parent reply | K |
| `API.GET_requests.response.created_at` | response | `created_at` | submission time | K |
| `API.GET_requests.response.decided_at` | response | `decided_at` | decision time | K |

#### POST /requests/{id}/decision
Parent only; CSRF and ownership; prevent repeated grant; per-device quota SC02/Q5.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.POST_requests_id_decision.request.id_route` | request | `id (route)` | authorized request | K |
| `API.POST_requests_id_decision.request.decision` | request | `decision` | grant/deny | K |
| `API.POST_requests_id_decision.request.structured_response` | request | `structured response` | explain decision | K |
| `API.POST_requests_id_decision.request.approved_minutes_if_applicable` | request | `approved_minutes (if applicable)` | bounded extra time | C |
| `API.POST_requests_id_decision.response.status` | response | `status` | actual decision | K |

#### GET /reports
Parent/child-view own scope; filter expiry/deletion before compute; no plaintext durable history; browser no-store; Q5 aggregation.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.GET_reports.request.child_scope_range_page_if_needed` | request | `child scope/range/page if needed` | authorized period query | K/C |
| `API.GET_reports.response.period_start` | response | `period_start` | start | K |
| `API.GET_reports.response.period_end` | response | `period_end` | end | K |
| `API.GET_reports.response.timezone` | response | `timezone` | calendar context | K |
| `API.GET_reports.response.daily_usage_date` | response | `daily_usage[].date` | day | M |
| `API.GET_reports.response.daily_usage_duration_sec` | response | `daily_usage[].duration_sec` | valid measured time | M |
| `API.GET_reports.response.weekly_usage` | response | `weekly_usage` | weekly totals; nested schema pending | M |
| `API.GET_reports.response.top_apps_subject` | response | `top_apps[].subject` | app | M |
| `API.GET_reports.response.top_apps_duration_sec` | response | `top_apps[].duration_sec` | app usage | M |
| `API.GET_reports.response.top_domains_subject` | response | `top_domains[].subject` | normalized domain | M |
| `API.GET_reports.response.top_domains_query_count` | response | `top_domains[].query_count` | DNS queries, not time/visits | M |
| `API.GET_reports.response.blocked_app_count` | response | `blocked_app_count` | block count | M |
| `API.GET_reports.response.blocked_domain_count` | response | `blocked_domain_count` | block count | M |
| `API.GET_reports.response.requests` | response | `requests` | scoped request summaries | M |
| `API.GET_reports.response.last_sync_at` | response | `last_sync_at` | freshness | K |
| `API.GET_reports.response.deletion_generation_if_needed` | response | `deletion_generation (if needed)` | cache invalidation | C |
| `API.GET_reports.response.earliest_source_expiry_if_needed` | response | `earliest_source_expiry (if needed)` | aggregate expiry gate | C |

#### GET /audit
Parent/child-view own scope; audit from Server, no credentials; retention Q4; no-store.

| Inventory ID | Direction | Field/candidate | Purpose | DM classification |
|---|---|---|---|---|
| `API.GET_audit.request.authorized_scope_range_page` | request | `authorized scope/range/page` | bounded query | K/C |
| `API.GET_audit.response.audit_id_if_needed` | response | `audit_id (if needed)` | audit reference | C |
| `API.GET_audit.response.actor` | response | `actor` | who changed policy | K |
| `API.GET_audit.response.timestamp` | response | `timestamp` | when | K |
| `API.GET_audit.response.source_ip` | response | `source_ip` | trusted source IP of change | K |
| `API.GET_audit.response.target_scope` | response | `target_scope` | affected child/device | K |
| `API.GET_audit.response.old_values` | response | `old_values` | previous policy; no secret/activity copies | K |
| `API.GET_audit.response.new_values` | response | `new_values` | new policy; no secret/activity copies | K |

### Browser and log inventory

The [family dashboard session check](docs/evidence/family-onboarding/README.md#khi-quay-lại-thẻ-quản-lý-gia-đình) uses the existing cookie and CSRF header over HTTPS. The HEAD response has no body or new cookie. The page requires JavaScript to reveal the authorized view. Leaving the tab clears the form, pairing result and profile list. Returning fetches a fresh authorized view. Clearing the screen does not revoke an issued code or change the audit inventory.

| Inventory ID | Data | Processing/storage | Purpose and lifecycle | Protection/authorized access | DM classification |
|---|---|---|---|---|---|
| `BROWSER_LOG.Session_ID` | Session ID | browser cookie; server digest | 12h validity, revoke logout; cleanup Q4 | HttpOnly, Secure, SameSite=Lax, scoped session | K |
| `BROWSER_LOG.CSRF_token` | CSRF token | form/header/session mechanism | protect writes; session lifecycle | no log, server validation | K |
| `BROWSER_LOG.password` | password | login DOM/RAM | authenticate temporarily | TLS, no OGK durable plaintext | K |
| `BROWSER_LOG.child_profile_view` | child profile view | DOM/RAM | scoped view | no-store, clear on logout | K |
| `BROWSER_LOG.policy_edit_state` | policy edit state | DOM/RAM | edit authorized policy | no default durable drafts | K |
| `BROWSER_LOG.report_audit` | report / audit | DOM/RAM | authorized view | no-store; no duplicate durable history | M |
| `BROWSER_LOG.pairing_code` | pairing code | DOM/RAM | short-lived enrollment | 10 min validity, no history | K |
| `BROWSER_LOG.UI_filters` | UI filters | RAM | view filtering | minimum non-sensitive state | C |
| `BROWSER_LOG.timestamp` | timestamp | protected app log | technical issue time; Q4 TTL | scoped operator | K |
| `BROWSER_LOG.component` | component | protected app log | origin; Q4 TTL | scoped operator | K |
| `BROWSER_LOG.error_code` | error_code | protected app log | classify error; Q4 TTL | sanitized | K |
| `BROWSER_LOG.HTTP_status` | HTTP status | protected app log if necessary | technical outcome; Q4 TTL | sanitized | C |
| `BROWSER_LOG.random_request_ID` | random request ID | protected app log if necessary | correlation; Q4 TTL | non-identifying | C |
| `BROWSER_LOG.latency` | latency | protected app log if necessary | measure service performance; Q4 TTL | no activity content | C |

No credential/activity in localStorage/sessionStorage/IndexedDB or Service Worker cache; sensitive responses no-store. Revoke Server session, clear view on logout and test Back/tab restore. No guarantees for user-controlled screenshots/prints/OS caches. No reading other websites' cookies/history/storage. No raw request body, Authorization/Cookie, password/token, full DNS qname, ActivityEvent/report/audit in operational logs. AuditEntry remains separate F4 authorized history. Provider-generated metadata review 2D.4. RAM-only excludes deliberate persistence, not an absolute OS guarantee.

## 6. Infrastructure Provider Inventory

II.4.1–II.4.10: giữ nguyên Danh mục cấm của đề bài (không gửi dữ liệu tới dịch vụ bên thứ ba). Owner duyệt cách diễn giải có điều kiện: phân biệt hạ tầng kỹ thuật cần thiết cho OGK với tổ chức khai thác dữ liệu cho mục đích riêng. Railway Cloud Lab chạy OGK-Server (FastAPI/Uvicorn, Python 3.11+, SQLite WAL + SQLAlchemy trên Persistent Volume); giữ Local/LAN cùng source. DNS Resolver chỉ phục vụ phân giải tên miền được phép qua DNS proxy cục bộ; xử lý chặn trước khi forward, không đính kèm child_id, device_id, fingerprint, lịch sử hoặc credential; không fallback sang upstream ngoài cấu hình. Chỉ truyền dữ liệu tối thiểu cần thiết, dùng đúng mục đích đã xác nhận; không bán/chia sẻ dữ liệu, quảng cáo, analytics hành vi hoặc AI training bên ngoài. GitHub/CI/dependency tooling chỉ source, tài liệu, fixture giả lập và dữ liệu build cần thiết; không gửi lịch sử trẻ/secret. Tài nguyên tĩnh bên ngoài nếu cần phải được kiểm soát, không tracking; ưu tiên đóng gói cục bộ. Kiểm kê provider/luồng dữ liệu, mục đích, quyền, log, retention tại PRIVACY.md (II.9 approved at principle/design level only). AES-256-GCM, TLS 1.2+, certificate pinning, RBAC, 90 ngày và Hybrid Deletion giữ nguyên. Kiểm soát egress do OGK thực hiện theo allowlist, không mở rộng giám sát toàn máy hoặc ảnh hưởng NT6. Xác minh bằng test và review source, dependency, provider config và lưu lượng lab.

Owner duyệt II.4 có điều kiện xác nhận phạm vi hạ tầng với giảng viên (PaaS thay VPS lab và dữ liệu tối thiểu qua provider/DNS). Không coi Railway/DNS không phải bên thứ ba theo nghĩa tổ chức; không tuyên bố đã được giảng viên chấp nhận. Trước xác nhận, dùng Local/LAN/fixture an toàn cho phần nghiệm thu cần thiết; không tự mở rộng phạm vi xử lý ngoài lab. Chỉ dữ liệu giả lập và môi trường có đồng ý. Provider DNS, pin rotation/TLS termination, gói/vùng/domain, cấu hình triển khai chưa chốt; Railway Logs/provider retention ngoài phạm vi theo 2D.4 E/C02. Q1–Q5 OPEN. II.9 và toàn bộ Nguyên tắc II–III đã được Owner ratify cấp nguyên tắc/thiết kế (II.4 có điều kiện); IV–V và toàn bộ Constitution/Plan chưa duyệt; không triển khai/CI/deploy.

Owner duyệt Review 2D.4 A–J với điều chỉnh phạm vi E theo ý kiến nguyên văn. (A) Railway Cloud Lab (FastAPI/Uvicorn, cùng source Local/LAN, dữ liệu giả lập, không public DB); (B) SQLite + SQLAlchemy trên Persistent Volume, bảo vệ DB/WAL/SHM, kiểm tra persistence/redeploy và retention/Hybrid Deletion; (C) biến môi trường cho khóa Server, ưu tiên đánh giá Sealed Variables, không hardcode/ghi log/đưa khóa vào SQLite, Git hoặc build image, kiểm soát quyền runtime/deploy và rotation; (D) Railway Edge kết thúc TLS tại endpoint public, Agent xác minh TLS>=1.2/CA/hostname/expiry/pin trên HTTPS/WSS thực tế, không coi Edge TLS là bằng chứng mã hóa end-to-end tới FastAPI, audit IP từ proxy tin cậy, rotation chờ Plan; (E) điều chỉnh ngoài phạm vi như bên dưới; (F) không Cloud Backup/Restore UI/API/job, người triển khai chịu trách nhiệm bản sao/snapshot và restore gate; (G) DNS Resolver chỉ nhận truy vấn được phép cần phân giải, không đính kèm định danh OGK hoặc dữ liệu dư thừa, không fallback trái phạm vi, chưa chọn resolver/upstream, kiểm tra NT6/SafeSearch/Q3; (H) CA nhận metadata cấp chứng chỉ, dùng tên miền chung không chứa định danh trẻ, CT logs và thời hạn CA là đặc tính hạ tầng, pin rotation chưa chốt; (I) GitHub private, Actions và registry chỉ source/tài liệu/build/fixture giả lập, quyền tối thiểu, không secret hoặc dữ liệu hoạt động thật trong Git/log/cache/artifact, dependency có version/hash phù hợp, không telemetry trái phép; (J) inventory provider và luồng dữ liệu, phân định trách nhiệm, Quality Gate, Q4/Q5 OPEN. Không tự chọn gói/vùng/domain Railway, DNS provider, TTL, khóa/token/pin rotation, cơ chế quota, hoặc thêm dịch vụ ngoài phạm vi.

Điều chỉnh E — Railway Logs và retention của provider: Owner ghi rõ “Không cần quan tâm đến \"E — Railway Logs và retention của provider\"”. Ghi nhận E là OUT OF SCOPE theo ý kiến Owner: không đưa quản trị, giám sát, cấu hình, đo thời hạn lưu, hoặc yêu cầu kiểm thử retention nội bộ Railway Logs thành chức năng hay gate nghiệm thu riêng của OGK; không chọn gói dựa trên retention log, không yêu cầu chứng minh xóa log do provider tự sinh. Chỉ giữ ghi chú minh bạch rằng provider có thể xử lý metadata/log theo chính sách riêng, không tuyên bố không có log hoặc đã xóa vật lý. Điều chỉnh này KHÔNG bãi bỏ II.1–II.8, NT2/F3/F4/F5, 2D.1–2D.3, hoặc nghĩa vụ không phát tán dữ liệu cấm: OGK vẫn sanitize stdout/stderr/build log/error, không ghi raw request/response, credential/key, activity/report/audit vào log vận hành; AuditEntry nghiệp vụ F4 giữ nguyên; giảm dữ liệu nhạy cảm trong URL/header và kiểm soát lookup do Backend tạo. Không triển khai log forwarding bên thứ ba. Các biện pháp kiểm soát dữ liệu do OGK phát sinh thuộc scope sản phẩm, không phải quản lý log của Railway. Case 2D.4-15 và -16 chỉ kiểm tra phần dữ liệu/log/lưu lượng do OGK kiểm soát; case 2D.4-17 loại khỏi nghiệm thu (OUT OF SCOPE, không PASS). Case 2B-08 và các yêu cầu log trước đây được hiểu theo phạm vi OGK kiểm soát, không yêu cầu kiểm chứng TTL hoặc truy xuất log nội bộ Railway. Retention dữ liệu nghiệp vụ 90 ngày và các TTL Q4 khác không đổi.

Operator copies/restore: section 8, INF-06. DNS query name/source IP/timing exposed to selected resolver, no OGK identity/history appended. Do not claim provider has no copies or logs without verification. Chưa xác minh Railway Project/gói/vùng/domain/backup/permissions hoặc DNS provider thực tế; GitHub private đã xác minh ở review trước, Actions permissions/cache chưa xác minh.

### Provider inventory
All data in Cloud Lab must be synthetic/consented. Each provider's own terms, technical processing and retention are not OGK application retention. No live provider settings were verified except GitHub repository visibility. Provider policy links below are references from the review, not evidence of account configuration or new TTL approvals. No provider receives data for independent advertising/behavioral analytics/AI training through OGK.

| ID | Component / provider | Data received or processed | Purpose / authorized access | Protection | Lifecycle / deletion / responsibility |
|---|---|---|---|---|---|
| INF-01 | Railway Compute | source, commit SHA, dependency/build config, API request/response including auth/session and authorized business data, decrypted report data in RAM, deployment/metrics metadata | build and run Backend; authorized Server, operator and infrastructure provider under its terms | field encryption, RBAC/ownership, scoped runtime and network | authorized persistent fields follow Server inventory; transient business processing; deployment lifecycle per provider; operator controls source/deploy; no runtime/build copy of activity |
| INF-02 | Railway Persistent Volume | SQLite DB, WAL, SHM; approved Server fields | primary durable storage; authorized Server and infrastructure access | AES-GCM sensitive fields, ACL, no public DB | activity max 90 days from ts and Hybrid; Q4 other fields; operator manages detached volumes/copies; no physical erasure claim |
| INF-03 | Railway Variables | candidate data-encryption/session/device-token/enrollment-HMAC/policy-signing keys if needed; DATABASE_URL, APP_ENV, PUBLIC_BASE_URL, LOG_LEVEL | supply scoped runtime configuration; authorized deploy/runtime and provider operations | environment variable management; assess Sealed Variables; no source/DB/log/image secrets | Q4/Plan key lifecycle; review old deployments on rotation; operator manages secrets; sealed values still available to runtime/build |
| INF-04 | Railway Edge | IP/port, Host/SNI, method/path, request/response headers/body, request ID, user-agent, time/region/size/status/latency | TLS termination, routing, protocol delivery; provider can process plaintext at termination | TLS >=1.2 + CA/hostname/expiry and Agent pinning; minimize URL/header data; trusted proxy IP | transient/network processing; provider metadata governed by provider; do not claim E2E TLS to FastAPI or provider erasure; no provider-log-retention requirement |
| INF-05 | Railway Logs — E EXCLUDED | provider may generate build/runtime/HTTP/DNS/metrics/admin metadata; exact retention/config not evaluated as OGK requirement | provider operations; authorized operator/provider under terms | OGK-generated output/error/build log sanitized, no prohibited data; provider-owned logs not an OGK feature | OUT OF SCOPE: no separate provider retention review/configuration/verification gate; do not claim absence or erasure; Q4 OGK-owned logs and F4 AuditEntry remain |
| INF-06 | Railway infrastructure backup/snapshot if any | volume/database copies incl metadata | operator-managed infrastructure only | operator controls access, verify restore gate | no OGK Cloud Backup/Restore; retention/deletion of any copies is operator responsibility; no restore of activity without trusted current deletion state; no new TTL |
| INF-07 | configured DNS Resolver — not selected | QNAME, QTYPE, QCLASS, network IP/port, time, flags, necessary EDNS, response code/answer | resolve allowed domains only; DNS proxy and selected resolver | local filtering first, minimize EDNS, no OGK identifiers, DoH/DoT candidate; no unauthorized fallback; NT6 | DNS processing/cache TTL; provider policy reviewed on selection Q3/Plan, no verified per-child erasure API; no raw DNS history in OGK; candidate Quad9/Cloudflare/Google only |
| INF-08 | TLS CA / CT logs — Railway expected Let's Encrypt | server domain, public key, challenge/validation data, connection metadata, serial, validity, issuer, CT certificate metadata | issue and verify public cert; CA/CT ecosystem | HTTPS/ACME trust; use generic server domain with no child/device ID | validity/renewal/revocation and CT public history distinct from deletion; exact pin rotation Plan; no activity/credentials/DB sent |
| INF-09 | GitHub repository | code, docs, commit SHA, author/committer/time, issue/PR/comment, developer account metadata, synthetic fixtures | source control; authorized repository roles and provider | private repo, minimal access, no sensitive DB/secret or real activity in Git | repository/history/provider lifecycle; deletion may require history remediation, revoke leaked secrets first; operator manages clones |
| INF-10 | GitHub Actions | workflow, code, scoped GITHUB_TOKEN, dependencies/cache, build/test logs/results, artifact/checksum/run metadata | build/test only under separate authorization | least privilege, fixture/test keys, no real DB/runtime key, pinned deps, sanitized logs | provider/configurable artifact/log/cache lifecycle; no selected TTL; delete artifacts/runs/cache as authorized, operator handles downloads |
| INF-11 | Package registry (PyPI candidate; other registry only if reviewed) | package/version, request URL, IP, user-agent, TLS/ download metadata | obtain dependencies during build | trusted registry, version/hash verification, dependency telemetry review, no runtime arbitrary downloads | provider policy; exact field TTL not verified, no OGK deletion API; no child/usage data transferred |

### Scope and sources
- Railway: https://docs.railway.com/volumes ; https://docs.railway.com/volumes/reference ; https://docs.railway.com/volumes/backups ; https://docs.railway.com/variables ; https://docs.railway.com/networking/edge-networking ; https://docs.railway.com/networking/public-networking/specs-and-limits ; https://railway.com/legal/dpa .
- DNS candidates (not selected): https://quad9.net/privacy/policy/ ; https://developers.cloudflare.com/1.1.1.1/privacy/public-dns-resolver/ ; https://developers.google.com/speed/public-dns/privacy .
- CA: https://letsencrypt.org/privacy/ ; https://certificate.transparency.dev/ .
- GitHub: https://docs.github.com/en/actions/administering-github-actions/usage-limits-billing-and-administration ; https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository ; https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions .
- Package registry: https://pypi.org/policy/privacy/ ; https://pip.pypa.io/en/stable/topics/secure-installs/ .
No commitment to provider-specific retention numbers, exact account configuration, DNS provider, new service, or physical payload schema. Verify selected provider scope when needed for implementation; no standalone review of Railway Logs/retention per E.

## 7. Security and Access Control

### Authentication, encryption and authorization (II.5, C05, M01/M02/M05/M13)

II.5.1–II.5.9: chọn Argon2id với salt riêng, mật khẩu tối thiểu 10 ký tự, khóa tài khoản 15 phút sau 5 lần sai và rate limit theo IP. Session 12h, cookie HttpOnly/Secure/SameSite=Lax, logout thu hồi phía server, CSRF cho thao tác ghi bằng session. Agent credential độc lập, access 15 phút gắn device_id, thu hồi thiết bị và Refresh Token Rotation: token cũ không dùng lại sau rotation; Server lưu digest/hash, Agent bảo vệ refresh credential bằng DPAPI. TLS 1.2+ với xác minh chứng chỉ và certificate pinning, không fallback không an toàn. AES-256-GCM cho trường nhạy cảm, nonce không lặp với cùng khóa, thư viện chuẩn; khóa Server từ môi trường và khóa Agent bảo vệ DPAPI theo danh tính Service kết hợp ACL, hai khóa độc lập, không hardcode. Không lưu password/token/key thô trong DB server hoặc log/source. Mã hóa subject ứng dụng/miền, định danh cá nhân nhạy cảm, yêu cầu/phản hồi, trường audit nhạy cảm gồm IP; các ID/thời điểm dùng truy vấn vẫn cần bảo vệ ACL/quyền truy cập và mã hóa ổ đĩa nếu có. Giải mã/tổng hợp trong bộ nhớ sau khi kiểm tra scope, không tạo lịch sử plaintext. RBAC parent/child-view/admin + ownership tại tầng truy vấn (IDOR), thiết bị chỉ scope đã ghép; parent quản lý con mình; child-view chỉ xem dữ liệu/chính sách/audit của mình và gửi yêu cầu; admin ứng dụng quản trị theo nhiệm vụ, mặc định không xem lịch sử hoạt động, sửa luật hay xóa dữ liệu. Windows Standard User không được ghi cấu hình/cache ProgramData, SYSTEM/Administrators được ghi, giữ quyền gỡ bình thường. TOTP vẫn BONUS. Không tuyên bố chống được OS Administrator hoặc Server đã bị xâm phạm. Chi tiết key lifecycle, pin rotation, refresh TTL/rotation recovery, xác thực child-view và danh mục field mã hóa chính xác chờ Q4/Plan và II.9.

Logical storage representation may contain cryptographic nonce/tag/key reference necessary for AES-GCM; exact fields, purpose, lifetime and access to be inventoried at II.9/Q4. Do not claim entire privacy inventory approved. No additional collection, TTL, or plaintext report history.

RBAC theo II.5/FR-041: parent chỉ đúng scope được sở hữu; child-view chỉ xem dữ liệu, báo cáo, luật/audit của mình và gửi yêu cầu, không sửa policy hoặc xóa activity. Admin ứng dụng chỉ được cấp quyền tối thiểu theo nhiệm vụ hợp lệ; mặc định không xem lịch sử hoạt động/báo cáo/audit của trẻ, không sửa policy hoặc xóa activity; không tự có thêm quyền do tên vai trò. Không giao diện nào trả password hash, mật khẩu thô, token thô hoặc khóa bí mật cho các vai trò nghiệp vụ. Quyền Windows Administrator/Railway Owner là đặc quyền hạ tầng riêng, không đồng nghĩa vai trò admin ứng dụng và không cam kết ngăn tuyệt đối người có toàn quyền hạ tầng. Cơ chế xác thực admin/child-view, quyền chi tiết và schema vẫn chờ Q4/Plan; không cấp quyền mới.

| Nhóm thao tác | Parent | Child-view | Admin ứng dụng |
|---|---|---|---|
| Xem activity/report/audit | Đúng scope | Của mình | Không mặc định |
| Sửa policy hoặc xóa activity | Đúng scope | Không | Không mặc định |
| Gửi yêu cầu của trẻ | Không | Đúng scope | Không |
| Xác thực/quản trị kỹ thuật, log do OGK tạo | Không có quyền quản trị mặc định | Không | Chỉ nhiệm vụ được cấp |
| Xem bí mật xác thực/khóa thô | Không | Không | Không |

### Processing roles
S=authorized Server, A=paired Agent/Core Service; P/C receive authorized scoped views through API/IPC only. ACL includes RBAC/ownership and infrastructure protections. Admin application rights are task-scoped, not infrastructure rights. Standard User cannot directly read/write private storage; protect directory, sidecars/temp and DPAPI identity. Credentials never exposed to UI. TLS/edge, Browser and log controls in sections 5–6; preserve I-01 and NT6.

## 8. Retention and Lifecycle

### Activity retention, validity and unresolved lifecycle (II.7, C04, M11)

Toàn bộ 7 trường ActivityEvent hết hạn tối đa sau 90 ngày kể từ `ts` phát sinh. Tính thời điểm hết hạn và thời gian còn lại để parent/child-view xem đúng scope, không thêm trường sự kiện. Sync trễ không gia hạn. Server và Agent tự dọn, Agent kiểm tra offline/startup; dữ liệu hết hạn không được báo cáo hoặc gửi lên server. Parent có quyền xóa chủ động dữ liệu hoạt động của trẻ đúng scope. II.8 đã duyệt Hybrid generation + cutoff; chi tiết giao thức/metadata, thời hạn lưu receipt/audit/consent và xử lý backup còn review Q4. II.10 MVP đã duyệt thống kê số truy vấn DNS, không suy diễn thời lượng website/lượt truy cập/số trang xem; tiêu chí Top 10 chờ Q5. Không mở rộng schema. Không phê duyệt thời hạn khác.

| Rule | Value / status |
|---|---|
| ActivityEvent | Max 90 days from ts; derived expiry/countdown, no added field |
| Pairing code | 8 characters, 10 min validity; record/consent cleanup Q4 |
| Session | 12h validity; revoke on logout; record cleanup Q4 |
| Access token | 15 min validity; refresh lifecycle Q4 |
| Account lock | 15 min after 5 failures; counter/rate-limit cleanup Q4 |
| Other profile/device/account/policy/audit/consent/request/command/batch/deletion/cache/OGK log metadata | Q4; per-group lifecycle/evidence constraints apply |
| Policy offline expiry | Q2 OPEN |
| Quota period/reset/reconcile | Q4/Q5 OPEN |
| Railway Logs | OUT OF SCOPE |

Validity is not physical retention. Initial grouped draft's ChildRequest 90-day proposal remains unapproved Q4; no new TTL from canonical restructuring.

### Hybrid Deletion and anti-resurrection (II.8, M06–M08, M11)

Hybrid Deletion Generation: mỗi trẻ có generation hiện hành và deleted_through (mốc xóa UTC do Server xác định); không lưu nhiều phiên bản lịch sử, không thêm trường vào ActivityEvent. Server tăng generation và cập nhật mốc xóa không lùi trong giao dịch xóa. Agent nhận trạng thái mới trước upload, loại dữ liệu trước hoặc tại mốc xóa, chỉ chuyển sự kiện mới được xác minh đáng tin cậy sang lô thế hệ hiện hành. Server kiểm tra độc lập generation, cutoff, thời hạn 90 ngày, scope và idempotency. Dùng mốc giờ Server đã xác thực kết hợp monotonic clock và kiểm tra sai lệch; không chuyển sự kiện nếu không chứng minh được nằm hoàn toàn sau mốc xóa (kể cả khoảng thời lượng vắt qua mốc, reboot, mất anchor hoặc clock rollback). Không cam kết giữ mọi dữ liệu mới khi thời gian không đáng tin. Hiển thị ACK từng thiết bị; chỉ xác nhận hoàn tất khi Server và tất cả Agent liên quan đã xác nhận. Không cho backup/retry làm hồi sinh dữ liệu; chi tiết backup, TTL metadata, audit/consent, quota, phạm vi xóa và protocol/clock tolerance chờ Q4. Không lưu nội dung hoạt động trong metadata chống hồi sinh.

Không lưu token thô, password thô, private keys trong log hoặc source. Mọi trường bổ sung phải cập nhật inventory, threat model và test. Xóa offline hiển thị pending, không nói xóa hoàn tất khi chưa ack. Phạm vi xóa audit/consent/tombstone cần Q4 được duyệt. Không liên hệ thật 111 hay dịch vụ khẩn cấp trong test.

### Operator copies and restoration (II.4, INF-06)

Điều chỉnh Owner về Cloud Backup: KHÔNG tích hợp tính năng Cloud Backup/Restore vào MVP, không có UI/API/lịch tự động sao lưu cloud hoặc tác vụ OGK gọi backup provider. Người triển khai chịu trách nhiệm cấu hình hạ tầng, kiểm tra backup/snapshot tự động của Railway hoặc bản sao do mình tạo, chính sách lưu/xóa, kiểm soát truy cập và phục hồi an toàn. Persistent Volume là lưu trữ chính, không phải tính năng backup. Không tự bật hoặc cấu hình backup chứa activity trong phạm vi OGK. Không miễn trừ II.7/II.8: nếu bản sao/snapshot tồn tại ngoài ứng dụng, không đưa database phục hồi vào hoạt động khi chưa xác minh retention, cutoff/generation hiện hành từ nguồn đáng tin không bị rollback cùng snapshot và không hồi sinh dữ liệu; khi không chứng minh được thì không phục hồi dữ liệu hoạt động cũ. Dùng fixture stale snapshot trong lab để kiểm chứng quy trình/gate, không xây Cloud Backup/Restore. Chi tiết trách nhiệm triển khai, snapshot mặc định/provider, TTL và restore fence vẫn OPEN tại Q4/II.9/Plan; chưa xác minh cấu hình Railway thực tế.

Không cam kết xóa vật lý tuyệt đối khỏi provider/SSD/bản sao; no Cloud Backup UI/API/job; stale synthetic snapshot test is an operator restore gate.

### Per-device quota and offline operation (SC02, M04)

Q5 — SC02: quota ngày thường/cuối tuần độc lập theo Device; parent cấu hình theo thiết bị, Agent đo usage cục bộ. F4 vẫn 1:n:m. Không lưu lịch sử heartbeat hay thêm ActivityEvent field. Q5 OPEN về reset/múi giờ, persistence, policy changes, cộng giờ, deletion interaction, report và nghiệm thu.

SC02 — Offline: mỗi Device dùng số dư cục bộ hợp lệ của chính nó, không cấp lại khi restart/reconnect/rollback; hiển thị offline/last sync. Không cần ngân sách chung, lease/reservation hay đối soát vượt quota liên thiết bị. Q1/Q2/Q4/Q5 OPEN.

### Transparent reporting and minimal cache/outbox (II.6, II.10, DM06)

II.6.1–II.6.6: Shared Report Engine/hợp đồng báo cáo chung cho parent và child-view đúng scope, cùng dữ liệu đã đồng bộ, kỳ báo cáo và múi giờ; khác cách trình bày và quyền thao tác. Child UI thân thiện, xem ngày/tuần, top 10 ứng dụng, top 10 miền theo số truy vấn DNS (II.10, tiêu chí Q5), số lần/lý do chặn, yêu cầu/phản hồi, chính sách và audit gồm actor, ts, IP nguồn thay đổi luật, giá trị cũ/mới. Không thu thập thêm dữ liệu. Khi offline hiển thị rõ last sync và tách dữ liệu cục bộ chưa đồng bộ khỏi snapshot đồng bộ gần nhất; không hứa bằng nhau tức thời; so sánh parity trên cùng dữ liệu hợp lệ đã đồng bộ, hội tụ sau sync thành công. Áp dụng retention II.7 và Hybrid Deletion II.8 trước khi hiển thị/đồng bộ; invalidate/recompute aggregate/cache để không hồi sinh dữ liệu; không giữ plaintext history phục vụ báo cáo. Chi tiết cache, offline scope/xác thực và timezone/multi-device/Top 10 chờ Q4/Q5/Plan.

DM06: Shared Report Engine computes required report fields from valid source in RAM when needed; no separate parent/child report histories or heartbeat history. Compute expiry/countdown from ts+90 days; report aggregations still use Q5 semantics, not DNS visit/time. L12 durable ReportCache conditional on justified offline restart need and expiry/generation validation; L09 request cache conditional on offline use, preserve pending requests and actual ACK. PolicyCache current valid policy only; local re-verification must not extend last authenticated sync/offline validity. Outbox references preferred over duplicate JSON only with stable refs, immutable retry content, transactional deletion and crash consistency. Keep current quota separate from activity history as a design concern, Q4/Q5 interaction unresolved. Cached remaining offline behavior unchanged: each device uses at most valid cached balance minus locally used unaccounted time, accept total multi-device offline overrun, no repeated allowance after restart or rollback. Warning/grace still satisfy F1/Q1; not frozen. Current time anchor only, no historical anchors. Keep F4 source IP, actor, time, old/new values; no activity/secret copy in operational logs.

## 9. Design Decisions and Open Gates

### Candidate technical metadata and nested fields (DM07)

DM07 classification (additional candidates, not counted in the 426 table rows):

| Candidate group | DM classification / dependency |
|---|---|
| failed_attempts; bounded rate-limit IP/digest, counter/window | K semantic anti-abuse state; exact store/TTL Q4/Plan |
| child-view/admin identity; CSRF verifier | K scope/CSRF mechanism; exact representation Q4/Plan |
| Enrollment.child_id; consent actor/target/timestamp/scope | K binding/consent evidence; Q4/Plan |
| consent notice version | C if needed to identify consent text; Q4 |
| weekday/weekend quota; schedule cells; app name/hash/action; domain/subdomain/action; category, SafeSearch, safety exceptions | K required policy semantics; nested schema Plan |
| current child budget, quota period, per-device usage | K semantic current quota; Q5 |
| usage_checkpoint and acknowledged_usage_checkpoint | C according to Q5; necessary if selected protocol depends on them |
| reservation/lease allocation metadata | X default MVP; Q5 may propose re-review only with need |
| credential rotation/revocation state; per-device deletion ACK | K semantic evidence; Q4/Plan |
| batch payload identity digest, receipt identifiers/extra timestamps | C if necessary for consistency/recovery; Q4 |
| migration/schema version | M one authoritative migration metadata source |
| AES-GCM nonce/tag/ciphertext | K required cryptographic representation; not extra ActivityEvent fields |
| key reference | C if key rotation design requires; Q4/Plan |
| trusted-time proof | C if protocol needs to accept post-cutoff data; otherwise conservative discard of unprovable data under II.8 |
| reason_code/requested_minutes/approved_minutes | C by request type, preserve required context; M10 Q4/Q5 |

No new schema or TTL approved. Earlier candidate descriptions remain as background; apply DM classification above.

- Auth: failed_attempts and bounded rate-limit state (IP/digest, counter/window), identity for child-view/admin, CSRF verifier; necessity, actual storage/TTL pending Q4/Plan.
- Enrollment.child_id binding; consent actor, target, timestamp, notice version and consent scope (proposed exact structure, Q4).
- Policy nested quota weekday/weekend, 7×48 schedule cells, app name/hash/action, domain/subdomain/action, category, SafeSearch and mandatory safety exceptions; strict allowlisted structure and per-field inventory; signing key outside DB.

- SC02: evaluate minimal current per-device quota and usage state (reservation/lease remains X for default MVP; re-review only if Q5 justifies) (candidate quota_used_sec/quota_period and protocol metadata), not historical heartbeats. No field/algorithm approved yet; Q5/Q4.

- Rotation/revocation metadata, batch payload identity digest if needed, timestamps, per-device deletion ACKs/receipt identifiers, migration version, encryption nonce/tag/ciphertext/key reference (physical representation, not extra ActivityEvent fields); only after purpose/retention/access review. LocalTimeAnchor stays Agent-local; proof metadata if needed in transport reviewed later.
- No raw passwords/tokens/keys, full URLs, PID/path history, full DNS query history, duplicate report history, or Cloud Backup feature. Operator copies subject to restore gate. Evaluate secure_delete, foreign keys, WAL/checkpoint, cleanup/VACUUM and encrypted storage; no absolute physical erasure claim. See AC-030/T076/T083 and 2D.1-01–22.

### Approved design directions M01–M13
Exact approved direction and open-dependency cells; not schema approval.

| ID | Topic | Approved direction and constraints | Still open |
|---|---|---|---|
| M01 | Trạng thái xác thực và Rate Limit tối thiểu | B — trạng thái anti-abuse tối thiểu bền vững qua restart, không lịch sử từng lần đăng nhập. Ứng viên failed_attempts, lock_until, IP rate-limit key (đánh giá keyed digest thay IP thô), request_count/window_state. Cập nhật nguyên tử, khóa 15 phút sau 5 lần sai; không password thô. IP nguồn AuditEntry F4 giữ nguyên. | Q4/Plan: cấu trúc, threshold/window/reset, retention/cleanup, digest; chưa chốt schema. |
| M02 | Child-view qua Agent, Admin riêng | B — Windows binding xác thực, IPC phân quyền, Core trung gian; không mặc định tài khoản/mật khẩu riêng cho trẻ. Backend kiểm tra child scope và quyền thao tác, không tin device_id tự khai hoặc coi credential thiết bị là quyền parent; không lộ credential UI. Admin danh tính riêng theo nhiệm vụ, mặc định không đọc/sửa/xóa dữ liệu trẻ; phân biệt đặc quyền OS/hạ tầng, giữ I-01. | Q4/Plan: identity/session/credential Child-view, IPC, cấp/thu hồi Admin và quyền chi tiết. |
| M03 | Enrollment ràng buộc Parent–Child | B — mã ràng buộc parent xác thực và child sở hữu khi tạo; 8 ký tự, 10 phút, dùng một lần, giao dịch chống dùng đồng thời. Fingerprint tối thiểu; consent actor/target/scope/timestamp cần giữ, notice_version có điều kiện. Không thu CCCD/ảnh giấy tờ/địa chỉ nhà. Mã và consent khác vòng đời; mã hết hạn không mặc nhiên xóa consent. | Q4/Plan: consent retention/withdrawal, biểu diễn chứng cứ, binding/fingerprint. |
| M04 | Trạng thái quota theo thiết bị, chưa chọn thuật toán Q5 | B cấp kiến trúc — trạng thái quota và usage theo Device, không mặc định tính từ ActivityEvent còn tồn tại. Quota riêng, mỗi thiết bị offline chỉ dùng số dư cục bộ hợp lệ, không đếm trùng usage; không cấp lại snapshot do restart/reconnect lỗi/rollback. Không mặc định reservation/lease, giữ ba allocation X. Heartbeat 60 giây không tự bảo đảm cap online tuyệt đối; đối soát không trùng hoặc che thời gian vượt. | Q1/Q2/Q4/Q5: device-seconds vs union intervals, checkpoint/atomicity/concurrency, reset/múi giờ, snapshot validity, offline qua ngày, cộng giờ, xử lý vượt, report và xóa; KHÔNG chọn thuật toán, TTL, khóa/ân hạn hay schema. |
| M05 | Rotation nghiêm ngặt và phục hồi xác thực | B — không dùng lại refresh token đã vô hiệu; mất phản hồi rotation ưu tiên xác thực lại có phép phụ huynh. Server digest/device binding/validity/revocation, quan hệ rotation tối thiểu nếu cần; không token thô; Agent DPAPI, access token RAM. Không tự đổi trẻ hoặc hồi sinh dữ liệu. Access 15 phút; kiểm tra hết hạn/thu hồi trên HTTPS/WSS. | Q4/Plan: refresh TTL, replay/window, metadata token cũ, recovery/re-enrollment protocol/lifecycle; không chọn token format. |
| M06 | Outbox dùng tham chiếu ổn định | B — ưu tiên event_ref kỹ thuật cục bộ bền vững, không sao chép payload, không hash nội dung làm định danh duy nhất cho hai event giống nhau; không dựa mặc định rowid ẩn có thể đổi khi VACUUM. Tái tạo đúng lô retry, không tái sử dụng key với nội dung khác, xóa ref cùng nguồn, crash/ACK nhất quán; ActivityEvent đúng 7 field/9 type, envelope riêng. | Q4/Plan: ref vật lý, ACK toàn lô/từng phần, retry window, immutable batch/deletion race; khóa vật lý bổ sung nếu cần phải đối chiếu giảng viên trước khi chốt; không duyệt cột thứ tám. |
| M07 | Mốc thời gian tin cậy và loại bỏ bảo thủ | B — authenticated Server time anchor + monotonic reference + boot/validity context, uncertainty nếu cần; không lịch sử anchor. Chỉ chuyển dữ liệu chứng minh nằm hoàn toàn sau cutoff; loại trước/tại cutoff hoặc không chứng minh được (reboot, mất anchor, rollback, vắt cutoff). Không mặc định ts-duration_sec là toàn khoảng vì duration loại idle/lock. Server kiểm tra độc lập scope/generation/cutoff/retention/idempotency; monotonic metadata không bảo đảm chống Agent bị xâm phạm. | Q4/Plan: ngữ nghĩa ts, phân đoạn, tolerance, anchor validity/proof, envelope/lifecycle; không thêm ActivityEvent field/type. |
| M08 | Deletion ACK từng thiết bị | B — Deletion Receipt theo scope/generation/cutoff và ACK từng thiết bị liên quan, không chỉ online. ACK sau local commit; hoàn tất khi Server và mọi Agent liên quan xác nhận. Revoke/gỡ/offline không tự coi đã xóa; ACK generation cũ không mặc nhiên xác nhận generation mới. Metadata tối thiểu, không activity history/Cloud Backup. | Q4: tập thiết bị, nhiều yêu cầu xóa, ACK recovery, máy mất liên lạc, lifecycle/retention, nested vs relation. |
| M09 | Cấu trúc lồng nhau có kiểu và allowlist | B cấp contract — typed/allowlisted quota, lịch 7×48, app name/hash/action, domain/subdomain/action, category (6 nhóm, >=200 mục, mặc định 6–11 tuổi), SafeSearch, NT6, consent, audit, deletion ACK. Không arbitrary JSON/trường cấm. Audit chỉ phần thay đổi nếu đủ actor/time/IP/old/new F4; policy hiện hành vẫn giải thích ai đặt luật khi audit hết hạn, không kéo dài toàn bộ audit vì mục đích đó. Giữ integrity/version/scope. | Q4/Q5/Plan: nested types/optionalities, canonical serialization/storage, key/version, nguồn gốc luật, TTL; không chọn JSON column hay bảng. |
| M10 | ChildRequest có cấu trúc | B — extra-time và mistaken-block, trạng thái và phản hồi trẻ xem được; request_kind/status/response cần thiết, safe_subject theo loại báo chặn nhầm, reason_code có cấu trúc, requested_minutes/approved_minutes theo chức năng, client_request_id nếu retry offline. Không mặc định free text/attachments/full URL; phản hồi đủ rõ, không tự cấp giờ/chấp thuận. Không tự mở rộng thu thập subdomain. | Q3/Q4/Q5/Plan: normalized subject, vocabulary, số phút, grant idempotency, offline cache/retry, retention; schema/route chưa chốt. |
| M11 | Tính expiry và countdown từ ts | B — expiry từ ts hợp lệ + 90 ngày đã duyệt II.7; countdown lúc xem, parity hai vai trò; không expires_at thứ tám, upload không gia hạn. Lọc khỏi report/sync khi hết hạn dù cleanup chưa chạy; xóa tự động Server/Agent, offline/startup. earliest_source_expiry có điều kiện nếu cache cần; generation/cutoff giữ nguyên. | Q4/Q5/Plan: ts/clock, cadence cleanup và metadata khác, múi giờ hiển thị; không TTL mới. |
| M12 | API quản lý trẻ, thiết bị tối thiểu | B — parent list/tạo/chỉnh hồ sơ tối thiểu đúng sở hữu; list thiết bị, tạo mã ghép, xem trạng thái, revoke, xóa activity đúng scope. Child-view chỉ view được phép; không thêm quyền Admin. Không generic CRUD ActivityEvent/Credential/AuditEntry/DeletionState. Phân biệt xóa activity, revoke device, xóa hồ sơ; revoke offline không bảo đảm xóa local. Chưa triển khai xóa hẳn hồ sơ trước Q4. | Q2/Q4/Plan: lifecycle hồ sơ/thiết bị, revoke/ACK/offline, quyền chi tiết/endpoint/payload/TTL; không đặt API vật lý. |
| M13 | Encrypted Value và Migration Metadata | B ưu tiên đánh giá — packed encrypted value theo trường, nonce/ciphertext/tag/format-version, key reference nếu cần; chưa chọn encoding/cột. AES-256-GCM nonce không lặp cùng khóa, đánh giá AAD gắn scope/field chống tráo ciphertext. Server key env, Agent DPAPI+ACL độc lập, không hardcode/plaintext fallback. Một nguồn schema/migration version mỗi DB; migration không plaintext, thêm field chưa duyệt, phá ref hay hồi sinh. | Q4/Plan: AAD/encoding/key reference/rotation, migration framework/metadata/schema; ưu tiên đánh giá, không chốt cơ chế. |

The existing 426 classified inventory rows and K/C/M/X dispositions are retained. Semantic candidates remain subject to field-level inventory and applicable gate approval; these directions are not physical-field additions. No retention value inferred from credential validity. C/M conditions preserve functions and evidence. Complete nested/physical inventory remains an implementation gate.

### Final Ratification — II.9.1–II.9.10 (2026-12-07)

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

### Approved decision index
| Decision | Canonical location |
|---|---|
| C01 | Sections 1, 6; conditional provider boundary |
| C02 | Section 6, INF-05; OGK-only log controls |
| C03 | Section 1; decisions.md history |
| C04 | Section 8; retention vs validity |
| C05 | Section 7; least privilege |
| C06 | Section 10; NT6 AC-006/T030 + DNS AC-023/T045 |
| DM01 | Section 3; Server classification |
| DM02 | Section 4; Agent classification |
| DM03 | Sections 2, 4; four X excluded |
| DM04 | Sections 4–5; RAM/credential/IPC/DNS |
| DM05 | Section 5; 19 API groups |
| DM06 | Section 8; report/cache/outbox |
| DM07 | Section 9; 15 candidates |
| DM08 | Sections 2, 10; new-field control |
| M01–M13 | Exact direction table above; references in relevant groups |
| CP01–CP08 | Canonical organization, preserved cells, IDs, consolidation, decision integration, access/lifecycle, authority, QA evidence |

Original decisions: [docs/decisions.md](docs/decisions.md).

### Open gates
See [clarifications.md](specs/001-openguard-kids-mvp/clarifications.md) for original Q1–Q5 rows, unchanged. Q1: safe quota/grace/NT6; Q2: policy offline validity/revoke; Q3: DNS attribution/resolver/fixtures; Q4: other retention/lifecycle, credential, consent, deletion and metadata; Q5: counting/concurrency/reconcile/reset/grants/reporting/timezone. Plan: physical/nested/wire schema, IPC, crypto/migration and evidence. II.4 instructor confirmation pending. M directions do not close these gates.

## 10. Quality Gate and Traceability

### Privacy Quality Gate and existing traceability
FR-030/AC-030/T076/T083 require actual field-by-field review of purpose, location/flow, protection, retention/deletion and access. Inventory/threat model/test required before new fields; reject X by default and unjustified/unapproved C/new fields; M preserves mandatory functions/evidence; K applies at permitted boundary. Review nested fields, models/migrations, config/files, SQLite/WAL/SHM, browser, RAM, IPC, API, network and OGK-controlled logs. Provider scope/egress and operator copies remain per approved decisions; no provider log retention test. Privacy Quality Gate design approved (PQG01–PQG12); actual gate evaluation pending; final II.9 principle/design approved; not runtime PASS.

### Approved Privacy Quality Gate — PQG01–PQG12

PQG01–PQG12 APPROVED BY OWNER — quality gate design only; NOT a PASS of G1/G2/G3, AC-030, T076/T083 or any product test. 2D.1–2D.4 (E excluded), C01–C06, DM01–DM08, M01–M13 directions and CP01–CP08 remain approved separately. II.9 APPROVED BY OWNER — PRINCIPLE AND DESIGN ONLY; Principles II and III ratified by Owner at principle/design level (II.4 conditional); IV–V and whole Constitution not ratified. Q1–Q5 OPEN; no physical schema, wire schema/endpoint, new TTL, DNS provider, pin/key/token mechanism, migration framework or quota algorithm selected. II.4 conditional on instructor confirmation; synthetic consented lab only. No Cloud Backup/Restore; Railway Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit unchanged. No implementation, runtime test, CI/deploy, release or official speckit-analyze authorized or performed in this review.

| ID | Approved topic | Approved direction |
|---|---|---|
| PQG01 | Kiến trúc ba cấp kiểm soát | G1 Design before dependent implementation; G2 Implementation checks actual code/storage/transport; G3 Acceptance on authorized lab and candidate build before release. Gate PASS is scoped, evidence-bound and not an authorization to run CI/deploy/release; separate Owner authorization required. |
| PQG02 | Design Gate và Q1–Q5 | DG01–DG10; map every intended datum to inventory, justify necessity, lifecycle, scope, protection, flow, threat model, NT1–NT6/I-01, existing traceability and resolve applicable open gates. Independent research/design may continue; do not implement unresolved dependent behavior. |
| PQG03 | Implementation Gate | IG01–IG12; bidirectional semantic mapping between actual data and approved inventory, including nested fields, models, migrations, actual SQLite schema, files, HTTP/WSS/IPC, config, browser, secrets, dependencies and egress. Preserve mandatory information and safe derived/merged representation; no physical schema freeze. |
| PQG04 | Kiểm tra tự động và canary | Use proposed pytest suites and local checks; synthetic forbidden-content/title/secret markers; inspect actual allowed processing and forbidden persistence/egress, including SQLite/WAL/SHM, files, payloads, browser and OGK logs. Combine static review and runtime checks; not proof of absolute absence of leakage. |
| PQG05 | Auth, quyền truy cập, mã hóa, TLS, ACL | Verify approved Argon2id, password/lock/rate limit, session/CSRF, enrollment, device rotation/revoke, query-level ownership, Admin minimum rights, AES-256-GCM, DPAPI/ACL, authenticated IPC and actual endpoint TLS 1.2+ pinning before sensitive transmission. Native Windows evidence required for native protections. |
| PQG06 | Retention và Hybrid Deletion | 90 days from ts, derived expiry/countdown, no prolongation on upload. Server and Agent expiry and deletion, cache/outbox invalidation, generation/cutoff, trusted time, independent Server checks, retry and per-device ACK after local commit. No stale resurrection or false completion; operator stale snapshot fixture only. Other TTLs and details Q4 open. |
| PQG07 | Quota theo thiết bị và offline | Independent per-device quota; each offline device uses its valid local remaining balance, without double counting. No budget reset on restart/reconnect/rollback; no default reservation. No algorithm for concurrency/reset/reconcile/grants/deletion chosen; Q1/Q2/Q4/Q5 remain open. |
| PQG08 | Minh bạch, an toàn và Lab | NT1–NT6/I-01, three Agent processes as approved; no hidden monitoring or anti-removal. Status UI loss stops collection/restriction, bounded public recovery, self-stop if visibility cannot be restored. Child parity and requests/explanations; synthetic consented fixtures, no actual emergency calls or real child testing. OS lock blocked until Q1 safety proven. |
| PQG09 | Infrastructure Gate | INF-01–INF-11, instructor confirmation for Railway/DNS, primary volume, keys/edge/CA/egress, GitHub/Actions/registry scope, operator copies/restore fence. INF-05 provider log retention excluded, 2D.4-17 OUT OF SCOPE—not PASS. No Cloud Backup/Restore feature or provider log gate; OGK outputs and F4 audit in scope. |
| PQG10 | Kiểm tra thủ công và bằng chứng | Manual review of purpose, threat model, access semantics, visibility/NT6, provider scope, deletion and lab consent; evidence bound to commit/build, inventory, FR/AC/task/case, environment, scope, expected/actual, sanitized artifacts, status and actual reviewer decision; self-review not independent review. |
| PQG11 | Hard Gate và chặn release | 100% actual applicable data mapped and applicable mandatory checks executed/passed; zero unapproved/X fields, detected privacy violations, failed mandatory tests or unresolved applicable blockers. FAIL/BLOCKED/NOT RUN prevent promotion of affected scope; OUT OF SCOPE only if explicitly approved, never PASS. No score averaging or skipping a required test to obtain release approval. |
| PQG12 | Change Control, TDD và Regression | Propose privacy impact before implementation; inventory/threat model/test and scope approval before adding fields; align Data Model/contracts/spec/tasks/traceability; T076 RED shows violation, T083 GREEN re-runs actual implementation; regression on affected changes, migration/dependency/provider; stop and remediate violations. Local checks first; CI/deploy separately authorized. |

### PQG01/PQG11 — Gate sequence and status semantics

G1 Design → G2 Implementation → G3 Acceptance → separate Owner acceptance/authorization. PASS requires evidence at the actual stage and approved scope, not Owner approval of the gate design. FAIL = observed violation or failed check; BLOCKED = unresolved applicable decision, missing environment or missing prerequisite; NOT RUN = not executed; OUT OF SCOPE = explicitly approved exclusion, not PASS. Do not advance affected implementation/release if any mandatory applicable check is FAIL, BLOCKED or NOT RUN. No aggregate score can compensate for a privacy failure. Scope, applicability and evidence must be explicit; an empty or incomplete check set is not PASS. Current: framework approved; G1 not accepted overall, G2/G3 NOT RUN; Q1–Q5 remain open; II.9 principle/design approved.

### PQG02 — G1 Design Gate

| Control | Topic | PASS criterion | Evidence |
|---|---|---|---|
| DG01 | Inventory Coverage | Map every intended datum and processing location to a documented ID; include technical/nested candidates. | Inventory mapping + reviewed scope |
| DG02 | Data Minimization | K semantics retained; C justified and approved after dependencies; M safe merge/derive; X absent from default MVP; K/C split required/conditional semantics. | DM disposition and justification |
| DG03 | Data Lifecycle | Retention, deletion, cache/receipt and validity defined for the affected feature; no unsupported TTL. | Lifecycle map + Q4/Q5 approval as applicable |
| DG04 | Authorization | Identity, allowed operations, ownership and least privilege defined for each flow. | Role/scope matrix |
| DG05 | Security Design | Approved crypto, credential, TLS/IPC and ACL requirements mapped; applicable details resolved. | Security design and threat controls |
| DG06 | Data Flow | Every recipient and destination scoped; no forbidden third-party egress; instructor conditions resolved for Cloud Lab. | Data-flow map + provider decision |
| DG07 | Threat Model | Abuse/leakage/replay/stale data risks addressed by reviewed mitigations and tests. | Threat model + negative test plan |
| DG08 | Safety & Transparency | I-01/NT1–NT6 and consented synthetic lab preserved; unsafe locking not authorized. | Safety/visibility review |
| DG09 | Traceability | Existing FR/AC/task and case links, expected results and environment specified. | Traceability + test plan |
| DG10 | Open Gates | Applicable Q1–Q5 and Plan decisions resolved; unrelated independent research/design may continue. | Approval records or BLOCKED dependency list |

Examples: window_title/full_url or eighth ActivityEvent field FAIL; any of L01.enrolled_at/L06.allocation_id/L06.allocated_sec/L06.allocation_expires_at in default MVP FAIL; unapproved conditional durable ReportCache BLOCKED before implementation and FAIL if actually deployed without approval. Necessary crypto/technical metadata must be justified and inventoried; no physical representation chosen. K is required semantic information at the permitted location, not every proposed column; C not needed may be omitted with documented reason; M must retain function, scope, evidence and invariants. No need to instantiate all 426 occurrences. Evidence matrix: inventory ID, purpose, location/flow, access, protection, retention/deletion, Owner decision, applicable FR/AC/case/task and gate state. Missing purpose, forbidden collection, unapproved scope or unresolved dependencies block dependent implementation.

### PQG03/PQG04 — G2 Implementation Gate

| Control | Topic | Proposed verification |
|---|---|---|
| IG01 | Source code | Static analysis and manual review of collection, sinks and forbidden APIs/data; negative fixtures. |
| IG02 | SQLAlchemy Models | Extract actual model fields and types, map semantic and technical fields to inventory. |
| IG03 | SQLite Schema | Inspect actual new and migrated databases; compare schema and stored values, including local cache and sidecars. |
| IG04 | Nested data | Validate typed allowlists, unknown properties rejected; no arbitrary nested data. |
| IG05 | HTTP API | Contract and observed request/response tests, scope, unexpected keys and sanitized errors. |
| IG06 | IPC and WebSocket | Message allowlist, authenticated session/device binding, rights, replay/expiry, no secret to UI. |
| IG07 | Credential | Secret scanning, Argon2id/digest, protected storage and rotation/revocation tests; no raw secret persistence. |
| IG08 | Encryption | Sensitive field encryption, tamper/wrong or missing key rejection, nonce non-reuse requirements, no plaintext fallback. |
| IG09 | Logs | Canary checks on OGK-controlled application/error/stdout/stderr/build output; no sensitive raw data; F4 audit unchanged. |
| IG10 | Dependency | Review versions, source/dependencies and telemetry behavior; no unapproved external sinks. |
| IG11 | Browser storage | Verify session/cookie/CSRF, cache/no-store, logout, Web Storage/IndexedDB/service-worker boundaries. |
| IG12 | Provider/Egress | Review actual allowed endpoints/data flows, TLS/pin, DNS forward rules, provider scope and synthetic network checks. |

PASS requires actual implemented fields/flows mapped bidirectionally to approved semantic inventory and approved physical/wire representation; no extra/unapproved fields and no lost mandatory K or M semantics. An unapproved C actually implemented is FAIL; unresolved condition before implementation is BLOCKED. Inventory ID is a document key, not schema. Check fresh and upgraded DB, encryption migrations, failure/recovery, retry/ref stability, deletion and absence of stale resurrection. Q4/Plan must approve exact mechanisms before dependent implementation. Compare real SQLite tables/columns and technical metadata, not merely ORM declarations; inspect Server and Agent storage, including WAL/SHM/temp/config/logs, approved transient locations, API/IPC and nested properties.

Synthetic canaries: OGK_TEST_PRIVATE_CONTENT_001, OGK_TEST_FORBIDDEN_TITLE_002, OGK_TEST_SECRET_TOKEN_003; test only with consented lab fixtures, not real content/credentials. Verify unexpected fields rejected without echo, markers not persisted/transmitted outside approved scope, no forbidden data even through errors, caches and retries. Scan SQLite/WAL/SHM, files, request/response, IPC/WSS, browser and OGK logs as appropriate; distinguish allowed ephemeral handling from forbidden collection/persistence/egress. Static checks, canary search and runtime inspection complement one another, not an absolute proof against every leak. Reuse pytest and existing test paths; no external analytics/inspection service, no new framework selected.

### PQG05–PQG09 — G3 Acceptance Gate (actual lab)

| Coverage | Required verification and PASS behavior |
|---|---|
| Activity schema/minimization | Exactly seven logical/wire fields and nine types; strict field/type/subject/duration validation; reject full URL/path/unknown attributes. PID/path/hash/idle/lock and raw DNS QNAME only approved transient purpose; no activity history from them. No heartbeat history or duplicate report history; actual data and metadata match inventory. |
| Authentication and access | Argon2id salted password hash, minimum 10 characters, 5 failures lock 15 min; approved IP rate limits after Q4/Plan, restart/concurrency. Session 12h HttpOnly/Secure/SameSite=Lax, server logout and CSRF writes. Access 15 min, strict refresh rotation/revoke, loss-response recovery authorized; pairing 8 chars/10 min/single use and correct Parent–Child consent. Two parents/multiple children and devices, query-level IDOR, Child-view correct binding and rights, Admin only task-scoped; no raw secret in UI. |
| TLS/crypto/Windows ACL | Actual HTTPS/WSS endpoint TLS >=1.2, trust chain/hostname/expiry and pin validated before credential or payload; mismatch reject without downgrade. AES-256-GCM sensitive fields, nonce unique per key, no raw Server secret/DB or plaintext fallback; Agent independent DPAPI+ACL. Test tamper/failed decryption, Windows Service identity, Standard User cannot directly access private data or write config/cache, ProgramData DB/WAL/SHM/secret/temp, IPC verified session/binding. Windows 10/11 x64 supported lab as applicable; Linux/mock not native PASS. |
| Retention | 89/90/91-day boundary from ts, delayed upload no extension; expired data excluded from reports/sync and auto-cleanup Server/Agent including offline/startup; countdown for both roles; cache invalidated. Other TTLs Q4; credential validity is not retention. |
| Hybrid deletion | Authenticated Server generation/cutoff in deletion transaction; Agent reconcile before upload, only provable fully post-cutoff events, Server independently validates generation/cutoff/retention/scope/idempotency. Test stale batch, before/at/after cutoff, cross-cutoff, rollback/reboot/lost anchor, cache/outbox deletion, retry/crash, lost ACK after commit, multiple generations, offline/revoked devices. Per-device ACK after commit, no false completion until all relevant devices and Server confirmed. Operator stale synthetic snapshot restore fence with independent current generation/cutoff; no Cloud Backup/Restore implementation or absolute physical erasure claim. Exact protocol/metadata/lifecycle Q4. |
| Per-device quota/offline | Independent device budgets; valid local remaining quota, no repeated allowance on restart/reconnect error/rollback. Last sync/offline disclosure, reconcile without double count or hiding real usage; Q1/Q2/Q4/Q5 must resolve simultaneous use, counting, reset, grants, overrun handling, deletion and report semantics. Do not treat accepted offline overrun as FAIL or select reservation by default. |
| Transparency/safety | NT1 visible Status UI/start notice; I-01 loss stops collection/restriction, bounded public recovery and self-stop if cannot display; close dashboard alone does not stop safe visible service. NT2 no forbidden data; NT3 two structured requests and responses; NT4 reasons and rule actor; NT5 same valid synchronized data/period/timezone and scoped audit, offline last sync/pending separate; NT6 permanent school/emergency exceptions. DNS local filter before forward, no unauthorized fallback; SafeSearch/category/50 safe fixture + separate 20 education requirements remain per F2 and Q3; no actual emergency calls or real child tests. Ordinary uninstall; no stealth/rootkit/anti-removal. |
| Infrastructure | INF-01 compute/INF-02 primary volume/INF-03 env secrets/INF-04 edge TLS/pin/INF-06 operator copies/INF-07 resolver/INF-08 CA/INF-09 GitHub/INF-10 Actions/INF-11 registry; scoped provider flow, persistence, allowed egress, no unapproved telemetry or child data to source/build tools. INF-05 internal Railway logs and retention excluded; inspect only OGK-controlled outputs. II.4 instructor confirmation for Railway PaaS/DNS pending; use Local/LAN/safe fixtures for permitted checks; unverified provider or native behavior remains BLOCKED or NOT RUN. |

Acceptance is against a specific authorized candidate and actual environment. Preserve 112 original 2D cases (111 applicable NOT RUN, 2D.4-17 OUT OF SCOPE), 13 M mappings and all other applicable FR/AC (including pre-existing 2A/2B/2C cases); the coverage groups above are not replacement case IDs. 2D.4-15/-16 and 2B-08 only OGK-controlled data; 2D.4-22 retains AC-023/T045 and AC-006/T030. Native verification and live provider configuration are not assumed. No production deploy.

### PQG10 — Manual review and evidence

Manually review necessity, threat model, actual access semantics, Status UI/Child Dashboard, NT6 safety, provider scope/operator responsibility, pending vs complete deletion and synthetic lab permission. Record actual reviewer, version, environment, method, expected vs observed result and limitations. Developer self-review is not independent review; do not claim independence without evidence.

| Evidence item | Required content |
|---|---|
| Build identity | Commit SHA, candidate/version; link evidence to actual build under review. |
| Inventory identity | PRIVACY.md version/hash; exact approved decisions and affected inventory IDs. |
| Test identity | FR/AC/task/case/control mapping, stage and scope/applicability. |
| Environment | OS/runtime, conditions online/offline, sanitized configuration, native vs mock, limitations. |
| Expected / actual | Concrete expected result, observed result, status and any blockers. |
| Artifacts | Sanitized test report, log or synthetic UI capture, storage/network verification summaries; no real child data, tokens, keys, plaintext DB/dumps or memory dumps in QA artifacts. |
| Approval | Actual reviewer and decision; independent review only when done; affected scope and remaining open gates. |

Evidence retention and storage of sensitive metadata remain Q4; do not set a TTL or upload raw secrets. No fabricated screenshots, test results or PASS; mark missing evidence BLOCKED/NOT RUN. CP-QA PASS—DOC ONLY is not AC-030/runtime PASS.

### PQG11 — Hard Gate

| Measure | Required threshold in applicable verified scope |
|---|---|
| Actual data mapped to approved inventory | 100% |
| Unapproved fields and default MVP X fields | 0 |
| Detected prohibited collection, disclosure, access or lifecycle violations | 0 |
| Applicable mandatory checks executed and passed | 100% |
| Failed mandatory tests and unresolved applicable release blockers | 0 |

FAIL/BLOCKED/NOT RUN prevent promotion of affected scope. Approved OUT OF SCOPE is never PASS or counted as executed; do not silently exclude mandatory requirements. 111/111 applicable 2D cases would not alone establish release readiness: all other applicable acceptance requirements, evidence and separate Owner authorization still required. Scope-specific G1 is possible only after its applicable decisions; overall current design remains conditional. No threshold changes to assignment or guarantee outside tested scope.

### PQG02 — Open decision dependencies

| Gate | Blocked dependent scope |
|---|---|
| Q1 | Safe OS restriction/lock, grace and NT6; no activation without approved proof. |
| Q2 | Policy cache expiry and offline behavior/revoke. |
| Q3 | DNS resolver/attribution/safe fixture and safe subject handling. |
| Q4 | Non-activity retention, consent, credential, metadata, cache, ACK/retry, time proof, crypto lifecycle and restore details. |
| Q5 | Per-device persistence/reset/grants, deletion interaction and report semantics/timezone. |
| Plan | Exact physical/nested/wire schema, IPC, migration and selected mechanisms. |
| Instructor / environment | II.4 PaaS/DNS scope and actual Windows/provider lab evidence. |

All original Q1–Q5 rows unchanged. Independent research/design may continue; no unresolved dependent behavior implementation, release or CI/deploy authorization in this review.

### PQG12 — Change control, TDD and regression

Before new data: propose purpose/location/flow, privacy impact and threat model; justify K/C/M/X, access, protection, retention/deletion, provider scope and affected tests; obtain applicable Owner/other approvals before implementation. Align PRIVACY.md, model, contracts, spec/plan/tasks and traceability; no post hoc legitimization of an unapproved field. T076 `tests/contract/test_privacy_inventory.py` RED must detect actual violation, not harness error. T083 updates implementation/inventory and re-runs GREEN plus affected functional tests; no weakening tests to hide failure. Local checks first; CI separately authorized. Regression for field/schema/migration/API/IPC/collection/dependency/provider and lifecycle changes; block, record and remediate detected violations before promotion. Use existing 44 FR/44 AC/90 tasks; no new requirement/task/case IDs. DG/IG/PQG are document controls only.

Current acceptance: G1 overall CONDITIONAL / BLOCKED for dependent scope; no scope-specific execution claimed. G2/G3, AC-030, T076/T083 and 111 applicable 2D cases NOT RUN; 2D.4-17 OUT OF SCOPE. Only PQG design approval recorded.

### Traceability references
- [Specification](specs/001-openguard-kids-mvp/spec.md): 44 FR, 44 AC.
- [Tasks](specs/001-openguard-kids-mvp/tasks.md): 90 unchecked; AC-030/T076/T083 NOT RUN.
- [Traceability](specs/001-openguard-kids-mvp/traceability.md): 112 original 2D cases (22/30/30/29 applicable + 1 excluded); 13 M mappings NOT RUN.
- 2D.4-17 OUT OF SCOPE — NOT PASS; 2D.4-15/-16, 2B-08 only OGK-controlled data; 2D.4-22 AC-023/T045 + AC-006/T030, safe fixtures only, no real emergency calls.
- [Draft validation](docs/draft-validation.md): CP-QA01–16 document preservation; [Requirements checklist](specs/001-openguard-kids-mvp/checklists/requirements.md): actual acceptance pending.

Current status: [section 1](#1-document-control-and-scope).

## III-3A–3D — Owner approval of III.1–III.13 (2026-12-07)

**Historical approval snapshot:** III.1–III.13 individual approvals preserved; whole III subsequently ratified at III-FINAL-RATIFICATION. All technical dependencies remain open.

III.1–III.13 (Review 3A–3D) APPROVED BY OWNER — principle and design directions only; whole Principle III NOT RATIFIED, pending separate Final Ratification; IV–V and whole Constitution NOT RATIFIED.

III.1–III.3 and III.8–III.13 reuse existing consent/enrollment, Windows binding, revocation, IPC, lifecycle and privacy inventory (including M02/M03/M12 and II.7/II.8). No additional field, provider, TTL, consent proof data, raw identifier or event type approved. Four X exclusions unchanged. Consent withdrawal and device revocation do not imply deletion ACK; Q2/Q4 remain open. Safety Gate is additional to PQG, not a replacement. See Constitution and Decision Log for approved scope.

I–II prior approvals preserved; II.4 conditional on instructor confirmation; Q1–Q5 OPEN; no Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, IPC mechanism, DNS provider, lock implementation or quota algorithm selected. No activation, runtime PASS, implementation, CI/deploy/release or official speckit-analyze authorized. All safety and privacy gates remain applicable; dependent scope BLOCKED until resolved.

## III-FINAL-RATIFICATION — Principle III (2026-12-07)

Historical approval: see [Decision Log](docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## IV-4A–4D — Owner approval of IV.1–IV.16 (2026-12-07)

**Historical approval snapshot:** individual IV approvals preserved; whole IV subsequently ratified by IV-FINAL-RATIFICATION. The QA01 mapping correction, QA02 formatting and QA08 status annotation supersede only the erroneous document details; all original requirements and execution statuses remain.

IV.1–IV.16 (Review 4A–4D) APPROVED BY OWNER — principle and design directions only; whole Principle IV NOT RATIFIED, pending separate Final Ratification; V and whole Constitution NOT RATIFIED.

IV builds on PQG01–PQG12, G1/G2/G3, DG01–DG10, IG01–IG12 and III.13 Safety Gate; no replacement or reduced scope. IV.10 evidence conventions are engineering documents for synthetic lab and code/test receipts only, not new product data fields or TTL. Any additional data processing needs existing II.9 approval. Keep 426 inventory rows, exclusions, F4 audit and OGK log sanitation; see Evidence Ledger.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope; R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, lock/IPC mechanism, DNS provider, quota algorithm, new tool or framework selection. Safety Gate and PQG both mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned review mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole IV, V, Constitution, Specification and Plan not approved as a whole.

## IV-FINAL-RATIFICATION — Principle IV (2026-12-07)

Historical approval: see [Decision Log](docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## V-5A–5D — Owner approval of V.1–V.16 (2026-12-07)

**Historical approval snapshot:** individual clause approvals preserved; whole V subsequently ratified at V-FINAL-RATIFICATION. V.8/V.16 source constraints unchanged. Later V mapping additions are design follow-ups, not execution results.

V.1–V.16 (Review 5A–5D) APPROVED BY OWNER — principle and design directions only; whole Principle V NOT RATIFIED, pending separate Final Ratification; whole Constitution NOT RATIFIED.

V.10–V.16 preserve data ownership, scope, minimization, crypto, retention/deletion, typed contracts and OGK logs; integrate architecture review into PQG/Safety Gate. 426 inventory rows and INF/PQG/DG/IG/M rows unchanged. No additional field/data sink/TTL/provider or schema freeze.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, lint tool or measurement protocol selected. Safety Gate and PQG mandatory; architecture review integrates with existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole V, Constitution, Specification and Plan not approved as a whole.

## V-FINAL-RATIFICATION — Principle V (2026-12-07)

Historical approval: see [Decision Log](docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## FULL-CONSTITUTION-FINAL-RATIFICATION — Whole Constitution (2026-12-07)

Historical approval: see [Decision Log](docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## II-4-INSTRUCTOR-CONFIRMATION (2026-12-07)

II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).

Baseline: `611e3cbab5a91605b725049854978d07037c28a6` (v0.1.25). v0.1.26 records satisfaction of the instructor-confirmation condition only. Railway PaaS/Persistent Volume may replace VPS Lab; external DNS Resolver may receive only permitted minimal DNS queries after local filtering, without attached child/device IDs, credentials or activity history. Existing synthetic consented lab scope, third-party data prohibition outside the approved boundary, encryption, retention and egress restrictions remain. No direct instructor correspondence was supplied; provenance is Owner attestation. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory.


## Q4-A–J — Owner approved design (2026-12-07)
All ten groups approved without amendments. A: Argon2id (argon2-cffi), unique salt, password >=10, 5 failures/15min lock, IP/account rate limit, server session 12h, HttpOnly Secure SameSite=Lax, CSRF, logout revocation, PyOTP TOTP bonus. B: single-use 8-character pairing 10min, consent, UUID device ID, installation identity digest, random opaque tokens stored as digest server-side, access 15min, refresh 30 days from issue/rotation, old token invalidated, DPAPI/ACL, revocation. C: parent/child-view/admin scoped ownership at query layer; admin no default activity access or policy/delete rights; Windows admin distinct. D: HTTPS/WSS TLS1.2+ hostname and certificate pinning, heartbeat60, per-device independent HMAC-SHA256 key, canonical scoped/versioned policy, constant-time verification, reject tampering/rollback. E: cryptography AES-256-GCM unique nonce per key, server env keys, Agent DPAPI+ACL, authorized in-memory decrypt, key versions and safe migration, trusted current/backup TLS pins, no custom PKI/KMS. F: pywin32 Named Pipe with ACL, client identity/session and operation allowlist; status/report/request only, no direct unlock/quota/file/shell, no UI elevation. G: activity/requests/audit/sync metadata <=90 days, report cache no longer than source, consent active management+90 days, deletion receipt 90 days after completion, account/device/current policy lifecycle; token validity distinct from minimal revocation/replay metadata. H: generation plus deleted_through cutoff, server delete then per-device local/cache/outbox deletion ACK, offline pending not complete, preserve verifiable post-cutoff data, quarantine unverifiable data without silently deleting legitimate out-of-scope data, minimal tombstone while stale upload possible, deletion never regrants quota. I: revoke server credentials immediately, offline cache max72h per Q2, stop and remove OGK restrictions upon receipt, I-01 visibility, legitimate admin stop/uninstall, restore OGK changes only, new enrollment/consent after reinstall, uninstall not deletion ACK. J: existing PQG/Safety/AQ and FR/AC/tasks cover auth/session/token/IDOR/CSRF/HMAC/version/TLS/IPC/retention/deletion/revocation/uninstall; NOT RUN. Physical schema, IPC wire format, refresh lost ACK, Railway pin rotation, reboot time and concurrent deletion details pending Plan/implementation. Q4 design complete, acceptance OPEN; Q1–Q5 OPEN, all R/S/QA/A blockers retained, G1 conditional/blocked G2/G3 NOT RUN; no code/CI/deploy or Spec/Plan approval.


Windows Cloud Agent • Browser DNS (Owner approved, 2026-12-21)

While scoped collection is eligible, a live DNS Client 3011 filter on Dnscache may receive shared replies, including unrelated traffic. Only loopback A/AAAA replies matched to a pending proxy decision and a non-elevated browser PID in the managed SID/session qualify. No ETL file, channel change or historical lookup. Pending keyed names are usable for under ten seconds in RAM to handle delayed delivery. The event timestamp must still match the original proxy decision. No PID, query subdomain, URL, title or browser history in reports. Existing domain_query and blocked_domain records count queries by registrable domain, including possible background traffic. Up to three verified registered domains are offered in the open web popup until dismissal or invalidation. No automatic submission or persistence. Retry starts another ten-second check for fresh browser evidence. The three-second IPC freshness check still applies to newly confirmed domains. A temporary quota lookup failure clears the sites and disables actions until confirmed. Submission requires a user action.

### Chính sách chung và riêng · 2026-12-21

Server lưu policy_layer trong SQLite theo parent_id và phạm vi gia đình hoặc child_id. Mỗi phạm vi chỉ giữ phiên bản cấu hình hiện tại. Nội dung chính sách chung hoặc phần khác biệt của trẻ được mã hóa AES-256-GCM bằng khóa lưu chính sách, ràng buộc phiên bản, chủ sở hữu và phạm vi qua AAD. Xóa hồ sơ sẽ xóa thiết lập riêng tương ứng, xóa tài khoản sẽ xóa các thiết lập thuộc tài khoản qua khóa ngoại. Không thay đổi dữ liệu ActivityEvent, lịch sử sử dụng, thời hạn lưu hay phạm vi báo cáo. Agent chỉ nhận chính sách đã tổng hợp và ký cho thiết bị của mình.

### Ghép lại sau thu hồi trên Windows

Khi máy chủ từ chối xác thực và người dùng đồng ý ghép mới, Core lưu định danh thư mục ngẫu nhiên trong kho xác thực mã hóa cục bộ. Thiết bị mới dùng khóa chính sách và kho hoạt động riêng. Core không chuyển hàng đợi hay lịch sử cũ sang hồ sơ mới. Vùng cũ vẫn được bảo vệ và chịu thời hạn lưu hiện hành. Việc dọn vùng đã tách còn cần xác minh.
