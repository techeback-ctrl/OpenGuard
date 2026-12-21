# Traceability & Acceptance Matrix

**21/12/2026 · T061/T069, FR/AC-043.** [Nguồn và khôi phục từng trường](../../server/static/policy_fields.js) → [kiểm tra giao diện](../../tests/integration/test_policy_field_browser.py), [quyền và kế thừa sau xuất bản](../../tests/integration/test_policy_inheritance.py), [biên bản](../../docs/evidence/family-policy.md#field-inheritance).

**21/12/2026 · T061/T069, T073/T080 · FR/AC-043, 027.** [Tổng hợp theo phạm vi](../../server/family_reports.py) và [biểu đồ](../../server/static/report_charts.js) → [kiểm thử quyền, xếp hạng và mốc xóa](../../tests/integration/test_family_reports.py), [kiểm thử Chrome](../../tests/integration/test_family_report_browser.py) và [biên bản](../../docs/evidence/parent-dashboard-integration/README.md#family-trends).

**21/12/2026 · T054/T062, T061/T069 · FR/AC-003, 043.** [Menu phụ huynh](../../server/workspace.py) và [hiển thị yêu cầu](../../server/static/workspace.js) → [kiểm tra Chrome](../../tests/integration/test_family_overview.py) và [phân quyền trang yêu cầu](../../tests/integration/test_appeal_picker.py) → [biên bản](../../docs/evidence/parent-dashboard-integration/README.md#parent-navigation).

**21/12/2026 · T010/T021, T011/T022, T013/T024, T061/T069 · FR/AC-009, 041, 037, 043.** [Danh sách theo trẻ](../../server/static/profiles.js) và [ghép máy đã đặt tên](../../server/static/device_setup.js) → [kiểm thử trên Chrome](../../tests/integration/test_profile_list.py) → [biên bản](../../docs/evidence/parent-dashboard-integration/README.md#child-profile-list). Giữ nguyên phạm vi quyền và các điều kiện nghiệm thu.

**21/12/2026 · T054/T062, T061/T069, T073/T080, T075/T082, T077/T084 · FR/AC-003, 043, 027, 029, 034.** [Tổng quan gia đình](../../server/static/family.js) và [cập nhật tại chỗ](../../server/static/live_views.js) → [kiểm thử Chrome](../../tests/integration/test_family_overview.py) → [biên bản](../../docs/evidence/parent-dashboard-integration/README.md#family-overview-live). Giữ các gate đang mở.

**21/12/2026 · T054/T062 · FR-003/AC-003.** [Duyệt ứng dụng trực tiếp từ yêu cầu của trẻ](../../docs/evidence/app-appeal-direct.md). Giữ nguyên trạng thái nghiệm thu.

**21/12/2026 · T010/T021, T014/T025, T086.** FR/AC-009, 038 · [Tên miền chính, ghép nối và kiểm tra chứng chỉ](../../docs/evidence/README.md#cloud-primary-domain). Giữ ràng buộc tên miền và pin của máy đã ghép.

**21/12/2026 · T010/T021, T061/T069, T073/T080, T076/T083.** FR/AC-009, 043, 027, 030 · [Ghép đúng máy đã đặt tên, dùng tên trong các trang theo quyền và đối chiếu lược đồ](../../docs/evidence/README.md#named-devices). Giữ nguyên UUID và dữ liệu hoạt động của máy đã ghép.

**21/12/2026 · T055/T063, T061/T069.** FR/AC-010, 043 · [Đồng hồ theo thiết bị](../../docs/evidence/README.md#dashboard-countdown). Kiểm thử Chrome qua HTTPS cục bộ với heartbeat giả lập. Chưa nghiệm thu Windows thật.

**21/12/2026 · T055/T063, T061/T069 · FR/AC-010, 043.** [Nhóm máy thu gọn và đồng hồ từng máy](../../server/static/family.js) → [kiểm thử tương tác và tín hiệu](../../tests/integration/test_family_overview.py) → [biên bản](../../docs/evidence/parent-dashboard-integration/README.md#compact-family).

**21/12/2026 · T071/T078, T073/T080, T086.** FR/AC-002, 026, 027 · [Nguồn ứng dụng, DNS, đồng bộ và hai bảng Top 10](../../docs/evidence/windows-report-events.md). Chỉ xác minh trong lab với phiên giả lập và tiến trình Windows thật.

**21/12/2026 · T031/T037, T033/T039, T034/T040, T035/T041, T086.** FR/AC-014, 016, 017, 018. [Đếm thời gian Windows khi mất mẫu, khóa máy và mở lại](../../docs/evidence/windows-stable-quota.md). Chưa nghiệm thu phiên Windows thật trên máy ghép nối.

**21/12/2026 · T044/T049, T045/T050, T054/T062, T086.** FR/AC-021, 022, 023, 003. [Chính sách ngoại lệ và popup Windows](../../docs/evidence/windows-quota-exceptions.md). Chưa xác nhận kết thúc tiến trình theo AC-022.

> **Phạm vi nghiệm thu 16/12/2026** · [OpenGuard Kids trên Railway](../../docs/final/README.md) · Một máy Windows 11 x64 của trẻ, phụ huynh dùng trình duyệt qua mạng khác, Server trên Railway. Local/LAN phục vụ hồi quy. Chưa triển khai Cloud và chưa đạt C01–C14. [Bảng đo](../../docs/final/windows11-cloud.csv). C01–03 gắn US1, C04 gắn US2, C05 và C09 gắn US4, C06–07 gắn US3, C08 và C11 gắn US5. C10, C12–14 kiểm tra xuyên các story và T086–087.

**P4 bàn giao · PARTIAL.** T029, T042, T053, T070, T085, T086 và T087. [Bốn tình huống và FR/AC](../../docs/evidence/final-product-acceptance.md#bốn-tình-huống-trong-một-lần-chạy-core) → [luồng Core](../../tests/integration/test_product_journey.py) → [video và phép đo](../../docs/evidence/final-product-acceptance.md#video-từ-core-và-hai-phiên-web). Ghi nhận phạm vi loopback. Giữ nguyên các điều kiện nghiệm thu độc lập và Windows.

**P1 và P3 bàn giao.** T009/T020, T010/T021, T014/T025, T015/T026, T016/T027 và T086. FR/AC-008, 042, 009, 038, 039 và 040. [Hợp đồng](contracts/interfaces.md#vòng-đời-service-với-core-lan) → [lớp Service](../../agent/service/scm.py) → [kiểm tra token trên Named Pipe](../../agent/service/ipc.py) → [bài thử](../../tests/integration/test_lan_scm_adapter.py) → [kết quả](../../docs/evidence/windows-agent-integration/README.md#vòng-đời-service-với-core-lan). Các ca này mô phỏng Win32 và SCM.

**P1, P2 và P4 bàn giao.** T010/T021, T016/T027, T031/T037, T035/T041, T056/T064, T057/T065, T076/T083 và T086. FR/AC-009, 040, 014, 018, 011, 012 và 030. Q2, Q4, Q5, 2D.2-06/09/18/19/28. [Quyết định](../../docs/decisions.md#l01--quyền-khởi-tạo-kho-một-lần-ngày-13-12-2026) → [hợp đồng](contracts/interfaces.md#mở-lại-kho-của-core-trong-lab) → [L01](../../PRIVACY.md#agent-sqlite-columns-in-the-lab) → [kho xác thực](../../agent/storage/credential_vault.py) → [khởi tạo](../../agent/service/components.py) → [bài thử](../../tests/integration/test_runtime_binding.py) → [kết quả Lab](../../docs/evidence/windows-agent-integration/README.md#quyền-khởi-tạo-kho-một-lần-trong-l01). Giữ điều kiện nghiệm thu độc lập và native.

**P1 và P3 bàn giao.** T009/T020, T010/T021, T014/T025, T016/T027 và T086. FR/AC-008, 042, 009, 038 và 040. Q4-B/D/E và 2C-08. [Hợp đồng](contracts/interfaces.md#đối-chiếu-chứng-chỉ-trong-core-lan-trước-khi-ghép) → [Core](../../agent/service/product.py) → [chuỗi chứng chỉ](../../agent/sync/server_bundle.py) → [thử sai pin và bộ dự phòng](../../tests/integration/test_core_server_bundle.py) → [kết quả](../../docs/evidence/windows-agent-integration/README.md#core-đối-chiếu-chứng-chỉ-trước-khi-ghi-kho). Giữ nguyên kiểm tra chứng chỉ khi kết nối HTTPS và WSS.

**P1 và P4 bàn giao.** T010/T021, T011/T022, T077/T084, T086. FR/AC-009, 041 và 034. M03, M12 và Q4-B/C. [Hợp đồng](contracts/interfaces.md#phân-biệt-biệt-danh-và-mã-hồ-sơ-khi-ghép-máy) → [tạo hồ sơ](../../server/templates/profile_form.html) → [đối chiếu mã hồ sơ](../../server/static/dashboard.js) → [ca trùng biệt danh](../../tests/integration/test_pairing_labels.py) → [kết quả](../../docs/evidence/family-onboarding/README.md#ghép-máy-khi-hồ-sơ-trùng-biệt-danh). Đổi biệt danh và ghi lịch sử đổi tên vẫn chưa được bật.

**P2 và P3 bàn giao.** T009/T020, T045/T050, T086. FR/AC-008, 042 và 023. Q3, Q4-I, 2D.2-29. [Hợp đồng](contracts/interfaces.md#đối-chiếu-dns-trong-một-phiên-windows) → [phép đo chỉ đọc](../../tools/windows_lab_dns.py) → [cài và gỡ giao diện](../../tests/lab/test_runtime.py) và [kiểm tra SCM riêng](../../tests/integration/test_scm_dns.py) → [phạm vi đã chạy](../../docs/evidence/network-safety-closure/README.md#đối-chiếu-dns-trong-phiên-cài-và-gỡ). Phép đo không kiểm tra khả năng lọc tên miền hay phục hồi sau khi đã đổi DNS.

**P1 và P3 bàn giao.** T009/T020, T014/T025 và T086. FR/AC-008, 038 và 042. [Hợp đồng](contracts/interfaces.md#đối-chiếu-máy-chủ-từ-trình-cài) → [trình cài](../../tools/lab_setup_ui.py) → [biểu mẫu](../../agent/tray/server_check.py) → [kiểm tra TLS ngoại tuyến](../../agent/sync/server_bundle.py) → [bằng chứng](../../docs/evidence/windows-agent-integration/README.md#đối-chiếu-server-ngoại-tuyến). Giữ nguyên điều kiện thử TLS qua mạng, ACL và tài khoản Standard User.

**P1, P3 và P4 bàn giao.** T009/T020, T010/T021, T014/T025, T045/T050, T046/T051, T071/T078 và T086. FR/AC-008, 042, 009, 038, 023, 024 và 026. [Hợp đồng](contracts/interfaces.md#kiểm-tra-cấu-hình-core-trước-khi-ghép) → [cấu hình cục bộ](../../agent/sync/lab_config.py), [khởi tạo Core](../../agent/service/product.py) và [ghép nối](../../agent/sync/credentials.py) → [kiểm thử trước khi ghép](../../tests/integration/test_core_preflight.py) → [kết quả và giới hạn](../../docs/evidence/windows-agent-integration/README.md#kiểm-tra-cấu-hình-core-trước-khi-ghép). Chưa nghiệm thu trên Windows.

**P1 và P4 bàn giao · T013/T024, T011/T022, T010/T021, T061/T069 và T086.** FR/AC-037, 041, 009 và 043, Q4-A/C, 2D.3-27 và 2D.3-28. [Hợp đồng kiểm tra phiên](contracts/interfaces.md#khi-quay-lại-thẻ-quản-lý-gia-đình) → [kiểm tra phiên trên Server](../../server/dashboard_ui.py) và [giao diện phụ huynh](../../server/static/dashboard.js) → [kiểm thử](../../tests/integration/test_dashboard_session.py) → [phạm vi kết quả](../../docs/evidence/family-onboarding/README.md#khi-quay-lại-thẻ-quản-lý-gia-đình). Chưa nghiệm thu trình duyệt trên thiết bị thật hay vòng đời phiên trên mọi trang.

**IV.9 và IV.15 · T001/QA06, T087.** [Biên bản công cụ](../../docs/evidence/spec-kit-activation/README.md#tích-hợp-vào-checkout) dẫn đến [kiểm tra bản cài và đường dẫn](../../tests/contract/test_spec_kit_checkout.py) cùng [đối chiếu FR/AC, task và trường dữ liệu](../../tests/contract/test_delivery_trace.py). Kết quả cục bộ bổ sung cho các bảng lịch sử bên dưới. Chưa có kết luận hội tụ hay nghiệm thu sản phẩm.

## Kiểm thử hiện có cho 41 yêu cầu bắt buộc

Dùng số AC để tra FR cùng số và cặp task trong ma trận gốc. Cột kiểm thử dưới đây dẫn tới mã có thể chạy theo từng môi trường, kể cả các bài cần Windows hoặc Linux cô lập. Các [tên dự kiến đã thay đổi](../../docs/evidence/spec-kit-activation/README.md#đối-chiếu-đường-dẫn-kiểm-thử-của-41-must) được lưu trong biên bản. Cột kết quả giữ nguyên các mốc lịch sử. Việc tìm thấy mã kiểm thử không xác nhận bài đã chạy hay AC đã đạt. Xem [biên bản từng lần chạy](../../docs/evidence/README.md) và [bốn tình huống trên Windows Client](../../docs/evidence/final-product-acceptance.md).

| Mã | Bài kiểm thử liên quan | Phần còn thiếu để nghiệm thu |
|---|---|---|
| `AC-001` | [startup_notice](../../tests/unit/test_startup_notice.py) · [visibility](../../tests/lab/test_visibility.py) · [notification_visibility](../../tests/unit/test_notification_visibility.py) · [inflight_decisions](../../tests/unit/test_inflight_decisions.py) · [product_ui](../../tests/unit/test_product_ui.py) · [windows_product](../../tests/integration/test_windows_product.py) · [native_quota](../../tests/unit/test_native_quota.py) | Cần quan sát khay hệ thống thật, khởi động và tự dừng khi mất hiển thị. |
| `AC-002` | [event_key_continuity](../../tests/integration/test_event_key_continuity.py) · [core_schema](../../tests/contract/test_core_schema.py) · [event_outbox](../../tests/unit/test_event_outbox.py) · [offline_sync](../../tests/integration/test_offline_sync.py) · [agent_inventory](../../tests/contract/test_agent_inventory.py) | Còn các nguồn hoạt động, nhật ký và lưu lượng ngoài SQLite. |
| `AC-003` | [event_key_continuity](../../tests/integration/test_event_key_continuity.py) · [windows_requests](../../tests/integration/test_windows_requests.py) · [request_retry](../../tests/unit/test_request_retry.py) · [request_recovery](../../tests/integration/test_request_recovery.py) · [dashboard_queue](../../tests/unit/test_dashboard_queue.py) · [startup_commands](../../tests/integration/test_startup_commands.py) · [child_consent](../../tests/integration/test_child_consent.py) · [product_journey](../../tests/integration/test_product_journey.py) · [product_lan](../../tests/integration/test_product_lan.py) · [request_activity](../../tests/integration/test_request_activity.py) · [quota_recovery](../../tests/integration/test_quota_recovery.py) · [requests](../../tests/integration/test_requests.py) · [requests_browser](../../tests/integration/test_requests_browser.py) · [requests_auth_browser](../../tests/integration/test_requests_auth_browser.py) | Chưa đo tác động lên máy trẻ sau khi duyệt từ máy khác. |
| `AC-004` | [app_rules](../../tests/unit/test_app_rules.py) · [windows_app_lab](../../tests/integration/test_windows_app_lab.py) · [requests_browser](../../tests/integration/test_requests_browser.py) | Thiếu thông báo chặn web, người đặt luật và phản hồi ngay tại nơi bị chặn. |
| `AC-005` | [child_view_freshness](../../tests/integration/test_child_view_freshness.py) · [report_parity](../../tests/integration/test_report_parity.py) · [dashboard_queue](../../tests/unit/test_dashboard_queue.py) · [child_consent](../../tests/integration/test_child_consent.py) · [product_journey](../../tests/integration/test_product_journey.py) · [product_lan](../../tests/integration/test_product_lan.py) · [report_ui](../../tests/integration/test_report_ui.py) · [audit](../../tests/integration/test_audit.py) · [activity_sources](../../tests/integration/test_activity_sources.py) | Cần đối chiếu lại hai vai trò sau khi máy trẻ mất mạng rồi kết nối lại. |
| `AC-006` | [dns_proxy](../../tests/integration/test_dns_proxy.py) · [product_journey](../../tests/integration/test_product_journey.py) · [quota_recovery](../../tests/integration/test_quota_recovery.py) · [app_rules](../../tests/unit/test_app_rules.py) · [categories](../../tests/unit/test_categories.py) · [dns_network](../../tests/integration/test_dns_network.py) | Chưa chứng minh các đường NT6 và kênh điều khiển khi Windows thực sự hạn chế mạng. |
| `AC-007` | [offline_sync](../../tests/integration/test_offline_sync.py) · [privacy_factory](../../tests/unit/test_privacy_factory.py) · [agent_inventory](../../tests/contract/test_agent_inventory.py) · [privacy_inventory](../../tests/contract/test_privacy_inventory.py) | Cần kiểm tra cả log, lưu lượng, đồng ý và gỡ cài đặt. |
| `AC-008` | [lan_scm_adapter](../../tests/integration/test_lan_scm_adapter.py) · [core_server_bundle](../../tests/integration/test_core_server_bundle.py) · [windows_dns_snapshot](../../tests/integration/test_windows_dns_snapshot.py) · [setup_server](../../tests/unit/test_setup_server.py) · [server_check_ui](../../tests/integration/test_server_check_ui.py) · [core_preflight](../../tests/integration/test_core_preflight.py) · [pairing_identity](../../tests/integration/test_pairing_identity.py) · [setup_sharing](../../tests/unit/test_setup_sharing.py) · [service_binding](../../tests/integration/test_service_binding.py) · [runtime](../../tests/lab/test_runtime.py) · [setup_recovery](../../tests/unit/test_setup_recovery.py) · [startup_notice](../../tests/unit/test_startup_notice.py) · [setup_preflight](../../tests/unit/test_setup_preflight.py) · [visibility](../../tests/lab/test_visibility.py) · [notification_visibility](../../tests/unit/test_notification_visibility.py) · [dashboard_queue](../../tests/unit/test_dashboard_queue.py) · [setup_lifecycle](../../tests/unit/test_setup_lifecycle.py) · [setup_ownership](../../tests/unit/test_setup_ownership.py) · [lab_setup](../../tests/unit/test_lab_setup.py) · [dashboard_lifecycle](../../tests/unit/test_dashboard_lifecycle.py) · [dashboard_process](../../tests/unit/test_dashboard_process.py) · [scm_security](../../tests/integration/test_scm_security.py) · [windows_native](../../tests/integration/test_windows_native.py) · [windows_product](../../tests/integration/test_windows_product.py) | Đã tách tiến trình ở CLI. Cần kiểm tra ba tiến trình, phiên, quyền và phục hồi Service trên Windows Client. |
| `AC-009` | [lan_scm_adapter](../../tests/integration/test_lan_scm_adapter.py) · [runtime_binding](../../tests/integration/test_runtime_binding.py) · [core_server_bundle](../../tests/integration/test_core_server_bundle.py) · [pairing_labels](../../tests/integration/test_pairing_labels.py) · [core_preflight](../../tests/integration/test_core_preflight.py) · [dashboard_session](../../tests/integration/test_dashboard_session.py) · [pairing_identity](../../tests/integration/test_pairing_identity.py) · [server_runtime](../../tests/integration/test_server_runtime.py) · [service_binding](../../tests/integration/test_service_binding.py) · [control_consent](../../tests/integration/test_control_consent.py) · [child_consent](../../tests/integration/test_child_consent.py) · [product_journey](../../tests/integration/test_product_journey.py) · [product_lan](../../tests/integration/test_product_lan.py) · [server_lan_flow](../../tests/integration/test_server_lan_flow.py) · [consent_reconnect](../../tests/integration/test_consent_reconnect.py) · [enrollment](../../tests/integration/test_enrollment.py) · [agent_credentials](../../tests/integration/test_agent_credentials.py) · [scm_product](../../tests/integration/test_scm_product.py) | Chưa ghép nối liên máy và cấp khóa ký chính sách cho Agent thật. |
| `AC-010` | [reconnect_policy](../../tests/integration/test_reconnect_policy.py) · [control_consent](../../tests/integration/test_control_consent.py) · [product_journey](../../tests/integration/test_product_journey.py) · [product_lan](../../tests/integration/test_product_lan.py) · [heartbeat](../../tests/integration/test_heartbeat.py) · [propagation](../../tests/integration/test_propagation.py) · [commands](../../tests/integration/test_commands.py) | Cần đo chu kỳ 60 giây trên mạng giữa hai máy. |
| `AC-011` | [runtime_binding](../../tests/integration/test_runtime_binding.py) · [reconnect_policy](../../tests/integration/test_reconnect_policy.py) · [startup_commands](../../tests/integration/test_startup_commands.py) · [core_storage_restart](../../tests/integration/test_core_storage_restart.py) · [inflight_decisions](../../tests/unit/test_inflight_decisions.py) · [device_revocation](../../tests/integration/test_device_revocation.py) · [control_consent](../../tests/integration/test_control_consent.py) · [product_journey](../../tests/integration/test_product_journey.py) · [product_lan](../../tests/integration/test_product_lan.py) · [quota_recovery](../../tests/integration/test_quota_recovery.py) · [commands](../../tests/integration/test_commands.py) · [dashboard_commands](../../tests/integration/test_dashboard_commands.py) · [windows_quota_native](../../tests/integration/test_windows_quota_native.py) | ACK trong lab chưa chứng minh lệnh có tác động thực sau dưới 5 giây. |
| `AC-012` | [runtime_binding](../../tests/integration/test_runtime_binding.py) · [event_key_continuity](../../tests/integration/test_event_key_continuity.py) · [windows_requests](../../tests/integration/test_windows_requests.py) · [request_retry](../../tests/unit/test_request_retry.py) · [request_recovery](../../tests/integration/test_request_recovery.py) · [core_storage_restart](../../tests/integration/test_core_storage_restart.py) · [product_lan](../../tests/integration/test_product_lan.py) · [consent_reconnect](../../tests/integration/test_consent_reconnect.py) · [offline_sync](../../tests/integration/test_offline_sync.py) · [quota_refresh_outage](../../tests/unit/test_quota_refresh_outage.py) · [deletion](../../tests/integration/test_deletion.py) | Cần mất mạng, khởi động lại và kiểm tra đồng bộ liên máy. |
| `AC-013` | [app_rules](../../tests/unit/test_app_rules.py) · [inflight_decisions](../../tests/unit/test_inflight_decisions.py) · [quota_refresh_outage](../../tests/unit/test_quota_refresh_outage.py) · [quota_engine](../../tests/unit/test_quota_engine.py) · [native_quota](../../tests/unit/test_native_quota.py) | Mốc 72 giờ dùng đồng hồ giả. Chưa quan sát thông báo và phục hồi thật. |
| `AC-014` | [runtime_binding](../../tests/integration/test_runtime_binding.py) · [core_storage_restart](../../tests/integration/test_core_storage_restart.py) · [product_journey](../../tests/integration/test_product_journey.py) · [quota_recovery](../../tests/integration/test_quota_recovery.py) · [quota_engine](../../tests/unit/test_quota_engine.py) · [quota_live](../../tests/integration/test_quota_live.py) · [quota_refresh_outage](../../tests/unit/test_quota_refresh_outage.py) | Thiếu demo 180 giây và 60 giây ân hạn trên hai thiết bị cùng hồ sơ. |
| `AC-015` | [reconnect_policy](../../tests/integration/test_reconnect_policy.py) · [quota_engine](../../tests/unit/test_quota_engine.py) · [dashboard_editor](../../tests/integration/test_dashboard_editor.py) · [dashboard_policy](../../tests/integration/test_dashboard_policy.py) | Chưa đo tác động trên Windows trong 5 giây từ lúc đổi ô lịch. |
| `AC-016` | [quota_engine](../../tests/unit/test_quota_engine.py) · [native_quota](../../tests/unit/test_native_quota.py) · [windows_quota_native](../../tests/integration/test_windows_quota_native.py) · [quota_timing](../../tests/integration/test_quota_timing.py) | Cần đo một giờ theo đồng hồ độc lập với phiên Windows thật. |
| `AC-017` | [windows_quota_native](../../tests/integration/test_windows_quota_native.py) · [product_journey](../../tests/integration/test_product_journey.py) · [quota_recovery](../../tests/integration/test_quota_recovery.py) · [quota_engine](../../tests/unit/test_quota_engine.py) · [native_quota](../../tests/unit/test_native_quota.py) | Cần quan sát cảnh báo 10, 5 và 1 phút, không phát bù mốc đã qua. |
| `AC-018` | [runtime_binding](../../tests/integration/test_runtime_binding.py) · [policy_confirmation](../../tests/unit/test_policy_confirmation.py) · [core_storage_restart](../../tests/integration/test_core_storage_restart.py) · [quota_engine](../../tests/unit/test_quota_engine.py) · [quota_refresh_outage](../../tests/unit/test_quota_refresh_outage.py) | Cần kiểm tra lùi giờ trên VM và nhật ký kỹ thuật tối thiểu. |
| `AC-021` | [app_rules](../../tests/unit/test_app_rules.py) · [windows_app_lab](../../tests/integration/test_windows_app_lab.py) | Kiểm tra nhận diện và đổi tên còn giới hạn ở ứng dụng thử. |
| `AC-022` | [inflight_decisions](../../tests/unit/test_inflight_decisions.py) · [product_journey](../../tests/integration/test_product_journey.py) · [quota_recovery](../../tests/integration/test_quota_recovery.py) · [windows_app_lab](../../tests/integration/test_windows_app_lab.py) · [app_rules](../../tests/unit/test_app_rules.py) · [windows_product](../../tests/integration/test_windows_product.py) | Thiếu ứng dụng thông thường, bảo vệ phiên ngoài phạm vi và NT6. |
| `AC-023` | [windows_dns_snapshot](../../tests/integration/test_windows_dns_snapshot.py) · [core_preflight](../../tests/integration/test_core_preflight.py) · [dns_network](../../tests/integration/test_dns_network.py) · [product_journey](../../tests/integration/test_product_journey.py) · [quota_recovery](../../tests/integration/test_quota_recovery.py) · [dns_proxy](../../tests/integration/test_dns_proxy.py) · [dns_service](../../tests/integration/test_dns_service.py) · [scm_dns](../../tests/integration/test_scm_dns.py) | Đã thử xung đột cổng tạm IPv4 và IPv6. Thiếu quy thuộc truy vấn theo phiên, cấu hình card mạng và hoàn nguyên trên Windows. |
| `AC-024` | [core_preflight](../../tests/integration/test_core_preflight.py) · [categories](../../tests/unit/test_categories.py) · [bootstrap](../../tests/unit/test_bootstrap.py) · [dns_proxy](../../tests/integration/test_dns_proxy.py) | 216 mục tổng hợp. Chưa kiểm chứng danh mục thực và chỉnh nhóm từ Dashboard. |
| `AC-025` | [dns_safesearch](../../tests/integration/test_dns_safesearch.py) · [dns_nslookup](../../tests/integration/test_dns_nslookup.py) · [dns_browser](../../tests/integration/test_dns_browser.py) | Chưa kiểm tra nhà cung cấp và trình duyệt được quản lý trên Client. |
| `AC-026` | [core_preflight](../../tests/integration/test_core_preflight.py) · [event_key_continuity](../../tests/integration/test_event_key_continuity.py) · [core_schema](../../tests/contract/test_core_schema.py) · [event_outbox](../../tests/unit/test_event_outbox.py) · [offline_sync](../../tests/integration/test_offline_sync.py) · [activity_sources](../../tests/integration/test_activity_sources.py) | Cần kiểm chứng miền đăng ký nhiều cấp và nguồn DNS thật. |
| `AC-027` | [reports](../../tests/integration/test_reports.py) · [report_parity](../../tests/integration/test_report_parity.py) · [product_journey](../../tests/integration/test_product_journey.py) · [reporting](../../tests/unit/test_reporting.py) · [report_ui](../../tests/integration/test_report_ui.py) · [report_browser](../../tests/integration/test_report_browser.py) | Cần đối chiếu dữ liệu đầu cuối với ứng dụng thực trên Client. |
| `AC-028` | [windows_product](../../tests/integration/test_windows_product.py) · [child_view_freshness](../../tests/integration/test_child_view_freshness.py) · [report_parity](../../tests/integration/test_report_parity.py) · [dashboard_queue](../../tests/unit/test_dashboard_queue.py) · [child_consent](../../tests/integration/test_child_consent.py) · [report_ui](../../tests/integration/test_report_ui.py) · [windows_native](../../tests/integration/test_windows_native.py) · [audit_browser](../../tests/integration/test_audit_browser.py) | Thiếu ảnh chụp dữ liệu lần đồng bộ cuối và phần đang chờ khi ngoại tuyến. |
| `AC-029` | [event_key_continuity](../../tests/integration/test_event_key_continuity.py) · [child_view_freshness](../../tests/integration/test_child_view_freshness.py) · [consent_retention](../../tests/integration/test_consent_retention.py) · [device_revocation](../../tests/integration/test_device_revocation.py) · [deletion](../../tests/integration/test_deletion.py) · [deletion_receipt_lifecycle](../../tests/integration/test_deletion_receipt_lifecycle.py) · [retention_scheduler](../../tests/unit/test_retention_scheduler.py) | Chưa kiểm tra xóa sau khởi động lại và khôi phục trên Client. |
| `AC-030` | [runtime_binding](../../tests/integration/test_runtime_binding.py) · [request_retry](../../tests/unit/test_request_retry.py) · [request_recovery](../../tests/integration/test_request_recovery.py) · [consent_retention](../../tests/integration/test_consent_retention.py) · [core_storage_restart](../../tests/integration/test_core_storage_restart.py) · [consent_reconnect](../../tests/integration/test_consent_reconnect.py) · [privacy_inventory](../../tests/contract/test_privacy_inventory.py) · [agent_inventory](../../tests/contract/test_agent_inventory.py) · [command_retention](../../tests/unit/test_command_retention.py) · [server_command_retention](../../tests/integration/test_server_command_retention.py) | Còn IPC, API, log, cấu hình, ACL và kiểm tra độc lập. |
| `AC-031` | [device_revocation](../../tests/integration/test_device_revocation.py) · [ownership](../../tests/integration/test_ownership.py) · [server_runtime](../../tests/integration/test_server_runtime.py) · [dashboard](../../tests/integration/test_dashboard.py) | Các thiết bị giả lập cùng máy. Chưa thử nhiều máy vật lý hoặc VM độc lập. |
| `AC-032` | [reconnect_policy](../../tests/integration/test_reconnect_policy.py) · [control_consent](../../tests/integration/test_control_consent.py) · [propagation](../../tests/integration/test_propagation.py) · [commands](../../tests/integration/test_commands.py) · [quota_live](../../tests/integration/test_quota_live.py) · [policy_confirmation](../../tests/unit/test_policy_confirmation.py) | Cần đo đến khi chính sách hoặc lệnh tác động lên hệ điều hành từ xa. |
| `AC-033` | [server_runtime](../../tests/integration/test_server_runtime.py) · [product_journey](../../tests/integration/test_product_journey.py) · [product_lan](../../tests/integration/test_product_lan.py) · [server_lan_flow](../../tests/integration/test_server_lan_flow.py) · [policy_integrity](../../tests/contract/test_policy_integrity.py) · [propagation](../../tests/integration/test_propagation.py) · [dashboard_policy](../../tests/integration/test_dashboard_policy.py) | Thiếu cấp và xoay khóa cho từng thiết bị thật. |
| `AC-034` | [pairing_labels](../../tests/integration/test_pairing_labels.py) · [audit_pagination](../../tests/integration/test_audit_pagination.py) · [server_runtime](../../tests/integration/test_server_runtime.py) · [child_view_freshness](../../tests/integration/test_child_view_freshness.py) · [dashboard_queue](../../tests/unit/test_dashboard_queue.py) · [device_revocation](../../tests/integration/test_device_revocation.py) · [child_consent](../../tests/integration/test_child_consent.py) · [product_journey](../../tests/integration/test_product_journey.py) · [product_lan](../../tests/integration/test_product_lan.py) · [server_lan_flow](../../tests/integration/test_server_lan_flow.py) · [audit](../../tests/integration/test_audit.py) · [audit_browser](../../tests/integration/test_audit_browser.py) · [audit_ipc](../../tests/unit/test_audit_ipc.py) | Chưa bao quát mọi đường ghi và nhật ký hiển thị trên Client. |
| `AC-035` | [server_runtime](../../tests/integration/test_server_runtime.py) · [parent_password](../../tests/unit/test_parent_password.py) · [parent_auth](../../tests/integration/test_parent_auth.py) · [parent_auth_browser](../../tests/integration/test_parent_auth_browser.py) | Còn đánh giá vận hành và giới hạn tần suất dưới tải. |
| `AC-037` | [dashboard_session](../../tests/integration/test_dashboard_session.py) · [child_consent](../../tests/integration/test_child_consent.py) · [server_lan_flow](../../tests/integration/test_server_lan_flow.py) · [parent_auth](../../tests/integration/test_parent_auth.py) · [parent_auth_browser](../../tests/integration/test_parent_auth_browser.py) · [child_web_session](../../tests/integration/test_child_web_session.py) | Cần kiểm tra mọi tuyến ghi và vòng đời phiên liên máy. |
| `AC-038` | [lan_scm_adapter](../../tests/integration/test_lan_scm_adapter.py) · [core_server_bundle](../../tests/integration/test_core_server_bundle.py) · [server_check_ui](../../tests/integration/test_server_check_ui.py) · [server_bundle_preflight](../../tests/integration/test_server_bundle_preflight.py) · [core_preflight](../../tests/integration/test_core_preflight.py) · [service_binding](../../tests/integration/test_service_binding.py) · [product_journey](../../tests/integration/test_product_journey.py) · [product_lan](../../tests/integration/test_product_lan.py) · [server_lan](../../tests/integration/test_server_lan.py) · [server_lan_flow](../../tests/integration/test_server_lan_flow.py) · [pin_rotation](../../tests/integration/test_pin_rotation.py) · [tls_loopback](../../tests/lab/test_tls_loopback.py) · [wss_wire](../../tests/lab/test_wss_wire.py) · [enrollment](../../tests/integration/test_enrollment.py) | Đã thử hai chứng chỉ cấp trước. Còn thu hồi pin, thay tập tin cậy trên Client và kiểm tra ngoài loopback. |
| `AC-039` | [lan_scm_adapter](../../tests/integration/test_lan_scm_adapter.py) · [pairing_identity](../../tests/integration/test_pairing_identity.py) · [audit_pagination](../../tests/integration/test_audit_pagination.py) · [child_view_freshness](../../tests/integration/test_child_view_freshness.py) · [device_revocation](../../tests/integration/test_device_revocation.py) · [control_consent](../../tests/integration/test_control_consent.py) · [child_consent](../../tests/integration/test_child_consent.py) · [refresh_deadline](../../tests/integration/test_refresh_deadline.py) · [consent_reconnect](../../tests/integration/test_consent_reconnect.py) · [device_auth](../../tests/contract/test_device_auth.py) · [agent_credentials](../../tests/integration/test_agent_credentials.py) · [enrollment](../../tests/integration/test_enrollment.py) | Chưa thử vòng đời gỡ, thu hồi và ghép lại trên máy thật. |
| `AC-040` | [lan_scm_adapter](../../tests/integration/test_lan_scm_adapter.py) · [runtime_binding](../../tests/integration/test_runtime_binding.py) · [core_server_bundle](../../tests/integration/test_core_server_bundle.py) · [event_key_continuity](../../tests/integration/test_event_key_continuity.py) · [crypto](../../tests/unit/test_crypto.py) · [child_consent](../../tests/integration/test_child_consent.py) · [product_lan](../../tests/integration/test_product_lan.py) · [consent_reconnect](../../tests/integration/test_consent_reconnect.py) · [pin_rotation](../../tests/integration/test_pin_rotation.py) · [field_migration](../../tests/contract/test_field_migration.py) · [windows_credentials](../../tests/integration/test_windows_credentials.py) · [server_runtime](../../tests/integration/test_server_runtime.py) | Còn kiểm tra sai bộ khóa, xoay khóa và khôi phục trên máy khác. |
| `AC-041` | [two_roles](../../tests/integration/test_two_roles.py) · [dashboard_policy](../../tests/integration/test_dashboard_policy.py) · [enrollment](../../tests/integration/test_enrollment.py) · [pairing_labels](../../tests/integration/test_pairing_labels.py) · [dashboard_session](../../tests/integration/test_dashboard_session.py) · [child_view_freshness](../../tests/integration/test_child_view_freshness.py) · [report_parity](../../tests/integration/test_report_parity.py) · [device_revocation](../../tests/integration/test_device_revocation.py) · [control_consent](../../tests/integration/test_control_consent.py) · [child_consent](../../tests/integration/test_child_consent.py) · [ownership](../../tests/integration/test_ownership.py) · [report_ui](../../tests/integration/test_report_ui.py) · [deletion](../../tests/integration/test_deletion.py) | Chưa kiểm tra đủ ma trận vai trò và tài nguyên cho mọi tuyến. |
| `AC-042` | [lan_scm_adapter](../../tests/integration/test_lan_scm_adapter.py) · [core_server_bundle](../../tests/integration/test_core_server_bundle.py) · [windows_dns_snapshot](../../tests/integration/test_windows_dns_snapshot.py) · [setup_server](../../tests/unit/test_setup_server.py) · [server_check_ui](../../tests/integration/test_server_check_ui.py) · [server_bundle_preflight](../../tests/integration/test_server_bundle_preflight.py) · [core_preflight](../../tests/integration/test_core_preflight.py) · [setup_sharing](../../tests/unit/test_setup_sharing.py) · [service_binding](../../tests/integration/test_service_binding.py) · [runtime](../../tests/lab/test_runtime.py) · [setup_recovery](../../tests/unit/test_setup_recovery.py) · [setup_preflight](../../tests/unit/test_setup_preflight.py) · [setup_lifecycle](../../tests/unit/test_setup_lifecycle.py) · [setup_ownership](../../tests/unit/test_setup_ownership.py) · [lab_setup](../../tests/unit/test_lab_setup.py) · [windows_native](../../tests/integration/test_windows_native.py) · [scm_security](../../tests/integration/test_scm_security.py) · [scm_product](../../tests/integration/test_scm_product.py) | Thiếu tài khoản Standard User trên Client, gỡ và kiểm tra hoàn nguyên. |
| `AC-043` | [dashboard_session](../../tests/integration/test_dashboard_session.py) · [reports](../../tests/integration/test_reports.py) · [dashboard_browser](../../tests/integration/test_dashboard_browser.py) · [requests_browser](../../tests/integration/test_requests_browser.py) · [ownership](../../tests/integration/test_ownership.py) | Đã có viewport di động. Cần kiểm tra thiết bị thật và thao tác với luật ứng dụng. |
| `AC-044` | [audit_pagination](../../tests/integration/test_audit_pagination.py) · [core_storage_restart](../../tests/integration/test_core_storage_restart.py) · [audit](../../tests/integration/test_audit.py) · [server_runtime](../../tests/integration/test_server_runtime.py) · [offline_sync](../../tests/integration/test_offline_sync.py) · [parent_auth](../../tests/integration/test_parent_auth.py) | Đã đối chiếu các trang trên dữ liệu cố định. Còn thay đổi đồng thời giữa hai lần đọc và giới hạn tần suất toàn Server. |

FR-019/AC-019, FR-020/AC-020 và FR-036/AC-036 nằm trong T088–T090, chỉ bắt đầu sau khi mọi MUST đạt. Cộng giờ bằng ADD15 chưa chứng minh tính năng thưởng sau khi hoàn thành nhiệm vụ.

## FR-010 và FR-011 — Heartbeat và hàng đợi lệnh

AC-010, T055/T063 và AC-011, T056/T064. [Xác thực danh sách](../../tests/unit/test_heartbeat_clock.py), [HTTPS và WSS thật trong lab](../../tests/integration/test_commands.py) và [kết quả đo](../../docs/evidence/heartbeat-policy-sync/README.md#tóm-tắt-lệnh-chờ). Không xem thông tin trong heartbeat là bằng chứng lệnh đã áp dụng.

## Q2 — Mất kết nối trong lúc làm mới phiên thiết bị

FR-012/AC-012 (T057/T065), FR-013/AC-013 (T058/T066), FR-014/AC-014 (T031/T037). [Bài kiểm thử](../../tests/unit/test_quota_refresh_outage.py) · [biên bản](../../docs/evidence/offline-refresh/README.md). Đồng hồ giả, quota và cache SQLite thật, mất mạng, hết hạn, phản hồi đến muộn, từ chối hoặc mất phạm vi. Còn thiếu kiểm tra người dùng có nhận được thông báo và tác động thực tế trên Windows.

## P4 bàn giao — Dữ liệu Agent

T076/T083, FR-030/AC-030 và T057/T065, FR-012/AC-012. [Kiểm thử kho thật với Windows mô phỏng](../../tests/contract/test_agent_inventory.py) đối chiếu [các cột Agent](../../PRIVACY.md#agent-sqlite-columns-in-the-lab) và [biên bản](../../docs/evidence/privacy-inventory/README.md#agent-lab). Phần liên quan 2D.2-30 và DM02/03/06. Không nâng kết quả kiểm thử cục bộ thành nghiệm thu PQG.

## Đối chiếu biên nhận lệnh sau mất kết nối

FR-011/AC-011 (T056/T064), FR-029/AC-029 (T075/T082), FR-030/AC-030 (T076/T083). [Biên thời gian và dữ liệu sai phạm vi](../../tests/unit/test_command_retention.py), [WSS sau khi quá hạn](../../tests/integration/test_commands.py) và [kết quả](../../docs/evidence/command-retention/README.md). Kiểm tra phần metadata đồng bộ L08 tại Agent. Chưa nghiệm thu vòng đời phía Server hoặc tác động lên ứng dụng và kết nối của Windows.

## P3 bàn giao — Thành phần trong wheel

T002 và T086 hỗ trợ T046/T051, FR-024/AC-024. [Kiểm tra metadata](../../tests/unit/test_bootstrap.py) và [kiểm tra sau khi cài](../../tests/lab/check_installed_wheel.py) chứng minh gói chứa mã DNS cùng danh mục 216 miền tổng hợp. [Kết quả và giới hạn](../../docs/evidence/wheel-install/README.md). Hiệu lực chặn trên Windows, chất lượng danh mục thực và bộ cài cuối còn mở.

## P1 bàn giao — Server chạy ở tiến trình riêng

[test_server_runtime.py](../../tests/integration/test_server_runtime.py) · [bằng chứng và giới hạn](../../docs/evidence/server-runtime/README.md). Các cặp FR/AC dưới đây chỉ được kiểm tra một phần bằng dữ liệu tổng hợp.

| FR và AC | Task | Quan sát |
|---|---|---|
| 038, 040, 033 | T014/T025, T016/T027, T060/T068 | HTTPS/WSS loopback, CA sai, khóa lưu trữ dùng trùng, chữ ký hai thiết bị và khởi động lại cùng khóa |
| 009, 003, 011 | T010/T021, T054/T062, T056/T064 | Ghép hai thiết bị, duyệt lại cùng yêu cầu, nhận một lần 900 giây ở nhật ký lệnh giả lập |
| 027, 034 | T073/T080, T077/T084 | Đếm truy vấn theo phạm vi, lịch sử hồ sơ, hai chính sách, yêu cầu và lệnh sau khởi động lại |

## M12 — Bằng chứng thực thi luồng tạo hồ sơ

[tests/integration/test_ownership.py](../../tests/integration/test_ownership.py) · [biên bản và giới hạn](../../docs/evidence/family-onboarding/README.md). Các dòng dưới đây bổ sung đường dẫn chạy thực tế, giữ nguyên tiêu chí nghiệm thu và ID.

| FR và AC | Task | Hành vi đã kiểm tra trong Lab |
|---|---|---|
| 009, 031, 041 | T010/T021, T011/T022 | Hai hồ sơ, hai phụ huynh, chọn đúng trẻ, mã một lần và từ chối truy cập chéo |
| 035, 037 | T012/T023, T013/T024 | CLI với schema 11, đăng nhập bằng mật khẩu, Origin, CSRF, thu hồi phiên |
| 040, 034 | T016/T027, T077/T084 | Biệt danh và nhóm tuổi được mã hóa, giao dịch có nhật ký, cùng bản ghi trên kênh phụ huynh và thiết bị |

> Activity/Audit Final Integration Closure — [implementation and evidence](../../docs/evidence/activity-audit-integration/README.md#final-integration-closure--implementation-checkpoint-2026-12-12). FR-002/003/026 (AC-002/003/026; T054/T062/T071/T078) → test_request_activity.py, transactional events, retry/rollback/forgery; FR-037 (AC-037; T013/T024, M02) → test_child_web_session.py, test_child_web_browser.py, test_child_web_ipc.py, test_windows_product.py; FR-029 (AC-029; T075/T082) → test_deletion_receipt_lifecycle.py and existing deletion/report tests; FR-034 (AC-034; T077/T084) → retained scoped audit and independent receipt TTL. Hosted results cover Linux (540 passed, 26 skipped, 11 warnings at d4ad5fe), Windows loopback (340 passed at 04c0208) and SCM (six passed at 4615c65). Actual client and independent acceptance remain open.

**Windows Agent scoped integration trace:** FR-009 -> test_agent_credentials.py/test_windows_credentials.py; FR-001/004/005/008/042 -> test_setup_ipc.py/test_product_ui.py/test_windows_product.py/test_scm_product.py; FR-011/038/040/044 -> test_managed_commands.py/test_managed_quota.py and credential vault tests. [Receipt](../../docs/evidence/windows-agent-integration/README.md). Core hosted GREEN; full product AC remains OPEN.


**Child request scoped trace (core executed; final pending):** FR-003/AC-003/T054,T062 -> test_requests.py (both kinds, owner, duplicate, atomic effect/audit), test_requests_browser.py (child/parent UI), test_requests_auth_browser.py (actual parent login, device request, WSS ACK), test_windows_requests.py/test_request_ipc.py (scoped native IPC); FR-027/028/043 and F4/F5 integration. [Receipt](../../docs/evidence/child-request-approval/README.md). Core 498 Linux PASS, no formal AC elevated before final evidence.


**Parent Authentication (pending execution):** FR-035/AC-035/T012,T023 and FR-037/AC-037/T013,T024 map to test_parent_password.py, test_parent_auth.py, test_parent_auth_browser.py (real HTTPS, SQLite, Argon2id, Chromium). See [receipt](../../docs/evidence/parent-authentication/README.md). No primary acceptance marked PASS before CI and review.


**Verified scoped Dashboard result:** 8e8dc9e Linux 479/Windows 280 PASS, including actual Chromium mobile pairing/editor/remote ACK. FR-009/010/011/014/015/021/023/027/031/032/033/034/041/043 scoped Lab evidence, not complete product AC; FR-035/037 remain next. See [receipt](../../docs/evidence/parent-dashboard-integration/README.md).

**Parent Dashboard integration scope (execution pending):** FR-009/010/031/041 -> test_dashboard.py; FR-014/015/021/023/032/033/034 -> test_dashboard_policy.py + test_dashboard_editor.py; FR-011/043 -> test_dashboard_commands.py + test_dashboard_browser.py; FR-027 -> test_dashboard_reports.py. See [actual implementation and pending evidence](../../docs/evidence/parent-dashboard-integration/README.md). No primary AC status elevated before exact-source test results; independent acceptance remains open.

**Latest scoped evidence:** [03d6cd0](https://github.com/techeback-ctrl/OpenGuard/commit/03d6cd025b7123509dcc2a3c92ac47bb48efc94c) PASS 465 Linux/269 Windows/5 SCM. FR-006/023/024/025 remain PARTIAL; active DNS process recovery and owned port-53 rollback now verified. Physical Windows Client gates remain in [final acceptance](../../docs/evidence/final-product-acceptance.md). Historical planned tables are not current runtime receipts.

## Scoped runtime trace — 2026-12-11

See [Network Safety evidence](../../docs/evidence/network-safety-closure/README.md) and [Quota timing](../../docs/evidence/native-quota-timing/README.md) for actual logs at a6b7543. PARTIAL means hosted Lab tests PASS, not a formal product AC pass. No FR/AC/task IDs added. Existing reviewed case tables are historical planned mappings.

| FR / AC / Tasks | Actual test paths | Scoped result / limit |
|---|---|---|
| FR-006 / AC-006 / T030,T036 | `tests/integration/test_dns_network.py`, `test_windows_service_dns.py`, `test_scm_dns.py` | NT6 school/server routes, safe stop and preserved HTTPS/WSS in synthetic Lab PASS; actual OS emergency dependencies OPEN |
| FR-023 / AC-023 / T045,T050 | `tests/integration/test_dns_proxy.py`, `test_dns_service.py`, `test_dns_existing_session.py`, `test_dns_network.py`, `test_dns_nslookup.py`, `test_scm_dns.py` | UDP/TCP 50/50 and 0/20, TTL, IPv6, owned sessions and demand-start SCM restart PASS; new crash/port collision rollback pending; actual DNS adapter changes, per-account attribution and wider enforcement OPEN |
| FR-024 / AC-024 / T046,T051 | `tests/unit/test_categories.py` | 216 unique neutral entries, 6 groups x 36 and default policy PASS; production catalog and final review OPEN |
| FR-025 / AC-025 / T047,T052 | `tests/integration/test_dns_safesearch.py`, `test_dns_nslookup.py`, `test_dns_browser.py` | DNS CNAME, nslookup, isolated Chromium synthetic SafeSearch PASS; actual managed-browser/provider content filtering OPEN |


> **CURRENT BASELINE — Constitution v0.1.34 · 2026-12-08 (design only).** [Decision Log: current status](../../docs/decisions.md#current-baseline--2026-12-08). Approved design commit [3a8a3f0](https://github.com/techeback-ctrl/OpenGuard/commit/3a8a3f00db535ac1f1323942fb690995e078f279). I–V/I-01, SC01–SC16, Q1–Q5 design (42/42 groups), SP01–SP07 approved; II.4 instructor confirmation satisfied by Owner attestation; SS03 Safe Lock design selected. 44 FR / 44 AC / 90 tasks (41 MUST, 1 SHOULD, 2 BONUS); 0/90 completed. Q1–Q5 acceptance dependencies and R/S/QA/A blockers OPEN; G1 CONDITIONAL/BLOCKED for dependent scope, G2/G3 and product acceptance NOT RUN. P1 official Spec Kit activation BLOCKED/not executed. No new physical/wire freeze, implementation/CI/deploy/release authorization. Historical snapshots apply only where not superseded; do not reopen approved decisions. [Handover](../../AGENTS.md) · [Integrator plan](../../specs/001-openguard-kids-mvp/plan.md#integration-execution-order).

> **Historical amendment snapshot (superseded as to status) v0.1.27 (SC01–SC16):** [Owner decision](https://github.com/techeback-ctrl/OpenGuard/blob/001-openguard-kids-mvp/docs/decisions.md). Independent daily quota per managed device supersedes Q5 B shared budget and offline aggregate-overrun semantics. ADD15 targets selected authorized device. Existing conflicting draft mappings/tests require reconciliation, retain IDs and blockers; no acceptance claimed. No staffing/time design constraint. Cutoff retained pending Q4. SS03 unresolved; Q1–Q5 OPEN; all gates unchanged; no implementation authorized.


**Historical controlling status — Constitution v0.1.26 (2026-12-07):** II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). Full Constitution I–V and I-01 remain ratified at principle/design level only. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory. Earlier II.4 conditional/pending wording in historical decisions, clause annotations, mappings and receipts is superseded ONLY for the instructor confirmation condition; all substantive boundaries, mapping rows and remaining blockers are unchanged. Confirmation is reported by Owner, not independently verified with instructor.

**Historical approval snapshot (2026-12-07):** PRINCIPLE II (II.1–II.10) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; II-FINAL-RATIFICATION); II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION). II.9.1–II.9.10 prior approval preserved. Q1–Q5 OPEN; PRINCIPLE III (III.1–III.13 and Review 3A–3D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; III-FINAL-RATIFICATION); PRINCIPLE IV (IV.1–IV.16 and Review 4A–4D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; IV-FINAL-RATIFICATION); PRINCIPLE V (V.1–V.16 and Review 5A–5D) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; V-FINAL-RATIFICATION); FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.26). Specification/Plan not approved as a whole. No physical/wire schema, new TTL, provider, mechanism or quota algorithm freeze. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit remain mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083 and 111 applicable 2D cases NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime test, official speckit-analyze, CI/deploy/release authorized. II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).  Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. Specification and Plan remain NOT APPROVED as a whole. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, line-count protocol, lint tool or measurement protocol selected. PQG and Safety Gate mandatory; AQ01–AQ10 integrated into existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned mappings, AC-030 and T076/T083 NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized.

Earlier dated review/approval snapshots and verbatim decisions are historical. Prior pending/unapproved wording about II.9, whole II and whole III is superseded only as to Owner principle/design approval by II-2D-FINAL-RATIFICATION, II-FINAL-RATIFICATION, III-3A–3D and III-FINAL-RATIFICATION. All prior decisions, dependencies and exclusions remain unchanged; current approval follows docs/decisions.md. Earlier pending wording for individual IV clauses and whole IV is superseded only as to principle/design approval by IV-4A–4D and IV-FINAL-RATIFICATION; all technical conditions and NOT RUN statuses remain. Earlier pending wording for V clauses and whole V in all dated review/approval sections is historical, superseded only as to principle/design approval by V-5A–5D and V-FINAL-RATIFICATION. I–IV approvals and all technical conditions, exclusions and NOT RUN statuses remain. FULL CONSTITUTION (I–V and I-01) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; FULL-CONSTITUTION-FINAL-RATIFICATION; v0.1.25). Earlier dated review/approval snapshots (including V-FINAL-RATIFICATION and the CP summary), verbatim Owner decisions and earlier validation receipts are historical and retained unchanged; their whole-Constitution pending/not-ratified wording is superseded only by FULL-CONSTITUTION-FINAL-RATIFICATION for principle/design approval. All other conditions, exclusions, technical blockers and execution statuses remain in force.
## Ma trận FR, AC và task

Với mỗi MUST, cả hai task cùng dẫn tới các tệp kiểm thử chính bên dưới. Tra [chỉ mục theo AC](#kiểm-thử-hiện-có-cho-41-yêu-cầu-bắt-buộc) để xem các bài bổ sung và phạm vi thiếu. Với SHOULD và BONUS, tên tệp vẫn là dự kiến. Cột Result lưu trạng thái tại lần ghi nhận tương ứng. NOT RUN trong cột này không loại trừ kết quả Lab ghi sau đó trong [sổ bằng chứng](../../docs/evidence/README.md).

| Requirement | Đề bài | Mức | Story | Acceptance | Test files | Tasks | Result |
|---|---|---|---|---|---|---|---|
| FR-001 | NT1, F5 | MUST | US1 | AC-001 | `tests/lab/test_visibility.py` | T007, T018 | NOT RUN |
| FR-002 | NT2, F3 | MUST | US5 | AC-002 | `tests/unit/test_event_outbox.py`, `tests/contract/test_core_schema.py`, `tests/integration/test_offline_sync.py` | T071, T078 | NOT RUN |
| FR-003 | NT3 | MUST | US4 | AC-003 | `tests/integration/test_requests.py` | T054, T062 | NOT RUN |
| FR-004 | NT4 | MUST | US3 | AC-004 | `tests/unit/test_app_rules.py`, `tests/integration/test_windows_app_lab.py`, `tests/integration/test_requests_browser.py` | T043, T048 | NOT RUN |
| FR-005 | NT5 | MUST | US5 | AC-005 | `tests/integration/test_report_parity.py` | T072, T079 | NOT RUN |
| FR-006 | NT6 | MUST | US2 | AC-006 | `tests/unit/test_app_rules.py`, `tests/integration/test_dns_proxy.py`, `tests/integration/test_product_journey.py` | T030, T036 | PARTIAL — hosted Lab PASS; final OPEN |
| FR-007 | Danh mục cấm, tr.2 | MUST | US1 | AC-007 | `tests/unit/test_privacy_factory.py`, `tests/contract/test_agent_inventory.py`, `tests/integration/test_offline_sync.py` | T008, T019 | NOT RUN |
| FR-008 | 2.2 | MUST | US1 | AC-008 | `tests/lab/test_runtime.py` | T009, T020 | NOT RUN |
| FR-009 | 2.3 enrollment | MUST | US1 | AC-009 | `tests/integration/test_enrollment.py` | T010, T021 | NOT RUN |
| FR-010 | 2.3 heartbeat | MUST | US4 | AC-010 | `tests/integration/test_heartbeat.py` | T055, T063 | NOT RUN |
| FR-011 | 2.3 WebSocket, F4 | MUST | US4 | AC-011 | `tests/integration/test_commands.py` | T056, T064 | NOT RUN |
| FR-012 | 2.3 offline | MUST | US4 | AC-012 | `tests/integration/test_offline_sync.py` | T057, T065 | NOT RUN |
| FR-013 | 2.3 policy expiry | MUST | US4 | AC-013 | `tests/unit/test_quota_engine.py`, `tests/unit/test_quota_refresh_outage.py`, `tests/unit/test_app_rules.py` | T058, T066 | NOT RUN |
| FR-014 | F1 quota | MUST | US2 | AC-014 | `tests/unit/test_quota_engine.py`, `tests/integration/test_quota_live.py`, `tests/integration/test_quota_recovery.py` | T031, T037 | NOT RUN |
| FR-015 | F1 schedule | MUST | US2 | AC-015 | `tests/unit/test_quota_engine.py`, `tests/integration/test_dashboard_policy.py`, `tests/integration/test_reconnect_policy.py` | T032, T038 | NOT RUN |
| FR-016 | F1 active time | MUST | US2 | AC-016 | `tests/unit/test_quota_engine.py`, `tests/unit/test_native_quota.py`, `tests/integration/test_windows_quota_native.py` | T033, T039 | NOT RUN |
| FR-017 | F1 warnings | MUST | US2 | AC-017 | `tests/unit/test_quota_engine.py`, `tests/integration/test_product_journey.py`, `tests/integration/test_windows_quota_native.py` | T034, T040 | NOT RUN |
| FR-018 | F1 clock rollback | MUST | US2 | AC-018 | `tests/unit/test_quota_engine.py`, `tests/unit/test_policy_confirmation.py`, `tests/unit/test_quota_refresh_outage.py` | T035, T041 | NOT RUN |
| FR-019 | F1 nhóm ứng dụng | SHOULD | US2 | AC-019 | `tests/unit/test_category_quota.py` | T088 | NOT RUN |
| FR-020 | F1 thưởng giờ | BONUS | US4 | AC-020 | `tests/integration/test_rewards.py` | T089 | NOT RUN |
| FR-021 | F2 app rules | MUST | US3 | AC-021 | `tests/unit/test_app_rules.py`, `tests/integration/test_windows_app_lab.py` | T044, T049 | NOT RUN |
| FR-022 | F2 blocked app | MUST | US3 | AC-022 | `tests/unit/test_app_rules.py`, `tests/integration/test_windows_app_lab.py` | T044, T049 | NOT RUN |
| FR-023 | F2 DNS | MUST | US3 | AC-023 | `tests/integration/test_dns_proxy.py`, `tests/integration/test_dns_service.py`, `tests/integration/test_dns_network.py` | T045, T050 | PARTIAL — hosted Lab PASS; final OPEN |
| FR-024 | F2 categories | MUST | US3 | AC-024 | `tests/unit/test_categories.py` | T046, T051 | PARTIAL — hosted Lab PASS; final OPEN |
| FR-025 | F2 SafeSearch | MUST | US3 | AC-025 | `tests/integration/test_dns_safesearch.py`, `tests/integration/test_dns_nslookup.py`, `tests/integration/test_dns_browser.py` | T047, T052 | PARTIAL — hosted Lab PASS; final OPEN |
| FR-026 | F3 schema | MUST | US5 | AC-026 | `tests/unit/test_event_outbox.py`, `tests/contract/test_core_schema.py`, `tests/integration/test_offline_sync.py` | T071, T078 | NOT RUN |
| FR-027 | F3 dashboard | MUST | US5 | AC-027 | `tests/integration/test_reports.py` | T073, T080 | NOT RUN |
| FR-028 | F3 child UI | MUST | US5 | AC-028 | `tests/integration/test_report_ui.py`, `tests/integration/test_child_view_freshness.py`, `tests/integration/test_windows_product.py` | T074, T081 | NOT RUN |
| FR-029 | F3 retention/deletion | MUST | US5 | AC-029 | `tests/integration/test_deletion.py` | T075, T082 | NOT RUN |
| FR-030 | F3 PRIVACY.md | MUST | US5 | AC-030 | `tests/contract/test_privacy_inventory.py` | T076, T083 | [PARTIAL, Server SQLite 2D.1-02/20](../../docs/evidence/privacy-inventory/README.md), [protected columns](../../docs/evidence/private-fields/README.md). Privacy gate OPEN |
| FR-031 | F4 data model | MUST | US1 | AC-031 | `tests/integration/test_ownership.py` | T011, T022 | NOT RUN |
| FR-032 | F4 propagation | MUST | US4 | AC-032 | `tests/integration/test_propagation.py` | T059, T067 | NOT RUN |
| FR-033 | F4 integrity | MUST | US4 | AC-033 | `tests/contract/test_policy_integrity.py` | T060, T068 | NOT RUN |
| FR-034 | F4 audit | MUST | US5 | AC-034 | `tests/integration/test_audit.py` | T077, T084 | NOT RUN |
| FR-035 | F5 parent auth | MUST | US1 | AC-035 | `tests/unit/test_parent_password.py`, `tests/integration/test_parent_auth.py` | T012, T023 | NOT RUN |
| FR-036 | F5 TOTP | BONUS | US1 | AC-036 | `tests/integration/test_totp.py` | T090 | NOT RUN |
| FR-037 | F5 session | MUST | US1 | AC-037 | `tests/integration/test_parent_auth.py`, `tests/integration/test_child_web_session.py`, `tests/integration/test_parent_auth_browser.py` | T013, T024 | NOT RUN |
| FR-038 | F5 TLS | MUST | US1 | AC-038 | `tests/lab/test_tls_loopback.py`, `tests/integration/test_pin_rotation.py`, `tests/integration/test_server_lan.py` | T014, T025 | NOT RUN |
| FR-039 | F5 device identity | MUST | US1 | AC-039 | `tests/integration/test_enrollment.py`, `tests/integration/test_agent_credentials.py`, `tests/integration/test_device_revocation.py` | T015, T026 | NOT RUN |
| FR-040 | F5 storage | MUST | US1 | AC-040 | `tests/unit/test_crypto.py`, `tests/contract/test_field_migration.py` | T016, T027 | [PARTIAL, Server Lab encryption and rollback](../../docs/evidence/private-fields/README.md). Key lifecycle and independent acceptance OPEN |
| FR-041 | F5 RBAC/IDOR · hai vai trò theo phạm vi điều chỉnh | MUST | US1 | AC-041 | `tests/integration/test_ownership.py` | T011, T022 | AC-041 điều chỉnh cho hai vai trò. Xem thêm ba ca tích hợp trong chỉ mục AC-041. Đề bài gốc ba vai trò chưa đạt. |
| FR-042 | F5 local privilege | MUST | US1 | AC-042 | `tests/lab/test_runtime.py` | T009, T020 | NOT RUN |
| FR-043 | 2.2 dashboard | MUST | US4 | AC-043 | `tests/integration/test_dashboard_browser.py`, `tests/integration/test_requests_browser.py`, `tests/integration/test_reports.py` | T061, T069 | NOT RUN |
| FR-044 | 2.2 server/cache | MUST | US1 | AC-044 | `tests/integration/test_core_storage_restart.py`, `tests/integration/test_audit.py`, `tests/integration/test_parent_auth.py` | T017, T028 | NOT RUN |

## I-01
- FR-001 / AC-001 / T007, T018. [Kiểm thử cửa sổ Windows](../../tests/integration/test_taskbar_status.py) và [kiểm thử khay](../../tests/unit/test_notification_visibility.py) kiểm tra X thu về khay, nút – thu nhỏ và không tự bật lại. Chỉ mất khả năng nhìn thấy biểu tượng do che khuất không làm mất phiên. F5 áp dụng khi không còn dấu hiệu hợp lệ.
- FR-008 / AC-008 / T009, T020: Core Service + Status UI + Child Dashboard; đúng quyền, phiên và recovery. FR-007/042 giữ nguyên an toàn, ACL, gỡ bình thường.
- 44 FR/AC và 90 task giữ nguyên ID; mọi runtime acceptance NOT RUN.

## II-07 — partial approval
- F3 / FR-029 / AC-029 / T075, T082: II.7 được Owner duyệt (90 ngày tính từ ts; hiển thị expiry/countdown; parent xóa chủ động; auto-retention server/agent, offline/startup). II.8/Q4 và II.10/Q5 vẫn đang thảo luận, không ratify phương án generation hoặc metric tên miền. ID giữ nguyên; mọi acceptance NOT RUN.

## II-10 — MVP approval
- F2/F3 / FR-027 / AC-027 / T073, T080: thống kê số truy vấn DNS theo tên miền; tách thời lượng ứng dụng, không suy diễn thời lượng website/lượt truy cập/số trang xem. Owner duyệt MVP; tiêu chí Top 10 chờ Q5. NOT RUN. II.8/Q4 vẫn mở.

## II-08 — Hybrid approval
- F3 / FR-029 / AC-029 / T075, T082; FR-012 offline sync: Hybrid generation + cutoff; bảo toàn dữ liệu mới đáng tin, reject dữ liệu cũ/không xác minh, test race/clock/backup/ACK. Q4 chi tiết OPEN. NOT RUN.

## II-2A — approved
- FR-002/026 / AC-002/026 / T071,T078: cases 2A-01–14, strict schema and source minimization; FR-016/AC-016/T033,T039 (foreground, lock/idle), FR-021/AC-021/T044,T049 (hash), FR-023/AC-023 (DNS normalization cross-check).
- FR-007 / AC-007 / T008,T019: 2A-15–22 privacy audit and safe errors. Cases refine existing ACs, all NOT RUN.

## II-2C — approved test case mapping
| Case | Acceptance expected | AC | Test task |
|---|---|---|---|
| 2C-01 | Mật khẩu dưới 10 ký tự bị từ chối | AC-035 | T012 |
| 2C-02 | DB chỉ giữ Argon2id hash mật khẩu, không raw | AC-035 | T012 |
| 2C-03 | 5 lần đăng nhập sai khóa 15 phút | AC-035 | T012 |
| 2C-04 | Rate limit theo IP hoạt động | AC-035 | T012 |
| 2C-05 | Session hết hạn 12h bị từ chối | AC-037 | T013 |
| 2C-06 | Logout thu hồi session server-side | AC-037 | T013 |
| 2C-07 | Thao tác ghi thiếu CSRF bị từ chối | AC-037 | T013 |
| 2C-08 | TLS pin sai bị từ chối, không downgrade | AC-038 | T014 |
| 2C-09 | Access token quá 15 phút bị từ chối | AC-039 | T015 |
| 2C-10 | Refresh token đã thu hồi bị từ chối | AC-039 | T015 |
| 2C-11 | DB copy thiếu khóa không đọc được field đã mã hóa | AC-040 | T016 |
| 2C-12 | Ciphertext bị sửa không giải mã thành công | AC-040 | T016 |
| 2C-13 | Parent A không truy cập Child B | AC-041 | T011 |
| 2C-14 | Child-view không sửa policy | AC-041 | T011 |
| 2C-15 | Child-view không xóa activity | AC-041 | T011 |
| 2C-16 | Standard User không ghi config/cache | AC-042 | T009 |
| 2C-17 | Thiếu khóa không fallback plaintext | AC-040 | T016 |
| 2C-18 | Refresh token cũ sau rotation không dùng lại | AC-039 | T015 |
| 2C-19 | Parity báo cáo ngày cùng dữ liệu đã đồng bộ | AC-005 | T072 |
| 2C-20 | Parity báo cáo tuần | AC-005 | T072 |
| 2C-21 | Parity Top 10 app | AC-027 | T073 |
| 2C-22 | Parity Top 10 DNS query, tiêu chí Q5 | AC-027 | T073 |
| 2C-23 | Cùng số liệu/lý do chặn | AC-005 | T072 |
| 2C-24 | Trẻ xem yêu cầu và phản hồi | AC-028 | T074 |
| 2C-25 | Cả hai xem audit đúng scope, đủ F4 fields | AC-034 | T077 |
| 2C-26 | Offline hiện trạng thái và last sync, local pending riêng | AC-028 | T074 |
| 2C-27 | Báo cáo hội tụ sau sync thành công | AC-005 | T072 |
| 2C-28 | Dữ liệu quá 90 ngày không xuất hiện hai bên | AC-029 | T075 |
| 2C-29 | Hybrid Deletion không hồi sinh dữ liệu/report cache | AC-029 | T075 |
| 2C-30 | Truy cập dữ liệu trẻ khác bị từ chối | AC-041 | T011 |

**Historical review snapshot — superseded as to II.9/Principle II approval:** All cases refine current AC/tasks (NOT RUN); II.4/II.9 pending, Q1–Q5 OPEN.

## II-2B — approved case mapping (conditional; NOT RUN)
| Case | Acceptance expected | AC | Test task |
|---|---|---|---|
| 2B-01 | Đồng bộ Agent chỉ đến OGK-Server Railway đã xác thực; không gửi token/event ngoài scope | AC-038 | T014 |
| 2B-02 | Redeploy BE giữ SQLite/WAL trên Persistent Volume; reconnect/idempotency; test Cloud Lab sau gate giảng viên | AC-012 | T057 |
| 2B-03 | TLS/pin đúng, sai hoặc chứng chỉ không hợp lệ: reject khi sai, không downgrade | AC-038 | T014 |
| 2B-04 | DNS bị chặn xử lý cục bộ, không forward đến resolver | AC-023 | T045 |
| 2B-05 | DNS được phép phân giải đúng bằng resolver đã cấu hình; Q3 fixture | AC-023 | T045 |
| 2B-06 | DNS query không đính kèm child_id/device_id/fingerprint/credential/history từ OGK | AC-023 | T045 |
| 2B-07 | Dependency/source/traffic review không truyền telemetry ngoài phạm vi | AC-007 | T008 |
| 2B-08 | Log, lỗi, build output, URL/header và egress do OGK kiểm soát không được làm lộ token/key/history hoặc nội dung bị cấm; kiểm tra cấu hình triển khai cần thiết trong phạm vi được duyệt, không kiểm tra/quản lý retention hay log nội bộ Railway (2D.4 E OUT OF SCOPE) | AC-007 | T008 |
| 2B-09 | Field nhạy cảm trong SQLite mã hóa AES-256-GCM, thiếu khóa không plaintext | AC-040 | T016 |
| 2B-10 | Không có chức năng Cloud Backup/Restore trong MVP; operator review snapshot; stale fixture restore gate không hồi sinh activity đã xóa/hết hạn, không rollback generation/cutoff | AC-029 | T075 |
| 2B-11 | OGK từ chối kết nối ra ngoài allowlist; không fallback trái phạm vi | AC-007 | T008 |
| 2B-12 | Egress không ảnh hưởng ngoại lệ an toàn/giáo dục, test NT6 an toàn lab | AC-006 | T030 |

**Historical review snapshot — superseded as to II.9/Principle II approval:** 2B-10 adjusted to operator restore gate and no backup feature; existing II.7/II.8 tests retained. All 12 cases refine existing AC/tasks. II.9 and Q1–Q5 open; instructor confirmation pending.

## II-2D.1 — reviewed Server cases (NOT RUN)
| Case | Acceptance expected | AC | Test task |
|---|---|---|---|
| 2D.1-01 | SQLAlchemy Models khớp inventory từng field | AC-030 | T076 |
| 2D.1-02 | SQLite sau migration không có cột nghiệp vụ chưa duyệt; kiểm kê metadata vật lý | AC-030 | T076 |
| 2D.1-03 | ActivityEvent đúng 7 field/9 type | AC-026 | T071 |
| 2D.1-04 | Không lưu mật khẩu thô | AC-035 | T012 |
| 2D.1-05 | Mã ghép sai/hết hạn/đã dùng bị từ chối | AC-009 | T010 |
| 2D.1-06 | Ghép sai child scope bị từ chối | AC-009 | T010 |
| 2D.1-07 | Session hết hạn/thu hồi không dùng được | AC-037 | T013 |
| 2D.1-08 | Refresh token cũ bị từ chối | AC-039 | T015 |
| 2D.1-09 | Heartbeat chỉ trạng thái cần thiết, không lịch sử theo dõi | AC-010 | T055 |
| 2D.1-10 | Kiểm tra version/integrity policy | AC-033 | T060 |
| 2D.1-11 | DB copy thiếu khóa không đọc field ENC | AC-040 | T016 |
| 2D.1-12 | Không tạo index/bản sao plaintext field ENC | AC-040 | T016 |
| 2D.1-13 | Cross-child/parent truy cập bị từ chối | AC-041 | T011 |
| 2D.1-14 | Retry không tạo event trùng | AC-012 | T057 |
| 2D.1-15 | Audit actor, timestamp, IP, old/new, scope đúng | AC-034 | T077 |
| 2D.1-16 | Xóa activity 90 ngày từ ts | AC-029 | T075 |
| 2D.1-17 | Hybrid không hồi sinh dữ liệu cũ | AC-029 | T075 |
| 2D.1-18 | Không báo xóa hoàn tất trước ACK đầy đủ | AC-029 | T075 |
| 2D.1-19 | Kiểm tra DB/WAL/SHM không chứa plaintext cấm và xóa an toàn; không cam kết xóa vật lý tuyệt đối | AC-029 | T075 |
| 2D.1-20 | Quality Gate reject field thiếu mục đích/retention/quyền hoặc chưa duyệt | AC-030 | T076 |
| 2D.1-21 | Redeploy Railway giữ dữ liệu hợp lệ trên volume sau gate giảng viên | AC-012 | T057 |
| 2D.1-22 | Không có feature Cloud Backup/Restore; operator restore gate | AC-029 | T075 |

**Historical review snapshot — superseded as to II.9/Principle II approval:** Historical Q5 B quota scope (superseded by SC02), AC-014/T031,T037 and AC-010/012/027/029 cross-checks remain blocked for algorithm/semantics and Q4/Q1/Q2 as applicable. No new FR/AC/task IDs. II.9 partial.

## II-2D.2 — reviewed Agent cases (NOT RUN)
| Case | Acceptance expected | AC | Test task |
|---|---|---|---|
| 2D.2-01 | ProgramData ACL đúng phạm vi, gồm DB/WAL/SHM/secret/log/temp | AC-042 | T009 |
| 2D.2-02 | Standard User không ghi DB/config | AC-042 | T009 |
| 2D.2-03 | Standard User không đọc trực tiếp DB/secret theo ACL thiết kế | AC-042 | T009 |
| 2D.2-04 | Child Dashboard chỉ nhận dữ liệu đúng scope qua IPC | AC-008 | T009 |
| 2D.2-05 | Phiên Windows ngoài binding không bị thu thập hoạt động | AC-008 | T009 |
| 2D.2-06 | DPAPI theo danh tính Service giải mã được qua restart | AC-040 | T016 |
| 2D.2-07 | Copy DPAPI blob sang máy khác không giải mã bằng thông tin thông thường | AC-040 | T016 |
| 2D.2-08 | Không có refresh token thô trong DB/log | AC-039 | T015 |
| 2D.2-09 | Mất khóa AES/DPAPI không fallback plaintext, báo lỗi minh bạch | AC-040 | T016 |
| 2D.2-10 | Policy sai integrity/scope bị từ chối | AC-033 | T060 |
| 2D.2-11 | Policy version rollback trái phép bị từ chối | AC-033 | T060 |
| 2D.2-12 | Policy cache offline tuân Q2 sau duyệt | AC-013 | T058 |
| 2D.2-13 | Local ActivityEvent đúng 7 field/9 type | AC-026 | T071 |
| 2D.2-14 | Dữ liệu cấm không lưu DB/log/outbox | AC-007 | T008 |
| 2D.2-15 | Mất Status UI dừng thu thập và hạn chế | AC-001 | T007 |
| 2D.2-16 | Mất mạng đệm sự kiện hợp lệ | AC-012 | T057 |
| 2D.2-17 | Retry cùng lô không tạo event trùng | AC-012 | T057 |
| 2D.2-18 | Restart sau send trước ACK phục hồi lô đúng, không đổi payload/key tùy tiện | AC-012 | T057 |
| 2D.2-19 | Restart không tự reset quota hoặc cấp lại snapshot | AC-014 | T031 |
| 2D.2-20 | Clock rollback không tăng quota | AC-018 | T035 |
| 2D.2-21 | Đổi máy online không nhận lại quota độc lập | AC-014 | T031 |
| 2D.2-22 | Nhiều máy offline: mỗi máy dùng số dư cục bộ hợp lệ của chính nó, không cấp lại; kiểm tra reconnect/idempotency, reset/expiry theo Q5/Q2 | AC-014 | T031 |
| 2D.2-23 | Retry add15 không cộng trùng, scope thiết bị được chọn theo SC02/Q5 | AC-011 | T056 |
| 2D.2-24 | Activity quá 90 ngày tự dọn offline/startup | AC-029 | T075 |
| 2D.2-25 | Hybrid generation/cutoff mới: xóa scope và vô hiệu lô cũ/cache | AC-029 | T075 |
| 2D.2-26 | Mất mạng sau commit xóa trước ACK: retry ACK không hồi sinh | AC-029 | T075 |
| 2D.2-27 | Báo cáo offline có last sync và local pending, không giả số dư live | AC-005 | T072 |
| 2D.2-28 | DB/WAL/SHM/log không chứa plaintext nhạy cảm bị cấm; kiểm tra xóa | AC-040 | T016 |
| 2D.2-29 | Gỡ Agent được ủy quyền bình thường, xử lý dữ liệu theo phạm vi đã duyệt | AC-042 | T009 |
| 2D.2-30 | Privacy Quality Gate kiểm kê field/tệp/metadata, reject mục chưa duyệt | AC-030 | T076 |

**Historical review snapshot — superseded as to II.9/Principle II approval:** 2D.2-22 updated per Owner: cached remaining quota per offline device; independent device budgets under SC02. Q5 algorithm/semantics open. No new FR/AC/task IDs. II.9 partial.

## II-2D.3 — reviewed transient/transport cases (NOT RUN)
| Case | Acceptance expected | AC | Test task |
|---|---|---|---|
| 2D.3-01 | PID/path chỉ xử lý tạm thời, không lịch sử/truyền Railway | AC-002 | T071 |
| 2D.3-02 | Hash executable đang kiểm tra chỉ phục vụ so khớp policy, không lịch sử hash | AC-021 | T044 |
| 2D.3-03 | Idle/lock không đọc nội dung người dùng | AC-016 | T033 |
| 2D.3-04 | IPC từ phiên Windows không được phép bị từ chối | AC-008 | T009 |
| 2D.3-05 | IPC vượt quyền/scope bị từ chối | AC-008 | T009 |
| 2D.3-06 | Mất Status UI dừng thu thập và hạn chế theo I-01 | AC-001 | T007 |
| 2D.3-07 | IPC không lộ token/key/raw DB | AC-008 | T009 |
| 2D.3-08 | DNS bị chặn không forward | AC-023 | T045 |
| 2D.3-09 | DNS được phép phân giải qua resolver đã cấu hình | AC-023 | T045 |
| 2D.3-10 | DNS không đính kèm định danh OGK hoặc metadata dư thừa | AC-023 | T045 |
| 2D.3-11 | Không gán DNS ngoài scope/không xác định cho trẻ; attribution cần Windows lab | AC-023 | T045 |
| 2D.3-12 | SafeSearch DNS hoạt động không đọc từ khóa tìm kiếm | AC-025 | T047 |
| 2D.3-13 | HTTPS/WSS kiểm tra TLS/CA/hostname/expiry/pin trước credential, reject sai | AC-038 | T014 |
| 2D.3-14 | Enrollment đúng/sai/hết hạn/dùng lại/sai scope | AC-009 | T010 |
| 2D.3-15 | Credential không trong URL/log/request error | AC-039 | T015 |
| 2D.3-16 | Refresh rotation: token cũ không dùng lại; recovery Q4 | AC-039 | T015 |
| 2D.3-17 | Heartbeat 60s đúng metadata cần thiết; không lịch sử heartbeat | AC-010 | T055 |
| 2D.3-18 | Offline cap = cached valid remaining trừ usage local chưa tính; không cấp lại snapshot | AC-014 | T031 |
| 2D.3-19 | Hai máy offline có quota độc lập; mỗi máy tuân cap riêng, không cấp lại hoặc đếm trùng | AC-014 | T031 |
| 2D.3-20 | Policy sai integrity/version/scope bị từ chối | AC-033 | T060 |
| 2D.3-21 | WSS credential hết hạn/thu hồi không tiếp tục quyền trái phép | AC-039 | T015 |
| 2D.3-22 | Command replay/expired không thực thi lại; add15 không cấp trùng | AC-011 | T056 |
| 2D.3-23 | ActivityEvent đúng 7 fields/9 types; strict scope/schema | AC-026 | T071 |
| 2D.3-24 | Retry cùng lô idempotent, không tạo sự kiện trùng | AC-012 | T057 |
| 2D.3-25 | Hybrid deletion không upload dữ liệu đã xóa, ACK sau commit | AC-029 | T075 |
| 2D.3-26 | Report parity/audit đúng scope và minh bạch hai chiều; audit AC-034/T077 | AC-005 | T072 |
| 2D.3-27 | Browser session/CSRF/revoke đúng quyền | AC-037 | T013 |
| 2D.3-28 | Browser no-store và không chủ động lưu secret/history nhạy cảm | AC-037 | T013 |
| 2D.3-29 | Log/error không lộ bí mật/dữ liệu cấm | AC-007 | T008 |
| 2D.3-30 | Privacy Quality Gate reject IPC/API/payload/metadata chưa kiểm kê hoặc chưa duyệt | AC-030 | T076 |

2D.3-26 additionally covers AC-034/T077. Q4/Q5/Plan and 2D.4 remain pending. All 30 cases refine existing AC/tasks; no new FR/AC/task IDs.

## II-2D.4 — final reviewed provider cases
| Case | Acceptance expected | AC | Task | State |
|---|---|---|---|---|
| 2D.4-01 | Xác nhận phạm vi Railway PaaS/DNS với giảng viên | AC-007 | T008 | NOT RUN |
| 2D.4-02 | Inventory provider/luồng dữ liệu, mục đích và trách nhiệm đầy đủ trong scope | AC-030 | T076 | NOT RUN |
| 2D.4-03 | Railway Compute chỉ xử lý fixture lab được phép | AC-007 | T008 | NOT RUN |
| 2D.4-04 | Build image không chứa DB hoạt động hoặc secret | AC-007 | T008 | NOT RUN |
| 2D.4-05 | SQLite/WAL đúng Persistent Volume | AC-012 | T057 | NOT RUN |
| 2D.4-06 | Redeploy giữ dữ liệu hợp lệ | AC-012 | T057 | NOT RUN |
| 2D.4-07 | Không public DB; chỉ scoped API | AC-041 | T011 | NOT RUN |
| 2D.4-08 | DB/WAL/SHM không có plaintext nhạy cảm trái quy định | AC-040 | T016 | NOT RUN |
| 2D.4-09 | Variables không hardcode key/secret | AC-040 | T016 | NOT RUN |
| 2D.4-10 | Đánh giá Sealed Variables/quyền build/runtime theo Plan | AC-040 | T016 | NOT RUN |
| 2D.4-11 | Rotation và thu hồi credential cũ theo Q4/Plan | AC-039 | T015 | NOT RUN |
| 2D.4-12 | HTTPS/WSS TLS và pin đúng trên connection thực tế | AC-038 | T014 | NOT RUN |
| 2D.4-13 | Pin mismatch bị từ chối, cập nhật pin được xác thực theo Plan | AC-038 | T014 | NOT RUN |
| 2D.4-14 | Audit IP không tin header client giả mạo | AC-034 | T077 | NOT RUN |
| 2D.4-15 | OGK log/error và dữ liệu gửi qua URL/header không lộ secret/activity; không audit log nội bộ Railway | AC-007 | T008 | NOT RUN |
| 2D.4-16 | Lookup do OGK Backend thực hiện không phát tán lịch sử hoạt động trái mục đích; không kiểm tra DNS log nội bộ Railway | AC-007 | T008 | NOT RUN |
| 2D.4-17 | OUT OF SCOPE theo Owner E — không kiểm thử/cấu hình/đo retention log nội bộ Railway | — | — | OUT OF SCOPE — NOT PASS |
| 2D.4-18 | Không có Cloud Backup UI/API/job | AC-029 | T075 | NOT RUN |
| 2D.4-19 | Stale synthetic snapshot restore gate không hồi sinh dữ liệu đã xóa | AC-029 | T075 | NOT RUN |
| 2D.4-20 | Resolver được kiểm kê theo policy và luồng dữ liệu; chưa chọn provider | AC-030 | T076 | NOT RUN |
| 2D.4-21 | DNS không forward truy vấn bị chặn, không gửi định danh OGK | AC-023 | T045 | NOT RUN |
| 2D.4-22 | Resolver lỗi không fallback trái phạm vi; giữ NT6; kiểm thử an toàn bằng fixture, không gọi thật 111/dịch vụ khẩn cấp | AC-023, AC-006 | T045, T030 | NOT RUN |
| 2D.4-23 | Tên miền cấp chứng chỉ không có định danh trẻ/thiết bị | AC-038 | T014 | NOT RUN |
| 2D.4-24 | Private GitHub và quyền truy cập tối thiểu; review config | AC-007 | T008 | NOT RUN |
| 2D.4-25 | Git history không có secret/dữ liệu trẻ thật | AC-007 | T008 | NOT RUN |
| 2D.4-26 | CI artifact/cache/log chỉ build/test fixture hợp lệ | AC-007 | T008 | NOT RUN |
| 2D.4-27 | CI permission tối thiểu; không chạy ngoài authorization | AC-007 | T008 | NOT RUN |
| 2D.4-28 | Registry/dependency được kiểm soát, không telemetry trái phạm vi | AC-007 | T008 | NOT RUN |
| 2D.4-29 | Trách nhiệm người triển khai và thu hồi quyền được ghi rõ | AC-030 | T076 | NOT RUN |
| 2D.4-30 | Quality Gate reject provider/data flow mới chưa kiểm kê/duyệt | AC-030 | T076 | NOT RUN |

**Historical review snapshot — superseded as to II.9/Principle II approval:** 2D.4-22 maps both AC-023/T045 (DNS) and AC-006/T030 (NT6 safety). 29 applicable cases NOT RUN; case 17 excluded, not a pass. Existing 44 FR/44 AC/90 tasks unchanged. Earlier 2B-08 and app-log controls apply only to OGK-controlled data; no provider log-retention gate. Final II.9 approval pending.

## II-2D-FINAL-DM — approved design disposition and traceability
**Historical review snapshot — superseded as to II.9/Principle II approval:** DM01–DM08 refine FR-030/AC-030/T076/T083. Preserve 44 FR, 44 AC, 90 unchecked tasks and 112 case IDs (111 applicable NOT RUN, 2D.4-17 OUT OF SCOPE). Existing 2D.1-01/-02/-20, 2D.2-30, 2D.3-30 and 2D.4-30 mappings remain. Verify no X fields in default MVP, required semantics not lost by M/C, no extra ActivityEvent field/type; dependent Q4/Q5/Plan and functional FR/AC apply. No new test ID or runtime PASS. II.9 subreviews 2D.1–2D.4, C01–C06 and DM01–DM08 approved separately; FINAL II.9 remains DISCUSSION OPEN / NOT APPROVED. M01–M13 design directions approved at the subsequent M review; detailed Q1–Q5/Plan gates still open. Canonical PRIVACY.md CP01–CP08 completed; PQG01–PQG12 design approved at the subsequent PQG review; actual gate evaluation and overall II.9/Principle II approval remain pending. Q1–Q5 OPEN; no physical schema, JSON/OpenAPI/IPC, TTL, resolver, key/pin rotation or quota algorithm selected. II.4 instructor confirmation conditional; synthetic consented lab only. No Cloud Backup/Restore; 2D.4 E Railway Logs/provider retention OUT OF SCOPE, preserve OGK-generated log sanitation, F4 audit and 90 days from ts. No implementation, test, CI, deployment or official speckit-analyze.

## II-2D-FINAL-M — M01–M13 approved design directions (2026-12-07)

| ID | Approved direction | Existing AC / tasks | Verification focus | State |
|---|---|---|---|---|
| M01 | Trạng thái xác thực và Rate Limit tối thiểu | AC-035/T012/T023 | Lần sai thứ năm, khóa 15 phút, restart, request đồng thời, rate-limit theo IP. | NOT RUN |
| M02 | Child-view qua Agent, Admin riêng | AC-031/T011/T022; AC-037/T013/T024; AC-041/T011/T022; AC-008/T009/T020; AC-042/T009/T020 | Truy cập chéo trẻ, giả vai trò, token sai chức năng, IPC sai phiên. | NOT RUN |
| M03 | Enrollment ràng buộc Parent–Child | AC-009/T010/T021 | Mã sai/hết hạn/đã dùng/sai trẻ, hai device dùng cùng mã, consent đúng scope. | NOT RUN |
| M04 | Trạng thái quota theo thiết bị, chưa chọn thuật toán Q5 | AC-010/T055/T063; AC-014/T031/T037; AC-018/T035/T041 | Quota độc lập khi đổi máy, đồng thời, restart, offline cap, reconnect/retry, clock rollback theo tiêu chí Q5 chưa chốt. | NOT RUN |
| M05 | Rotation nghiêm ngặt và phục hồi xác thực | AC-039/T015/T026 | Mất phản hồi rotation, từ chối token cũ, recovery đúng scope, revoke, không hồi sinh. | NOT RUN |
| M06 | Outbox dùng tham chiếu ổn định | AC-012/T057/T065; AC-026/T071/T078; AC-029/T075/T082 | Retry/crash, event giống nhau, xóa ref, migration/VACUUM, strict schema. | NOT RUN |
| M07 | Mốc thời gian tin cậy và loại bỏ bảo thủ | AC-018/T035/T041; AC-029/T075/T082 | Trước/tại/sau cutoff, vắt cutoff, rollback/reboot, mất anchor; không hồi sinh. | NOT RUN |
| M08 | Deletion ACK từng thiết bị | AC-029/T075/T082 | Nhiều thiết bị offline, mất ACK sau commit, nhiều lần xóa, revoke; không hoàn tất sai. | NOT RUN |
| M09 | Cấu trúc lồng nhau có kiểu và allowlist | AC-004/T043/T048; AC-006/T030/T036; AC-015/T032/T038; AC-021/T044/T049; AC-023/T045/T050; AC-024/T046/T051; AC-025/T047/T052; AC-033/T060/T068; AC-034/T077/T084; AC-030/T076/T083 | Reject nested field lạ; policy/integrity/NT6/audit/lý do và người đặt luật đúng. | NOT RUN |
| M10 | ChildRequest có cấu trúc | AC-003/T054/T062; AC-011/T056/T064 | Hai loại yêu cầu, phản hồi/trạng thái, sai scope, retry không ghi trùng/cấp giờ trùng. | NOT RUN |
| M11 | Tính expiry và countdown từ ts | AC-005/T072/T079; AC-029/T075/T082 | 89/90/91 ngày, parity/countdown, upload trễ, offline/startup/cache invalidation. | NOT RUN |
| M12 | API quản lý trẻ, thiết bị tối thiểu | AC-009/T010/T021; AC-029/T075/T082; AC-031/T011/T022; AC-039/T015/T026; AC-041/T011/T022 | Parent nhiều trẻ/máy, IDOR, revoke credential, không nhầm xóa với revoke, child-view không sửa/xóa. | NOT RUN |
| M13 | Encrypted Value và Migration Metadata | AC-040/T016/T027; AC-030/T076/T083; AC-029/T075/T082 | Crypto/thiếu khóa/tamper/nonce, migration giữ privacy, ref và deletion invariants. | NOT RUN |

**Historical review snapshot — superseded as to II.9/Principle II approval:** 13 rows are direction-to-existing-AC/task links, not new runtime test case IDs or pass evidence. All 112 original 2D cases unchanged (111 applicable NOT RUN, 2D.4-17 OUT OF SCOPE). M01–M13 APPROVED BY OWNER at design-direction level only; detailed resolution remains gated by Q1–Q5/Plan. II.9 remains DISCUSSION OPEN / NOT APPROVED, whole Principle II not ratified; Canonical PRIVACY.md CP01–CP08 completed; PQG01–PQG12 design approved at the subsequent PQG review; actual gate evaluation and overall II.9/Principle II approval remain pending. All Q1–Q5 rows unchanged. No physical schema, payload/endpoint freeze, quota algorithm, new retention, DNS provider, rotation format, IPC mechanism or migration framework selected. C01–C06 and DM01–DM08 unchanged, four X excluded from default MVP. Preserve 7 ActivityEvent fields/9 types, II.7 90 days from ts, II.8 Hybrid, approved shared quota/offline exception, NT6/I-01, least privilege and synthetic consented lab. II.4 instructor confirmation pending; no Cloud Backup/Restore; Railway provider Logs/retention OUT OF SCOPE, preserve OGK-owned log sanitation and F4 audit. No implementation, runtime test, CI/deploy or official speckit-analyze.

## II-2D-FINAL-CP — Canonical PRIVACY.md approval (2026-12-07)
**Historical review snapshot — superseded as to II.9/Principle II approval:** [Canonical PRIVACY.md](../../PRIVACY.md) is the authoritative inventory only. This document retains its own authority; Inventory ID is not a physical field. See sections 7–10 for protection/lifecycle/candidates/gates/traceability. CP01–CP08 APPROVED BY OWNER — document organization and preservation only. 2D.1–2D.4 (E excluded), C01–C06, DM01–DM08, M01–M13 design directions remain approved separately. FINAL II.9 DISCUSSION OPEN / NOT APPROVED; Principle II and III–V not fully ratified. Q1–Q5 OPEN; no physical schema, wire schema/endpoint, new TTL, DNS provider, pin/key/token mechanism or quota algorithm selected. II.4 conditional on instructor confirmation; synthetic consented lab only. No Cloud Backup/Restore; Railway Logs/provider retention OUT OF SCOPE, OGK-owned log sanitation and F4 audit unchanged. No implementation, runtime tests, CI/deploy or official speckit-analyze.

## II-2D-FINAL-PQG — Privacy Quality Gate design approval (2026-12-07)

| Control | Coverage | Existing AC / tasks (not exhaustive release scope) | Execution state |
|---|---|---|---|
| PQG01 | G1/G2/G3 | AC-030/T076/T083 | NOT RUN |
| PQG02 | DG01–DG10, Q dependencies | AC-030/T076/T083; AC-006/T030/T036; AC-007/T008/T019 | NOT RUN |
| PQG03 | IG01–IG12, actual schema and transport | AC-030/T076/T083; AC-026/T071/T078; AC-008/T009/T020; AC-012/T057/T065; AC-033/T060/T068; AC-044/T017/T028 | NOT RUN |
| PQG04 | Forbidden-data canaries and automated comparison | AC-030/T076/T083; AC-002/T071/T078; AC-007/T008/T019; AC-026/T071/T078 | NOT RUN |
| PQG05 | Authentication/authorization/crypto/TLS/ACL | AC-009/T010/T021; AC-031/T011/T022; AC-035/T012/T023; AC-037/T013/T024; AC-038/T014/T025; AC-039/T015/T026; AC-040/T016/T027; AC-041/T011/T022; AC-042/T009/T020; AC-008/T009/T020 | NOT RUN |
| PQG06 | Retention/deletion/retry | AC-029/T075/T082; AC-005/T072/T079; AC-012/T057/T065; AC-018/T035/T041; AC-030/T076/T083 | NOT RUN |
| PQG07 | Per-device quota and offline | AC-010/T055/T063; AC-011/T056/T064; AC-012/T057/T065; AC-013/T058/T066; AC-014/T031/T037; AC-016/T033/T039; AC-018/T035/T041 | NOT RUN |
| PQG08 | NT1–NT6/I-01 and authorized lab | AC-001/T007/T018; AC-002/T071/T078; AC-003/T054/T062; AC-004/T043/T048; AC-005/T072/T079; AC-006/T030/T036; AC-007/T008/T019; AC-008/T009/T020; AC-023/T045/T050; AC-025/T047/T052; AC-028/T074/T081; AC-034/T077/T084; AC-042/T009/T020 | NOT RUN |
| PQG09 | Infrastructure/egress/operator copies | AC-007/T008/T019; AC-023/T045/T050; AC-029/T075/T082; AC-030/T076/T083; AC-038/T014/T025; AC-040/T016/T027; AC-041/T011/T022; AC-044/T017/T028; AC-006/T030/T036 | NOT RUN |
| PQG10 | Manual and sanitized evidence | AC-030/T076/T083; AC-007/T008/T019; AC-001/T007/T018; AC-005/T072/T079; AC-006/T030/T036; AC-029/T075/T082 | NOT RUN |
| PQG11 | Hard gate, all applicable mandatory requirements | AC-030/T076/T083 | NOT RUN |
| PQG12 | Change control and RED/GREEN/regression | AC-030/T076/T083; AC-026/T071/T078; AC-029/T075/T082 | NOT RUN |

**Historical review snapshot — superseded as to II.9/Principle II approval:** These are 12 control-to-existing-AC/task links, not new case IDs. DG01–DG10/IG01–IG12 and G3 coverage are documented in [PRIVACY.md section 10](../../PRIVACY.md#10-quality-gate-and-traceability); 2D cases and M mappings stay unchanged. G1 overall conditional, G2/G3 NOT RUN; approved OUT OF SCOPE 2D.4-17 remains NOT PASS. All applicable mandatory requirements remain in release scope; PQG11 links to AC-030 but does not replace other acceptance criteria. PQG01–PQG12 APPROVED BY OWNER — quality gate design only; NOT a PASS of G1/G2/G3, AC-030, T076/T083 or any product test. 2D.1–2D.4 (E excluded), C01–C06, DM01–DM08, M01–M13 directions and CP01–CP08 remain approved separately. FINAL II.9 DISCUSSION OPEN / NOT APPROVED; whole Principle II and III–V not ratified. Q1–Q5 OPEN; no physical schema, wire schema/endpoint, new TTL, DNS provider, pin/key/token mechanism, migration framework or quota algorithm selected. II.4 conditional on instructor confirmation; synthetic consented lab only. No Cloud Backup/Restore; Railway Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit unchanged. No implementation, runtime test, CI/deploy, release or official speckit-analyze authorized or performed in this review.


II-2D-FINAL-RATIFICATION: Existing FR-030/AC-030/T076/T083 and prior FR/AC/task/case/PQG mappings govern the ten approved clauses; no additional IDs or execution status changes.

## II-FINAL-RATIFICATION — Principle II (2026-12-07)

PRINCIPLE II (II.1–II.10) RATIFIED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07; II-FINAL-RATIFICATION); II.4 remains CONDITIONAL on instructor confirmation. Q1–Q5 OPEN; 44 FR/44 AC/90 unchecked tasks, 112 2D cases (111 applicable NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS), M01–M13 and PQG01–PQG12 mappings unchanged. Existing mappings and mandatory criteria remain authoritative; no new ID or execution status. R01–R12 recorded in [Decision Log](../../docs/decisions.md#ii-final-ratification--principle-ii-2026-12-07). No G1/G2/G3 or runtime acceptance granted.

## III-3A–3D — Owner approval of III.1–III.13 (2026-12-07)

**Historical approval snapshot:** III.1–III.13 individual approvals preserved; whole III subsequently ratified at III-FINAL-RATIFICATION. All technical dependencies remain open.

III.1–III.13 (Review 3A–3D) APPROVED BY OWNER — principle and design directions only; whole Principle III NOT RATIFIED, pending separate Final Ratification; IV–V and whole Constitution NOT RATIFIED.

The 13 clause-level links below refine review coverage of existing AC/tasks only; not new requirement/acceptance/task/test-case IDs. No original mapping changed.

| Clause | Existing FR | Existing AC | Existing tasks | Planned design verification | Runtime status |
|---|---|---|---|---|---|
| III.1 | FR-007, FR-009, FR-001 | AC-007, AC-009, AC-001 | T008, T019, T010, T021, T007, T018 | Xác nhận lab consent, chưa enrollment hoặc sai session/scope không thu thập/hạn chế; người ngoài phạm vi không bị quản lý. | NOT RUN |
| III.2 | FR-009, FR-041 | AC-009, AC-041 | T010, T021, T011, T022 | Mã hợp lệ/hết hạn/đã dùng/sai ownership; consent receipt đúng scope; không có dữ liệu định danh vượt inventory. | NOT RUN |
| III.3 | FR-009, FR-029, FR-039 | AC-009, AC-029, AC-039 | T010, T021, T075, T082, T015, T026 | Thu hồi online/offline, trạng thái pending trung thực, không tái enrollment, không nhầm revoke/uninstall với ACK xóa. | NOT RUN |
| III.4 | FR-006, FR-004, FR-011, FR-023 | AC-006, AC-004, AC-011, AC-023 | T030, T036, T043, T048, T056, T064, T045, T050 | Policy mâu thuẫn, hết quota, lệnh khẩn và DNS không ghi đè ngoại lệ NT6; chỉ dùng fixture an toàn. | NOT RUN |
| III.5 | FR-006, FR-011, FR-014, FR-015, FR-017 | AC-006, AC-011, AC-014, AC-015, AC-017 | T030, T036, T056, T064, T031, T037, T032, T038, T034, T040 | Đo quota, warning, grace, schedule, lệnh và đường an toàn; khóa OS chỉ sau bằng chứng NT6; các mâu thuẫn Q1 chưa giải quyết. | NOT RUN |
| III.6 | FR-006, FR-021, FR-022, FR-023, FR-025 | AC-006, AC-021, AC-022, AC-023, AC-025 | T030, T036, T044, T049, T045, T050, T047, T052 | Ứng dụng lab đổi tên/hash, thông báo, tiến trình/scope an toàn; DNS/education/SafeSearch fixture, không hạ KPI. | NOT RUN |
| III.7 | FR-012, FR-013, FR-033, FR-038 | AC-012, AC-013, AC-033, AC-038 | T057, T065, T058, T066, T060, T068, T014, T025 | Mất mạng, expiry, policy bị sửa, pin sai, scope không xác minh và lỗi visibility; không mất NT6 hoặc cấp lại quota. | NOT RUN |
| III.8 | FR-008, FR-042 | AC-008, AC-042 | T009, T020 | Kiểm tra 3 tiến trình, quyền và session, ACL; Standard User không ghi cache/config, quản trị viên gỡ bình thường. | NOT RUN |
| III.9 | FR-008, FR-041 | AC-008, AC-041 | T009, T020, T011, T022 | Yêu cầu sai session, identity, scope hoặc operation bị từ chối; không thực thi thao tác tùy ý/tiết lộ bí mật. | NOT RUN |
| III.10 | FR-011, FR-033, FR-039, FR-041 | AC-011, AC-033, AC-039, AC-041 | T056, T064, T060, T068, T015, T026, T011, T022 | Lệnh sai quyền/phạm vi, lặp, sai policy bị từ chối; không remote shell; ACK đúng kết quả; NT6 ưu tiên. | NOT RUN |
| III.11 | FR-001, FR-008 | AC-001, AC-008 | T007, T018, T009, T020 | Đóng Dashboard, crash/mất icon, phục hồi thất bại và thành công; không có quản lý ẩn. | NOT RUN |
| III.12 | FR-007, FR-039, FR-042 | AC-007, AC-039, AC-042 | T008, T019, T015, T026, T009, T020 | Dừng/gỡ hợp lệ, rollback cấu hình không làm mất mạng hoặc ghi đè cấu hình admin; không tái cài, không ACK xóa giả. | NOT RUN |
| III.13 | FR-001, FR-006, FR-008 | AC-001, AC-006, AC-008 | T007, T018, T030, T036, T009, T020 | Crash/reboot/safe stop/admin stop/revoke; chỉ kích hoạt lại sau gate thật, không chạy ẩn; fixture không thay native lab. | NOT RUN |

I–II prior approvals preserved; II.4 conditional on instructor confirmation; Q1–Q5 OPEN; no Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, IPC mechanism, DNS provider, lock implementation or quota algorithm selected. No activation, runtime PASS, implementation, CI/deploy/release or official speckit-analyze authorized. All safety and privacy gates remain applicable; dependent scope BLOCKED until resolved.

## III-FINAL-RATIFICATION — Principle III (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## IV-4A–4D — Owner approval of IV.1–IV.16 (2026-12-07)

**Historical approval snapshot:** individual IV approvals preserved; whole IV subsequently ratified by IV-FINAL-RATIFICATION. The QA01 mapping correction, QA02 formatting and QA08 status annotation supersede only the erroneous document details; all original requirements and execution statuses remain.

IV.1–IV.16 (Review 4A–4D) APPROVED BY OWNER — principle and design directions only; whole Principle IV NOT RATIFIED, pending separate Final Ratification; V and whole Constitution NOT RATIFIED.

Add 16 planned review links to existing requirements/tasks/gates, not new FR/AC/task/case IDs. Preserve every earlier table row and status. 41/41 MUST paired RED/GREEN in documents; 37 distinct planned MUST test paths, no tests executed. See [Evidence Ledger](../../docs/evidence/README.md). The 16 rows are planned governance checks, not implementation results.

| Clause | Existing reference(s) | Planned governance/verification check | Runtime status |
|---|---|---|---|
| IV.1 | 41 MUST; 44 FR/AC (primary matrix); T001 | Kiểm tra nguồn, AC, test/task, gate và tiêu chí trước hiện thực. | NOT RUN |
| IV.2 | 37 RED tasks from primary MUST matrix: T007, T008, T009, T010, T011, T012, T013, T014, T015, T016, T017, T030, T031, T032, T033, T034, T035, T043, T044, T045, T046, T047, T054, T055, T056, T057, T058, T059, T060, T061, T071, T072, T073, T074, T075, T076, T077 (including T076) | Kiểm chứng RED thật, nguyên nhân thất bại và commit/test trước hiện thực. | NOT RUN |
| IV.3 | 37 GREEN tasks from primary MUST matrix: T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T036, T037, T038, T039, T040, T041, T048, T049, T050, T051, T052, T062, T063, T064, T065, T066, T067, T068, T069, T078, T079, T080, T081, T082, T083, T084; T086 (including T083 in GREEN set) | So sánh RED/GREEN, regression, không làm yếu AC/test. | NOT RUN |
| IV.4 | PQG12; T076, T083, T086, T087 | Impact review, approval, version binding và regression. | NOT RUN |
| IV.5 | T002, T004, T005, T086; 37 distinct planned MUST test paths in primary matrix | Kiểm tra tầng/môi trường phù hợp từng AC, phân biệt mock và native. | NOT RUN |
| IV.6 | AC-006, AC-007, AC-008, AC-042; T003, T006, T030, T036, T008, T019, T009, T020, T086 | Lab consent, native environment, NT6 fixture và safe rollback. | NOT RUN |
| IV.7 | PQG04, PQG05, PQG06, PQG07, PQG08, PQG09; AC-006, AC-007, AC-009, AC-012, AC-013, AC-018, AC-029, AC-030, AC-033, AC-035, AC-037, AC-038, AC-039, AC-040, AC-041, AC-042 | Kiểm tra luồng lỗi, actual data sinks, safe recovery và đúng scope. | NOT RUN |
| IV.8 | AC-011, AC-014, AC-015, AC-016, AC-017, AC-018, AC-023, AC-024, AC-025, AC-029, AC-032 | Đối chiếu ngưỡng đề bài, phép đo và actual result; không dùng số minh họa làm evidence. | NOT RUN |
| IV.9 | 44 FR/AC and 90 tasks (primary matrix and tasks.md); T001, T087 | Đối chiếu tham chiếu, mapping và evidence sau khi có thực thi. | NOT RUN |
| IV.10 | T029, T042, T053, T070, T085, T086; PQG10; [Evidence Ledger](../../docs/evidence/README.md) | Kiểm tra khả năng tái lập, binding, redaction và reviewer thật. | NOT RUN |
| IV.11 | PQG11; 44 primary AC; [Evidence Ledger](../../docs/evidence/README.md); 2D.4-17 | Đối chiếu trạng thái với log/result, không nâng kết quả giả. | NOT RUN |
| IV.12 | PQG10; 27 reviewer-owned checklist rows; T086, T087 | Xác minh người review, vai trò, quyết định và tính độc lập. | NOT RUN |
| IV.13 | PQG01, PQG02, PQG03, PQG04, PQG05, PQG06, PQG07, PQG08, PQG09, PQG10, PQG11, PQG12; DG01, DG02, DG03, DG04, DG05, DG06, DG07, DG08, DG09, DG10; IG01, IG02, IG03, IG04, IG05, IG06, IG07, IG08, IG09, IG10, IG11, IG12; G1/G2/G3; III.13; T076, T083, T086, T087 | Kiểm chứng gate evidence, phạm vi, blocker và authorization riêng. | NOT RUN |
| IV.14 | T086; PQG12 | Regression receipt, defect trace, rerun và reviewer. | NOT RUN |
| IV.15 | T001, T087 | Kiểm chứng phiên bản/lệnh thực, findings và closure evidence; hiện NOT RUN. | NOT RUN |
| IV.16 | T087, T088, T089, T090; PQG01, PQG11 | Kiểm tra acceptance scope và quyền cấp riêng, optional tasks chưa chạy. | NOT RUN |

I–III approvals preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12 and S01–S12 remain unresolved for affected scope; R11 previous wording alignment preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit remain mandatory. No physical/wire schema, new TTL, lock/IPC mechanism, DNS provider, quota algorithm, new tool or framework selection. Safety Gate and PQG both mandatory. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, all 44 primary AC, 111 applicable 2D cases, 13 III and 16 IV planned review mappings NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole IV, V, Constitution, Specification and Plan not approved as a whole.

## IV-FINAL-RATIFICATION — Principle IV (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## V-5A–5D — Owner approval of V.1–V.16 (2026-12-07)

**Historical approval snapshot:** individual clause approvals preserved; whole V subsequently ratified at V-FINAL-RATIFICATION. V.8/V.16 source constraints unchanged. Later V mapping additions are design follow-ups, not execution results.

V.1–V.16 (Review 5A–5D) APPROVED BY OWNER — principle and design directions only; whole Principle V NOT RATIFIED, pending separate Final Ratification; whole Constitution NOT RATIFIED.

Add 16 planned V links to existing FR/AC/task/gates, no new requirement/acceptance/task/test-case ID. Explicit references and verification phrases separated in four nonempty columns; semantic links per approved V clause. All NOT RUN; prior tables including corrected IV unchanged.

| Clause | Existing reference(s) | Planned governance/verification check | Runtime status |
|---|---|---|
| V.1 | I-01; AC-001, AC-008, AC-042; T007, T018, T009, T020 | Đối chiếu 5 thành phần, 3 tiến trình Agent, quyền, IPC, visibility và F5. | NOT RUN |
| V.2 | AC-008, AC-038, AC-043, AC-044; T002, T005, T006 | Đối chiếu stack, nền tảng, thư viện và lý do chọn ở Plan. | NOT RUN |
| V.3 | Plan — Project Structure; T002, T004, T005; AC-044 | Rà soát ranh giới triển khai, dependency, chi phí và transaction; không thêm dịch vụ ngoài scope. | NOT RUN |
| V.4 | I-01; M04; AC-008, AC-031, AC-041, AC-042, AC-033, AC-029 | Rà soát authority, scope và trạng thái pending; không có nguồn cạnh tranh không kiểm soát. | NOT RUN |
| V.5 | T002, T004; AC-001, AC-008, AC-014, AC-015, AC-016, AC-017, AC-018, AC-021, AC-022, AC-023, AC-025, AC-010, AC-011, AC-012, AC-029, AC-040, AC-042, AC-044; AC-006, AC-013, AC-024 | Đối chiếu bảy nhóm với AC và đường dẫn task Agent; không bypass gate hay thêm process. Design follow-up: NT6 safety, policy cache expiry Q2, DNS category coverage Q3; map existing requirements, no mechanism selected. | NOT RUN |
| V.6 | T002, T005; AC-003, AC-005, AC-009, AC-010, AC-011, AC-012, AC-027, AC-029, AC-031, AC-032, AC-033, AC-034, AC-035, AC-037, AC-039, AC-040, AC-041, AC-043, AC-044 | Đối chiếu 11 trách nhiệm Server với AC/task, authority và transaction; không bypass RBAC. | NOT RUN |
| V.7 | T004, T086; AC-008, AC-016, AC-042; IV.5, IV.6 | Rà soát hướng dependency, I/O boundaries, composition và testability; không vòng phụ thuộc. | NOT RUN |
| V.8 | T002, T004, T076, T083, T086; AC-002, AC-005, AC-030; PQG12 | Kiểm tra shared boundary, file mã nguồn <=500 dòng, hàm/method <=40 dòng, hàm nhỏ rõ logic và UI component/widget tái sử dụng; chưa đo source. | NOT RUN |
| V.9 | AC-009, AC-010, AC-011, AC-012, AC-026, AC-033, AC-041; M02, M12; T004; AC-037, AC-038, AC-039 | Kiểm tra contract actor, scope, error, authorization, version và test trước code. Design follow-up: Session/CSRF, TLS/pin and scoped device credential/rotation contracts; A02/A03/A08 remain OPEN. | NOT RUN |
| V.10 | AC-002, AC-026, AC-029, AC-030, AC-040; DG01, DG02, DG03, DG04, DG05, DG06; T076, T083 | Đối chiếu nguồn, boundary, sink và lifecycle với inventory/PQG, 7/9 contract và X exclusions. | NOT RUN |
| V.11 | AC-009, AC-012, AC-014, AC-018, AC-029, AC-033, AC-034, AC-039; M04, M05, M06, M07, M08; AC-011, AC-013 | Kiểm tra invariants transaction/retry/deletion/quota, offline status và ACK; không chọn thuật toán. Design follow-up: Command acceptance/ACK and policy expiry behavior, Q1/Q2/Q5; do not choose offline or reconciliation algorithm. | NOT RUN |
| V.12 | II.6; II.10; AC-005, AC-027, AC-028, AC-029; T072, T079; M11; T073, T074, T075, T080, T081, T082 | Kiểm tra parity đúng tập dữ liệu và scope, offline freshness và lifecycle. Design follow-up: Existing RED/GREEN pairs for AC-027 Top 10/DNS metrics, AC-028 child report freshness, AC-029 retention/deletion filtering and parity; Q4/Q5 still OPEN. | NOT RUN |
| V.13 | AC-038, AC-040, AC-042, AC-044; DG05, DG06; T002, T006 | Review config/secret/dependency/provider, no insecure fallback và Local/LAN parity. | NOT RUN |
| V.14 | T005; AC-029, AC-040, AC-042, AC-044; M06, M08, M13 | Review migration, integrity, no plaintext/resurrection, safe rollback/uninstall và restore fence. | NOT RUN |
| V.15 | AC-001, AC-008, AC-030, AC-034, AC-044; T086; PQG08, PQG09 | Review sanitized error/log/audit, trạng thái trung thực, module documentation và native packaging. | NOT RUN |
| V.16 | DG01, DG02, DG03, DG04, DG05, DG06, DG07, DG08, DG09, DG10; PQG12; III.13; IV.13; T002, T004, T076, T083, T086, T087 | Kiểm tra AQ01–AQ10 và coding standard tại gate áp dụng; review complexity và evidence thực tế. | NOT RUN |

I–IV and I-01 preserved; II.4 CONDITIONAL on instructor confirmation; Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 remain unresolved for affected scope; R11 and QA01/QA02/QA08 document corrections preserved. No Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE; OGK-controlled log sanitation and F4 audit mandatory. No physical/wire schema, new TTL, lock/IPC, UI toolkit, migration framework, DNS provider, quota algorithm, lint tool or measurement protocol selected. Safety Gate and PQG mandatory; architecture review integrates with existing G1/G2/G3, not a replacement. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, 44 primary AC, 111 applicable 2D cases, 13 III, 16 IV and 16 V planned links NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime PASS, official Spec Kit CLI execution, CI/deploy/release authorized. Whole V, Constitution, Specification and Plan not approved as a whole.

## V-FINAL-RATIFICATION — Principle V (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## FULL-CONSTITUTION-FINAL-RATIFICATION — Whole Constitution (2026-12-07)

Historical approval: see [Decision Log](../../docs/decisions.md) and Constitution v0.1.27. Original snapshot preserved at commit 62a56ce; no change to approved scope or gate status.

## II-4-INSTRUCTOR-CONFIRMATION (2026-12-07)

II.4 INSTRUCTOR CONFIRMATION SATISFIED — Owner reports instructor approved both Railway PaaS instead of VPS Lab and external DNS Resolver under existing II.4 data-minimization boundaries (2026-12-07; II-4-INSTRUCTOR-CONFIRMATION).

Baseline: `611e3cbab5a91605b725049854978d07037c28a6` (v0.1.25). v0.1.26 records satisfaction of the instructor-confirmation condition only. Railway PaaS/Persistent Volume may replace VPS Lab; external DNS Resolver may receive only permitted minimal DNS queries after local filtering, without attached child/device IDs, credentials or activity history. Existing synthetic consented lab scope, third-party data prohibition outside the approved boundary, encryption, retention and egress restrictions remain. No direct instructor correspondence was supplied; provenance is Owner attestation. Q1–Q5 OPEN; R01–R10/R12, S01–S12, QA03–QA07 and A01–A10 remain unresolved for affected scope; R11 and QA01/QA02/QA08 corrections preserved. All privacy, safety and architecture gates remain mandatory; G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3 and all runtime acceptance NOT RUN. Specification/Plan NOT APPROVED. No implementation, CI/deploy/release or official Spec Kit execution authorized. No provider configuration, DNS provider, schema, TTL or other technical choice frozen. No Cloud Backup/Restore; Railway internal logs/provider retention OUT OF SCOPE; OGK log sanitation and F4 audit mandatory.

## Q1-A — Owner decision (2026-12-07)

Owner selected option C: quota exhaustion starts a fixed 60-second grace period for saving work; safe restriction follows expiry. For a 180-second quota, grace begins at 180 seconds and restriction at 240 seconds. Grace does not increase granted quota; restart, reconnect or clock rollback must not renew it. NT6 always takes precedence. No configurable or 300-second grace approved. Instructor confirmation of the interpretation of 'lock on time' remains pending; schedule and immediate remote command grace semantics remain Q1-E/F review items. Q1-A design direction approved conditionally; Q1–Q5 remain OPEN, all R/S/QA/A blockers and quality gates unchanged. No OS lock mechanism, quota algorithm or technical schema selected; no implementation, CI/deploy or runtime PASS. Constitution v0.1.26 unchanged. Existing FR-006/014/017, AC-006/014/017 and T030/T036/T031/T037/T034/T040 remain unchanged and NOT RUN.

## Q1-B — Owner approval (2026-12-07)

All six review items approved at design/acceptance-criteria level only; no exclusions or additional Owner comments. Baseline 5ddf23dc7e82ccf2b4ca16dda37b638c08f2380f; Constitution v0.1.26 unchanged.

- Q1-B01 Active Session Accounting: managed Windows session, foreground application and elapsed time since last input; no separate background process time or duplicate device time; no keystroke content, screenshots or window titles.
- Q1-B02 Idle Threshold: count first 300 seconds since last input while otherwise eligible; stop at 300 seconds, no retrospective refund; resume on input only when policy permits.
- Q1-B03 Time Source: monotonic elapsed time plus trusted-time cross-check; calendar time for schedule/day classification; clock rollback must not increase quota, renew grace or improperly reset period. Trusted-time protocol, reboot persistence/checkpoint and per-device quota persistence remain Q4/Q5/Plan dependencies. Record minimal technical anomaly, no new ActivityEvent type or field.
- Q1-B04 Warning System: remaining quota thresholds 10/5/1 minutes; omit thresholds already passed at initial short quota, no repeated unchanged warnings; if sync crosses multiple thresholds show current relevant warning only; valid extra time re-arms applicable thresholds. Fixed 60-second grace per Q1-A; no third-party personal activity notifications.
- Q1-B05 Windows Lifecycle: no quota accrual while locked, sleeping, hibernating, shut down, idle at threshold or outside managed account scope; no separate background process accrual. Grace countdown separate, no extra quota deduction; restricted time not counted as locked usage. NT6 exempt resource accounting remains Q1-D; grace behavior during sleep/recovery remains Q1-G and must not renew grace.
- Q1-B06 Acceptance Criteria: 60-minute stopwatch comparison absolute error <=30 seconds including lock/idle; idle 10 minutes counts first five only if otherwise eligible; lock 10 minutes and sleep 30 minutes excluded; rollback three hours does not increase quota; restart preserves accrued usage; no duplicate process accounting on one device; 15-minute quota warns at 10/5/1, 3-minute quota at 1; grace 60 seconds. Existing FR-016/017/018, AC-016/017/018 and T033/T039, T034/T040, T035/T041 preserved; all tests NOT RUN. No new normative IDs.

Q1-A instructor confirmation of lock-on-time interpretation still pending. Q1-C through Q1-H remain OPEN; Q1–Q5 OPEN; all R/S/QA/A blockers and Privacy/Safety/Architecture Quality Gates preserved. No physical/wire schema, Windows API, trusted-time protocol, quota algorithm or implementation selected. No code, CI/deploy, release, official Spec Kit execution or runtime PASS authorized.


Q1-D–H Owner approved without amendments; Q1-A–H design complete, acceptance OPEN. See Constitution v0.1.29 and Plan Q1-D–H. Existing FR/AC/task mappings, blockers and gates unchanged; runtime NOT RUN.


T045/T050, T054/T062, T071/T078, T073/T080 — [Browser DNS synthetic evidence](../../docs/evidence/browser-dns.md). Native acceptance pending.

T054/T062, T072–T074/T079–T081, T077/T084 · [Góc của em · Windows dashboard](../../docs/evidence/child-dashboard-windows.md). T086 pending.

2026-12-21 · [Chính sách gia đình và hồ sơ trẻ](../../docs/evidence/family-policy.md) · T054/T062 (FR-003/AC-003), T059/T067 (FR-032/AC-032), T060/T068 (FR-033/AC-033), T061/T069 (FR-043/AC-043). Giữ nguyên trạng thái nghiệm thu.
