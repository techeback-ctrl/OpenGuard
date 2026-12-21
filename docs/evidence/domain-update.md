# Cập nhật tên miền cho máy đã ghép

21/12/2026 17h35 UTC+7, Windows 11 build 22631. T010/T021, T014/T025, T086 · FR/AC-009, 038. Nền main f8bd1cb, nhánh codex/domain-update. Owner yêu cầu cập nhật tại chỗ sang openguardkids.eback.vn.

- RED trên dữ liệu giả lập. require_binding từ chối địa chỉ cũ và ProductRuntime vẫn chọn Railway. 2 lỗi, 24 đạt sau sửa fixture.
- GREEN 26/26 với test_domain_update, test_cloud_update và test_cloud_setup. Ràng buộc đích danh cặp cũ và mới, kiểm tra danh tính, phiên, chứng chỉ và quyền. Kho vẫn dùng liên kết gốc, không đọc hay ghi lại bí mật để chuyển tên miền. Thư mục Installer/public nằm trong nhóm tệp khôi phục cùng chương trình.
- Hồi quy python -m pytest -q với tests/unit/test_{domain_update,cloud_update,cloud_setup,agent_bundle,runtime_bundle,scm_quota_readiness,cloud_route,cloud_readiness,product_ui}.py và tests/integration/test_{appeal_picker,named_devices,pairing_labels,pairing_identity,report_ui,cloud_edge}.py. 149 PASS trong 41,76 giây, localhost trỏ IPv4 trong tiến trình thử. Kiểm tra chuỗi công khai và TLS 1.3 trực tiếp khớp chứng chỉ đích.
- Thử nghiệm ghép nối dùng mock kho và phiên. Chưa xác nhận cập nhật Windows thật, heartbeat sau cập nhật hoặc nghiệm thu độc lập. Không thay đổi main hoặc triển khai Server.
