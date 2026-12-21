# T054/T062, T059–T061, T067–T069 · Chính sách gia đình

<a id="field-inheritance"></a>

## 21/12/2026 · Khôi phục từng mục ở hồ sơ trẻ

P4 · T061/T069 (FR/AC-043), hồi quy T059/T067 và T060/T068 (FR/AC-032, 033). Chủ dự án duyệt hai phạm vi, nhãn theo từng thiết lập, khôi phục riêng từng mục, merge vào main và triển khai lên openguardkids.eback.vn. Nhánh `codex/policy-field-inheritance`, từ `b6bf2d63cb67f062327f8940fca302ef6710f5dc` đến [caaf1e5](https://github.com/techeback-ctrl/OpenGuard/commit/caaf1e5fbf8b419ef28ba5bdbe6227b0e5541404). Cây máy chủ `34b095df2d1fd9a50d150885a51f5f4962fd5985`.

- Hiển thị riêng Chính sách chung và Chính sách riêng theo trẻ. Phạm vi chỉnh sửa được lặp ở bản nháp và hộp xác nhận. Danh sách máy dùng để xem đồng bộ và lấy ứng dụng. Khi chưa có bản chung, chỉ dẫn phụ huynh xuất bản trước khi khôi phục.
- Hạn mức ngày thường và cuối tuần, từng ô 30 phút, quy tắc ứng dụng và tên miền xác định nguồn từ ngoại lệ đã lưu và giá trị bản nháp. Có thể khôi phục cả quy tắc từng bị bỏ ở hồ sơ trẻ. Khôi phục cả ngày hoặc khoảng đã chọn chỉ đổi ô trong khoảng đó. Thao tác khôi phục cần xem trước và xác nhận xuất bản.
- [Hợp đồng](../../specs/001-openguard-kids-mvp/contracts/interfaces.md) kiểm tra từng khóa với phiên bản hiện tại. Xóa đúng ngoại lệ khi giá trị bằng nhau để các lần cập nhật từ gia đình tiếp theo vẫn có hiệu lực. Không thay đổi schema, cách cấp hạn mức, ứng dụng Agent, cơ chế ký hay quyền ưu tiên NT6.
- RED cục bộ ban đầu, yêu cầu khôi phục riêng trả 400, Chrome thiếu chỉ báo phạm vi. Ca đổi tên miền rồi khôi phục từng trả hàng trống, đã sửa để nhớ quy tắc gốc. Khóa mục gợi ý trên hộp chọn trẻ để không làm mất dấu hồ sơ đang chỉnh. Kiểm tra lại trường hợp cùng giá trị, sai khóa, sai quyền, dữ liệu cũ, thiết bị mới và hủy xem trước.
- GREEN và hồi quy trên macOS 26.6 build 25G72, Python 3.15.2, Chrome 159, từ 19 giờ 55 đến 20 giờ 09 UTC+7. SQLite tạm, máy chủ HTTPS loopback, hồ sơ và máy giả. Kiểm tra 4 trạng thái (gia đình, trẻ, đồng bộ mở rộng, lịch tuần) ở 320, 390, 540, 660, 768, 820, 1.024 và 1.366 px. Cả 32 bố cục đều không tràn ngang và các điều khiển được kiểm tra đều bấm được. Kiểm tra cú pháp JavaScript, AST Python và `git diff --check` đạt.

| Nhóm | Kết quả | SHA-256 của tóm tắt pytest |
|---|---|---|
| API, hợp đồng, tích hợp | 187 đạt | `e02c8f26fa96d7b9e4806c4379c2fd182d2f42b69924e578c96db38796d4a94c` |
| Giao diện và chính sách | 55 đạt | `45fe724c59c588895e2159cf0907142988319345163f9df652e1918fee96cad1` |
| Chạy lại sau sửa bộ chọn hồ sơ | 26 đạt, đã nằm trong nhóm trên | `097b49677c8edab9611ab5c7b958e88c04403fa5359e9ccd03adecf04f0b79c4` |
| Bố cục bổ sung | 1 đạt, script tạm | `ebaa2822029cd09f399adcb5d04a8cf836751f217a60605e790f13e60d34da61` |

Các nhóm trong kho có 242 ca đạt, không bỏ qua hoặc lỗi. Lệnh zsh dùng thư mục tạm riêng cho từng nhóm.

```zsh
python -B -m pytest -p no:cacheprovider -q --tb=short -rs tests/integration/test_{dashboard,dashboard_policy,dashboard_editor,policy_inheritance,policy_push,propagation,reconnect_policy,requests,audit,heartbeat,enrollment,ownership,named_devices,device_revocation,cloud_edge,family_reports}.py tests/contract/test_{policy_integrity,field_migration}.py tests/unit/test_windows_resolution.py
python -B -m pytest -p no:cacheprovider -q --tb=short -rs tests/integration/test_{family_policy,policy_field_browser,dashboard_browser,application_picker,parent_workspace,parent_auth_browser,audit_browser,family_report_browser,family_overview}.py
python -B -m pytest -p no:cacheprovider -q --tb=short -rs tests/integration/test_{policy_field_browser,family_policy,dashboard_browser,application_picker}.py
```

Không chạy CI hoặc kích hoạt Agent trên máy thật. Đo trễ Windows và đánh giá độc lập giữ nguyên trạng thái. Không thay đổi chính sách trên tài khoản thật.

Ngày 21/12/2026 (UTC+7), Windows 11 build 22631, nhánh codex/family-policy từ b6581c9390d9b871db458167a562a697b15e39db. Dùng SQLite tạm, HTTPS loopback và Chromium với hồ sơ thử nghiệm. Không dùng dữ liệu thật.

## Phạm vi

- FR-043/AC-043 và FR-003/AC-003. Trang gia đình và hồ sơ trẻ dùng chung trình sửa. Khi xuất bản lần đầu, chọn bản mới nhất theo thứ tự ghi chính sách trong SQLite của các máy còn đủ điều kiện. Mở trang chỉ để xem không thay đổi dữ liệu. Máy mới nhận chính sách khi ghép nối sau khi có thiết lập chung hoặc riêng.
- FR-032/AC-032 và FR-033/AC-033. Tổng hợp trước khi ký riêng cho từng máy. Giữ phần riêng theo từng trường hạn mức, từng ô lịch, mã SHA-256 ứng dụng và tên miền. Hai tên miền khác nhau vẫn dùng thứ tự so khớp DNS hiện có, kể cả khi một tên miền là miền con của tên miền kia. Không thay đổi bộ đếm thời gian.
- Quy tắc Windows dùng chung nguồn với dashboard. Chặn tên miền mặc định bằng ngoại lệ và xóa ngoại lệ để khôi phục. Các nhóm dữ liệu mẫu và NT6 chỉ xem. Không đặt số phút mặc định thay phụ huynh.

## Kiểm thử

RED hai kiểm thử HTTPS đầu tiên trả 404. GREEN cả hai đạt sau khi thêm tuyến. [Tám trường hợp mới](../../tests/integration/test_family_policy.py) bao gồm phân quyền, CSRF, lưu mã hóa, ghép máy mới, chuyển dữ liệu nhiều máy, kế thừa và khôi phục, duyệt yêu cầu, trình duyệt di động, xung đột sửa, rollback và loại máy hết hạn.

Chạy pytest -q --tb=short -ra với OPENSSL_CONF=NUL, localhost IPv4 trong tiến trình test, basetemp riêng và các tệp sau.

```
tests/integration/test_family_policy.py
tests/integration/test_dashboard_editor.py
tests/integration/test_dashboard_policy.py
tests/integration/test_dashboard_browser.py
tests/integration/test_application_picker.py
tests/integration/test_parent_workspace.py
tests/integration/test_profile_list.py
tests/integration/test_family_overview.py
tests/integration/test_policy_push.py
tests/integration/test_requests.py
tests/integration/test_enrollment.py
tests/integration/test_propagation.py
tests/contract/test_policy_integrity.py
tests/contract/test_field_migration.py
tests/unit/test_windows_resolution.py
```

Lượt đầu 139 đạt trên 140. Windows báo PermissionError khi đọc DevToolsActivePort trong lúc Chromium khởi động. Cho phép thử đọc lại trong thời hạn 40 giây ban đầu. Chạy lại nhóm family_policy, dashboard_browser, application_picker và dashboard_editor đạt 19/19.

Hồi quy toàn bộ danh sách trên sau khi sửa bộ kiểm thử đạt 140/140 trong 200,26 giây, không bỏ qua bài nào.

Chưa chạy nghiệm thu Agent trên máy trẻ, đo độ trễ thực địa, CI hoặc Railway. Chưa duyệt độc lập, không đóng gate.
