# Device Enrollment — integration and CI closure (synthetic Linux lab)

## Quyền đọc của trẻ và thiết bị

**PARTIAL · P4 bàn giao.** Bản gốc [634254c](https://github.com/techeback-ctrl/OpenGuard/commit/634254c27392f8a4285d673b0801dcc40a9aec23), nhánh `codex/ogk-handover-19899db`, 13-12-2026 giờ Việt Nam. Q4-B/C/E, các phần liên quan của 2C-06/30 và 2D.1-05/06/07/08. T010/T021 (FR/AC-009), T011/T022 (041), T013/T024 (037), T015/T026 (039), T016/T027 (040), T054/T062 (003), T072/T079 (005), T074/T081 (028), T076/T083 (030) và T077/T084 (034). Chỉ dùng dữ liệu, khóa và tài khoản tổng hợp, DB tạm, HTTPS và WSS trên loopback. macOS 26.6 arm64 25G72, Python 3.14.5, SQLite 3.54.1, pytest 9.2.0, cryptography 51.0.1, Uvicorn 0.56.0.

### Lỗi và phạm vi sửa

[Kiểm tra đồng bộ](#xác-minh-đồng-ý-khi-kết-nối-lại) đã từ chối lô khi hồ sơ đổi chủ. Tuy vậy, cùng thiết bị vẫn có thể xin mã web mới và đọc báo cáo. Khi bản ghi đồng ý mất hoặc sai dữ liệu xác thực AES-GCM, mã chờ vẫn đổi được thành phiên và phiên cũ vẫn đọc được dữ liệu. Một trình duyệt mất quyền còn có thể gửi yêu cầu nhắm đến thiết bị khác cùng hồ sơ đang có quyền.

- [Cấp mã và đổi mã](../../../server/child_web.py) kiểm tra lại [biên nhận gốc](../../../server/enrollment.py) trong từng giao dịch. Khi từ chối đổi mã, không cấp cookie phiên và không thay thế phiên cũ. Không thay đổi hạn mã 120 giây hoặc phiên 12 giờ.
- [Phiên web](../../../server/child_web_state.py) gắn với thiết bị đã cấp phiên, trẻ và phụ huynh. Kiểm tra liên kết và biên nhận trước khi đọc. Khi gửi yêu cầu, xác minh riêng cả máy cấp phiên và máy đích. Cho phép phiên còn đúng liên kết danh tính đăng xuất theo CSRF dù mất biên nhận.
- [Báo cáo tổng hợp](../../../server/reports.py), [báo cáo chi tiết](../../../server/report_details.py), [lịch sử](../../../server/audit.py) và [yêu cầu](../../../server/requests.py) dùng cùng [kiểm tra thiết bị](../../../server/events.py) với đồng bộ khi nhận token thiết bị. Trả 401 cho token mất quyền, 403 cho phiên trẻ bị từ chối. Thiếu bộ xác minh cũng bị từ chối. Giữ nguyên quyền phụ huynh và luồng ACK xóa, không thêm trường, log hay dữ liệu lưu.

### Lượt chạy

Dùng `python -B -m pytest -p no:cacheprovider -q` với `--tb=short --show-capture=no`. [Tệp kiểm thử mới](../../../tests/integration/test_child_consent.py) kiểm tra bảy đường đọc web của trẻ và năm API đọc từ thiết bị. Một phép đối chứng ghi nhận giải mã báo cáo, yêu cầu và nhật ký khi đúng quyền, sau đó kiểm tra cả ba không hề giải mã dữ liệu nghiệp vụ khi biên nhận hỏng.

| Lượt | Kết quả |
|---|---|
| RED · 20 ca ban đầu | 18 lỗi, 2 đạt trong 7,95 giây. Nhận HTTP 200 hoặc chuyển hướng 303 ở các ca đáng lẽ từ chối. Đổi chủ sau khi đã cấp mã và đăng xuất khi mất biên nhận là hai đối chứng đạt sẵn. |
| GREEN · cùng nhóm | 20/20 đạt trong 7,71 giây. |
| Nhóm tích hợp bên dưới | 137 đạt và một lỗi fixture do thiếu policy_id trong phép đối chứng giải mã. Lấy ID đúng từ phiên bản đã lưu trong SQLite. Chạy lại riêng đạt 1/1, cả nhóm đạt 138/138 trong 65,61 giây. |
| Đóng gói Python | `tests/lab/check_installed_wheel.py` kiểm tra đủ 177 tệp và cài ngoại tuyến trong môi trường riêng. SHA-256 wheel `014403ffb33d13cce6843d4821a83564792335f98a55b3d14ab7c862737764b3`. |
| Hồi quy toàn bộ · thêm `-ra` | 1.021 đạt trong 165,72 giây, 0 lỗi. Bỏ qua 26 ca Windows và hai ca cần trình duyệt Linux cô lập. Kiểm tra riêng liên kết task và Spec Kit đạt 5/5. |

```bash
python -B -m pytest -p no:cacheprovider -q tests/integration/test_{child_consent,child_web_session,child_web_browser,consent_reconnect,report_ui,report_browser,requests,requests_browser,requests_auth_browser,request_activity,audit,audit_browser,offline_sync,deletion,server_runtime,product_journey}.py tests/contract/test_delivery_trace.py --tb=short --show-capture=no
```

Tám tệp Python thay đổi, tối đa 171 dòng/tệp và 25 dòng/hàm. SHA-256 của danh sách SHA-256 xếp theo đường dẫn bằng `LC_ALL=C` là `d5015c48f254a23f12a672fddff5eed60abc4486cbb0d03fdfa7532a00a38d5f`. Việc đổi chủ trong bài thử là thay đổi dữ liệu tổng hợp để kiểm tra quyền, không cung cấp chức năng chuyển chủ. Chưa nghiệm thu toàn bộ kênh điều khiển, vòng đời thu hồi và cấp lại, Windows Client hoặc review độc lập. Không chạy CI hay triển khai.

## Thời hạn sau khi đổi token

**PARTIAL · P1 và P4 bàn giao · T015/T026 · FR-039/AC-039.** Theo [Q4-B](../../../specs/001-openguard-kids-mvp/clarifications.md#q4-aj--owner-approved-design-2026-12-07), 2C-09/10/18, 2D.1-08 và phần liên quan 2D.3-16/21. Đầu vào [98bbafc](https://github.com/techeback-ctrl/OpenGuard/commit/98bbafc534bbd2c839360b4f951e43877929a3ca), nhánh `codex/ogk-handover-19899db`. Ngày 12-12-2026 UTC, macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. Dữ liệu và khóa tổng hợp, đồng hồ điều khiển trong tiến trình thử, Uvicorn HTTPS/WSS trên loopback.

[Server](../../../server/device_auth.py) trước đây chỉ đổi digest. Token mới vẫn hết hạn theo ngày [ghép thiết bị](../../../server/enrollment.py), khiến cả access token vừa cấp cũng có thể ngừng hoạt động sớm. Nay cùng một giao dịch xác thực thông tin cũ, kiểm tra đồng ý, thay digest và đặt hạn mới 30 ngày, hủy access cũ và tạo access mới 15 phút. Chỉ trả cặp mới sau commit. Dùng chung hằng số với lần cấp đầu. Không gia hạn khi chỉ đọc, khi gửi token cũ, sai thiết bị, thiếu đồng ý, đã thu hồi hoặc đã hết hạn. Không hồi sinh thông tin xác thực hết hạn trước bản sửa.

[Chín ca với đồng hồ giả lập và một ca qua mạng cục bộ](../../../tests/integration/test_refresh_deadline.py) kiểm tra trước hạn một microgiây, đúng hạn, mở lại DB, đổi tiếp sau mốc hết hạn ban đầu và bốn lượt cạnh tranh chỉ một thành công. Khi ép lỗi chèn access, cả hai hạn vẫn giữ nguyên, token cũ vẫn dùng được để thử lại. Ca HTTPS ghép bằng đồng hồ lùi 29 ngày rồi đổi qua giao thức có pin với giờ Server thật. Cả hai hạn bắt nguồn từ cùng một thời điểm trong khoảng gửi và nhận. WSS từ chối access cũ, chấp nhận access mới.

Dùng `python -B -m pytest -p no:cacheprovider -q` và `--tb=short --show-capture=no`. Dòng có cùng phạm vi không cộng dồn.

| Lượt | Kết quả |
|---|---|
| RED · chín ca SQLite | 4 lỗi, 5 đạt trong 0,64 giây. Hạn cũ không đổi sau các lần xoay thành công. |
| GREEN · cùng ca | 9 đạt trong 0,99 giây. |
| Nhóm bên dưới, gồm ca HTTPS bổ sung | 109 đạt, một lỗi sau 47,36 giây. `test_refresh_rotation_and_wss_revocation` chờ bắt tay WSS 5 giây khi kiểm tra từ chối sau thu hồi và hết thời gian. Chạy lại riêng đạt 1/1 trong 0,70 giây. Chạy lại cả nhóm đạt 110/110 trong 40,58 giây. Không đổi timeout hay mã nguồn giữa các lượt. Thử riêng thêm 5 lần trong các tiến trình pytest khác nhau, cả 5 đạt trong 0,60–0,93 giây mỗi lần. Chưa xác định nguyên nhân lần hết thời gian. |
| Hồi quy toàn bộ · thêm `-ra` | 863 đạt và 28 bỏ qua trong 223,97 giây. Hai ca DNS trình duyệt cần Linux cô lập, 26 ca cần Windows. Kiểm tra riêng chỉ mục `tests/contract/test_delivery_trace.py` đạt 3/3. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/contract/test_device_auth.py tests/integration/test_{refresh_deadline,agent_credentials,consent_reconnect,enrollment,heartbeat,commands,pin_rotation,server_runtime}.py tests/contract/test_delivery_trace.py --tb=short --show-capture=no
```

SHA-256 của danh sách SHA-256 và đường dẫn ba tệp Python thay đổi, sắp theo đường dẫn với `LC_ALL=C`, là `791d8a9ea5914fd6f6ad994a4545bb16301a94309e883bfd80b6b118334cd066`. Không đổi schema, wire hay thời hạn đã duyệt. Chưa nghiệm thu DPAPI, khôi phục khi mất phản hồi đổi token, thu hồi và ghép lại trên Windows Client, LAN hoặc đánh giá độc lập. Không chạy CI hoặc triển khai.

## Xác minh đồng ý khi kết nối lại

**PARTIAL · P1 và P4 bàn giao.** Đầu vào [c4f57d8](https://github.com/techeback-ctrl/OpenGuard/commit/c4f57d82b73408d7471516a03b9090e0d345408a), nhánh `codex/ogk-handover-19899db`, ngày 12-12-2026 UTC. Q2 và Q4-B/C/E, các phần liên quan của T010/T021 (FR/AC-009), T015/T026 (039), T016/T027 (040), T054/T062 (003), T057/T065 (012) và T076/T083 (030). Đối chiếu các [trường Server](../../../PRIVACY.md#server-sqlite-columns-in-the-lab), các trường hợp 2D.1-05/06/08 và 2C-10 trong phạm vi xác thực.

### Hành vi quan sát được

- [Kiểm thử kết nối lại](../../../tests/integration/test_consent_reconnect.py) dùng SQLite thật, TLS loopback có CA tạm và kiểm tra pin. Mở cùng DB với khóa mã hóa đồng ý khác. Agent dừng sau GET `/events/state` và giữ một sự kiện trong hàng đợi. POST trực tiếp và làm mới thông tin xác thực đều bị từ chối. Trả lại khóa đúng và gọi trực tiếp API làm mới với token cũ thành công. Nếu Core đã nhận 401 cả ở bước làm mới, trình quản lý phiên chuyển sang `reauthorize`. Phép thử không chứng minh Agent tự khôi phục trong cùng tiến trình. Hàng đợi về 0 sau ACK, Server có đúng một hoạt động, một biên nhận lô và một biên nhận sự kiện.
- Đổi chủ hồ sơ sau khi GET thành công nhưng trước POST. Server trả 401, cả ba bảng trên vẫn trống. Với lô đã nhận trước đó, việc gửi lại khi biên nhận đồng ý không còn hợp lệ bị từ chối trước khi trả ACK cũ. Không giải mã biên nhận cho token lạ, thiết bị bị thu hồi hoặc yêu cầu làm mới sai thiết bị. Các lỗi trả nội dung chung.
- [Xác minh trong giao dịch](../../../server/enrollment.py) yêu cầu đúng một liên kết thiết bị, đúng hồ sơ, vai trò và chủ sở hữu hiện tại, đã tiêu thụ mã, không còn đồng ý chờ. AES-GCM dùng digest mã ghép nối làm dữ liệu xác thực bổ sung. Đối chiếu đúng bốn trường, hiệu lực mã 10 phút tại thời điểm ghép và thời điểm ghép không nằm trong tương lai. Mã đã hết hạn không hủy sự đồng ý đã ghi. Không có bộ xác minh thì [đồng bộ](../../../server/events.py) và [làm mới](../../../server/device_auth.py) từ chối.
- [Kiểm thử yêu cầu](../../../tests/integration/test_request_activity.py) từ Agent và phiên web của trẻ. Khi mất liên kết, không tạo yêu cầu hoặc sự kiện mới. Nếu yêu cầu đã chờ, duyệt thêm giờ trả 409, trạng thái vẫn chờ, không tạo lệnh, không ghi sự kiện cấp giờ. Kiểm tra cùng giao dịch trước khi cấp giờ hoặc đổi luật, không thay đổi cách xử lý xóa và ACK xóa.

### Nhật ký cục bộ

macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0, cryptography 51.0.1 và Uvicorn 0.56.0. Chỉ dùng tài khoản, sự kiện, khóa và hồ sơ tổng hợp. Chạy `python -B -m pytest -p no:cacheprovider -q` với `--tb=short --show-capture=no`. Phạm vi giữa các lượt có giao nhau.

| Lượt | Kết quả |
|---|---|
| RED · `tests/integration/test_consent_reconnect.py` và `test_request_activity.py::test_request_uploads_require_current_consent` | 19 lỗi, 1 đạt trong 8,47 giây. Server nhận sai lô với khóa sai hoặc khi đổi chủ. Ca mã đã hết hạn sau ghép hợp lệ vẫn hoạt động. |
| GREEN · cùng nhóm | 20 đạt trong 8,97 giây. Nhóm tích hợp ở dưới đạt 135 bài trong 51,37 giây trước khi thêm ca duyệt muộn. |
| RED · `test_request_activity.py::test_pending_grant_rechecks_consent_before_new_activity` | HTTP 200 thay vì 409. Lần đầu 2,28 giây. Sửa tên bảng trong xác nhận cuối và chạy lại vẫn lỗi cùng hành vi trong 0,80 giây. |
| GREEN · nhóm tích hợp sau sửa | 136 đạt trong 51,40 giây. Hai fixture kiểm thử dọn dữ liệu dùng thời điểm ghép trước mốc tải giả lập. Kiểm thử hợp đồng v3 khai báo trực tiếp phạm vi thiết bị thử do schema này chưa có bảng liên kết. |
| Hồi quy toàn bộ · thêm `-ra` | 853 đạt, 28 bỏ qua trong 187,00 giây. Có 26 ca cần Windows và hai ca DNS trình duyệt trên Linux cô lập. Chạy lại `tests/contract/test_delivery_trace.py` sau cập nhật chỉ mục, 3/3 đạt. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/contract/test_device_auth.py tests/contract/test_delivery_trace.py tests/integration/test_{consent_reconnect,request_activity,enrollment,offline_sync,agent_credentials,retention_lifecycle,report_ui,deletion,deletion_receipt_lifecycle,requests,server_runtime}.py --tb=short --show-capture=no
```

SHA-256 của danh sách SHA-256 và đường dẫn 14 tệp Python thay đổi, sắp theo đường dẫn với `LC_ALL=C`, là `642b7aaa8e60190b7520f12f783697f9859604f3a8cabb2f9d59b44410c19aae`. Không ghi token, nội dung hoạt động, DB hoặc khóa vào hồ sơ.

**Giới hạn.** Đây là kiểm tra tại các giao dịch nêu trên. Biên nhận cũ liên kết với `device_id` qua bảng, chưa có ràng buộc mật mã trực tiếp chống tráo hai liên kết hợp lệ của cùng một hồ sơ. Chưa chứng minh mọi hoạt động bắt đầu sau ghép, vòng đời thu hồi và lưu đồng ý, tất cả tuyến đọc, đối chiếu cả bảy khóa khi khởi động, liên máy, Windows Client hay đánh giá độc lập. Không thay schema, TTL, định dạng truyền hoặc gói Agent. Không chạy CI, triển khai hoặc đóng gate.

## Historical Linux evidence

Date: 2026-12-10 UTC+7. Branch: `001-openguard-kids-mvp`.
Baseline: [c472c06](https://github.com/techeback-ctrl/OpenGuard/commit/c472c06540a3c1bbe07fd10f7d81b0c77aca00f8).
Related existing tasks T010/T015/T021/T026; FR-009/AC-009 and FR-039/AC-039; case mappings 2D.1-05/06/08, 2D.3-14/15/16/21, 2C-09/10/18 where exercised. This is scoped server/lab evidence, not full product/native AC closure.

## Actual hosted evidence

| Commit | GitHub Actions run | Outcome |
|---|---|---|
| c472c06 | [48492534716](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48492534716) | 161 passed in 6.11 s; prior regression only |
| 10f9ff8 | [48499463430](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499463430) | 175 passed in 10.61 s; real enrollment integration |
| 676c9be | [48499734976](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499734976) | 175 passed in 14.28 s; static crypto lock |
| 8025a33 | [48499770664](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499770664) | RED: 3 failed, 175 passed; malformed Unicode CSRF, corrupted consent and changed consent actor |
| 8768a96 | [48499832936](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48499832936) | GREEN: 178 passed in 15.82 s; job 148991089932 success |
 
Runner Ubuntu 24.04, CPython 3.13.18, SQLite real database, disposable localhost CA, Uvicorn HTTPS/WSS, synthetic parent session seeded in DB. Command: `python -m pytest -q`, executed as unprivileged runner user inside a network namespace with only loopback enabled. No production listener, real child data, OS restriction, deployment or main change. Test code: [tests/integration/test_enrollment.py](../../../tests/integration/test_enrollment.py).

Verified: issue/enroll through HTTPS, one-time code/expiry and replay, ownership/role/session/CSRF denial, AES-GCM consent and tamper rejection, transaction rollback/concurrency, digest persistence, refresh rotation and exact expiry, device mismatch/revocation, WSS token authorization and refusal. WSS still sends a one-shot policy-version message; client certificate pinning on the same authenticated WSS connection is not yet verified in this increment. RED output contained disposable synthetic token values via pytest assertion introspection; subsequent commit cec342f changes that assertion to a fixed failure message. No real credentials were used. Do not reproduce token values from the log.

## Crypto dependencies

[Linux CP313 candidate lock](requirements-linux-cp313.lock) records the three exact wheel hashes obtained in run 48499463430; that run compared wheel digests to PyPI metadata, queried OSV (no matches returned), and installed with require-hashes. Static lock install and pip check succeeded in run 48499832936. Independent publisher attestation review, other platform locks and release acceptance remain open. No dependency risk is self-approved.

## Boundary / next gate

Server integration and regression PASS for the covered synthetic lab cases. Do not tick all T010/T015/T021/T026 or AC-009/AC-039 based only on this receipt: actual parent login/CSRF issuance, device enrollment UI/DPAPI, approved Windows client lab, refresh-loss recovery, production rate limiting and consent lifecycle/audit acceptance remain open. No independent reviewer approval. Preserve T001/T002 and affected privacy/safety/architecture blockers. Next increment: WSS same-connection CA/hostname/TLS/pin verification before any credential, then authenticated heartbeat and policy synchronization with scoped integrity/version checks. No real device enforcement.
