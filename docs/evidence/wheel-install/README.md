# Kiểm tra cài wheel ngoại tuyến

P3 bàn giao, T002, T046/T051, T086, FR-024/AC-024. Nhánh `codex/ogk-handover-19899db` từ [5a96323](https://github.com/techeback-ctrl/OpenGuard/commit/5a9632304a7efb04d2fa6aed605728e673c403dd). Chạy ngày 13-12-2026 giờ Việt Nam, kết thúc hồi quy khoảng 00:04. macOS 26.6 arm64 25G72, Python 3.11.16 với setuptools 84.0.0 để build, môi trường thử Python 3.14.5 với pip 26.1.1, pytest 9.2.0 và các thư viện Lab có sẵn.

## Tái hiện

Từ checkout tin cậy, đặt thư mục tạm ngoài repo, dùng môi trường Lab riêng có pip, dnslib và phụ thuộc Server. Truyền đường dẫn tuyệt đối tới Python có setuptools ≥77 qua `BUILD_PYTHON`. Lệnh sau tự tạo và thu dọn thư mục thử. Không cần quyền Administrator, kết nối mạng hoặc Windows Service.

```sh
python -I -B tests/lab/check_installed_wheel.py "$BUILD_PYTHON"
python -B -m pytest -p no:cacheprovider -q tests/unit/test_bootstrap.py tests/unit/test_categories.py tests/unit/test_agent_bundle.py tests/integration/test_dns_service.py
```

[Bài kiểm tra](../../../tests/lab/check_installed_wheel.py) build từ bản sao riêng, đặt SOURCE_DATE_EPOCH cố định, so từng byte của các tệp ứng dụng và kiểm tra CRC. Sau đó cài bằng pip với `--no-index --no-deps --no-cache-dir --target` vào thư mục trống. Trình thông dịch cô lập kiểm tra nguồn import, tài nguyên giao diện, số miền và việc loại fixture kịch bản. Bài này chạy riêng vì môi trường kiểm thử thường xuyên không yêu cầu công cụ build.

| Bước | Kết quả |
|---|---|
| RED | 2 lỗi và 5 đạt trong test_bootstrap. Wheel build thành công nhưng thiếu sáu tệp agent/dns gồm cache, listener, proxy, safesearch, service, wire và thiếu fixtures/domain_categories.csv. |
| GREEN | [pyproject.toml](../../../pyproject.toml) khai báo rõ dữ liệu, giữ namespaces=false và thêm dấu nhận diện package cho DNS và fixtures. Cả hai lần build và cài đều đạt. 171 tệp ứng dụng đúng từng byte, 216 miền tổng hợp trong 6 nhóm. Hai cảnh báo bỏ qua bytecode do chạy với -B. |
| Hồi quy liên quan | 27 đạt trong 2,02 giây, gồm ZIP nguồn, danh mục và DNS service. |
| Hồi quy chung | `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` đạt 603, lỗi 0, bỏ qua 28 trong 117,40 giây. Cần Windows cho 26 ca và trình duyệt Linux cô lập cho 2 ca. |
| Tĩnh | `git diff --check` đạt. 4 tệp Python tối đa 82 dòng/tệp và 25 dòng/hàm theo AST. |

Cả hai bản `openguard_kids-0.0.0-py3-none-any.whl` có SHA-256 `8e8104e0751f6cc1c0dd3cfc826030af0f5dcb16395d9fac6f2c004d5b7e1f46`. Không phát hành wheel thử. Gói gồm Agent và Server. Dùng môi trường riêng tránh xung đột package `fixtures`. Không thay đổi khóa phụ thuộc hoặc tự cài thư viện.

**PARTIAL.** Chưa đóng task, chưa có bộ cài Windows cho người dùng, Service host độc lập, chứng cứ đăng ký/gỡ/khôi phục, kiểm tra phụ thuộc Windows hoàn chỉnh, ký bản dựng hoặc review độc lập. Không CI, triển khai hay kích hoạt hạn chế. Xem [điều kiện Windows](../../windows-agent-handover.md).
