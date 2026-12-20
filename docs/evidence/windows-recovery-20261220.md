# T018, T049, T050, T086 · Khôi phục hiển thị và quyết định sau gián đoạn

FR/AC-001, 021–023. 20/12/2026 17:39–17:40 UTC+7, Windows 11 build 22631, Python 3.13.
Base ce0ba4efa76c125e3884b878aa7a2dc7a2e80afd, codex/railway-windows-installer.
Nguồn và kiểm thử cùng commit với biên bản. Không đóng gate. Không CI, deploy hoặc sửa DNS Windows.

- RED 3 ca thất bại. Khi có mẫu mới trước lần tính lại, app trả block, DNS trả restricted. Biểu tượng không thể kiểm tra lại sau khi dừng.
- GREEN ba ca trên. Lần đầu regression 95 đạt, 1 lỗi vì nhãn tạo thêm lần xuất hiện tên ứng dụng. Sửa câu thông báo rồi chạy lại.
- Regression 198 passed in 79.41s, không skip. PYTHONPATH dùng thư mục công cụ tạm từ lock agent/tooling T002 network transport. Lệnh từ gốc repo

    python -B -m pytest -p no:cacheprovider -q --tb=short tests/unit/test_app_rules.py tests/unit/test_notification_visibility.py tests/unit/test_startup_notice.py tests/unit/test_product_ui.py tests/unit/test_native_quota.py tests/unit/test_quota_engine.py tests/integration/test_dns_proxy.py tests/integration/test_dns_service.py tests/integration/test_dns_safesearch.py tests/unit/test_cloud_setup.py::test_cloud_config_uses_verified_user_and_never_the_admin_or_a_secret

- Đặt PYTHONPATH thêm thư mục repo và tests/unit. Chạy python -B tests/integration/windows_visibility_smoke.py. PASS với HWND riêng của Tk và DNS loopback UDP/TCP cổng tạm, policy ký thử và SQLite tạm, phiên và đồng hồ mô phỏng. t=3 grace 60, t=62 grace 1, t=63 restricted. ordinary.test REFUSED, school.test NOERROR. Mất hiển thị và nhận lại mẫu chưa đủ để đóng cửa sổ. Sau tick, xác minh HWND đã đóng, admission từ chối khởi chạy. Đã kiểm tra giải phóng listener. Không thử dừng tiến trình bên ngoài.
- Test thủ công bằng ProductWindow từ source với client giả UNAVAILABLE, Tk và Explorer thật. Giả lập _lost và _stop. Kiểm tra nút hiện, gọi retry_icon.invoke(), sau đó icon.visible() True, stopped False, nút ẩn. Không chứng minh hết mọi nguyên nhân mất biểu tượng.
- Bản cài cũ riêng biệt. Lúc 17:39 Core online, observation_unavailable, biểu tượng đã có vùng hợp lệ nhưng UI dừng. Đóng và mở UI qua ui.pyz open. 17:40:22 online, policy 4, quota_exhausted, dns_ready False. Không ghi đè bản cài, sửa policy hoặc tài khoản.
- Chưa có xác nhận của reviewer, chưa có VM rollback hay kiểm chứng hạn chế ứng dụng/Edge toàn máy. DNS Cloud vẫn tắt. Không dùng kết quả lab thay cho nghiệm thu. GitHub ls-remote lỗi xác thực và nhánh đang phân kỳ.
