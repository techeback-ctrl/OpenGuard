# Tasks: OpenGuard Kids MVP

> T061/T069 · 21/12/2026. [Kiểm thử nguồn thiết lập và khôi phục theo từng trường](../../docs/evidence/family-policy.md#field-inheritance). Giữ nguyên các điều kiện nghiệm thu.

> T061/T069, T073/T080 · 21/12/2026. [Xu hướng theo ngày, thống kê gia đình và báo cáo riêng của trẻ](../../docs/evidence/parent-dashboard-integration/README.md#family-trends). Kiểm thử cục bộ với dữ liệu tổng hợp. Giữ nguyên trạng thái nghiệm thu.

> T054/T062, T061/T069 · 21/12/2026. [Điều hướng bốn mục và truy cập yêu cầu từ Tổng quan hoặc chuông](../../docs/evidence/parent-dashboard-integration/README.md#parent-navigation). Giữ trạng thái nghiệm thu.

> T010/T021, T011/T022, T013/T024, T061/T069 · 21/12/2026. [Hồ sơ trẻ và quản lý thiết bị theo trẻ](../../docs/evidence/parent-dashboard-integration/README.md#child-profile-list). Đã kiểm thử trên web cục bộ. Giữ nguyên trạng thái các task và điều kiện nghiệm thu.

**21/12/2026 · T054/T062 · FR-003/AC-003.** [Duyệt ứng dụng trực tiếp từ yêu cầu của trẻ](../../docs/evidence/app-appeal-direct.md). Giữ nguyên trạng thái nghiệm thu.

> T010/T021, T014/T025, T086 · 21/12/2026. [Tên miền chính cho bộ cài và Dashboard](../../docs/evidence/README.md#cloud-primary-domain). Đã thử hai địa chỉ bằng HTTPS/WSS cục bộ. Chưa nghiệm thu bộ cài Windows mới.

> T010/T021, T061/T069, T073/T080, T076/T083 · 21/12/2026. [Đặt tên máy trước khi cấp mã, hiển thị đúng máy và lưu nhãn mã hóa](../../docs/evidence/README.md#named-devices). Phạm vi Server và web. Giữ nguyên các điều kiện nghiệm thu Windows và đánh giá độc lập.

> T055/T063, T061/T069 · 21/12/2026. [Ước tính thời gian còn lại trên Dashboard và đối chiếu với Agent](../../docs/evidence/README.md#dashboard-countdown). Giữ nguyên nhịp heartbeat và điều kiện nghiệm thu.

> T071/T078, T073/T080, T086 · 21/12/2026. [Nối nguồn hoạt động Windows với báo cáo](../../docs/evidence/windows-report-events.md). Đã kiểm thử dữ liệu lab. Giữ trạng thái nghiệm thu, phụ thuộc và yêu cầu đánh giá độc lập.

> T031/T037, T033/T039, T034/T040, T035/T041 và T086 · 21/12/2026. [Đồng hồ Windows, khóa máy và kiểm tra thời gian](../../docs/evidence/windows-stable-quota.md). Giữ các điều kiện nghiệm thu hiện hành.

> T044/T049, T045/T050, T054/T062 và T086 · 21/12/2026. [Ngoại lệ hạn mức ứng dụng Windows và DNS GitHub](../../docs/evidence/windows-quota-exceptions.md). Giữ trạng thái nghiệm thu và phụ thuộc hiện có.

> **Phạm vi nghiệm thu 16/12/2026** · [OpenGuard Kids trên Railway](../../docs/final/README.md) · Một máy Windows 11 x64 của trẻ, phụ huynh dùng trình duyệt qua mạng khác, Server trên Railway. Local/LAN phục vụ hồi quy. Chưa triển khai Cloud và chưa đạt C01–C14. [Bảng đo C01–C14](../../docs/final/windows11-cloud.csv). T086–087 OPEN. Các dòng theo commit bên dưới là lịch sử.

## Cloud Architecture Integration & Railway Readiness — 16/12/2026

- T009/T020, T014/T025, T055/T063, T060/T068, T086–087. [Cloud Lab](../../ops/railway/README.md) có cấu hình Server riêng, kiểm tra proxy, volume, khóa, Core v2 DNS:443 và TLS pin. Giữ Core v1 LAN. Chưa deploy.
- RED 3 ca cấu hình trước khi sửa. GREEN cục bộ [3 ca cấu hình](../../tests/unit/test_cloud_readiness.py) và [3 ca tích hợp](../../tests/integration/test_cloud_edge.py). TLS/WSS thật trên loopback, proxy và mount mô phỏng, xác thực, ghép nối, heartbeat, HMAC, LOCK/UNLOCK/ADD15 và ACK giả lập.
- Đối chiếu CI đúng SHA bản push. C01–C14 còn NOT RUN trên Railway và Windows 11. Chưa xác nhận Docker build, CIDR ingress, chuyển pin khi gia hạn, dữ liệu sau redeploy hoặc độ trễ qua hai mạng.

## Lịch sử T086–T087 — Windows Client & Product Acceptance, 16-12-2026

Ứng viên `507afd3` đạt CI Lab 4/4. [Foundation](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49693352257) 2.024 PASS, 41 SKIP. [Windows Native](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49693352166) 7/7, Runtime 25/25, DNS 100 vòng. [SCM](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49693352190) 16/16 và quota 10/10. [Packaging và LAN cô lập](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49693352209) 3/3 job.

[Biên bản kiểm tra gói](../../docs/release/client-507afd3.md) và [bảng Client](../../docs/release/client-results-507afd3.csv). Đã kiểm tra 13/13 tệp. Bảng 28 mục của bản LAN đã được thay thế cho đợt Cloud. T086–T087 OPEN, chưa phát hành.

## T055/T063, T071–T085, T086 — Windows Recovery & Runtime Acceptance, 16-12-2026

- [Windows Native #122](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49551477501/job/152566646746) tại `e43bb59` đạt 6/7 nhóm. Bước gộp 5 lượt WSS và 10 lượt Activity Report lỗi. Chưa xác định lượt lỗi từ log cũ.
- RED cục bộ tái hiện mất `blocked_app` khi quyết định chặn và ghi sự kiện nằm ở hai giây khác nhau. Các tình huống dừng, xóa, mở khóa và tắt thu thập cũng làm lộ lỗi ghi sau khi điều kiện thay đổi.
- GREEN cục bộ 8/8 trong [test_owned_app_activity.py](../../tests/unit/test_owned_app_activity.py). Kiểm tra lại quyết định với policy đã ký, phiên, thế hệ xóa và quyền thu thập trước khi ghi. Giữ nguyên thời hạn cấp quota. Kiểm thử [WSS restart](../../tests/integration/test_product_lan.py) qua 5/5 tiến trình Linux độc lập, kiểm tra ACK sau LOCK, mở lại kho và UNLOCK trong giới hạn cũ.
- Đối chiếu CI theo SHA của lần push này trước khi đóng nghiệm thu Lab. Yêu cầu 5 WSS + 10 Activity Report + 10 Stopwatch, DNS 100 vòng, SCM quota 10 lượt, Windows Native 7/7 và đủ 4 workflow gồm Full Regression. Windows Client, LAN hai máy và đánh giá độc lập vẫn mở.

## Trạng thái nghiệm thu và thứ tự hoàn thành — 15-12-2026

Mốc đã đối chiếu: [5ac3fd3](https://github.com/techeback-ctrl/OpenGuard/commit/5ac3fd3fa6ab89ebec5d44871ca8d6b706f5b5c4). Foundation Regression, Windows Native Foundation (7/7 nhóm) và Lab Release Candidate PASS; [SCM Lifecycle](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49482493119) FAIL tại quota probe Stage 34, sau đó cleanup gặp WinError 5. Không chuyển các kết quả này thành PASS của Windows Client.

| Task hiện có | Trạng thái triển khai / bằng chứng | Điều kiện còn mở |
|---|---|---|
| T001–T004 | PARTIAL; hồ sơ Spec Kit, nền tảng và Lab đã có | Đối chiếu công cụ, phụ thuộc, threat model và nghiệm thu cuối |
| T005–T006 | DONE theo checklist hiện hành | Giữ hồi quy schema, TLS và an toàn Lab |
| T007–T029 | PARTIAL; enrollment, TLS, UI/SCM và kho bảo vệ có bằng chứng Lab | SCM readiness, cleanup, Windows Client, kiểm tra liên máy và quyền |
| T030–T042 | PARTIAL; quota, clock, lịch, warning và runtime có mã/test Lab | SCM quota 10 lượt, native timing và tác động thực |
| T043–T053 | PARTIAL; quyết định chặn app hợp tác, DNS proxy UDP/TCP và catalog Lab | Kiểm soát app/mạng trên Windows Client trong phạm vi đồng ý; NT6, rollback, đo Direct IP/IPv6/DoH/DoT và SafeSearch |
| T054–T070 | PARTIAL; heartbeat, policy, WSS command, durable ACK, request và offline có mã/test | Tác động thực, thời gian truyền, reconnect, ownership và LAN |
| T071–T085 | PARTIAL; ActivityEvent, báo cáo, retention, deletion và audit có mã/test | End-to-end thực, privacy, các gate độc lập và demo |
| T086–T087 | OPEN; Release Candidate ứng viên có CI Lab | Full Regression All Green, Windows 11 x64 Cloud, Spec Kit, báo cáo/video và nghiệm thu cuối |
| T088–T090 | DEFERRED | SHOULD/BONUS chỉ sau mọi MUST |

### Giai đoạn 1 — Final SCM Quota Readiness & Secure Cleanup Closure (HISTORICAL CANDIDATE)

Không tạo task ID mới. Ánh xạ T009/T020, T016/T027, T031/T037, T033/T039, T035/T041, T055/T063, T059/T067, T060/T068, T086.

- Đã commit bản sửa ứng viên: [4bc77cc](https://github.com/techeback-ctrl/OpenGuard/commit/4bc77ccec82ab4a323b9d76af3502b1a5e6cdf3f) xác thực policy/clock trước các worker Lab; [e9eaf51](https://github.com/techeback-ctrl/OpenGuard/commit/e9eaf5197254b55186bec306613bd80f91059cfb) receipt và cleanup dưới SYSTEM; [3d5ed46](https://github.com/techeback-ctrl/OpenGuard/commit/3d5ed467c5a923356a1daf672bc602be64bf8230) stop-during-factory; [503eb15](https://github.com/techeback-ctrl/OpenGuard/commit/503eb1561d20e8005717ad9942be56e63eea1ab2) bảo toàn lỗi gốc.
- Đã bổ sung [native negative control](../../tests/integration/test_scm_quota.py), [regression unit](../../tests/unit/test_scm_quota_readiness.py) và [SCM workflow](../../.github/workflows/windows-scm-lab.yml) với 10 lần độc lập; chưa xác nhận GREEN ở mốc tài liệu này.
- Chưa đóng: nguyên nhân gốc Stage 34 chưa được xác minh thực nghiệm trên candidate; kiểm tra RED/GREEN, lỗi khởi tạo thật, 10/10 SCM, DNS socket 100/100, Runtime Acceptance 25/25, SCM DNS/product và tất cả workflow thành công trên cùng SHA. Không giảm điều kiện ACL/DPAPI hoặc consent/NT6.

### Final SCM Regression & Command Receipt Closure — 15-12-2026 (CI LAB PASS; history below)

Bằng chứng tại [c1f1eb6](https://github.com/techeback-ctrl/OpenGuard/commit/c1f1eb64ed696b38c7b7dc4856ad962ef7b72052): [Foundation](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49496291582) 1982 passed, 1 failed, 38 skipped; [Native](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49496291602) 5/7 nhóm PASS; [SCM](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49496291585) RED 2/2 đúng lỗi, GREEN 15/16; [Release Candidate](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49496291577) PASS 3/3 job. DNS socket 100/100 và Runtime Acceptance 25/25 đã đạt tại mốc này, cần chạy lại trên SHA cuối. SCM quota 0/10 vì bước GREEN lỗi, chưa xác nhận Stage 34.

- [53dd555](https://github.com/techeback-ctrl/OpenGuard/commit/53dd55548d1119ce72aa208734f849fb3f7575d7): test cleanup tạo receipt tại đúng thư mục fixture và xác minh tệp ngoài phạm vi không bị xóa.
- [ed3bc6b](https://github.com/techeback-ctrl/OpenGuard/commit/ed3bc6b4f08503921d157a8443c006613cbbb557): test stale-close đợi WSS resume thật trước khi phát LOCK, vẫn kiểm tra receipt Server trong 5 giây và từ chối close khi unlock/stop/hidden. Log timeout chỉ ghi trạng thái và cờ offered. Lỗi trước đó xảy ra khi chờ receipt LOCK đầu tiên, trước khi kích hoạt hidden; chưa có bằng chứng xác định nguyên nhân gốc của timeout ngoài khả năng race khởi tạo. Không thay đổi cơ chế xác thực hoặc kéo dài thời hạn ACK.
- [d8d12ad](https://github.com/techeback-ctrl/OpenGuard/commit/d8d12ad26216dbe12d70b9bba21feab47b4b0f1e): giữ matrix 7 nhóm, bổ sung 5 lượt độc lập (3 tình huống mỗi lượt) cho receipt/stale-close; giữ nguyên các gate 100 DNS, 25 Runtime và 10 SCM.
- Chờ bằng chứng trên commit mới: GREEN 16/16, negative control khởi tạo LocalSystem, SCM quota 10/10, receipt/stale-close 5/5, DNS 100/100, Runtime 25/25, SCM DNS/product, Full Regression và CI 4/4. Không đóng task/AC hoặc chuyển sang Giai đoạn 2 nếu gate chưa đạt.

### Giai đoạn 1 — CI Lab closure đã xác minh

Commit [6cd186c](https://github.com/techeback-ctrl/OpenGuard/commit/6cd186c4293f4f5c4bee6d4b83e35624e22c6171), ngày 15-12-2026: [Foundation](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49506020088) 1983 PASS / 38 SKIP / 0 FAIL; [Native](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49506020042) 7/7 nhóm PASS, DNS socket 100/100 (50 IPv4, 50 IPv6), 25 runtime (5 WSS restart, 10 Activity Report, 10 stopwatch), receipt/stale-close 15/15; [SCM](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49506019927) RED 2/2 đúng kỳ vọng, GREEN 16/16, quota 10/10, failed-start cleanup, DNS restart/crash recovery và product bootstrap PASS; [Release Candidate](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49506020836) 3/3 job PASS. CI 4/4. Stage 34 không tái diễn trong 10 lượt; không khẳng định đã chứng minh mọi nguyên nhân gốc. Đóng giai đoạn CI Lab, không đóng AC Windows Client, không coi SKIP là PASS.

### Giai đoạn 2 — Native Application & Network Enforcement (CI LAB PASS; historical candidate below)

Ánh xạ T030/T036, T043–T053, T058/T066, T086, FR/AC-006, 021–025. Mốc code ứng viên từ 6cd186c; kết quả mới chờ CI trên SHA nghiệm thu.

| Phạm vi | Code/test ứng viên | Gate còn mở |
|---|---|---|
| Managed application | [a2ecf67](https://github.com/techeback-ctrl/OpenGuard/commit/a2ecf67a3addb7f7c57d0e6ddd6fc8282dfcb831), [897c40f](https://github.com/techeback-ctrl/OpenGuard/commit/897c40f500432cdd1dd432cb68bdff327f17b05a): registry tạm thời và Service worker; [11cdb9c](https://github.com/techeback-ctrl/OpenGuard/commit/11cdb9ca0c8af923452b7aa6ee5ae178d60ca62c) recheck khi khởi chạy | Windows hosted: tiến trình cửa sổ Lab được đăng ký, thực sự thoát, NT6 và out-of-scope không ảnh hưởng; chưa quản lý ứng dụng bất kỳ toàn máy |
| Network | [88bbf56](https://github.com/techeback-ctrl/OpenGuard/commit/88bbf56353748a8c7dd81b94381f39638613b01e), [225ac3c](https://github.com/techeback-ctrl/OpenGuard/commit/225ac3c0d480a231898501ae4b3177942dbf3c09): IPv4/IPv6 loopback, chung policy/cache, atomic readiness và giải phóng cả hai listener; [f4f2544](https://github.com/techeback-ctrl/OpenGuard/commit/f4f2544df5dca2c13ccec60f2a2d63140ed785ff): loại phản hồi HTTPS cũ sau đổi policy | Native socket và kết nối Lab sở hữu; chưa WFP/Firewall hoặc kết nối OS-wide |
| Direct IP/DoH/DoT | [cc34267](https://github.com/techeback-ctrl/OpenGuard/commit/cc34267d8551dca03ceca815d44e2dd9366a7beb), [4636d8c](https://github.com/techeback-ctrl/OpenGuard/commit/4636d8c961048cdb9df651428c7d4b406501bcb1): route Lab và TLS DNS framing loopback với negative control | Không tuyên bố DNS-only ngăn mọi truy cập ngoài DNS |
| DNS adapter | [06caac5](https://github.com/techeback-ctrl/OpenGuard/commit/06caac55671b7902d723007280fd6cacd2703485), [a0c59e0](https://github.com/techeback-ctrl/OpenGuard/commit/a0c59e0c4cdb9cbd04f4b5997c06e396430d31c4): native nslookup system executable, cố định resolver 127.0.0.1:53, UDP/TCP, đối chiếu adapter read-only trước/sau | Chưa thay đổi Windows DNS adapter, chưa restore DHCP/static settings thật; cần VM Client được phép có snapshot và phục hồi admin độc lập |
| CI | [0460a43](https://github.com/techeback-ctrl/OpenGuard/commit/0460a434b1669f7b129da249924748000a8c3c15), [74441a0](https://github.com/techeback-ctrl/OpenGuard/commit/74441a0216b1bce45f393a89b8ffb9e3677d4894): hai RED đối chứng, tám GREEN bắt buộc và native resolver không skip | Chờ chạy; giữ SCM 10/10, DNS socket 100/100, runtime 25/25, receipt 15/15 và Full CI 4/4 |

Không thêm IPC điều khiển PID, không quyền mới, không can thiệp tiến trình ngoài registry, không đổi DNS/Firewall/registry/adapter máy Runner. [Lab safety](../../docs/lab-safety.md) vẫn áp dụng. Các ca Native Windows Client OS-wide và rollback cấu hình thực tế còn BLOCKED vì chưa có VM Windows 10/11 x64 được xác minh. T043–T053 và T086 chưa đủ bằng chứng đóng; không phát sinh task ID hoặc vòng duyệt thiết kế.

### Giai đoạn 2 — CI Lab evidence verified (15-12-2026)

Commit [c8ce205](https://github.com/techeback-ctrl/OpenGuard/commit/c8ce2052ba233f99a64d3349d6205d1761adcd5d): [Foundation](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49520096314) 1994 PASS / 40 SKIP / 0 FAIL; [Native](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49520096300) matrix 7/7, owned enforcement RED 2/2 đúng lỗi, GREEN 8/8, DNS socket 100/100, runtime 25/25, receipt 15/15; [SCM](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49520096313) GREEN 16/16, quota 10/10, native explicit resolver và DNS installed/checked/recovery/stop/exit MATCH; [Release Candidate](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49520096532) PASS 3/3. CI 4/4. Chỉ đóng phần Lab; không đánh dấu các yêu cầu OS-wide/Windows Client là PASS.

### Final Windows Enforcement & Adapter Integration Closure — IN PROGRESS

T030/T036, T043–T053, T058/T066, T086; giữ nguyên FR/AC và phạm vi đề bài.

| Hạng mục | Mã nguồn ứng viên | Nghiệm thu |
|---|---|---|
| Giao dịch mạng | [client_network.py](../../agent/policy/client_network.py): một lease cố định, read-back, rollback khi scope mất/exception, không nhận trạng thái ngoại lai | CI contract pending |
| Windows Firewall | [Windows cmdlet backend](../../tools/windows_client_network.ps1): luật outbound TCP/UDP giới hạn executable, child SID, NIC, đích/port mô phỏng, NT6 tách biệt; không đổi default policy | PowerShell syntax pending; hiệu lực trên Windows Client NOT RUN |
| DNS Adapter | [Native bridge](../../tools/windows_client_network.py): đổi static DNS IPv4/IPv6 đúng adapter GUID, cổng 53 loopback hai ngăn xếp chỉ opt-in, kiểm tra NT6 trước apply, restore theo baseline | Client native NOT RUN; DHCP và mạng thật OPEN |
| Recovery | [Protected receipt](../../tools/windows_client_receipt.py): ghi marker trước thao tác, clear sau read-back, recovery chỉ marker đã ghi, không ghi đè drift | CI giả lập pending; crash/reboot thật OPEN |
| Native test | [Opt-in Windows Client actuator acceptance](../../tests/lab/test_client_network_native.py), dùng synthetic quota state và cmdlet thật nếu được chạy trong VM; [Lab safety](../../docs/lab-safety.md) | NOT RUN (chưa có Client VM được xác minh); WSS/peer/noncooperative/NT6 traffic vẫn OPEN |
| Regression | [22 adapter contract cases](../../tests/unit/test_client_network_lease.py), TDD RED đối chứng authority exception và parse PowerShell trên Runner; giữ nguyên mọi gate từ c8ce205 | CI candidate pending |

Native adapter chỉ compose theo lựa chọn cục bộ của quản trị viên trong Lab cố định, không kích hoạt qua bộ cài hoặc IPC từ xa. Không tuyên bố ngăn toàn bộ Internet/DoH/DoT/IPv6 hay ứng dụng OS-wide. Không chạy native mutation trên hosted CI. Không phát sinh task ID, vòng duyệt thiết kế, hoặc SHOULD/BONUS. Chỉ chuyển sang final installer sau khi đủ bằng chứng bắt buộc; có thể build candidate song song nhưng không phát hành v1.0.0.

### Phạm vi nghiệm thu Giai đoạn 2 (tiếp tục sau CI)

T030/T036, T043–T053, T058/T066, T086. Phạm vi chỉ Windows 10/11 x64 Lab được phép, tài khoản Standard User và ứng dụng/mạng được quản lý; không triển khai trên máy thật chưa được cấp quyền. Bổ sung kiểm thử/khắc phục adapter ứng dụng và mạng thực tế, ngoại lệ NT6, ứng dụng đang mở/mở mới, kết nối đang mở/mới, DNS và các đường truy cập ngoài DNS, restore cấu hình do OGK sở hữu. Không coi AppController hợp tác hoặc DNS listener loopback là kiểm soát OS-wide đã nghiệm thu.

Sau đó: Integrated Installer → Windows Client và LAN Acceptance → Privacy/Safety/Architecture và review độc lập → báo cáo, demo, Spec Kit → Release v1.0.0 khi mọi MUST đạt. Xem [Final Product Acceptance](../../docs/evidence/final-product-acceptance.md). Giữ nguyên 90 task gốc (2 đã đóng, 88 chưa đóng); trạng thái PARTIAL là bằng chứng triển khai, không phải xác nhận AC PASS. Không phát sinh vòng duyệt thiết kế hoặc tính năng ngoài phạm vi.


## Mốc bàn giao và tiêu chí từng story

> **P4 bàn giao · PARTIAL.** T029, T042, T053, T070, T085, T086 và T087. [Video Core và hai phiên web](../../docs/evidence/final-product-acceptance.md#video-từ-core-và-hai-phiên-web) ghi một lượt tích hợp cục bộ. Còn cần các demo độc lập, nghiệm thu trên Client và video từ bản cài Windows.

> **P1 và P3 bàn giao.** T009/T020, T010/T021, T014/T025, T015/T026, T016/T027 và T086. FR/AC-008, 042, 009, 038, 039 và 040. [Vòng đời Service](../../docs/evidence/windows-agent-integration/README.md#vòng-đời-service-với-core-lan) và [bài thử với SCM mô phỏng](../../tests/integration/test_lan_scm_adapter.py). Giữ điều kiện xác minh SCM, phiên tương tác và vận hành liên máy thật.

> **P1, P2 và P4 bàn giao.** T010/T021, T016/T027, T031/T037, T035/T041, T056/T064, T057/T065, T076/T083 và T086. FR/AC-009, 040, 014, 018, 011, 012 và 030. [Giữ quyền tạo kho một lần trong L01](../../docs/evidence/windows-agent-integration/README.md#quyền-khởi-tạo-kho-một-lần-trong-l01). [Ca mất toàn bộ kho](../../tests/integration/test_runtime_binding.py) và [kiểm kê](../../tests/contract/test_agent_inventory.py). Chưa nghiệm thu mất điện, khôi phục snapshot, DPAPI hay ACL Windows.

> **P1 và P3 bàn giao.** T009/T020, T010/T021, T014/T025, T016/T027 và T086. FR/AC-008, 042, 009, 038 và 040. [Kiểm tra chứng chỉ trước khi tạo kho và gửi mã ghép](../../docs/evidence/windows-agent-integration/README.md#core-đối-chiếu-chứng-chỉ-trước-khi-ghi-kho). [Các ca thử](../../tests/integration/test_core_server_bundle.py) dùng tệp công khai tạo cục bộ và TLS trên loopback. Vẫn cần xác nhận kênh cấp chứng chỉ, nguồn khóa HMAC và vận hành trên hai thiết bị.

> **P1 và P4 bàn giao.** T010/T021, T011/T022, T077/T084, T086. FR/AC-009, 041 và 034. [Ghép máy khi các hồ sơ trùng tên](../../docs/evidence/family-onboarding/README.md#ghép-máy-khi-hồ-sơ-trùng-biệt-danh) và [bài thử bằng trình duyệt](../../tests/integration/test_pairing_labels.py). Chỉ thay cách giải thích và xác nhận hồ sơ. Giữ nguyên quyền tạo hồ sơ, nội dung nhật ký và điều kiện kiểm tra trên Windows Client.

> **P2 và P3 bàn giao.** T009/T020, T045/T050, T086. FR/AC-008, 042 và 023. [Đối chiếu DNS khi cài và gỡ](../../docs/evidence/network-safety-closure/README.md#đối-chiếu-dns-trong-phiên-cài-và-gỡ). Đã thử [dữ liệu tổng hợp](../../tests/integration/test_windows_dns_snapshot.py). Cần chạy [trên Client](../../tests/lab/test_runtime.py) và kiểm tra riêng [SCM](../../tests/integration/test_scm_dns.py). Chưa đo thay đổi và khôi phục mạng thật.

> **P1 và P3 bàn giao.** T009/T020, T014/T025 và T086. FR/AC-008, 038 và 042. [Đối chiếu Server từ trình cài](../../docs/evidence/windows-agent-integration/README.md#đối-chiếu-server-ngoại-tuyến). Đã thử riêng [chuỗi chứng chỉ và pin](../../tests/integration/test_server_bundle_preflight.py), [biểu mẫu](../../tests/integration/test_server_check_ui.py) và [vòng đời cửa sổ](../../tests/unit/test_setup_server.py). Cần kiểm tra trên Windows Client, cài Core, cấp khóa, cấu hình và kết nối giữa các máy được phép.

> **P1, P3 và P4 bàn giao.** T009/T020, T010/T021, T014/T025, T045/T050, T046/T051, T071/T078 và T086. FR/AC-008, 042, 009, 038, 023, 024 và 026. [Kiểm tra cấu hình trước khi tạo kho và gửi mã](../../docs/evidence/windows-agent-integration/README.md#kiểm-tra-cấu-hình-core-trước-khi-ghép). [Ca thử cấu hình Core](../../tests/integration/test_core_preflight.py) dùng HTTPS loopback, sự kiện tổng hợp và kho SQLite. Cần kiểm tra trên Windows Client với quyền, tệp CA, khóa riêng từng máy và đường truyền giữa các thiết bị độc lập.

> **P1 và P4 bàn giao · T013/T024, T011/T022, T010/T021, T061/T069 và T086.** FR/AC-037, 041, 009 và 043. [Kiểm tra lại phiên khi quay về trang quản lý](../../docs/evidence/family-onboarding/README.md#khi-quay-lại-thẻ-quản-lý-gia-đình) và [các ca trên hai thẻ](../../tests/integration/test_dashboard_session.py). Đã kiểm tra riêng thao tác đăng xuất, chuyển tài khoản và phản hồi ghép muộn trong Lab cục bộ. Còn kiểm tra trên thiết bị độc lập và review quyền riêng tư. Giữ nguyên M12 và F4, chưa bật sửa biệt danh.

> **P1 và P4 bàn giao · T010/T021, T015/T026, T009/T020, FR/AC-009, 039 và 008.** [Xác minh mã thiết bị](../../docs/evidence/device-enrollment/README.md#xác-minh-mã-thiết-bị-trước-khi-lưu) trước khi lưu và sau khi mở lại. Đã thử [phản hồi sai, mất kết nối và đối chiếu sau khi phụ huynh thu hồi](../../tests/integration/test_pairing_identity.py). Chưa chạy trên Windows Client, cấp khóa thực hoặc nghiệm thu độc lập.

> **P4 bàn giao · T077/T084, T017/T028 và T015/T026, FR/AC-034, 044 và 039.** [Đọc lịch sử sau mục quá lớn](../../docs/evidence/activity-audit-integration/README.md#xem-lịch-sử-sau-một-mục-quá-lớn) và [bài kiểm tra phân trang](../../tests/integration/test_audit_pagination.py). Đã đối chiếu dữ liệu tĩnh của web với thiết bị và kiểm tra [khi mất quyền](../../tests/integration/test_child_view_freshness.py). Còn Named Pipe, hai máy Windows và trường hợp có thay đổi đồng thời giữa hai lần đọc.

> **P3 bàn giao · T002, T009/T020 và T086, FR/AC-008 và 042.** [Trình gỡ r23](../../docs/evidence/windows-agent-package/README.md#gỡ-giao-diện-khi-windows-đang-giữ-tệp) kiểm tra xung đột chia sẻ, xác minh phần còn lại trong cùng lần gỡ và thông báo nếu đã xóa dở. Đã [thử bằng mô phỏng](../../tests/unit/test_setup_sharing.py). Còn [bài trên Client có cấp quyền](../../tests/lab/test_runtime.py), Core Service và phục hồi mạng.

> **P1 và P4 bàn giao · T057/T065, T016/T027, T054/T062, T071/T078 và T075/T082.** FR/AC-012, 040, 003, 002, 026 và 029. [Gửi lại lô sau khi Server dùng nhầm khóa](../../docs/evidence/offline-event-sync/README.md#đối-chiếu-khóa-trước-khi-ghi-hoạt-động) và đối chiếu thêm T010/T021, T060/T068, T077/T084, T012/T023 cho FR/AC-009, 033, 034 và 035. [Bài kiểm tra khi ghi](../../tests/integration/test_event_key_continuity.py) và [kiểm tra qua CLI](../../tests/integration/test_server_runtime.py) dùng dữ liệu tổng hợp. Chưa có kiểm chứng toàn bộ khóa lúc khởi động, chuyển đổi khóa, DPAPI, Windows Client hoặc review độc lập.

> **P4 bàn giao · T086/T087.** [Đối chiếu các đường dẫn kiểm thử](../../docs/evidence/spec-kit-activation/README.md#đối-chiếu-đường-dẫn-kiểm-thử-của-41-must) cho 41 MUST. Dùng cùng tệp trong bước RED và bước chạy lại của từng cặp task. [Chỉ mục theo AC](traceability.md#kiểm-thử-hiện-có-cho-41-yêu-cầu-bắt-buộc) nêu rõ phần cần bổ sung trên Windows Client và khi nghiệm thu độc lập. Giữ nguyên các ca bắt buộc, kể cả khi đường dẫn hiện có chỉ kiểm tra một phần.

> **P4 bàn giao · T072/T079, T074/T081, T075/T082, T077/T084, T011/T022 và T015/T026.** FR/AC-005, 028, 029, 034, 039 và 041. [Đối chiếu mốc xóa và phiên trước khi trả kết quả cho UI](../../docs/evidence/parent-child-report-ui/README.md#phản-hồi-đến-muộn-sau-khi-xóa-hoặc-mất-quyền) trong [33 ca tích hợp](../../tests/integration/test_child_view_freshness.py). Cần thử liên máy, cửa sổ đang mở, khởi động lại, ACL và phiên người dùng thật trên Windows Client. PQG và nghiệm thu độc lập còn mở.

> **P1 và P3 bàn giao · T009/T020, T010/T021 và T014/T025, FR/AC-008, 009, 038 và 042.** [Ba kênh IPC giữa giao diện và Core LAN](../../docs/evidence/windows-agent-integration/README.md#kết-nối-core-lan-với-đúng-service) có [bài thử kết nối](../../tests/integration/test_service_binding.py) trên mã nguồn và [gói r21](../../docs/evidence/windows-agent-package/README.md#bản-r21-kết-nối-giao-diện-với-core-lan). Đã kiểm tra đổi tiến trình trước và sau khi ghi. Vẫn chờ Windows Client, cấp khóa, SCM LAN và thử liên máy.

> **P1 và P4 bàn giao · T054/T062, T057/T065 và T076/T083, FR/AC-003, 012 và 030.** [Một yêu cầu chưa rõ kết quả](../../docs/evidence/child-request-approval/README.md#khôi-phục-yêu-cầu-chưa-xác-nhận) được giữ qua khởi động lại Core trong Lab. Đã thử trước và sau khi Server ghi, kiểm tra hạn, [đối chiếu lưu trữ L09](../../PRIVACY.md#agent-sqlite-columns-in-the-lab) và thử lại thủ công. Còn [bài Windows](../../tests/integration/test_windows_requests.py), hai máy, mất mạng kéo dài, khởi động lại hệ điều hành và PQG.

> **P3 bàn giao · T002, T009/T020 và T086, FR/AC-008 và 042.** [Phục hồi khi cài và gỡ giao diện r19](../../docs/evidence/windows-agent-package/README.md#phục-hồi-khi-cài-hoặc-gỡ-giao-diện-gặp-lỗi). [Kiểm thử phục hồi](../../tests/unit/test_setup_recovery.py) đã chạy trên cây mô phỏng. [Bài kiểm tra ở đường dẫn T009](../../tests/lab/test_runtime.py) mới bao phủ phần cài môi trường riêng. Chưa chạy trên Windows Client, chưa nghiệm thu Service, IPC ba tiến trình, ACL hoặc cấu hình mạng.

> **P2 và P3 bàn giao · T007/T018 và T009/T020, FR/AC-001 và 008.** [Thông báo khi mở Trạng thái](../../docs/evidence/windows-agent-integration/README.md#thông-báo-khi-mở-trạng-thái) có trong [gói r18](../../docs/evidence/windows-agent-package/README.md#bản-r18-thông-báo-khi-mở-trạng-thái). Đã kiểm tra trên Tk với Service và biểu tượng mô phỏng. Cần [thử trên Windows Client](../../tests/lab/test_visibility.py), quan sát khi Core khởi động lại, xác nhận phục hồi và tự dừng theo I-01, F5. Chưa đóng S09–S12.

> **P1 và P4 bàn giao · T072/T079, T073/T080, T074/T081, T011/T022, T061/T069 và T086.** FR/AC-005, 027, 028, 041 và 043. [Báo cáo theo máy](../../docs/evidence/parent-child-report-ui/README.md#báo-cáo-riêng-từng-thiết-bị) trên Dashboard. Hai đường dẫn dự kiến của T072 và T073 đã có [kiểm tra đối chiếu](../../tests/integration/test_report_parity.py) và [kiểm tra Chrome](../../tests/integration/test_reports.py). Chưa có bằng chứng hai máy vật lý, giao diện Windows, điện thoại thật hoặc nghiệm thu độc lập.

> **P3 bàn giao · T002, T009/T020 và T086, FR/AC-008 và 042.** [Thử trình cài giao diện r17](../../docs/evidence/windows-agent-package/README.md#thử-trình-cài-khi-thiếu-thành-phần) trước khi tạo thư mục và khi mở gói lỗi. Có [31 ca kiểm thử](../../tests/unit/test_setup_preflight.py) dùng dữ liệu tổng hợp, không thay quyền cài đặt. Còn cài/gỡ trên Windows 10/11, Core Service, ACL, cấu hình liên máy và khôi phục.

> **P2 và P3 bàn giao · T007/T018, T009/T020, FR/AC-001 và 008.** [Kiểm tra biểu tượng trước và sau khi lấy mẫu](../../docs/evidence/windows-agent-integration/README.md#biểu-tượng-trạng-thái-và-quyền-lấy-mẫu) và [gói r16](../../docs/evidence/windows-agent-package/README.md#bản-r16-kiểm-tra-biểu-tượng-trạng-thái). [Bài kiểm tra Client](../../tests/lab/test_visibility.py) đã có tại đường dẫn T007. Chưa chạy bài này. I-01, F5, S09 và S11 còn mở, gồm hiển thị thật, thông báo khởi động và tự dừng Service.

> **P3 và P4 bàn giao · T009/T020, T054/T062, T072/T079, T074/T081 và T077/T084.** [Các tab Góc của em](../../docs/evidence/windows-agent-integration/README.md#hàng-đợi-cho-các-tab-góc-của-em) dùng một hàng đợi cho cùng đường ống. Đã thử đổi PID, mất phản hồi, ẩn tab và đóng cửa sổ trong [gói nguồn r15](../../docs/evidence/windows-agent-package/README.md#bản-r15-dùng-chung-hàng-đợi-trong-góc-của-em) bằng mô phỏng. Còn thử [Named Pipe với báo cáo chậm](../../tests/integration/test_windows_product.py) và nghiệm thu hai vai trò trên Windows Client.

> **P1 và P3 bàn giao · T055/T063, T056/T064, T059/T067 và T086.** [Xác nhận chính sách khi nối lại WSS](../../docs/evidence/remote-command-delivery/README.md#xác-nhận-chính-sách-khi-nối-lại-wss) sau lỗi mở kênh, đổi lịch, mất hiển thị và mất ACK. Giữ nhịp heartbeat 60 giây trong bộ thử. Đã kiểm tra [gói r14](../../docs/evidence/windows-agent-package/README.md#bản-r14-xác-nhận-chính-sách-trước-khi-nối-lại-wss) ngoại tuyến. Còn đo chỉ tiêu liên máy trên Windows 10/11.

> **P1 và P3 bàn giao · T054/T062, T056/T064 và T086.** [Lệnh xếp hàng trước khi khởi động](../../docs/evidence/remote-command-delivery/README.md#lệnh-đang-chờ-khi-khởi-động-lại) gồm duyệt thêm giờ, giữ thứ tự, mất ACK và hết hạn trước khi xác thực xong. [Gói r13](../../docs/evidence/windows-agent-package/README.md#bản-r13-giữ-lệnh-chờ-khi-khởi-động) đã thử ngoại tuyến. Phiên bản lúc nối lại được kiểm tra tiếp ở r14. Còn tác động thực và độ trễ trên Windows Client.

> **P4 bàn giao · T075/T082, T076/T083, FR/AC-029 và 030.** [Dọn biên nhận đã dùng](../../docs/evidence/device-enrollment/README.md#dọn-biên-nhận-đồng-ý-sau-thu-hồi) sau khi kết thúc quản lý thiết bị 90 ngày, giữ nguyên ACK xóa còn chờ. Xem [kiểm kê](../../PRIVACY.md#biên-nhận-đồng-ý-đã-dùng). Còn xác minh toàn vẹn liên kết, vòng đời bản ghi chưa ghép, WAL và nghiệm thu độc lập.

> **P2 và P3 bàn giao · T045/T050 và T086.** [Thử xung đột cổng DNS tạm](../../docs/evidence/network-safety-closure/README.md#xung-đột-cổng-tạm-giữa-tcp-và-udp) trên IPv4 và IPv6 và cập nhật [gói r12](../../docs/evidence/windows-agent-package/README.md#bản-r12-xử-lý-xung-đột-cổng-tạm-dns). Không thay đổi ràng buộc cổng cố định. Nghiệm thu mạng và phục hồi trên Windows Client còn mở.

> **P2 và P3 bàn giao · T031/T037, T035/T041, T056/T064 và T057/T065.** [Mở lại kho Core](../../docs/evidence/windows-agent-integration/README.md#mở-lại-kho-khi-thiếu-dữ-liệu) từ chối kho thiếu và giữ nguyên hạn mức đã hết khi trả lại đúng tệp thử. [Gói r11](../../docs/evidence/windows-agent-package/README.md#bản-r11-kiểm-tra-kho-khi-khởi-động-lại) cho VM được phép. Còn kiểm tra Windows Client, khởi động lại máy và phát hiện snapshot cũ.

> **P2 bàn giao · T044/T049, T045/T050 và T056/T064.** [Kiểm tra lại quyền trong lúc xử lý](../../docs/evidence/safe-lock-app-lab/README.md#thay-đổi-quyền-trong-khi-xử-lý) ở ứng dụng thử, DNS và lệnh WSS. [Gói r10](../../docs/evidence/windows-agent-package/README.md#bản-r10-kiểm-tra-lại-quyền-trước-khi-thực-hiện-lệnh) đã được kiểm tra ngoại tuyến. Chưa có kết quả tác động và khôi phục trên Windows Client.

> **M12 và Q4-I · T011/T022, T015/T026, T075/T082 và T077/T084.** [Thu hồi riêng một thiết bị](../../docs/evidence/device-enrollment/README.md#thu-hồi-thiết-bị-từ-dashboard) đã thử với phiên trẻ, mất quyền WSS, khôi phục logic ứng dụng/DNS trong Core và giữ trạng thái xóa chờ. [Gói r9](../../docs/evidence/windows-agent-package/README.md#bản-r9-cho-nhật-ký-thu-hồi-thiết-bị) đã được kiểm tra ngoại tuyến. Chưa nghiệm thu phục hồi hệ điều hành hoặc tái ghép.

> **P1 và P4 bàn giao · T010/T021, T011/T022, T015/T026, T055/T063, T056/T064, T059/T067.** [Kiểm tra biên nhận khi điều khiển](../../docs/evidence/device-enrollment/README.md#quyền-điều-khiển-trong-phiên-đang-mở) bao gồm mất quyền giữa phiên, từ chối đọc trước giải mã, từ chối lệnh và đối chiếu lại ACK sau khôi phục. Cần thử trên Windows Client được phép và đánh giá độc lập.

> **P4 bàn giao · T010/T021, T011/T022, T013/T024, T015/T026 và T016/T027.** [Kiểm tra đồng ý trước khi trả dữ liệu](../../docs/evidence/device-enrollment/README.md#quyền-đọc-của-trẻ-và-thiết-bị) cho phiên trẻ và thiết bị. Liên quan yêu cầu, báo cáo, nhật ký và quyền riêng tư T054/T062, T072/T079, T074/T081, T076/T083 và T077/T084. Còn nghiệm thu độc lập và Windows Client.

> **Bàn giao · T029, T042, T053, T070, T085 và T086.** [Bốn tình huống trong một lần chạy Core](../../docs/evidence/final-product-acceptance.md#bốn-tình-huống-trong-một-lần-chạy-core) gồm ghép nối, hết giờ, khôi phục và đối chiếu báo cáo. Dùng WSS, DNS và HTTPS trên loopback, phiên và đồng hồ giả lập. Các bài diễn giải từng story và nghiệm thu trên hai máy Windows còn mở.

> **P3 bàn giao · T009/T020, T086, FR/AC-008 và 042.** [Trình cài giao diện r8](../../docs/evidence/windows-agent-package/README.md#bản-r8-kiểm-tra-thư-viện-và-ngăn-gỡ-khi-đang-dùng) kiểm tra đủ thư viện, điều phối truy cập và đối chiếu quyền sở hữu tệp khi cài, kiểm tra, mở, hoàn tác và gỡ. Đã thử hệ thống tệp cục bộ với thư viện Windows được giải nén ngoại tuyến. Còn thiếu kiểm tra cài/gỡ Service, phục hồi hệ điều hành và nghiệm thu Windows 10/11.

> **P1 bàn giao · T010/T021, T014/T025, T016/T027, T060/T068.** [Core dùng cấu hình Server LAN](../../docs/evidence/windows-agent-integration/README.md#kết-nối-core-với-server-lan) đã thử ghép nối, mở lại kho, kiểm tra chính sách, nhận lệnh, gửi yêu cầu và đọc báo cáo qua TLS trên loopback. Địa chỉ nguồn, phiên Windows và nguồn khóa là giả lập. Còn tích hợp với Service, cấp khóa từng thiết bị và nghiệm thu liên máy.

> **P1 bàn giao · T014/T025, T010/T021, T013/T024, T060/T068.** [Cấu hình Server LAN](../../docs/evidence/server-runtime/README.md#cấu-hình-server-cho-lab-lan-cô-lập) cho IP riêng và máy khách được chỉ định. Đã thử bắt tay và hai địa chỉ giả lập qua loopback. Giao tiếp với Windows Client thật và cấp khóa riêng cho từng Agent còn mở.

> **T015/T026 · FR/AC-039.** [Thời hạn sau khi đổi token](../../docs/evidence/device-enrollment/README.md#thời-hạn-sau-khi-đổi-token) được kiểm tra cùng giao dịch lưu thông tin xác thực theo Q4-B. Còn thử nghiệm xoay, thu hồi và ghép lại trong vòng đời Windows thực.

> **P1 và P4 bàn giao · T010/T021, T015/T026, T054/T062, T057/T065 và T076/T083.** [Xác minh lại sự đồng ý](../../docs/evidence/device-enrollment/README.md#xác-minh-đồng-ý-khi-kết-nối-lại) trong giao dịch nhận dữ liệu. Đã thử khóa sai, biên nhận hỏng và hồ sơ đổi chủ khi kết nối lại trong Lab cục bộ. Chưa đóng task.

[Chỉ mục kiểm thử cho 41 MUST](traceability.md#kiểm-thử-hiện-có-cho-41-yêu-cầu-bắt-buộc) bổ sung các đường dẫn đang dùng cho cặp task kiểm thử và hiện thực. Các đường dẫn dự kiến trong checklist giữ nguyên để truy ngược kế hoạch. Các trích dẫn `Entity.field` liên kết đúng tên logic, kể cả tên có khoảng trắng trong [mô hình](data-model.md). Chúng không quy định tên cột vật lý hay cấp phép thu thêm trường.

Sau T001–T006 trong phạm vi được phép, thử luồng US1 trước. Cả năm story cùng ưu tiên P1 theo [đặc tả](spec.md). Mỗi lần tích hợp một thay đổi có RED, GREEN, hồi quy và biên bản riêng. Cột cuối chỉ nêu ví dụ chuẩn bị fixture độc lập khi hợp đồng đã ổn định và đã phân quyền tệp. Integrator vẫn tuần tự hóa tệp chung. T086–T087 kiểm tra các phần đã tích hợp. T088–T090 chỉ bắt đầu sau khi đủ mọi MUST.

| Phạm vi | Mục tiêu và phép thử độc lập | Ví dụ công việc có thể tách |
|---|---|---|
| US1 · 23 task | Ghép đúng trẻ trên VM có đồng ý, từ chối chéo tài khoản, thu hồi phiên và kiểm tra hiển thị. | Chuẩn bị bộ chứng chỉ thử T014 và dữ liệu hai chủ sở hữu T011. |
| US2 · 13 task | Đo quota 180 giây theo thiết bị, ân hạn 60 giây một lần, lịch và ngoại lệ NT6 bằng đồng hồ kiểm soát được rồi trên VM. | Chuẩn bị ranh giới lịch T032 và chuỗi lùi giờ T035. |
| US3 · 11 task | Dùng ứng dụng vô hại đã đổi tên và mẫu miền trung tính, đối chiếu quyết định, giải thích, bảo vệ NT6 và khôi phục. | Chuẩn bị tệp thử T044 và danh mục T046 ở hai nơi riêng. |
| US4 · 17 task | Dùng Server lab và Agent thử, đo nhận chính sách, đối chiếu ACK, mất mạng và gửi lại không trùng. | Chuẩn bị dữ liệu sửa chữ ký T060 và kịch bản màn hình nhỏ T061. |
| US5 · 15 task | Nạp sự kiện tổng hợp, đối chiếu báo cáo và audit hai vai trò, xóa khi offline, nối lại và kiểm tra không hồi sinh dữ liệu. | Chuẩn bị các mốc hết hạn T075 và tập giá trị kiểm tra schema T071. |

> **T055/T063 và T056/T064.** [Tóm tắt lệnh chờ](../../docs/evidence/heartbeat-policy-sync/README.md#tóm-tắt-lệnh-chờ) qua heartbeat, đối chiếu quyền và giao lệnh qua WSS. Cần cập nhật hai đầu cùng lúc trong lab. Giao tiếp qua LAN và thời gian tác động trên Windows Client chưa nghiệm thu.

> **T031/T037, T057/T065, T058/T066.** [Mất mạng khi refresh](../../docs/evidence/offline-refresh/README.md) kiểm tra giới hạn 72 giờ từ lần xác thực chính sách và không cấp lại thời gian. Mất mạng và reboot thật trên Windows Client còn mở.

> **P4 bàn giao · T076/T083, T057/T065.** [Kiểm kê Agent](../../docs/evidence/privacy-inventory/README.md#agent-lab) so sánh SQLite và danh mục, kiểm tra cấu trúc bên trong dữ liệu mã hóa, thử thay đổi schema và lô lỗi. Chưa nghiệm thu DPAPI, quyền hệ thống hoặc toàn bộ AC-030.

> **T056/T064, T075/T082, T076/T083.** [Dọn biên nhận Agent và nối lại WSS](../../docs/evidence/command-retention/README.md) theo Q4-G, có kiểm tra thời gian, phạm vi và lỗi giao dịch. Nghiệm thu lưu trữ toàn hệ thống và Windows còn mở.

> **P3 bàn giao · T002, T046/T051, T086.** [Cài thử wheel](../../docs/evidence/wheel-install/README.md) kiểm tra mô-đun DNS, dữ liệu danh mục và tài nguyên giao diện. Chưa có trình cài Service hay nghiệm thu gỡ trên Windows.

> **P1 bàn giao · [Server HTTPS/WSS độc lập](../../docs/evidence/server-runtime/README.md).** T014/T025, T016/T027, T060/T068 đã có kiểm thử tích hợp với hai client giả lập và khởi động lại. Cấp khóa cho Agent, vận hành liên máy, vòng đời khóa và nghiệm thu độc lập còn mở.

> **M12 — P1 bàn giao.** [Khởi tạo gia đình](../../docs/evidence/family-onboarding/README.md) bổ sung đường đi từ SQLite mới đến thiết bị đã ghép nối cho T010/T021 và T011/T022, dùng T012/T023, T013/T024, T016/T027 và T077/T084. Chỉ kiểm thử tích hợp cục bộ. Chưa đóng task, chưa nghiệm thu Windows hoặc toàn bộ M12.

> T016/T027, FR-040/AC-040 and T076/T083, FR-030/AC-030. [Server SQLite inventory](../../docs/evidence/privacy-inventory/README.md) and [protected-field migration](../../docs/evidence/private-fields/README.md) cover fresh, upgraded and reopened Lab databases. Synthetic evidence only. Key lifecycle, full inventory, Windows client and independent review remain open.

> [Activity and audit integration results](../../docs/evidence/activity-audit-integration/README.md#final-integration-closure--implementation-checkpoint-2026-12-12) cover T054/T062/T071/T078 nine scoped producers, T013/T024 device-bound child browser handoff, T075/T082 receipt lifecycle and stale-generation rejection, T077/T084 audit retention. Linux passed 540 tests at d4ad5fe with 26 skips and 11 warnings. Hosted Windows passed 340 loopback tests at 04c0208 and six SCM tests at 4615c65. T076/T083 independent privacy review and T086/T087 actual client and final deliverables remain OPEN.

**Windows Agent integration:** T007/T009/T010/T018/T020/T021/T025/T027/T028/T063/T064/T079 relevant code/test increments; [receipt](../../docs/evidence/windows-agent-integration/README.md). Child requests prior 505 Linux/303 Windows/5 SCM PASS. Credential RED/GREEN and composition core verified; final native, SCM, UI and package results pending. No formal acceptance/checklist auto-approved.


> **NT3 Functional & Acceptance Closure — 2026-12-17:** T054/T062, FR-003/AC-003. Exact CTA labels, local PSL-backed explicit registered-domain requests, authenticated 100-row history pagination and fresh feedback implemented. [NT3 evidence](../../reports/acceptance/NT3.html), [use cases](../../reports/acceptance/NT3-UI-UX.html). Local TDD 4/4; local SQLite service acceptance covered 103 committed request decisions and 100+3 pagination across all three scopes. Runner evidence for `218d512` pending. Actual Windows Client and external parent device, NT2, NT6 and T086/T087 acceptance gates remain open.

**Child request increment:** T054/T062/T069 code/tests on branch, [receipt](../../docs/evidence/child-request-approval/README.md). Parent authentication hosted closure 493 Linux/292 Windows PASS at c8ac357; request core 498 Linux PASS at 5e05fd6. Final runtime validation pending; formal checkboxes retained. T086/T087 client Lab and independent review remain.


**Parent Authentication:** T012/T013 tests-first, T023/T024 implementation and browser/API integration on branch; [receipt](../../docs/evidence/parent-authentication/README.md). Actual CI pending; no new task IDs, formal checkboxes remain until criteria fulfilled.


**Dashboard hosted regression:** 8e8dc9e Linux 479/Windows 280 PASS; see [receipts](../../docs/evidence/parent-dashboard-integration/README.md). Continue T012/T013/T023/T024 real parent login/session. Formal acceptance remains OPEN; preserve existing task IDs.

**Parent Dashboard increment:** code and tests for T021/T063 (inventory/pairing), T037/T038/T049/T050/T067/T068 (parent policy write and editor), T064/T069 (remote controls and responsive UI), T080 (report links) are on branch; [receipt](../../docs/evidence/parent-dashboard-integration/README.md). New runtime results pending; formal checkboxes retained until relevant criteria fulfilled. T023/T024 parent login/session, T062 request/approval, T084 audit read view and T086/T087 final acceptance remain open.

**Current development handoff:** 03d6cd0 hosted regression 465 Linux/269 Windows/5 SCM PASS; new DNS process recovery and owned port-53 rollback PASS. [Verified receipt](../../docs/evidence/network-safety-closure/README.md#hosted-network-regression-closure--verified-2026-12-11). Consolidate remaining Windows Client Lab gates under T086/T087 using [final acceptance checklist](../../docs/evidence/final-product-acceptance.md). Continue Parent Dashboard (T059/T061/T067/T069, T056/T064, T073/T080 and dependencies); no normative task IDs added, no unchecked formal task auto-approved.

## Runtime evidence update — 2026-12-11 (hosted Lab, not final acceptance)

Exact source [a6b7543](https://github.com/techeback-ctrl/OpenGuard/commit/a6b7543f58ee49b3b316f79360f253f3a238a5cf) verified: 465 Linux, 268 selected Windows, 4 SCM tests PASS; see [Network Safety receipt](../../docs/evidence/network-safety-closure/README.md) and [Quota timing receipt](../../docs/evidence/native-quota-timing/README.md). Existing IDs and formal checkboxes are retained: implementation/hosted evidence is not proof of all acceptance criteria, genuine per-task RED or independent reviewer sign-off.

| Existing tasks | Current scoped execution evidence | Remaining gate |
|---|---|---|
| T030/T036 | NT6 synthetic school/server, LOCK/UNLOCK and safe stop PASS | Physical emergency dependencies and real authorized OS safety scope |
| T045/T050 | DNS UDP/TCP, 50/50 blocked and 0/20 education false positives each, cache/TTL, IPv6, SCM restart PASS | Per-account OS enforcement, adapter configuration rollback, new active-process crash and port-53 rollback tests pending |
| T046/T051 | 216 unique synthetic entries, 6 groups x 36, defaults PASS | Curated product catalog / final independent acceptance |
| T047/T052 | SafeSearch CNAME, Windows nslookup, real isolated Chromium synthetic route PASS | Managed client browser/provider runtime acceptance |
| T037–T041/T081/T086 | Hosted quota timing <=2s, Linux and selected Windows regression PASS | Physical client and remaining product acceptance gates |


> **CURRENT BASELINE — Constitution v0.1.34 · 2026-12-08 (design only).** [Decision Log: current status](../../docs/decisions.md#current-baseline--2026-12-08). Approved design commit [3a8a3f0](https://github.com/techeback-ctrl/OpenGuard/commit/3a8a3f00db535ac1f1323942fb690995e078f279). I–V/I-01, SC01–SC16, Q1–Q5 design (42/42 groups), SP01–SP07 approved; II.4 instructor confirmation satisfied by Owner attestation; SS03 Safe Lock design selected. 44 FR / 44 AC / 90 tasks (41 MUST, 1 SHOULD, 2 BONUS); 0/90 completed. Q1–Q5 acceptance dependencies and R/S/QA/A blockers OPEN; G1 CONDITIONAL/BLOCKED for dependent scope, G2/G3 and product acceptance NOT RUN. P1 official Spec Kit activation BLOCKED/not executed. No new physical/wire freeze, implementation/CI/deploy/release authorization. Historical snapshots apply only where not superseded; do not reopen approved decisions. [Handover](../../AGENTS.md) · [Integrator plan](../../specs/001-openguard-kids-mvp/plan.md#integration-execution-order).

> **Historical amendment snapshot (superseded as to status) v0.1.27 (SC01–SC16):** [Owner decision](https://github.com/techeback-ctrl/OpenGuard/blob/001-openguard-kids-mvp/docs/decisions.md). Independent daily quota per managed device supersedes Q5 B shared budget and offline aggregate-overrun semantics. ADD15 targets selected authorized device. Existing conflicting draft mappings/tests require reconciliation, retain IDs and blockers; no acceptance claimed. No staffing/time design constraint. Cutoff retained pending Q4. SS03 unresolved; Q1–Q5 OPEN; all gates unchanged; no implementation authorized.


**Historical controlling status — Constitution v0.1.26 (2026-12-07):** II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). Full Constitution I–V and I-01 remain ratified at principle/design level only. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory. Earlier II.4 conditional/pending wording in historical decisions, clause annotations, mappings and receipts is superseded ONLY for the instructor confirmation condition; all substantive boundaries, mapping rows and remaining blockers are unchanged. Confirmation is reported by Owner, not independently verified with instructor.

**Historical approval snapshot (2026-12-07):** PRINCIPLE II (II.1–II.10) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; II-FINAL-RATIFICATION); II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). II.9.1–II.9.10 prior approval preserved. Q1–Q5 OPEN; PRINCIPLE III (III.1–III.13 and Review 3A–3D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; III-FINAL-RATIFICATION); PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.26). Specification/Plan not approved as a whole. No physical/wire schema, new TTL, provider, mechanism or quota algorithm freeze. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit remain mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083 and 111 applicable 2D cases NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime test, official speckit-analyze, CI/deploy/release authorized. II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).  Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

Earlier dated review/approval snapshots and verbatim decisions are historical. Prior pending/unapproved wording about II.9, whole II and whole III is superseded only as to Owner principle/design approval by II-2D-FINAL-RATIFICATION, II-FINAL-RATIFICATION, III-3A–3D and III-FINAL-RATIFICATION. All prior decisions, dependencies and exclusions remain unchanged; current approval follows docs/decisions.md. Earlier pending wording for individual IV clauses and whole IV is superseded only as to principle/design approval by IV-4A–4D and IV-FINAL-RATIFICATION; all technical conditions and NOT RUN statuses remain. Earlier pending wording for V clauses and whole V in all dated review/approval sections is historical, superseded only as to principle/design approval by V-5A–5D and V-FINAL-RATIFICATION. I–IV approvals and all technical conditions, exclusions and NOT RUN statuses remain. FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25). Earlier dated review/approval snapshots (including V-FINAL-RATIFICATION and the CP summary), verbatim Owner decisions and earlier validation receipts are historical and retained unchanged; their whole-Constitution pending/not-ratified wording is superseded only by FULL-CONSTITUTION-FINAL-RATIFICATION for principle/design approval. All other conditions, exclusions, technical blockers and execution statuses remain in force.

**Input**: spec.md, plan.md, research.md, data-model.md, contracts/interfaces.md.

**Trạng thái checklist.** T005 và T006 đã được đánh dấu (2/90). Các mốc 0/90 trong bản chụp thiết kế là lịch sử. Q1–Q5 đã chốt thiết kế, các phụ thuộc nghiệm thu vẫn mở. [Spec Kit 1.4.8 đã tích hợp trong checkout](../../docs/evidence/spec-kit-activation/README.md#tích-hợp-vào-checkout). T001/QA06 và T087 chưa đóng. Giữ TDD và quyền nghiệm thu của reviewer.

## Execution order

See [Integration execution order](plan.md#integration-execution-order) for all 90 existing IDs, prerequisites, file ownership, exit conditions and Integrator handoff. No new tasks or checkmarks. Parallel fixture preparation does not authorize blocked implementation.

Setup → Foundation → US1 → US2/US3/US4/US5 (theo phụ thuộc contract và fixture) → Polish. US1 cung cấp identity/security/visibility gate cho active restriction. US4 sync phụ thuộc shared contract và server; US5 có thể làm trước với fixture sau foundation. Không có `[P]` tự động vì nhiều file dùng chung; nhóm phân công file ownership trước khi chạy song song.

## SETUP

- [ ] T001 [SETUP] Khởi tạo Spec Kit chính thức, review constitution và Q1–Q5; ghi quyết định trong docs/decisions.md. Không bật hạn chế khi gate mở.

- [ ] T002 [SETUP] Tạo pyproject.toml, cấu trúc Python agent/server/shared và test runner; kiểm tra Python 3.11+, dependencies và môi trường Windows VM được đồng ý.

  Execution progress (2026-12-08): initial non-enforcing package/test-runner bootstrap implemented and tested; [T002 partial receipt](../../docs/evidence/t002-bootstrap-01/README.md). Runtime dependency and authorized Windows VM verification remain pending; checkbox unchanged. This is an increment label, not a new task ID.

  Execution progress (2026-12-09): [T002 increment 02](../../docs/evidence/t002-dependencies-02/README.md), dependency/environment checker and scoped metadata closure tested on Linux; Server dependency smoke PASS, Agent BLOCKED, 27 Python tests and 123 BA checks passed. Whole-environment pip check has unrelated MoviePy/Pillow conflict. Dependency lock/provenance and authorized Windows VM still unverified, checkbox unchanged.

  Execution progress (2026-12-09): [T002 increment 03A](../../docs/evidence/t002-dependencies-03a/README.md) implemented and tested the offline per-target lock validator (64 Python tests, 123 BA assertions); 15 observed Server versions and 5 published wheel hashes are candidate metadata only. Real lock/provenance BLOCKED; vulnerability audit and Windows native NOT RUN. T002 remains unchecked.

  Execution progress (2026-12-09): [T002 increment 03B](../../docs/evidence/t002-dependencies-03b/README.md) selected advisory screening implemented and tested; 78 Python tests and 123 BA assertions PASS. Historical Server candidates match 10 selected advisory ranges (3 packages) and are quarantined. Remediation inputs only at that stage; historical runner-independent results preserved. T002 remains unchecked.

  Execution progress (2026-12-09): [authorized hosted runner](../../docs/evidence/t002-runner/run-48273938657/README.md) success for actual Linux and Windows Server dependency resolution, 17 runtime wheel registry hashes, OSV queries (28 including tool packages), exact-hash clean installs, pip checks and 99/99 Python regression per hosted target. 46 byte-verified evidence files recovered after artifact quota failure. Windows client gate BLOCKED (Server product type 3); publisher signature/source/telemetry review and independent acceptance remain OPEN. T002 unchecked; no runtime product AC PASS.

  Execution progress (2026-12-09): [final dependency review](../../docs/evidence/t002-final-review/README.md). All 17 stored attestation claims match expected repository, wheel name and SHA-256; 13 distinct publishing workflows and 10 missing-attestation source project/version references corroborated (not signature or source-to-wheel verification). 11/28 target-package entries have no attestation. FastAPI 0.166.0 native telemetry defaults identified as privacy gate risk; exact runtime acceptance pending. Local project regression 78/78, BA 123/123. Windows Server product type 3 is not client VM; consented Windows 10/11 lab and independent review BLOCKED. T002 remains unchecked.

  Execution progress (2026-12-09): [privacy and provenance execution](../../docs/evidence/t002-privacy-provenance/README.md), run 48286259022 SUCCESS. 28 exact recorded wheels matched registry/hash; 17/17 available attestations cryptographically verified; 11/28 lack attestations and remain BLOCKED. Wrong publisher and tampered wheel rejected. FastAPI candidate 0.166.0 actual native telemetry disablement synthetic ASGI 5/5 plus two negative controls PASS, zero monitored provider calls/egress attempts, not wire TLS or OS egress proof. Privacy factory and six unit tests integrated; project regression 84/84, lab regression 96/96, BA 123/123. Remaining missing-attestation risk review, product privacy acceptance, authorized Windows client VM and independent reviewer pending. T002 stays unchecked.

  Execution progress (2026-12-09): [residual supply-chain review and lab handover](../../docs/evidence/t002-residual-handover/README.md). All 10 distinct missing-attestation wheel SHA-256 values independently re-read from exact PyPI file pages and matched 11 original target entries; selected source review and alternatives recorded; independent package-specific risk decisions pending. Current minimal Server lock lacks a WebSocket backend (Uvicorn source verified); actual WSS/TLS capability and product privacy remain OPEN. Local staged project regression 84/84, BA 123/123; 19 baseline code/config/BA blobs matched. Windows 10/11 client lab and independent reviewer templates ready but not signed/executed. No lock/dependency changes, new CI or deployment. T002 unchecked; no new task IDs or product AC PASS.

  Execution progress (2026-12-09): [network transport dependency closure](../../docs/evidence/t002-network-transport/README.md), authorized run 48289130328 SUCCESS. Added explicit shared websockets 17.4 universal wheel candidate, opt-in transport lock validation and TLS CA/hostname/pin helpers (12 new unit tests); exact prior runtime pins retained. Actual 19 runtime and 11 tooling target entries matched registry hashes; fresh OSV 30 queries no matches; official publisher verifier for new wheel PASS and negative controls reject. 96/96 Python regression locally and on each hosted target, BA 123/123. Actual Linux HTTPS TLS 1.2 and WSS TLS 1.3 synthetic TCP loopback, invalid pin/CA/hostname and unauthorized upgrade rejected; network namespace only lo, negative outside route control ENETUNREACH, 0 monitored egress attempts and canary leaks. Windows Server package/client import only; client gate exit 2. 11 residual risk decisions, product-wide transport/privacy, Windows client and independent acceptance remain open. No release/deploy/enforcement, no task checkbox changed.

  Execution progress (2026-12-09): [final readiness consolidation and reviewer handover](../../docs/evidence/t002-readiness-consolidation/README.md). Reconciled 30 target entries against exact four current lock blobs, registry, OSV and publisher receipts; 19 covered by verification and 11 missing-attestation decisions PENDING. Fresh staged regression 96/96, BA 123/123, 22/22 blobs; prior three successful runs/six jobs re-read, no new CI. Package-specific decision worksheet and single current Windows lab runbook prepared; no approval, native execution or closure. Proposed T002-only setup exit scope distinguished from later product acceptance, subject to reviewer/Owner confirmation; no gate waived. T002 remains unchecked; T003 not started.

- [ ] T003 [SETUP] Thiết lập fixtures/README.md, docs/lab-safety.md và evidence convention; không dữ liệu thật, không CI/deploy tự động.

  Execution progress (2026-12-09): [T003 starter](../../docs/evidence/t003-fixtures/README.md). Synthetic fixture seed, lab safety boundaries and reused evidence convention added; six intentional RED assertions and six local GREEN integrity tests. No new product code, real data, enforcement, CI or deploy. Full repository regression not rerun (direct Git DNS blocked); native/independent acceptance pending. Checkbox unchanged. Existing T002 scoped blockers retained.

## FOUNDATION

- [ ] T004 [FOUNDATION] Định nghĩa interface thuần Python cho OS/clock/transport trong shared/interfaces.py, mock trong tests/conftest.py; review threat model.

- [x] T005 [FOUNDATION] Tạo migration và schema strict theo data-model.md trong server/db.py; tests/contract/test_schema.py chạy trước code.

  Execution progress (2026-12-09): [migration infrastructure](../../docs/evidence/t005-db-foundation/README.md), [core schema](../../docs/evidence/t005-db-foundation/CORE-SCHEMA.md) and [auxiliary schema](../../docs/evidence/t005-db-foundation/AUXILIARY-SCHEMA.md). Candidate migrations v1/v2 cover 14 logical Server entities via 15 STRICT tables; 41/41 local DB contract tests PASS (synthetic); no full regression, cryptographic/service-layer acceptance or independent review. T005 remains unchecked.

- [x] T006 [FOUNDATION] Thiết kế môi trường lab, TLS test certificate và cách rollback/gỡ cài đặt bình thường; docs/lab-safety.md. Chưa kích hoạt hạn chế.

## US1 — Ghép đôi có đồng ý và nền tảng an toàn

- [ ] T007 [US1] Viết test RED tại `tests/lab/test_visibility.py`: AC-001 FR-001: kiểm tra biểu tượng/khởi động, đóng/lỗi Child Dashboard, mất Status UI, phục hồi công khai và Agent tự dừng theo F5 nếu không thể hiển thị. (Refs: FR-001) Review 2D.2: 2D.2-15 (see spec/traceability). Review 2D.3: 2D.3-06 (see spec/traceability).

- [ ] T008 [US1] Viết test RED tại `tests/unit/test_privacy_factory.py`, `tests/contract/test_agent_inventory.py`, `tests/integration/test_offline_sync.py`: AC-007 FR-007; 2A-15–22 privacy canary, source/dependencies, cache/log/traffic/backup/error review. (Refs: FR-007) Review 2B cases: 2B-07, 2B-08, 2B-11 (see spec/traceability). C02/2D.4 E: 2B-08 chỉ kiểm tra log/lỗi/dữ liệu truyền do OGK kiểm soát; không kiểm tra hoặc quản lý log/retention nội bộ Railway. Review 2D.2: 2D.2-14 (see spec/traceability). Review 2D.3: 2D.3-29 (see spec/traceability). Review 2D.4: 2D.4-01, 2D.4-03, 2D.4-04, 2D.4-15, 2D.4-16, 2D.4-24, 2D.4-25, 2D.4-26, 2D.4-27, 2D.4-28 (see spec/traceability; provider log retention excluded).

- [ ] T009 [US1] Viết test RED tại `tests/lab/test_runtime.py`: AC-008 FR-008; AC-042 FR-042: ba tiến trình, quyền/phiên, lỗi Service và SCM recovery, IPC/ACL, gỡ bình thường; không chạy ẩn. (Refs: FR-008, FR-042) Review 2C cases: 2C-16 (see spec/traceability). Review 2D.2: 2D.2-01, 2D.2-02, 2D.2-03, 2D.2-04, 2D.2-05, 2D.2-29 (see spec/traceability). Review 2D.3: 2D.3-04, 2D.3-05, 2D.3-07 (see spec/traceability). M review: M02 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T010 [US1] Viết test RED tại `tests/integration/test_enrollment.py`: AC-009 FR-009. (Refs: FR-009) Review 2D.1: 2D.1-05, 2D.1-06 (see spec/traceability). Review 2D.3: 2D.3-14 (see spec/traceability). M review: M03, M12 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T011 [US1] Viết test RED tại `tests/integration/test_ownership.py`: AC-031 FR-031; AC-041 FR-041. (Refs: FR-031, FR-041) Review 2C cases: 2C-13, 2C-14, 2C-15, 2C-30 (see spec/traceability). Review 2D.1: 2D.1-13 (see spec/traceability). C05/AC-041 điều chỉnh: kiểm tra hai vai trò và quyền sở hữu server-side; không có đường đăng nhập/cấp phiên/API admin; hồ sơ admin cũ luôn vô hiệu. Không chấm PASS tiêu chí ba vai trò của đề bài gốc. Review 2D.4: 2D.4-07 (see spec/traceability; provider log retention excluded). M review: M02, M12 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T012 [US1] Viết test RED tại `tests/unit/test_parent_password.py`, `tests/integration/test_parent_auth.py`: AC-035 FR-035. (Refs: FR-035) Review 2C cases: 2C-01, 2C-02, 2C-03, 2C-04 (see spec/traceability). Review 2D.1: 2D.1-04 (see spec/traceability). M review: M01 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T013 [US1] Viết test RED tại `tests/integration/test_parent_auth.py`, `tests/integration/test_child_web_session.py`, `tests/integration/test_parent_auth_browser.py`: AC-037 FR-037. (Refs: FR-037) Review 2C cases: 2C-05, 2C-06, 2C-07 (see spec/traceability). Review 2D.1: 2D.1-07 (see spec/traceability). Review 2D.3: 2D.3-27, 2D.3-28 (see spec/traceability). M review: M02 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T014 [US1] Viết test RED tại `tests/lab/test_tls_loopback.py`, `tests/integration/test_pin_rotation.py`, `tests/integration/test_server_lan.py`: AC-038 FR-038. (Refs: FR-038) Review 2C cases: 2C-08 (see spec/traceability). Review 2B cases: 2B-01, 2B-03 (see spec/traceability). Review 2D.3: 2D.3-13 (see spec/traceability). Review 2D.4: 2D.4-12, 2D.4-13, 2D.4-23 (see spec/traceability; provider log retention excluded).

- [ ] T015 [US1] Viết test RED tại `tests/integration/test_enrollment.py`, `tests/integration/test_agent_credentials.py`, `tests/integration/test_device_revocation.py`: AC-039 FR-039. (Refs: FR-039) Review 2C cases: 2C-09, 2C-10, 2C-18 (see spec/traceability). Review 2D.1: 2D.1-08 (see spec/traceability). Review 2D.2: 2D.2-08 (see spec/traceability). Review 2D.3: 2D.3-15, 2D.3-16, 2D.3-21 (see spec/traceability). Review 2D.4: 2D.4-11 (see spec/traceability; provider log retention excluded). M review: M05, M12 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T016 [US1] Viết test RED tại `tests/unit/test_crypto.py`, `tests/contract/test_field_migration.py`: AC-040 FR-040. (Refs: FR-040) Review 2C cases: 2C-11, 2C-12, 2C-17 (see spec/traceability). Review 2B cases: 2B-09 (see spec/traceability). Review 2D.1: 2D.1-11, 2D.1-12 (see spec/traceability). Review 2D.2: 2D.2-06, 2D.2-07, 2D.2-09, 2D.2-28 (see spec/traceability). Review 2D.4: 2D.4-08, 2D.4-09, 2D.4-10 (see spec/traceability; provider log retention excluded). M review: M13 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T017 [US1] Viết test RED tại `tests/integration/test_core_storage_restart.py`, `tests/integration/test_audit.py`, `tests/integration/test_parent_auth.py`: AC-044 FR-044. (Refs: FR-044)

- [ ] T018 [US1] Hiện thực/hoàn thiện `agent/tray/visibility.py, agent/tray/status/` để đạt AC-001; gate hiển thị và tự dừng theo I-01; chạy lại `tests/lab/test_visibility.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-001)

- [ ] T019 [US1] Hiện thực/hoàn thiện `agent/tray/visibility.py, docs/lab-safety.md` để đạt AC-007; chạy lại `tests/unit/test_privacy_factory.py`, `tests/contract/test_agent_inventory.py`, `tests/integration/test_offline_sync.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-007)

- [ ] T020 [US1] Hiện thực/hoàn thiện `agent/service/runtime.py, agent/tray/main.py, agent/tray/status/, agent/tray/dashboard/, docs/lab-safety.md` để đạt AC-008, AC-042; phân rã tiến trình theo I-01; chạy lại `tests/lab/test_runtime.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-008, FR-042) M review: M02 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T021 [US1] Hiện thực/hoàn thiện `server/enrollment.py` để đạt AC-009; chạy lại `tests/integration/test_enrollment.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-009) M review: M03, M12 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`Device.device_id`](data-model.md), [`Device.child_id`](data-model.md), [`Device.fingerprint digest`](data-model.md), [`Device.status`](data-model.md), [`Device.last_seen`](data-model.md), [`Device.policy_version`](data-model.md), [`Enrollment.pairing code digest`](data-model.md), [`Enrollment.parent_id`](data-model.md), [`Enrollment.expires_at`](data-model.md), [`Enrollment.consumed_at`](data-model.md), [`Enrollment.consent receipt`](data-model.md).

- [ ] T022 [US1] Hiện thực/hoàn thiện quyền sở hữu hai vai trò theo AC-031, AC-041 điều chỉnh; chạy lại `tests/integration/test_ownership.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-031, FR-041) M review: M02, M12 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`Child.id`](data-model.md), [`Child.parent_id`](data-model.md), [`Child.display alias`](data-model.md), [`Child.age band`](data-model.md), [`Child.timezone`](data-model.md).

- [ ] T023 [US1] Hiện thực/hoàn thiện `server/auth.py` để đạt AC-035; chạy lại `tests/unit/test_parent_password.py`, `tests/integration/test_parent_auth.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-035) M review: M01 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`Parent.id`](data-model.md), [`Parent.login identifier`](data-model.md), [`Parent.password hash`](data-model.md), [`Parent.role`](data-model.md), [`Parent.lock-until`](data-model.md).

- [ ] T024 [US1] Hiện thực/hoàn thiện `server/session.py` để đạt AC-037; chạy lại `tests/integration/test_parent_auth.py`, `tests/integration/test_child_web_session.py`, `tests/integration/test_parent_auth_browser.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-037) M review: M02 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`Session.session_id digest`](data-model.md), [`Session.parent/child-view identity`](data-model.md), [`Session.expires_at`](data-model.md), [`Session.revoked_at`](data-model.md).

- [ ] T025 [US1] Hiện thực/hoàn thiện `agent/sync/transport.py, server/tls.py` để đạt AC-038; chạy lại `tests/lab/test_tls_loopback.py`, `tests/integration/test_pin_rotation.py`, `tests/integration/test_server_lan.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-038)

- [ ] T026 [US1] Hiện thực/hoàn thiện `server/device_auth.py` để đạt AC-039; refresh rotation/recovery theo II.5/Q4; chạy lại `tests/integration/test_enrollment.py`, `tests/integration/test_agent_credentials.py`, `tests/integration/test_device_revocation.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-039) M review: M05, M12 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`DeviceCredential.device_id`](data-model.md), [`DeviceCredential.refresh digest`](data-model.md), [`DeviceCredential.expiry`](data-model.md), [`DeviceCredential.revoked_at`](data-model.md).

- [ ] T027 [US1] Hiện thực/hoàn thiện `agent/storage/crypto.py, server/crypto.py` để đạt AC-040; AES-256-GCM, key lifecycle/DPAPI/ACL và fail-safe II.5; chạy lại `tests/unit/test_crypto.py`, `tests/contract/test_field_migration.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-040) M review: M13 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T028 [US1] Hiện thực/hoàn thiện `agent/storage/cache.py, server/db.py` để đạt AC-044; chạy lại `tests/integration/test_core_storage_restart.py`, `tests/integration/test_audit.py`, `tests/integration/test_parent_auth.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-044)

- [ ] T029 [US1] Chạy demo độc lập, ghi bằng chứng theo từng AC vào `docs/evidence/`; không ghi PASS nếu chưa có kết quả thật.

## US2 — Quản lý thời gian có giải thích và ngoại lệ an toàn

- [ ] T030 [US2] Viết test RED tại `tests/unit/test_app_rules.py`, `tests/integration/test_dns_proxy.py`, `tests/integration/test_product_journey.py`: AC-006 FR-006. (Refs: FR-006) Review 2B cases: 2B-12 (see spec/traceability). C06: 2D.4-22 — kiểm thử khi DNS resolver lỗi, giữ ngoại lệ NT6, không fallback trái phạm vi; phối hợp T045/AC-023, chỉ mô phỏng, không gọi thật 111/dịch vụ khẩn cấp. M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T031 [US2] Viết test RED tại `tests/unit/test_quota_engine.py`, `tests/integration/test_quota_live.py`, `tests/integration/test_quota_recovery.py`: AC-014 FR-014. (Refs: FR-014) SC02 independent per-device quota; relevant multi-device/offline/report/deletion interaction to be specified and reviewed before implementation, not a selected algorithm. Review 2D.2: 2D.2-19, 2D.2-21, 2D.2-22 (see spec/traceability). Q5 offline cached remaining selected: no renewed allowance on restart, independent device budgets; no shared overrun concept; reconcile/reset/deletion/commands semantics pending Q5/Q4/Q2/Q1. Review 2D.3: 2D.3-18, 2D.3-19 (see spec/traceability). M review: M04 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T032 [US2] Viết test RED tại `tests/unit/test_quota_engine.py`, `tests/integration/test_dashboard_policy.py`, `tests/integration/test_reconnect_policy.py`: AC-015 FR-015. (Refs: FR-015) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T033 [US2] Viết test RED tại `tests/unit/test_quota_engine.py`, `tests/unit/test_native_quota.py`, `tests/integration/test_windows_quota_native.py`: AC-016 FR-016; 2A-02/12 foreground, lock/idle, no background usage or double count. (Refs: FR-016) Review 2D.3: 2D.3-03 (see spec/traceability).

- [ ] T034 [US2] Viết test RED tại `tests/unit/test_quota_engine.py`, `tests/integration/test_product_journey.py`, `tests/integration/test_windows_quota_native.py`: AC-017 FR-017. (Refs: FR-017)

- [ ] T035 [US2] Viết test RED tại `tests/unit/test_quota_engine.py`, `tests/unit/test_policy_confirmation.py`, `tests/unit/test_quota_refresh_outage.py`: AC-018 FR-018. (Refs: FR-018) Review 2D.2: 2D.2-20 (see spec/traceability). M review: M04, M07 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T036 [US2] Hiện thực/hoàn thiện `agent/policy/safety.py, shared/safety.py` để đạt AC-006; chạy lại `tests/unit/test_app_rules.py`, `tests/integration/test_dns_proxy.py`, `tests/integration/test_product_journey.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-006) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T037 [US2] Hiện thực/hoàn thiện `agent/time/quota.py, server/policy.py` để đạt AC-014; chạy lại `tests/unit/test_quota_engine.py`, `tests/integration/test_quota_live.py`, `tests/integration/test_quota_recovery.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-014) SC02 independent per-device quota; relevant multi-device/offline/report/deletion interaction to be specified and reviewed before implementation, not a selected algorithm. Q5 offline cached remaining selected: no renewed allowance on restart, independent device budgets; no shared overrun concept; reconcile/reset/deletion/commands semantics pending Q5/Q4/Q2/Q1. M review: M04 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T038 [US2] Hiện thực/hoàn thiện `agent/time/schedule.py` để đạt AC-015; chạy lại `tests/unit/test_quota_engine.py`, `tests/integration/test_dashboard_policy.py`, `tests/integration/test_reconnect_policy.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-015) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T039 [US2] Hiện thực/hoàn thiện `agent/time/usage.py` để đạt AC-016; chạy lại `tests/unit/test_quota_engine.py`, `tests/unit/test_native_quota.py`, `tests/integration/test_windows_quota_native.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-016)

- [ ] T040 [US2] Hiện thực/hoàn thiện `agent/time/warnings.py, agent/tray/warnings.py` để đạt AC-017; chạy lại `tests/unit/test_quota_engine.py`, `tests/integration/test_product_journey.py`, `tests/integration/test_windows_quota_native.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-017)

- [ ] T041 [US2] Hiện thực/hoàn thiện `agent/time/clock.py` để đạt AC-018; chạy lại `tests/unit/test_quota_engine.py`, `tests/unit/test_policy_confirmation.py`, `tests/unit/test_quota_refresh_outage.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-018) M review: M04, M07 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`LocalTimeAnchor.authenticated server time`](data-model.md), [`LocalTimeAnchor.monotonic reference`](data-model.md), [`LocalTimeAnchor.validity context`](data-model.md).

- [ ] T042 [US2] Chạy demo độc lập, ghi bằng chứng theo từng AC vào `docs/evidence/`; không ghi PASS nếu chưa có kết quả thật.

## US3 — Lọc ứng dụng và tên miền minh bạch

- [ ] T043 [US3] Viết test RED tại `tests/unit/test_app_rules.py`, `tests/integration/test_windows_app_lab.py`, `tests/integration/test_requests_browser.py`: AC-004 FR-004. (Refs: FR-004) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T044 [US3] Viết test RED tại `tests/unit/test_app_rules.py`, `tests/integration/test_windows_app_lab.py`: AC-021 FR-021; AC-022 FR-022: RED verifies eligible blocked lab process actually terminates, reason + rule author visible, system/admin/other-session and NT6 untouched, failure/unverified termination never reported as success; 2A-03 hash executable local, no content/path history. (Refs: FR-021, FR-022) Review 2D.3: 2D.3-02 (see spec/traceability). M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T045 [US3] Viết test RED tại `tests/integration/test_dns_proxy.py`, `tests/integration/test_dns_service.py`, `tests/integration/test_dns_network.py`: AC-023 FR-023. (Refs: FR-023) Review 2B cases: 2B-04, 2B-05, 2B-06 (see spec/traceability). Review 2D.3: 2D.3-08, 2D.3-09, 2D.3-10, 2D.3-11 (see spec/traceability). Review 2D.4: 2D.4-21, 2D.4-22 (see spec/traceability; provider log retention excluded). M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T046 [US3] Viết test RED tại `tests/unit/test_categories.py`: AC-024 FR-024. (Refs: FR-024) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T047 [US3] Viết test RED tại `tests/integration/test_dns_safesearch.py`, `tests/integration/test_dns_nslookup.py`, `tests/integration/test_dns_browser.py`: AC-025 FR-025. (Refs: FR-025) Review 2D.3: 2D.3-12 (see spec/traceability). M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T048 [US3] Hiện thực/hoàn thiện `agent/tray/explanations.py` để đạt AC-004; chạy lại `tests/unit/test_app_rules.py`, `tests/integration/test_windows_app_lab.py`, `tests/integration/test_requests_browser.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-004) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T049 [US3] Hiện thực/hoàn thiện `agent/policy/app_controller.py, agent/policy/app_rules.py` để đạt AC-021, AC-022 (actual termination + explanation + protected out-of-scope process checks); chạy lại `tests/unit/test_app_rules.py`, `tests/integration/test_windows_app_lab.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-021, FR-022) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T050 [US3] Hiện thực/hoàn thiện `agent/dns/proxy.py, agent/policy/domain_rules.py` để đạt AC-023; chạy lại `tests/integration/test_dns_proxy.py`, `tests/integration/test_dns_service.py`, `tests/integration/test_dns_network.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-023) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T051 [US3] Hiện thực/hoàn thiện `fixtures/domain_categories.csv, shared/domain_categories.py` để đạt AC-024; chạy lại `tests/unit/test_categories.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-024) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T052 [US3] Hiện thực/hoàn thiện `agent/dns/safesearch.py` để đạt AC-025; chạy lại `tests/integration/test_dns_safesearch.py`, `tests/integration/test_dns_nslookup.py`, `tests/integration/test_dns_browser.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-025) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T053 [US3] Chạy demo độc lập, ghi bằng chứng theo từng AC vào `docs/evidence/`; không ghi PASS nếu chưa có kết quả thật.

## US4 — Điều khiển từ xa, yêu cầu của trẻ và đồng bộ

- [ ] T054 [US4] Viết test RED tại `tests/integration/test_requests.py`: AC-003 FR-003. (Refs: FR-003) M review: M10 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T055 [US4] Viết test RED tại `tests/integration/test_heartbeat.py`: AC-010 FR-010. (Refs: FR-010) Review 2D.1: 2D.1-09 (see spec/traceability). SC02 independent per-device quota; relevant multi-device/offline/report/deletion interaction to be specified and reviewed before implementation, not a selected algorithm. Q5 offline cached remaining selected: no renewed allowance on restart, independent device budgets; no shared overrun concept; reconcile/reset/deletion/commands semantics pending Q5/Q4/Q2/Q1. Review 2D.3: 2D.3-17 (see spec/traceability). M review: M04 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T056 [US4] Viết test RED tại `tests/integration/test_commands.py`: AC-011 FR-011. (Refs: FR-011) Review 2D.2: 2D.2-23 (see spec/traceability). Q5 offline cached remaining selected: no renewed allowance on restart, independent device budgets; no shared overrun concept; reconcile/reset/deletion/commands semantics pending Q5/Q4/Q2/Q1. Review 2D.3: 2D.3-22 (see spec/traceability). M review: M10 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T057 [US4] Viết test RED tại `tests/integration/test_offline_sync.py`: AC-012 FR-012. (Refs: FR-012) Review 2B cases: 2B-02 (see spec/traceability). Review 2D.1: 2D.1-14, 2D.1-21 (see spec/traceability). SC02 independent per-device quota; relevant multi-device/offline/report/deletion interaction to be specified and reviewed before implementation, not a selected algorithm. Review 2D.2: 2D.2-16, 2D.2-17, 2D.2-18 (see spec/traceability). Q5 offline cached remaining selected: no renewed allowance on restart, independent device budgets; no shared overrun concept; reconcile/reset/deletion/commands semantics pending Q5/Q4/Q2/Q1. Review 2D.3: 2D.3-24 (see spec/traceability). Review 2D.4: 2D.4-05, 2D.4-06 (see spec/traceability; provider log retention excluded). M review: M06 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T058 [US4] Viết test RED tại `tests/unit/test_quota_engine.py`, `tests/unit/test_quota_refresh_outage.py`, `tests/unit/test_app_rules.py`: AC-013 FR-013. (Refs: FR-013) Review 2D.2: 2D.2-12 (see spec/traceability).

- [ ] T059 [US4] Viết test RED tại `tests/integration/test_propagation.py`: AC-032 FR-032. (Refs: FR-032)

- [ ] T060 [US4] Viết test RED tại `tests/contract/test_policy_integrity.py`: AC-033 FR-033. (Refs: FR-033) Review 2D.1: 2D.1-10 (see spec/traceability). Review 2D.2: 2D.2-10, 2D.2-11 (see spec/traceability). Review 2D.3: 2D.3-20 (see spec/traceability). M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T061 [US4] Viết test RED tại `tests/integration/test_dashboard_browser.py`, `tests/integration/test_requests_browser.py`, `tests/integration/test_reports.py`: AC-043 FR-043. (Refs: FR-043)

- [ ] T062 [US4] Hiện thực/hoàn thiện `agent/tray/requests.py, server/requests.py` để đạt AC-003; chạy lại `tests/integration/test_requests.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-003) M review: M10 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`ChildRequest.id`](data-model.md), [`ChildRequest.child_id`](data-model.md), [`ChildRequest.device_id`](data-model.md), [`ChildRequest.request kind`](data-model.md), [`ChildRequest.safe subject`](data-model.md), [`ChildRequest.status`](data-model.md), [`ChildRequest.response`](data-model.md), [`ChildRequest.timestamps`](data-model.md).

- [ ] T063 [US4] Hiện thực/hoàn thiện `agent/sync/heartbeat.py, server/devices.py` để đạt AC-010; chạy lại `tests/integration/test_heartbeat.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-010) SC02 independent per-device quota; relevant multi-device/offline/report/deletion interaction to be specified and reviewed before implementation, not a selected algorithm. Q5 offline cached remaining selected: no renewed allowance on restart, independent device budgets; no shared overrun concept; reconcile/reset/deletion/commands semantics pending Q5/Q4/Q2/Q1. M review: M04 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T064 [US4] Hiện thực/hoàn thiện `agent/sync/commands.py, server/commands.py` để đạt AC-011; chạy lại `tests/integration/test_commands.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-011) Q5 offline cached remaining selected: no renewed allowance on restart, independent device budgets; no shared overrun concept; reconcile/reset/deletion/commands semantics pending Q5/Q4/Q2/Q1. M review: M10 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`RemoteCommand.command_id`](data-model.md), [`RemoteCommand.device_id`](data-model.md), [`RemoteCommand.kind`](data-model.md), [`RemoteCommand.approved payload`](data-model.md), [`RemoteCommand.issued/expiry`](data-model.md), [`RemoteCommand.status/ack`](data-model.md).

- [ ] T065 [US4] Hiện thực/hoàn thiện `agent/sync/outbox.py, server/events.py` để đạt AC-012; chạy lại `tests/integration/test_offline_sync.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-012) SC02 independent per-device quota; relevant multi-device/offline/report/deletion interaction to be specified and reviewed before implementation, not a selected algorithm. Q5 offline cached remaining selected: no renewed allowance on restart, independent device budgets; no shared overrun concept; reconcile/reset/deletion/commands semantics pending Q5/Q4/Q2/Q1. M review: M06 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`EventBatchReceipt.device_id`](data-model.md), [`EventBatchReceipt.idempotency key/digest`](data-model.md), [`EventBatchReceipt.deletion generation`](data-model.md), [`EventBatchReceipt.receipt status`](data-model.md).

- [ ] T066 [US4] Hiện thực/hoàn thiện `agent/policy/expiry.py` để đạt AC-013; chạy lại `tests/unit/test_quota_engine.py`, `tests/unit/test_quota_refresh_outage.py`, `tests/unit/test_app_rules.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-013)

- [ ] T067 [US4] Hiện thực/hoàn thiện `agent/sync/heartbeat.py, server/policy.py` để đạt AC-032; chạy lại `tests/integration/test_propagation.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-032)

- [ ] T068 [US4] Hiện thực/hoàn thiện `agent/policy/verify.py, shared/policy.py` để đạt AC-033; chạy lại `tests/contract/test_policy_integrity.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-033) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`PolicyVersion.policy_id`](data-model.md), [`PolicyVersion.device/child scope`](data-model.md), [`PolicyVersion.version`](data-model.md), [`PolicyVersion.quota`](data-model.md), [`PolicyVersion.schedule 7x48`](data-model.md), [`PolicyVersion.rules`](data-model.md), [`PolicyVersion.safety constraints`](data-model.md), [`PolicyVersion.integrity marker`](data-model.md).

- [ ] T069 [US4] Hiện thực/hoàn thiện `server/templates/policy.html, server/templates/requests.html` để đạt AC-043; chạy lại `tests/integration/test_dashboard_browser.py`, `tests/integration/test_requests_browser.py`, `tests/integration/test_reports.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-043)

- [ ] T070 [US4] Chạy demo độc lập, ghi bằng chứng theo từng AC vào `docs/evidence/`; không ghi PASS nếu chưa có kết quả thật.

## US5 — Báo cáo hai chiều và vòng đời dữ liệu

- [ ] T071 [US5] Viết test RED tại `tests/unit/test_event_outbox.py`, `tests/contract/test_core_schema.py`, `tests/integration/test_offline_sync.py`: AC-002 FR-002; AC-026 FR-026; 2A-01–14 strict schema/type/nullable, PSL, metadata separation, forbidden payload; cross-reference lab tests for usage/hash/DNS. (Refs: FR-002, FR-026) Review 2D.1: 2D.1-03 (see spec/traceability). Review 2D.2: 2D.2-13 (see spec/traceability). Review 2D.3: 2D.3-01, 2D.3-23 (see spec/traceability). M review: M06 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T072 [US5] Viết test RED tại `tests/integration/test_report_parity.py`: AC-005 FR-005. (Refs: FR-005) Review 2C cases: 2C-19, 2C-20, 2C-23, 2C-27 (see spec/traceability). Review 2D.2: 2D.2-27 (see spec/traceability). Review 2D.3: 2D.3-26 (see spec/traceability). M review: M11 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T073 [US5] Viết test RED tại `tests/integration/test_reports.py`: AC-027 FR-027: kiểm tra số truy vấn DNS theo tên miền, nhãn đơn vị, không suy diễn duration/lượt truy cập/số trang; tiêu chí Top 10 chờ Q5. (Refs: FR-027) Review 2C cases: 2C-21, 2C-22 (see spec/traceability). SC02 independent per-device quota; relevant multi-device/offline/report/deletion interaction to be specified and reviewed before implementation, not a selected algorithm.

- [ ] T074 [US5] Viết test RED tại `tests/integration/test_report_ui.py`, `tests/integration/test_child_view_freshness.py`, `tests/integration/test_windows_product.py`: AC-028 FR-028. (Refs: FR-028) Review 2C cases: 2C-24, 2C-26 (see spec/traceability).

- [ ] T075 [US5] Viết test RED tại `tests/integration/test_deletion.py`: AC-029 FR-029: II.7 kiểm tra 89/90/91 ngày, hiển thị expiry/countdown cho hai vai trò, sync trễ, offline/startup, loại dữ liệu hết hạn, quyền parent xóa; II.8 Hybrid: test cutoff trước/tại/sau, nhiều Agent offline, giữ dữ liệu mới đáng tin, retry/race, clock rollback/reboot/mất anchor, khoảng thời lượng vắt cutoff, stale snapshot fixture/restore gate (operator backup, no MVP backup feature), ACK từng thiết bị; Q4 chi tiết mở. (Refs: FR-029) Review 2C cases: 2C-28, 2C-29 (see spec/traceability). Review 2B cases: 2B-10 (see spec/traceability). Review 2D.1: 2D.1-16, 2D.1-17, 2D.1-18, 2D.1-19, 2D.1-22 (see spec/traceability). SC02 independent per-device quota; relevant multi-device/offline/report/deletion interaction to be specified and reviewed before implementation, not a selected algorithm. Review 2D.2: 2D.2-24, 2D.2-25, 2D.2-26 (see spec/traceability). Q5 offline cached remaining selected: no renewed allowance on restart, independent device budgets; no shared overrun concept; reconcile/reset/deletion/commands semantics pending Q5/Q4/Q2/Q1. Review 2D.3: 2D.3-25 (see spec/traceability). Review 2D.4: 2D.4-18, 2D.4-19 (see spec/traceability; provider log retention excluded). M review: M06, M07, M08, M11, M12, M13 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T076 [US5] Viết test RED tại `tests/contract/test_privacy_inventory.py`: AC-030 FR-030. (Refs: FR-030) Review 2D.1: 2D.1-01, 2D.1-02, 2D.1-20 (see spec/traceability). Review 2D.2: 2D.2-30 (see spec/traceability). Review 2D.3: 2D.3-30 (see spec/traceability). Review 2D.4: 2D.4-02, 2D.4-20, 2D.4-29, 2D.4-30 (see spec/traceability; provider log retention excluded). DM01–DM08: use PRIVACY.md K/C/M/X classification; exclude four X from default MVP; validate necessity, scope, retention and safety of conditional/merged/derived fields against approved design, no runtime PASS. Q4/Q5/Plan remain gates. M review: M09, M13 — apply approved directions only after dependent gates, see traceability; no runtime PASS. CP01–CP08 canonical document preserved; compare actual implementation later; no task completion or runtime PASS. PQG01–PQG12 approved framework: RED test must detect genuine inventory/forbidden-field/scope violations; map actual model/schema/migration/nested/API/IPC/metadata and synthetic canaries, reuse functional tests. See PRIVACY.md section 10; applicable gates remain unresolved; task unchecked, NOT RUN.

- [ ] T077 [US5] Viết test RED tại `tests/integration/test_audit.py`: AC-034 FR-034. (Refs: FR-034) Review 2C cases: 2C-25 (see spec/traceability). Review 2D.1: 2D.1-15 (see spec/traceability). Review 2D.3: 2D.3-26 audit scope (see spec/traceability). Review 2D.4: 2D.4-14 (see spec/traceability; provider log retention excluded). M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T078 [US5] Hiện thực/hoàn thiện `server/events.py, shared/events.py` để đạt AC-002, AC-026; shared strict Pydantic, privacy boundary Agent/Server, safe errors theo II-2A; chạy lại `tests/unit/test_event_outbox.py`, `tests/contract/test_core_schema.py`, `tests/integration/test_offline_sync.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-002, FR-026) M review: M06 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`ActivityEvent.ts`](data-model.md), [`ActivityEvent.device_id`](data-model.md), [`ActivityEvent.child_id`](data-model.md), [`ActivityEvent.type`](data-model.md), [`ActivityEvent.subject`](data-model.md), [`ActivityEvent.duration_sec`](data-model.md), [`ActivityEvent.policy_id`](data-model.md).

- [ ] T079 [US5] Hiện thực/hoàn thiện `agent/tray/reports.py, server/reports.py, shared/reporting.py` để đạt AC-005; shared report logic, parity và trạng thái offline II.6; chạy lại `tests/integration/test_report_parity.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-005) M review: M11 — apply approved directions only after dependent gates, see traceability; no runtime PASS.

- [ ] T080 [US5] Hiện thực/hoàn thiện `server/reports.py, server/templates/reports.html` để đạt AC-027; thống kê DNS theo II.10 MVP, tiêu chí Top 10 chờ Q5; chạy lại `tests/integration/test_reports.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-027) SC02 independent per-device quota; relevant multi-device/offline/report/deletion interaction to be specified and reviewed before implementation, not a selected algorithm.

- [ ] T081 [US5] Hiện thực/hoàn thiện `agent/tray/reports.py` để đạt AC-028; chạy lại `tests/integration/test_report_ui.py`, `tests/integration/test_child_view_freshness.py`, `tests/integration/test_windows_product.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-028)

- [ ] T082 [US5] Hiện thực/hoàn thiện `agent/sync/deletion.py, server/retention.py, agent/tray/reports.py, server/templates/reports.html` để đạt AC-029; II.7 hiển thị expiry/countdown, tự dọn cả hai nơi, kiểm tra quyền xóa; II.8 hiện thực Hybrid theo plan, không mở rộng schema F3; chi tiết Q4 phải chốt trước hiện thực; chạy lại `tests/integration/test_deletion.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-029) SC02 independent per-device quota; relevant multi-device/offline/report/deletion interaction to be specified and reviewed before implementation, not a selected algorithm. Q5 offline cached remaining selected: no renewed allowance on restart, independent device budgets; no shared overrun concept; reconcile/reset/deletion/commands semantics pending Q5/Q4/Q2/Q1. M review: M06, M07, M08, M11, M12, M13 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`DeletionReceipt.scope identifier`](data-model.md), [`DeletionReceipt.generation`](data-model.md), [`DeletionReceipt.deleted_through`](data-model.md), [`DeletionReceipt.server status`](data-model.md), [`DeletionReceipt.agent ack`](data-model.md), [`DeletionReceipt.timestamps`](data-model.md), [`DeletionState.child scope`](data-model.md), [`DeletionState.current generation`](data-model.md), [`DeletionState.deleted_through`](data-model.md).

- [ ] T083 [US5] Hiện thực/hoàn thiện `PRIVACY.md` để đạt AC-030; chạy lại `tests/contract/test_privacy_inventory.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-030) DM01–DM08: use PRIVACY.md K/C/M/X classification; exclude four X from default MVP; validate necessity, scope, retention and safety of conditional/merged/derived fields against approved design, no runtime PASS. Q4/Q5/Plan remain gates. M review: M09, M13 — apply approved directions only after dependent gates, see traceability; no runtime PASS. CP01–CP08 canonical document preserved; compare actual implementation later; no task completion or runtime PASS. PQG01–PQG12 approved framework: GREEN re-run on approved actual implementation; reconcile inventory, preserve K/C/M/X and scope, manual evidence plus regression. See PRIVACY.md section 10; applicable gates remain unresolved; task unchecked, NOT RUN.

- [ ] T084 [US5] Hiện thực/hoàn thiện `server/audit.py, server/templates/audit.html` để đạt AC-034; chạy lại `tests/integration/test_audit.py`; giữ các gate an toàn, Q1–Q5. (Refs: FR-034) M review: M09 — apply approved directions only after dependent gates, see traceability; no runtime PASS. Trường logic theo [`AuditEntry.audit_id`](data-model.md), [`AuditEntry.actor`](data-model.md), [`AuditEntry.target scope`](data-model.md), [`AuditEntry.timestamp`](data-model.md), [`AuditEntry.IP`](data-model.md), [`AuditEntry.old/new policy values`](data-model.md).

- [ ] T085 [US5] Chạy demo độc lập, ghi bằng chứng theo từng AC vào `docs/evidence/`; không ghi PASS nếu chưa có kết quả thật.

## POLISH

- [ ] T086 [POLISH] Chạy full regression, kiểm tra Windows 11 x64 và Railway qua hai mạng, responsive và review bảo mật/PRIVACY.md; lưu commit/môi trường/test result trong docs/evidence/.

- [ ] T087 [POLISH] Thực hiện speckit-analyze/converge chính thức, xử lý findings; hoàn thiện báo cáo và demo theo đề bài trong docs/report.md; không tự approve.

## OPTIONAL

- [ ] T088 [OPTIONAL] [SHOULD] Sau khi MUST pass: viết test `tests/unit/test_category_quota.py` rồi hiện thực `agent/time/categories.py`; Hai bộ đếm độc lập; chỉ làm sau mọi MUST đạt. (Refs: FR-019)

- [ ] T089 [OPTIONAL] [BONUS] Sau khi MUST pass: viết test `tests/integration/test_rewards.py` rồi hiện thực `server/rewards.py`; Nhiệm vụ hoàn thành được duyệt và cộng giờ một lần. (Refs: FR-020)

- [ ] T090 [OPTIONAL] [BONUS] Sau khi MUST pass: viết test `tests/integration/test_totp.py` rồi hiện thực `server/totp.py`; Kiểm tra đăng nhập bằng mã đúng/sai, không ghi seed vào log. (Refs: FR-036)

## Exit gates

- Viết test RED trước code; GREEN bằng chứng thật; không gỡ bỏ test để đạt.
- Chạy Windows lab với người trưởng thành đóng vai và thiết bị có đồng ý; không gọi dịch vụ khẩn cấp thật.
- Scope MUST: tất cả AC tương ứng phải có PASS. Optional là điểm cộng, không thay MUST.
- Sau implementation chạy converge; chưa có Converged trong gói này.

## II-2B scope constraint
No Cloud Backup/Restore implementation task. T075/T082 verify deletion protections using synthetic stale snapshot fixtures and operator-controlled restore procedure, not a backup service. Cloud Lab redeploy/persistence evidence under T057/T065 and Plan after instructor confirmation; all existing tasks unchecked. Owner duyệt II.4 có điều kiện xác nhận phạm vi hạ tầng với giảng viên (PaaS thay VPS lab và dữ liệu tối thiểu qua provider/DNS). Không coi Railway/DNS không phải bên thứ ba theo nghĩa tổ chức; không tuyên bố đã được giảng viên chấp nhận. Trước xác nhận, dùng Local/LAN/fixture an toàn cho phần nghiệm thu cần thiết; không tự mở rộng phạm vi xử lý ngoài lab. Chỉ dữ liệu giả lập và môi trường có đồng ý. Provider DNS, pin rotation/TLS termination, gói/vùng/domain và cấu hình triển khai trong phạm vi OGK chưa chốt. Quản lý/retention Railway Logs nội bộ OUT OF SCOPE; OGK-controlled log sanitation và F4 audit giữ nguyên. Q1–Q5 OPEN. Nguyên tắc II và III đã được Owner ratify cấp nguyên tắc/thiết kế, II.4 vẫn có điều kiện xác nhận giảng viên; IV–V, toàn bộ Constitution/Plan chưa duyệt; không triển khai/CI/deploy.

## II-2D.1 scope and Q5 dependency
Review 2D.1 A–J được Owner duyệt về thiết kế inventory Server: (A) giữ 14 thực thể logic Railway/Local-LAN, chưa chốt số bảng vật lý; (B) giữ đúng 7 field/9 type ActivityEvent; (C) đặc tả metadata kỹ thuật tối thiểu có mục đích; (D) kiểm kê từng thuộc tính lồng nhau (policy/consent/receipt); (E) AES-256-GCM cho field nhạy cảm, Argon2id/digest đúng mục đích, RBAC/ownership, không plaintext secret; (F) không tạo lịch sử heartbeat hoặc báo cáo trùng lặp; (G) kiểm soát xóa SQLite, WAL/SHM và dữ liệu phục hồi; (H) Privacy Inventory Quality Gate đối chiếu model, migration, schema, API và PRIVACY.md, fail khi thiếu mục đích/retention/quyền hoặc field chưa duyệt; (I) không phát triển Cloud Backup/Restore, người triển khai chịu trách nhiệm bản sao; (J) không chốt retention mới, Q4 OPEN. Inventory theo vị trí lưu/xử lý, luồng dữ liệu, quyền, bảo vệ và cơ chế xóa. Các tên field vật lý, candidate metadata, lựa chọn SQLAlchemy Core/rowid, pragma secure_delete/checkpoint/VACUUM, TTL và cấu trúc lồng nhau chi tiết vẫn cần Plan/Q4 review, không tự coi đã duyệt triển khai. Không cam kết xóa vật lý tuyệt đối khỏi hạ tầng/snapshot.

Q5 — SC02: quota ngày thường/cuối tuần độc lập theo Device; parent cấu hình theo thiết bị, Agent đo usage cục bộ. F4 vẫn 1:n:m. Không lưu lịch sử heartbeat hay thêm ActivityEvent field. Q5 OPEN về reset/múi giờ, persistence, policy changes, cộng giờ, deletion interaction, report và nghiệm thu.

Trạng thái lịch sử tại thời điểm duyệt 2D.1 — II.9 PARTIAL REVIEW: chỉ 2D.1 A–J được duyệt; 2D.2 Windows Agent, 2D.3 Transient/Transport, 2D.4 Infrastructure Provider chưa review/duyệt. Không phê duyệt toàn bộ II.9, Nguyên tắc II, III–V, Constitution/Spec/Plan. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab được phép. Không chạy implementation, CI, deploy, test hoặc speckit-analyze.

## II-2D.2 scope and offline quota dependency
Review 2D.2 A–J được Owner duyệt ở mức thiết kế inventory Agent: (A) Core Service LocalSystem quản lý SQLite trong ProgramData, Status UI/Child Dashboard Standard User nhận dữ liệu qua IPC xác thực và đúng scope, ACL hạn chế đọc/ghi DB/WAL/SHM/secret; giữ I-01, gỡ bình thường; (B) 12 nhóm logic L01–L12, chỉ lưu field/bảng thực sự cần, không chốt số bảng vật lý; (C) device binding tối thiểu, chỉ phiên Windows được phép, cache chính sách hợp lệ gần nhất, xác minh scope/version/integrity, không sao chép toàn bộ history Server; (D) đúng 7 field/9 type ActivityEvent, outbox metadata riêng, tham chiếu ổn định, tránh sao chép payload, retry idempotent; (E) AES-256-GCM cho field nhạy cảm, khóa Agent độc lập với Server, DPAPI theo danh tính Service kết hợp ACL, access token RAM, refresh credential được bảo vệ, IPC đúng phạm vi; (F) quota độc lập theo thiết bị với số dư offline hợp lệ, thuật toán Q5 OPEN; (G) 90 ngày từ ts, Hybrid Deletion local, đối soát trước upload, transaction xóa/outbox/cache, ACK sau commit, kiểm tra SQLite/WAL/SHM, không cam kết xóa vật lý tuyệt đối; (H) báo cáo offline tối thiểu, phân biệt snapshot đồng bộ và local pending, ưu tiên RAM, report_cache chỉ nếu cần qua restart; (I) không thu/lưu nội dung cấm, không lịch sử heartbeat/quota chi tiết, không Cloud Backup/Restore hoặc replica đầy đủ database Railway; (J) Privacy Inventory Quality Gate kiểm kê field/tệp/config/secret/metadata/schema, 30 case 2D.2, retention mới Q4 OPEN. Tên bảng, đường dẫn, trường ứng viên, Windows user binding cụ thể, IPC, stable event_ref, local journal mode/secure_delete/checkpoint/VACUUM, cấu trúc lồng nhau, khóa/credential lifecycle và TTL còn phải đặc tả và nghiệm thu, không mặc nhiên phê duyệt schema vật lý. Không tuyên bố ngăn OS Administrator hoặc xóa mọi dấu vết SSD/pagefile/snapshot.

SC02 — Offline: mỗi Device dùng số dư cục bộ hợp lệ của chính nó, không cấp lại khi restart/reconnect/rollback; hiển thị offline/last sync. Không cần ngân sách chung, lease/reservation hay đối soát vượt quota liên thiết bị. Q1/Q2/Q4/Q5 OPEN.

Trạng thái lịch sử tại thời điểm duyệt 2D.2 — II.9 PARTIAL: 2D.1 và 2D.2 A–J đã được Owner duyệt; 2D.3 Transient/Transport và 2D.4 Infrastructure Provider còn pending. Không phê duyệt toàn bộ II.9, Nguyên tắc II, III–V, Constitution/Spec/Plan. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab được phép. Không thực hiện implementation, CI, deploy, test hoặc speckit-analyze.

## II-2D.3 scope constraints
Review 2D.3 A–J được Owner duyệt ở mức nguyên tắc và inventory giao tiếp: (A) dữ liệu RAM tối thiểu theo mục đích, không tạo lịch sử từ PID/path/hash/idle/session/full DNS qname hoặc debug dump; (B) IPC xác thực theo danh tính/phiên Windows, đúng binding, allowlist thao tác, không tiết lộ bí mật, không tin scope tự khai; ưu tiên đánh giá Named Pipe có ACL nhưng chưa chọn giao thức; giữ visibility gate I-01; (C) DNS proxy cục bộ, lọc trước khi forward, resolver đã cấu hình, không đính kèm định danh OGK hoặc metadata không cần thiết, không fallback trái phạm vi, chỉ ghi nhận ActivityEvent DNS khi có căn cứ phạm vi trẻ; quy kết DNS theo phiên và upstream còn cần nghiệm thu Q3/Plan/2D.4; không đọc nội dung tìm kiếm hay giải mã HTTPS để giám sát; (D) TLS >=1.2, CA/hostname/hạn chứng chỉ và pinning trên chính HTTPS/WSS connection trước khi gửi credential/payload, reject mismatch, không downgrade/tự học pin mới; (E) auth/enrollment/refresh theo yêu cầu F5 và II.5, code 8 ký tự/10 phút, consent, fingerprint tối thiểu, token riêng Agent, rotation, no raw secrets in logs/Server DB; (F) heartbeat 60 giây và quota chung theo trẻ, giữ ngoại lệ offline cached remaining đã duyệt, chỉ trạng thái hiện hành, không lưu lịch sử heartbeat; (G) policy version/scope/integrity, remote command allowlist lock/unlock/add15, ACK thực tế, chống replay/expiry, kiểm tra hết hạn/thu hồi credential trên WSS, không cộng giờ trùng; (H) ActivityEvent đúng 7 field/9 type, batch envelope riêng, retry idempotent, Hybrid Deletion đối soát trước upload và ACK sau local commit; (I) request/report/audit đúng scope, structured request, minh bạch hai chiều, browser session/CSRF, không lưu secret/activity trong Web Storage/IndexedDB/service worker cache, no-store phản hồi nhạy cảm, dọn UI khi logout, log/error sanitize; (J) Privacy Quality Gate cho RAM/IPC/API/transport/browser/logs và field lồng nhau, 30 case 2D.3 theo review, Q4/Q5 OPEN.

Phê duyệt inventory/ngữ nghĩa, KHÔNG đóng băng JSON/OpenAPI/IPC message schema, tên trường vật lý, loại token, endpoint mới, HTTP error cụ thể, Named Pipe vs localhost, fingerprint, policy signing key/rotation, WSS re-auth protocol, DNS attribution/upstream, batch ACK semantics, clock proof, retry window, cache/log TTL, quota checkpoint/reconcile/đồng thời/reset hoặc cách xử lý phần vượt. Mọi ứng viên metadata chỉ triển khai nếu cần thiết và kiểm kê purpose/location/recipient/access/protection/retention/deletion; không thêm trường/type ActivityEvent. 2D.2 cached remaining quota giữ nguyên: mỗi thiết bị offline chỉ dùng số dư hợp lệ đã lưu trừ usage local chưa tính, không có ngân sách chung do nhiều máy offline, không tái cấp số dư do restart/lùi đồng hồ; Q1/Q2/NT6/visibility/retention/Hybrid không bị nới lỏng. Không cam kết RAM không bao giờ xuất hiện trong pagefile/crash dump hoặc xóa tuyệt đối dữ liệu do trình duyệt/OS/người dùng tự lưu. Phạm vi hạ tầng và xác nhận giảng viên tại II.4 vẫn là điều kiện; provider thực tế review 2D.4. Không mở rộng phạm vi thu thập, theo dõi ẩn hoặc thực thi lệnh tùy ý.

Trạng thái lịch sử tại thời điểm duyệt 2D.3 (đã được cập nhật bởi các review sau): II.9 PARTIAL — 2D.1–2D.3 A–J approved; 2D.4 pending at that time. II.9 và toàn bộ Nguyên tắc II chưa được phê duyệt; III–V/Constitution/Spec/Plan chưa ratify toàn bộ. Q1–Q5 OPEN; II.4 vẫn có điều kiện xác nhận giảng viên. Chỉ dữ liệu giả lập trong lab có đồng ý. Không implementation, CI, deploy, test hoặc speckit-analyze.

## II-2D.4 scope constraints
Owner duyệt Review 2D.4 A–J với điều chỉnh phạm vi E theo ý kiến nguyên văn. (A) Railway Cloud Lab (FastAPI/Uvicorn, cùng source Local/LAN, dữ liệu giả lập, không public DB); (B) SQLite + SQLAlchemy trên Persistent Volume, bảo vệ DB/WAL/SHM, kiểm tra persistence/redeploy và retention/Hybrid Deletion; (C) biến môi trường cho khóa Server, ưu tiên đánh giá Sealed Variables, không hardcode/ghi log/đưa khóa vào SQLite, Git hoặc build image, kiểm soát quyền runtime/deploy và rotation; (D) Railway Edge kết thúc TLS tại endpoint public, Agent xác minh TLS>=1.2/CA/hostname/expiry/pin trên HTTPS/WSS thực tế, không coi Edge TLS là bằng chứng mã hóa end-to-end tới FastAPI, audit IP từ proxy tin cậy, rotation chờ Plan; (E) điều chỉnh ngoài phạm vi như bên dưới; (F) không Cloud Backup/Restore UI/API/job, người triển khai chịu trách nhiệm bản sao/snapshot và restore gate; (G) DNS Resolver chỉ nhận truy vấn được phép cần phân giải, không đính kèm định danh OGK hoặc dữ liệu dư thừa, không fallback trái phạm vi, chưa chọn resolver/upstream, kiểm tra NT6/SafeSearch/Q3; (H) CA nhận metadata cấp chứng chỉ, dùng tên miền chung không chứa định danh trẻ, CT logs và thời hạn CA là đặc tính hạ tầng, pin rotation chưa chốt; (I) GitHub private, Actions và registry chỉ source/tài liệu/build/fixture giả lập, quyền tối thiểu, không secret hoặc dữ liệu hoạt động thật trong Git/log/cache/artifact, dependency có version/hash phù hợp, không telemetry trái phép; (J) inventory provider và luồng dữ liệu, phân định trách nhiệm, Quality Gate, Q4/Q5 OPEN. Không tự chọn gói/vùng/domain Railway, DNS provider, TTL, khóa/token/pin rotation, cơ chế quota, hoặc thêm dịch vụ ngoài phạm vi.

Điều chỉnh E — Railway Logs và retention của provider: Owner ghi rõ “Không cần quan tâm đến \"E — Railway Logs và retention của provider\"”. Ghi nhận E là OUT OF SCOPE theo ý kiến Owner: không đưa quản trị, giám sát, cấu hình, đo thời hạn lưu, hoặc yêu cầu kiểm thử retention nội bộ Railway Logs thành chức năng hay gate nghiệm thu riêng của OGK; không chọn gói dựa trên retention log, không yêu cầu chứng minh xóa log do provider tự sinh. Chỉ giữ ghi chú minh bạch rằng provider có thể xử lý metadata/log theo chính sách riêng, không tuyên bố không có log hoặc đã xóa vật lý. Điều chỉnh này KHÔNG bãi bỏ II.1–II.8, NT2/F3/F4/F5, 2D.1–2D.3, hoặc nghĩa vụ không phát tán dữ liệu cấm: OGK vẫn sanitize stdout/stderr/build log/error, không ghi raw request/response, credential/key, activity/report/audit vào log vận hành; AuditEntry nghiệp vụ F4 giữ nguyên; giảm dữ liệu nhạy cảm trong URL/header và kiểm soát lookup do Backend tạo. Không triển khai log forwarding bên thứ ba. Các biện pháp kiểm soát dữ liệu do OGK phát sinh thuộc scope sản phẩm, không phải quản lý log của Railway. Case 2D.4-15 và -16 chỉ kiểm tra phần dữ liệu/log/lưu lượng do OGK kiểm soát; case 2D.4-17 loại khỏi nghiệm thu (OUT OF SCOPE, không PASS). Case 2B-08 và các yêu cầu log trước đây được hiểu theo phạm vi OGK kiểm soát, không yêu cầu kiểm chứng TTL hoặc truy xuất log nội bộ Railway. Retention dữ liệu nghiệp vụ 90 ngày và các TTL Q4 khác không đổi.

Cloud Backup vẫn không thuộc MVP. Persistent Volume là lưu trữ chính. Không tự bật backup chứa activity hoặc tạo backup service. Người triển khai chịu trách nhiệm bản sao hạ tầng, quyền, retention/xóa và restore gate; chỉ đưa database phục hồi vào hoạt động khi xác minh generation/cutoff hiện hành từ nguồn tin cậy không rollback cùng snapshot, áp dụng retention và chống hồi sinh; không chứng minh được thì không phục hồi activity cũ. Test bằng stale synthetic fixture, không xây tính năng restore. Không cam kết xóa vật lý tuyệt đối khỏi provider/SSD/bản sao.

Trạng thái lịch sử tại thời điểm duyệt 2D.4 — II.9 PARTIAL: 2D.1–2D.4 đã hoàn tất review từng nhóm và Owner duyệt phạm vi A–J (2D.4 E ngoài phạm vi theo Owner); chờ vòng tổng kết/phê duyệt II.9 riêng. KHÔNG tự phê duyệt toàn bộ II.9, Nguyên tắc II, III–V hoặc Constitution/Spec/Plan. Q1–Q5 OPEN, II.4 vẫn có điều kiện xác nhận giảng viên (PaaS/DNS và phạm vi hạ tầng). Chỉ dữ liệu giả lập trong lab có đồng ý. Chưa xác minh Railway Project/gói/vùng/domain/backup/permissions hoặc DNS provider thực tế; GitHub private đã xác minh, Actions permissions/cache chưa xác minh. Không implementation, CI, deploy, test hoặc speckit-analyze.

## III-3A–3D — Owner approval of III.1–III.13 (2026-12-07)

**Historical approval snapshot:** III.1–III.13 individual approvals preserved; whole III subsequently ratified at III-FINAL-RATIFICATION. All technical dependencies remain open.

III.1–III.13 (Review 3A–3D) APPROVED BY OWNER — principle and design directions only; whole Principle III NOT RATIFIED, pending separate Final Ratification; IV–V and whole Constitution NOT RATIFIED.

Existing tasks unchanged and unchecked. Apply approved III.1–III.13 design directions and clause-level planned checks in traceability.md only after dependent Q/Plan/instructor/safety gates. No test files created or run. Do not enable lock/enforcement before relevant NT6/visibility/scope gate; review actual Windows lab separately. Preserve TDD and PQG.

I–II prior approvals preserved; II.4 conditional on instructor confirmation; Q1–Q5 OPEN; no Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, IPC mechanism, DNS provider, lock implementation or quota algorithm selected. No activation, runtime PASS, implementation, CI/deploy/release or official speckit-analyze authorized. All safety and privacy gates remain applicable; dependent scope BLOCKED until resolved.

## III-FINAL-RATIFICATION — Principle III (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## IV-4A–4D — Owner approval of IV.1–IV.16 (2026-12-07)

**Historical approval snapshot:** individual IV approvals preserved; whole IV subsequently ratified by IV-FINAL-RATIFICATION. The QA01 mapping correction, QA02 formatting and QA08 status annotation supersede only the erroneous document details; all original requirements and execution statuses remain.

IV.1–IV.16 (Review 4A–4D) APPROVED BY OWNER — principle and design directions only; whole Principle IV NOT RATIFIED, pending separate Final Ratification; V and whole Constitution NOT RATIFIED.

Preserve 90 unchecked tasks: 37 named RED, 37 named GREEN, 16 other. 41 MUST have paired tasks. T029/T042/T053/T070/T085 independent story demonstrations, T086 full regression, T087 official analyze/convergence after verifying supported installed commands, T088–T090 only after MUST pass. No new task or actual run; follow IV and Evidence Ledger after relevant approvals.

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope; R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, lock/IPC mechanism, DNS provider, quota algorithm, new tool or framework selection. Safety Gate and PQG both mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned review mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole IV, V, Constitution, Specification and Plan not approved as a whole.

## IV-FINAL-RATIFICATION — Principle IV (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## V-5A–5D — Owner approval of V.1–V.16 (2026-12-07)

**Historical approval snapshot:** individual clause approvals preserved; whole V subsequently ratified at V-FINAL-RATIFICATION. V.8/V.16 source constraints unchanged. Later V mapping additions are design follow-ups, not execution results.

V.1–V.16 (Review 5A–5D) APPROVED BY OWNER — principle and design directions only; whole Principle V NOT RATIFIED, pending separate Final Ratification; whole Constitution NOT RATIFIED.

90 tasks unchanged and unchecked. In future authorized work apply V.8 source file <=500 lines, function/method <=40 lines, small clear functions and reusable UI component/widget/template partials. T002/T004 setup/dependency and T086/T087 review/regression/convergence are existing links. Plan defines counting/verification method, not new task or tool selection. T088–T090 only after MUST pass.

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, lint tool or measurement protocol selected. Safety Gate and PQG mandatory; architecture review integrates with existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole V, Constitution, Specification and Plan not approved as a whole.

## V-FINAL-RATIFICATION — Principle V (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## FULL-CONSTITUTION-FINAL-RATIFICATION — Whole Constitution (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## II-4-INSTRUCTOR-CONFIRMATION (2026-12-07)

II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).

Baseline: `611e3cbab5a91605b725049854978d07037c28a6` (v0.1.25). v0.1.26 records satisfaction of the instructor-confirmation condition only. Railway PaaS/Persistent Volume may replace VPS Lab; external DNS Resolver may receive only permitted minimal DNS queries after local filtering, without attached child/device IDs, credentials or activity history. Existing synthetic consented lab scope, third-party data prohibition outside the approved boundary, encryption, retention and egress restrictions remain. No direct instructor correspondence was supplied; provenance is Owner attestation. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory.

## Q1-B — Owner approval (2026-12-07)

All six review items approved at design/acceptance-criteria level only; no exclusions or additional Owner comments. Baseline 5ddf23dc7e82ccf2b4ca16dda37b638c08f2380f; Constitution v0.1.26 unchanged.

- Q1-B01 Active Session Accounting: managed Windows session, foreground application and elapsed time since last input; no separate background process time or duplicate device time; no keystroke content, screenshots or window titles.
- Q1-B02 Idle Threshold: count first 300 seconds since last input while otherwise eligible; stop at 300 seconds, no retrospective refund; resume on input only when policy permits.
- Q1-B03 Time Source: monotonic elapsed time plus trusted-time cross-check; calendar time for schedule/day classification; clock rollback must not increase quota, renew grace or improperly reset period. Trusted-time protocol, reboot persistence/checkpoint and per-device quota persistence remain Q4/Q5/Plan dependencies. Record minimal technical anomaly, no new ActivityEvent type or field.
- Q1-B04 Warning System: remaining quota thresholds 10/5/1 minutes; omit thresholds already passed at initial short quota, no repeated unchanged warnings; if sync crosses multiple thresholds show current relevant warning only; valid extra time re-arms applicable thresholds. Fixed 60-second grace per Q1-A; no third-party personal activity notifications.
- Q1-B05 Windows Lifecycle: no quota accrual while locked, sleeping, hibernating, shut down, idle at threshold or outside managed account scope; no separate background process accrual. Grace countdown separate, no extra quota deduction; restricted time not counted as locked usage. NT6 exempt resource accounting remains Q1-D; grace behavior during sleep/recovery remains Q1-G and must not renew grace.
- Q1-B06 Acceptance Criteria: 60-minute stopwatch comparison absolute error <=30 seconds including lock/idle; idle 10 minutes counts first five only if otherwise eligible; lock 10 minutes and sleep 30 minutes excluded; rollback three hours does not increase quota; restart preserves accrued usage; no duplicate process accounting on one device; 15-minute quota warns at 10/5/1, 3-minute quota at 1; grace 60 seconds. Existing FR-016/017/018, AC-016/017/018 and T033/T039, T034/T040, T035/T041 preserved; all tests NOT RUN. No new normative IDs.

Q1-A instructor confirmation of lock-on-time interpretation still pending. Q1-C through Q1-H remain OPEN; Q1–Q5 OPEN; all R/S/QA/A blockers and Privacy/Safety/Architecture Quality Gates preserved. No physical/wire schema, Windows API, trusted-time protocol, quota algorithm or implementation selected. No code, CI/deploy, release, official Spec Kit execution or runtime PASS authorized.


## Shared verification (SC10–SC11)
Use the existing requirements checklist and Traceability as the common gate/test index; PRIVACY.md defines PQG criteria and Constitution defines Safety/Architecture criteria. A single execution may satisfy multiple mapped assertions only when each assertion, scope and evidence is explicitly recorded. Keep all task and case IDs, independent reviewer, native QA and hard gates. G1 CONDITIONAL/BLOCKED; G2/G3 NOT RUN. No test is marked passed by consolidation.


Q1-D–H Owner approved without amendments; Q1-A–H design complete, acceptance OPEN. See Constitution v0.1.29 and Plan Q1-D–H. Existing FR/AC/task mappings, blockers and gates unchanged; runtime NOT RUN.


T045/T050, T054/T062, T071/T078, T073/T080 — [Browser DNS synthetic evidence](../../docs/evidence/browser-dns.md). Native acceptance pending.

T054/T062, T072–T074/T079–T081, T077/T084 · [Góc của em · Windows dashboard](../../docs/evidence/child-dashboard-windows.md). T086 pending.

2026-12-21 · [Chính sách gia đình và hồ sơ trẻ](../../docs/evidence/family-policy.md) · T054/T062 (FR-003/AC-003), T059/T067 (FR-032/AC-032), T060/T068 (FR-033/AC-033), T061/T069 (FR-043/AC-043). Giữ nguyên trạng thái nghiệm thu.
