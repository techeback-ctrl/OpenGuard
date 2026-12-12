# Gói Agent ngoại tuyến cho lab Windows x64

**T002, T009/T020 và T086, FR/AC-008, 038, 040, 042, 044.** Chỉ kiểm tra sự hiện diện và tính toàn vẹn của mã cùng phụ thuộc. Ngày 12-12-2026 UTC, bản nguồn [ebc1f05](https://github.com/techeback-ctrl/OpenGuard/commit/ebc1f05dcc5e05fc60fa131b55845f73c0e92fdb), nhánh `codex/ogk-handover-19899db`. macOS 26.6 arm64 25G72, CPython 3.14.5, pip 26.1.1, pytest 9.2.0. Không chạy wheel Windows, không dùng thông tin ghép nối, không cài Service hay thay đổi máy thật.

## Đầu vào và cách kiểm tra

Bộ pin Agent ban đầu của T002 có psutil, pywin32 và websockets. Gói nguồn cũng có dnslib riêng. Để chạy các phần còn lại, [mô hình sự kiện](../../../shared/events.py) cần Pydantic, [mã hóa](../../../shared/policy_crypto.py) cần cryptography và [lịch báo cáo](../../../shared/reporting.py) cần cơ sở dữ liệu múi giờ. Giữ nguyên các phiên bản của lần chạy Windows trước.

- [Job 150629145312 tại 428135d](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48973392523/job/150629145312) ghi CPython 3.13.17 AMD64 và các mã băm của cffi, cryptography, pydantic-core và tzdata. Đọc lại các dòng chọn wheel và pip check từ log sẵn có. Chín mã băm khác lấy từ [Agent](../t002-network-transport/agent/runtime/requirements.lock), [Server](../t002-network-transport/server/runtime/requirements.lock) cho gói dùng chung đa nền tảng, [pycparser](../device-enrollment/requirements-linux-cp313.lock) và [DNS](../dns-filtering/requirements.lock). Không lấy wheel nhị phân Linux cho Windows.
- [Lock riêng cho Agent lab](../../../requirements/agent-lab-windows-amd64-cp313.lock) có bảy phụ thuộc trực tiếp và sáu phụ thuộc gián tiếp. SHA-256 `e4decfccd4f089c2d89b152601e78695668e55e4f1e38d33aa32d5918cb40a63`. Các profile T002 cũ không đổi. Profile mới yêu cầu cả websockets dù không đặt cờ transport.
- [Tải và kiểm tra lại](../../windows-agent-handover.md#windows-amd64-offline-lab-kit) bằng wheel nhị phân từ PyPI, bắt buộc hash. [Danh sách cụ thể](wheels.json) có URL, số byte, phiên bản và SHA-256. Đối chiếu JSON phát hành PyPI cho cả 13 tệp, đúng kích thước và hash, không có tệp bị thu hồi. Truy vấn OSV theo tên và phiên bản công khai cho 13 gói trả về 0 kết quả và không còn trang. Đây là ảnh chụp theo thời điểm, chưa chứng minh nguồn phát hành hay an toàn tuyệt đối.
- [Kiểm tra metadata](../../../tools/check_dependency_lock.py) dùng bộ tag và điều kiện môi trường Windows AMD64 CPython 3.13.17 mô phỏng theo runner. Đạt 13/13, không có pin thiếu, thừa, sai phiên bản, sai nền tảng hoặc thuộc vùng loại trừ đã biết. `pip install --dry-run --ignore-installed --no-index --only-binary=:all: --require-hashes --platform win_amd64 --implementation cp --python-version 3.13.17 --abi cp313` với thư mục wheel cục bộ và lock trả về đúng 13 lựa chọn. Việc cài và chạy native vẫn NOT RUN.

## Thử nghiệm

| Lớp | Kết quả |
|---|---|
| RED · [test_windows_agent_lock.py](../../../tests/unit/test_windows_agent_lock.py) | 11 lỗi do thiếu lock, profile và kiểm tra đích Windows. Khi chạy nhóm mở rộng, bộ lọc phát hiện fixture websockets 1.0 thuộc vùng bị loại. Sửa fixture dương dùng 17.4, giữ nguyên bộ lọc. |
| RED bổ sung | 11 đạt, 2 lỗi do trình đóng gói chưa hỗ trợ đưa các wheel đã xác minh vào ZIP. |
| GREEN | `python -B -m pytest -p no:cacheprovider -q tests/unit/test_windows_agent_lock.py tests/unit/test_dependency_lock.py tests/unit/test_dependency_advisories.py tests/unit/test_agent_bundle.py` đạt 65 trong 0,41 giây. Từ chối thiếu từng phụ thuộc, thiếu wheel và tệp sửa nội dung. |
| Hồi quy | `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` đạt 727, không lỗi, 28 bỏ qua trong 118,71 giây. 26 ca Windows và hai bài DNS trên Linux cô lập. |
| Tĩnh | Ba tệp Python có tối đa 272 dòng/tệp và 27 dòng/hàm. SHA-256 danh sách mã băm theo đường dẫn `d68ac0661fb0fc10812f57f255bd8ae016f01643a88489ac751576aa1da05a18`. |

[Trình đóng gói](../../../tools/agent_bundle.py) tạo hai bản ZIP giống nhau từng byte, 14.624.180 byte mỗi bản. SHA-256 `689f5cb47c29829f9b0b9724606e727d6bc08327fe30ea3b339276730e0f55ce`. Kiểm tra CRC, tên tệp, hash của 105 mục và nội dung MANIFEST.json. Không kèm mã Server, đường dẫn SCM thử, khóa, chứng chỉ, trạng thái thiết bị hay bộ cài hệ thống. Bản này được ghi bên ngoài Git, không tải lên dịch vụ phát hành.

**PARTIAL.** Vẫn cần người đánh giá độc lập, xác minh publisher, kiểm thử cài trong môi trường sạch trên Windows 10/11 x64, Tk và pywin32, cấu hình Server và cấp khóa tin cậy, cài/gỡ Service, khôi phục sau lỗi và đối chiếu cấu hình hệ điều hành. [Điều kiện nghiệm thu](../final-product-acceptance.md) giữ nguyên.
