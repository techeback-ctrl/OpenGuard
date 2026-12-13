# Server HTTPS/WSS cục bộ và hai thiết bị giả lập

## Khi mở lại cơ sở dữ liệu Lab

Dùng đúng bộ khóa đã cấp cho cơ sở dữ liệu. [Kiểm tra lúc đọc và ghi](../offline-event-sync/README.md#đối-chiếu-khóa-trước-khi-ghi-hoạt-động) diễn ra theo từng thao tác đã cấp quyền. Phản hồi thành công của `/health` chỉ xác nhận Server đang đáp ứng. Khi dữ liệu cũ không còn đọc được, dừng thử nghiệm, đối chiếu nguồn cấu hình được bảo vệ và khôi phục bộ khóa gốc. Không tạo lại DB, không thay khóa bằng giá trị ngẫu nhiên và không xóa hàng đợi của thiết bị.

Nếu Agent đã dừng vì lô bị từ chối, người quản trị Lab cần khởi động lại trong phạm vi đã được phép sau khi khôi phục Server. Xác minh lại phiên, đồng ý, trạng thái xóa, chính sách và biên nhận của lô, sau đó đối chiếu báo cáo hai phía. Không tự kích hoạt lại một máy đã bị quản trị viên dừng hoặc đã thu hồi quyền. Nếu thiếu khóa gốc hoặc nghi ngờ kho chứa nhiều khóa, giữ nguyên dữ liệu và chuyển cho người có thẩm quyền xử lý. Chưa có quy trình luân chuyển khóa được nghiệm thu.

## Cấu hình Server cho Lab LAN cô lập

**PARTIAL · P1 bàn giao.** T014/T025 (FR/AC-038, 2C-08, 2B-03 và 2D.3-13). Đối chiếu thêm ghép nối T010/T021 (009), phiên T013/T024 (037), chính sách T060/T068 (033), xóa T075/T082 (029) và lịch sử T077/T084 (034). Đầu vào [01af0ab](https://github.com/techeback-ctrl/OpenGuard/commit/01af0abc321d5deb3ab570b3bfcf60046fb424a5). Cùng mã [Server](../../../server/runtime.py) dùng được cho cấu hình loopback hoặc một địa chỉ IPv4 riêng do quản trị viên chọn theo [Plan](../../../specs/001-openguard-kids-mvp/plan.md#final-specification--plan--owner-approval-2026-12-08). Đã thử giao thức trên máy cục bộ, chưa mở cổng trên LAN hoặc xác minh truy cập liên máy.

### Phạm vi của cấu hình

- Mặc định chỉ nghe `127.0.0.1:8443`. Chấp nhận Host là localhost hoặc 127.0.0.1 kèm cổng thật. Máy khách phải dùng đúng địa chỉ đã chọn xuyên suốt phiên.
- Trên **mạng lab cô lập đã được phép**, chỉ định một `--lab-ip` và lặp `--allow-peer` cho từng IP máy khách. Dùng IPv4 thập phân chuẩn trong 10.0.0.0/8, 172.16.0.0/12 hoặc 192.168.0.0/16. Từ chối địa chỉ đại diện cho mọi giao diện, địa chỉ công cộng, tên DNS, CIDR, IP sai định dạng, danh sách trống hoặc trùng lặp. Không suy ra subnet hoặc tự tìm máy. Quản trị viên cần kiểm tra địa chỉ thực tế, đường đi trực tiếp và phân tách mạng. Không dùng proxy, chuyển tiếp cổng, máy chia sẻ NAT hoặc địa chỉ công cộng.
- [Kiểm tra trước khi vào ứng dụng](../../../server/lab_endpoint.py) dùng địa chỉ nguồn do kết nối cung cấp. Không tin X-Forwarded-For. Lọc sau bắt tay TLS, không thay tường lửa hoặc xác thực phiên, token, quyền sở hữu và CSRF. Danh sách máy chỉ ở cấu hình tiến trình, không thêm bảng hoặc ghi access log. IP nguồn trong F4 vẫn theo [danh mục](../../../PRIVACY.md#server-sqlite-columns-in-the-lab). Một IP được phép không chứng minh danh tính của người dùng hay thiết bị.
- Yêu cầu HTTPS/WSS, Host duy nhất đúng IP và cổng, Origin nếu có phải khớp chính xác nguồn HTTPS. Client mang token có thể không gửi Origin. Giữ trang báo cáo ở `no-referrer`. Chrome gửi Origin null khi gửi biểu mẫu HTML gốc. Chỉ chấp nhận trường hợp này trên POST biểu mẫu xóa ngày hoặc tuần đúng đường dẫn, kiểu nội dung và các trường Fetch Metadata duy nhất xác nhận điều hướng tài liệu cùng nguồn. Vẫn bắt buộc mọi bước kiểm tra ở [bộ xử lý xóa](../../../server/report_ui.py). Từ chối Origin null ở WSS, API JSON và các đường dẫn khác.
- Trước khi tạo DB, kiểm tra chuỗi chứng chỉ, thời hạn và SAN kiểu IP khớp chính xác IP Server. Với loopback, tiếp tục yêu cầu cả tên localhost và IPv4 127.0.0.1. TLS tối thiểu 1.2, một worker, tắt proxy headers, access log và telemetry.

### Chuẩn bị khi có Lab được cấp quyền

Dùng **một DB mới** trong thư mục riêng của Lab, cấp bảy khóa độc lập qua môi trường quản trị như mục [chạy cục bộ](#chạy-lại-trên-máy-lab). Không sinh lại khóa khi mở DB đã có. Chuẩn bị CA và chứng chỉ cho đúng địa chỉ trước khi khởi tạo. Với thử nghiệm dùng một lần, gọi `generate(root / "tls", lan_ip=os.environ["OGK_LAB_IP"])` trong [tiện ích TLS](../../../tools/lab_tls.py), chuyển khóa riêng CA khỏi thư mục TLS như ví dụ bên dưới. Không cài CA toàn hệ thống. Chỉ chuyển chứng chỉ CA công khai và dấu vân tay chứng chỉ lá qua kênh được tin cậy. Dùng hồ sơ trình duyệt Lab riêng và kiểm tra chứng chỉ, không bỏ qua lỗi TLS.

Ví dụ Bash dùng các biến chứa đường dẫn tuyệt đối và địa chỉ đã xác minh. `--init` tạo DB và thoát, không nhận kết nối. `--serve` chỉ dùng trên máy Server đã được cấp phép. Nếu phụ huynh dùng máy Server làm Dashboard, khai báo chính IP riêng đó như một peer được phép. Dừng bằng Ctrl+C và kiểm tra cổng đã đóng.

```bash
args=(--db "$LAB/family.db" --tls-dir "$LAB/tls" --port 8443
      --lab-ip "$OGK_LAB_IP" --allow-peer "$PARENT_IP" --allow-peer "$CLIENT_IP")
python -B -m server.runtime --init "${args[@]}"
python -B -m tools.provision_parent --db "$LAB/family.db"
python -B -m server.runtime --serve "${args[@]}"
```

Từ máy phụ huynh đã được phép, kiểm tra `https://<IP-Server>:8443/health` và `/ui/login`, đăng nhập, tạo hồ sơ tổng hợp và xác nhận mã ghép. Nếu IP nguồn hoặc chứng chỉ sai, dừng và kiểm tra lại cấu hình. Không tự mở quyền toàn mạng. [API tích hợp Core](../windows-agent-integration/README.md#kết-nối-core-với-server-lan) nhận cấu hình địa chỉ riêng trong bộ thử. Service SCM v3 vẫn chỉ dùng loopback. Chưa cấp khóa ký riêng cho Core qua LAN. Không dùng khóa ký gốc, khóa mẫu SCM hoặc dữ liệu trẻ thật để thử liên máy.

### Kết quả kiểm thử cấu hình

Ngày 12-12-2026 UTC trên nhánh `codex/ogk-handover-19899db`, macOS 26.6 arm64 25G72, Python 3.14.5, SQLite 3.54.1, pytest 9.2.0, Uvicorn 0.56.0 và Chrome headless. Tài khoản, khóa, IP và hoạt động tổng hợp. Không thử Windows Client, không đổi DNS, firewall hoặc kho tin cậy của hệ điều hành. Không chạy CI hay triển khai.

[Kiểm thử đầu vào, TLS và HTTP/WSS](../../../tests/integration/test_server_lan.py) dùng khởi tạo không lắng nghe cho LAN, cặp socket cục bộ, yêu cầu ASGI mô phỏng và tiến trình thật trên loopback. [Luồng hai địa chỉ giả lập](../../../tests/integration/test_server_lan_flow.py) dùng hai listener loopback, kiểm tra chứng chỉ theo IP LAN và pin trước khi gửi dữ liệu. Fixture thay địa chỉ nguồn trong phạm vi ASGI, không dùng header do máy khách cung cấp. Trên DB trống, đăng nhập qua biểu mẫu, tạo hồ sơ, ghép đúng một lần, từ chối dùng lại mã, xuất bản và xác minh chính sách bản 1, mở lại phiên lệnh WSS. Nhật ký trả hai thay đổi đúng nguồn, bỏ qua IP khai trong header. Bộ thử dẫn xuất khóa ký theo thiết bị tại chỗ, chưa thử cấp khóa từ xa.

[Dashboard](../../../tests/integration/test_dashboard_browser.py) và [báo cáo](../../../tests/integration/test_report_browser.py) chạy trong Chromium qua cùng bộ lọc. Xác nhận ghép nối, sửa lịch, ADD15, xóa có JavaScript và gửi biểu mẫu HTML gốc. Khi chưa có ACK thiết bị, báo cáo hiển thị trạng thái chờ. Dữ liệu vẫn còn nguyên nếu phiên trẻ, CSRF sai hoặc không xác nhận xóa.

| Lượt | Kết quả |
|---|---|
| RED · `tests/integration/test_server_lan.py` | 26 lỗi trong 4,82 giây. HTTPS chấp nhận nguồn không khớp, WSS chấp nhận nguồn khác khi token hợp lệ, chưa hỗ trợ cờ LAN và chứng chỉ theo IP. |
| GREEN · cùng tệp | 26 đạt trong 6,02 giây. Thêm kiểm tra hai địa chỉ giả lập và trường hợp bị từ chối, 48 đạt trong 8,05 giây. |
| RED bổ sung · Chromium | 4 đạt, 1 lỗi trong 20,54 giây. Sau khi thêm quan sát chỉ ghi giá trị đúng/sai, xác nhận Chrome gửi Origin null, không gửi Referer và bộ lọc từ chối biểu mẫu trong 11,78 giây. Kiểm tra điều kiện cụ thể ban đầu thất bại trong 0,60 giây. |
| Sửa và chạy nhóm bên dưới | 117 đạt, 1 lỗi trong 39,77 giây. Thiếu thư mục cha khi tạo chứng chỉ sai IP cho ca thử. Sửa fixture, thêm ca kiểm tra quyền xóa. Chạy lại 119/119 đạt trong 41,48 giây. |
| Hồi quy toàn bộ · `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` | 914 đạt, 28 bỏ qua trong 146,58 giây. 26 ca cần Windows, hai ca DNS qua trình duyệt cần Linux cô lập. Sau cập nhật liên kết, `tests/contract/test_delivery_trace.py` đạt 3/3. |
| Wheel ngoại tuyến | Dùng `tests/lab/check_installed_wheel.py`, kiểm tra đủ 175 tệp, cài tách biệt và import thành công. SHA-256 `e271be16e1ec3a34bd785d328f6ae95070a536a53d5c3ca39291c5055ad3bc92`. Không tạo bộ cài Windows từ wheel này. |

```bash
python -B -m pytest -p no:cacheprovider -q tests/integration/test_{server_lan,server_lan_flow,server_runtime,enrollment,report_browser,dashboard_browser,report_ui,parent_auth_browser,requests_auth_browser,pin_rotation}.py tests/lab/test_tls_loopback.py tests/contract/test_delivery_trace.py --tb=short --show-capture=no
```

SHA-256 của danh sách SHA-256 và đường dẫn chín tệp Python thay đổi theo thứ tự `LC_ALL=C` là `d79679710f0f883019ffaa6649972fe0b531900e01cf4f2db043b20ef163dc82`. Kết quả chỉ áp dụng cho Lab cục bộ. Còn kiểm tra địa chỉ thực, kết nối từ máy thứ hai, phân tách mạng, nhận diện ứng dụng và người dùng, vòng đời khóa, tác động thật và đánh giá độc lập.

## Mốc loopback ban đầu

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
