# Server HTTPS/WSS cục bộ và hai thiết bị giả lập

Ngày 12-12-2026 UTC, kết thúc hồi quy lúc 16:58 UTC. Nhánh `codex/ogk-handover-19899db`, đầu vào [35c910d](https://github.com/techeback-ctrl/OpenGuard/commit/35c910d738960d78aed7bea8dfa931fc9406d985), Constitution v0.1.34. [Mapping task và FR/AC](../../../specs/001-openguard-kids-mvp/traceability.md#p1-bàn-giao--server-chạy-ở-tiến-trình-riêng).

## Chạy lại trên máy lab

Cách ngắn nhất từ checkout có môi trường kiểm thử là chạy `python -B -m pytest -p no:cacheprovider -q tests/integration/test_server_runtime.py`. Bài kiểm thử tự tạo CA tạm, DB mới, bảy khóa ngẫu nhiên và hai phiên Server liên tiếp. Mọi kết nối ở loopback. Không cài CA vào hệ điều hành.

Để mở Dashboard thủ công, dùng terminal riêng trong lab cô lập, checkout và môi trường đã có các phụ thuộc Server, Argon2, cryptography, websockets, OpenSSL và múi giờ Việt Nam. Đặt `TMPDIR` vào thư mục tạm cá nhân được phép bên ngoài repo. Đoạn sau dùng POSIX shell, tạo thư mục mới, giữ khóa CA bên ngoài thư mục TLS của Server và cấp khóa môi trường chỉ cho các tiến trình lab. Tắt chế độ ghi lệnh chi tiết. Dùng tài khoản tổng hợp, không ghi màn hình lúc nhập mật khẩu.

```sh
(
  set -eu
  set +x
  umask 077
  lab=$(mktemp -d "${TMPDIR:?}/ogk-local.XXXXXXXX")
  export OGK_LAB_DIR="$lab"
  python -B -c 'import os
from pathlib import Path
from tools.lab_tls import generate
root = Path(os.environ["OGK_LAB_DIR"])
tls = generate(root / "tls")
(tls / "ca.key").rename(root / "ca.key")'
  for name in ENROLLMENT CONSENT PARENT_AUTH POLICY_STORAGE POLICY_SIGNING COMMAND_STORAGE EVENT_STORAGE
  do
    key=$(openssl rand -hex 32)
    export "OGK_${name}_KEY=$key"
  done
  unset key
  python -B -m server.runtime --init --db "$lab/family.db" --tls-dir "$lab/tls"
  python -B -m tools.provision_parent --db "$lab/family.db"
  printf 'Lab directory %s\n' "$lab"
  python -B -m server.runtime --serve --db "$lab/family.db" --tls-dir "$lab/tls"
)
```

Từ một terminal khác, đặt `lab` theo đường dẫn vừa in, chạy `curl --noproxy '*' --cacert "$lab/tls/ca.pem" https://127.0.0.1:8443/health` và kiểm tra JSON `{"status":"ok"}`. Truy cập `https://localhost:8443/ui/login` chỉ từ hồ sơ trình duyệt lab riêng đã cấu hình tin cậy CA này. Không bỏ qua lỗi TLS. Xem [cách tạo hồ sơ](../family-onboarding/README.md). Dừng bằng Ctrl+C và hủy thư mục tạm theo quy trình lab, bao gồm khóa riêng, DB và sidecar.

**Chỉ dùng một lần.** Khóa môi trường của ví dụ mất khi thoát subshell. Để thử khởi động lại dùng bài kiểm thử tự động hoặc cấp lại chính xác cùng bộ khóa qua môi trường quản trị được bảo vệ. Không sinh khóa mới cho DB cũ. CLI kiểm tra định dạng, độ dài, trùng lặp và từ chối khóa toàn số 0. CLI chưa xác minh bộ khóa hợp lệ về định dạng có khớp DB cũ. Không dùng cho dữ liệu thật. Chưa thêm metadata nhận dạng bộ khóa vào DB. Chế độ `--serve` yêu cầu schema bảo vệ v11, không dùng để nâng cấp DB cũ.

## Nhật ký tổng hợp

macOS 26.6 arm64 25G72, Python 3.14.5, pytest 9.2.0, SQLite 3.54.1, FastAPI 0.166.0, Uvicorn 0.56.0, cryptography 51.0.1. [CLI](../../../server/runtime.py), [kiểm tra cấu hình trước khi mở DB](../../../server/app.py), [kiểm thử](../../../tests/integration/test_server_runtime.py). Chạy `python -B -m pytest -p no:cacheprovider -q` với các đối số sau.

| Lớp và đối số | Kết quả thực tế |
|---|---|
| RED · `tests/integration/test_server_runtime.py` | 6 thất bại ban đầu, 8 sau khi mở rộng. Bốn trường hợp khóa trùng, ngắn hoặc mutable không bị từ chối đúng lúc. CLI chưa có. |
| GREEN · cùng tệp | 8 đạt trong 6,50 giây. |
| RED bổ sung · cùng tệp | Kiểm tra phát hiện lựa chọn WebSocket tự động và lỗi cổng bận không có thông báo. |
| GREEN · cùng tệp | 9 đạt trong 6,62 giây. Chỉ định websockets-sansio, từ chối CA sai, cổng bận trả lỗi ngắn, không in khóa. |
| Hồi quy · `-ra --tb=short --show-capture=no` | 601 đạt, 0 lỗi, 28 bỏ qua trong 114,47 giây. 26 ca Windows và 2 ca trình duyệt DNS Linux cô lập. |
| Tĩnh | `git diff --check` đạt. AST ba tệp Python có tối đa 241 dòng/tệp và 31 dòng/hàm. A09 còn mở. |

Hai thiết bị dùng hai vault mô phỏng, thiết bị thứ hai không thấy yêu cầu của thiết bị thứ nhất. Hai lần duyệt cùng yêu cầu chỉ tăng 900 giây một lần trong journal tổng hợp qua WSS. Báo cáo tuần của phụ huynh và thiết bị thứ nhất có một truy vấn, thiết bị thứ hai có 0. Sau khởi động lại còn hai thiết bị, chính sách xác minh được và năm mục nhật ký đúng loại. Thử khóa của thiết bị khác bị từ chối. Bài kiểm thử tự dẫn xuất khóa xác minh bằng khóa gốc ở phía mô phỏng, chưa cấp khóa cho Agent Windows.

SHA-256 của bài tích hợp là `81aa22f2dd51726940dbe5b0ef78af22b46bc0371f4c4a4ff19efb096b4ea3da`. SHA-256 danh sách `shasum -a 256` của ba tệp Python xếp theo đường dẫn là `91f608bfaeb19e8dc3bde1d118a3ca6050c97a27c2110213af1466ec6ec7bea9`.

**PARTIAL.** Chưa chạy qua LAN, chưa có đồng hồ đo tác động thật của lệnh, kiểm thử Windows 10/11, review độc lập hoặc nghiệm thu vòng đời khóa. Không đổi cấu hình máy, không CI hoặc triển khai. Không đóng task.
