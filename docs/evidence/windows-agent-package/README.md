# Gói Agent ngoại tuyến cho lab Windows x64

## Trình cài giao diện Lab

### Bản r33 dừng khi không thể trả danh tính Service

**Bản thử cho VM được cấp quyền.** [Core LAN](../windows-agent-integration/README.md#vòng-đời-service-với-core-lan) đóng kênh và báo dừng Core khi Windows không thể trả luồng về danh tính Service. Không chạy mã trong thư mục cài của người dùng dưới quyền LocalSystem. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r33.pyz` | 14.662.258 | `d714cd6ed255830e3b26705d5ea1d43963a2773992a0e0379f5c4ecaee33c30b` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r33.zip` | 14.653.286 | `6fb37dda17a00c49f4adc33fb5499b8d7f16480abb426c31e1ba8d357aad5a4d` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 99 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.782 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r32 tích hợp lớp Service LAN

**Bản r32 đã được thay thế bằng r33.** [Lớp Service LAN](../windows-agent-integration/README.md#vòng-đời-service-với-core-lan) đã qua kiểm tra vòng đời với SCM mô phỏng. Không dùng mã từ thư mục cài giao diện làm mã chạy dưới quyền LocalSystem. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r32.pyz` | 14.662.112 | `568badcd81561986a26576b3cbbee694f84da221ddedd7297aa3060e84633e53` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r32.zip` | 14.653.147 | `b11f318d7d466de6e6b55c4f57ff8a7b9316012b972e54c492696ea59d0a4325` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 99 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.782 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r31 không tạo lại thư mục khi mở kho

**Bản r31 đã được thay thế bằng r32.** [Kiểm tra L01](../windows-agent-integration/README.md#quyền-khởi-tạo-kho-một-lần-trong-l01) dừng khi thư mục biến mất trong lúc mở. Nếu còn khóa hay tệp phụ nhưng mất DB xác thực, giữ nguyên dữ liệu còn lại. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r31.pyz` | 14.660.556 | `d25a28fa49c5d11612bec445ac346e502f4a2f1965e053fbcd93dc38e4350d92` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r31.zip` | 14.651.630 | `092e67435d3445b629d077152beddeb258fe5a85302709be3b865baaa17b9ebd` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 99 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.782 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r30 bảo vệ quyền khởi tạo kho

**Bản r30 đã được thay thế bằng r31.** [Core lưu trạng thái khởi tạo trong L01](../windows-agent-integration/README.md#quyền-khởi-tạo-kho-một-lần-trong-l01). Khi đã dùng quyền, mất toàn bộ thư mục runtime sẽ dừng an toàn. Kho cũ đã ghép cần đủ dữ liệu gốc để mở lại. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r30.pyz` | 14.660.461 | `d1d53efc3593007002fae7ea32f4a1dabf59ec8a873c8bf94f1adf55f7e899f8` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r30.zip` | 14.651.529 | `23057dbe3fd4666e9dfb3a3450f94124fb3ae04967eb8e32efd37198470f65ef` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 99 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.782 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r29 kiểm tra chứng chỉ trong Core LAN

**Bản r29 đã được thay thế bằng r30.** [Core tự đối chiếu chứng chỉ](../windows-agent-integration/README.md#core-đối-chiếu-chứng-chỉ-trước-khi-ghi-kho) trước khi ghi kho và gửi mã ghép. Đường LAN cần tệp công khai cho từng dấu vân tay đã cấp. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r29.pyz` | 14.659.603 | `c5f34d4566bf719833c744d3c739317cc9f57d6941b1b0e4160a6910f9d15809` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r29.zip` | 14.650.684 | `39c9771c4110dd4d7b94203ff9046653c3e6bfb29c3e6d12fd4c8d24b6eb75b8` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 99 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.782 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r28 đối chiếu Server từ trình cài

**Bản r28 đã được thay thế bằng r29.** [Cửa sổ Đối chiếu Server](../windows-agent-integration/README.md#đối-chiếu-server-ngoại-tuyến) xác minh IP, chuỗi chứng chỉ và dấu vân tay đã cấp. Chưa kết nối tới Server hoặc lưu cấu hình. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r28.pyz` | 14.659.085 | `fe8d545296340da9aa32356d4addd951747f22fc567bf3e076c5e7f1c622c3a3` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r28.zip` | 14.650.172 | `42717c02c7d4c5d951e9af5a4240103eb898b38aa68c46e3a6f0e9de77963448` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 99 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.782 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r27 có đối chiếu Server ngoại tuyến

**Bản trung gian r27 đã được thay thế bằng r28.** Giữ mã băm để phân biệt bản dựng. Dùng r28 để kiểm tra cửa sổ và chuỗi có chứng chỉ trung gian.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r27.pyz` | 14.655.937 | `62feb84d5e0fb7557ad9f855e78b3312dffc999a04af971557583b903d91e6fc` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r27.zip` | 14.647.386 | `a844b00fafe250713521d5a2d81059f425fdc057b9c6e4c2c98ac60204682967` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 98 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. Bản trung gian chỉ có dòng lệnh, chưa kiểm tra cài và gỡ bản này. Không dùng bản này để nghiệm thu.

### Bản r26 kiểm tra cấu hình trước khi ghép

**Bản r26 đã được thay thế bằng r27.** [Kiểm tra cấu hình Core](../windows-agent-integration/README.md#kiểm-tra-cấu-hình-core-trước-khi-ghép) trước khi tạo kho và trước khi chuyển mã tới Server. Không kèm chứng chỉ hoặc khóa của quản trị viên. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r26.pyz` | 14.654.376 | `29d439da46993c780cc4ddce5871801b487131f626aed939a912e85297764505` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r26.zip` | 14.645.773 | `ad152cbc1ddcc28a03c471de5b5b49e040dee54d84fad7eebb6075cacd2baf09` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 97 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.780 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r25 xác minh mã thiết bị trước khi lưu

**Bản r25 đã được thay thế bằng r26.** [Kiểm tra định danh khi ghép](../device-enrollment/README.md#xác-minh-mã-thiết-bị-trước-khi-lưu) trong kho Core và trên giao diện. Khi chưa rõ Server đã xử lý hay chưa, phụ huynh cần đối chiếu danh sách thiết bị trước khi tạo mã mới. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r25.pyz` | 14.652.186 | `9d1af316a8ef8adabd916639148249add339a850746a17458e5466ff2b7f497e` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r25.zip` | 14.643.487 | `a066d571832a4f4ca190cd132b67c9577061f81cac11ca8a31a628bf6b6b5929` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 96 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.779 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r24 xem tiếp lịch sử thay đổi

**Bản r24 đã được thay thế bằng r25.** [Xem lịch sử sau một mục quá lớn](../activity-audit-integration/README.md#xem-lịch-sử-sau-một-mục-quá-lớn) trong Góc của em. Nếu quyền đọc thay đổi giữa chừng, giao diện ẩn nội dung và vô hiệu hóa nút xem tiếp. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r24.pyz` | 14.651.705 | `a3dd2ef115aaa51c43fdfbd9a7ba59be58021a593e98b63ff03abddf21821512` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r24.zip` | 14.643.024 | `58c904f2897c155389f9231e41b401c6351b224e9553e01f235b21e507b95215` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 96 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.779 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r23 kiểm tra tệp đang được sử dụng

**Bản r23 đã được thay thế bằng r24.** [Thử xung đột khi gỡ](#gỡ-giao-diện-khi-windows-đang-giữ-tệp). Kiểm tra trước khi xóa và dừng nếu không xác minh được phần còn lại. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r23.pyz` | 14.650.853 | `a0813999e1f6aeb3f7bcfc98fdf1727971d357348e564ee6861ccad43ba01ba7` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r23.zip` | 14.642.206 | `c65940bd619947f322fe33c6835612f3326e01c5a225c42c968f5d47a6f4e635` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 96 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.779 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

#### Gỡ giao diện khi Windows đang giữ tệp

**P3 bàn giao · PARTIAL.** T002, T009/T020 và T086, FR/AC-008 và 042, III.8, III.12, I-01. Từ [d8ba317](https://github.com/techeback-ctrl/OpenGuard/commit/d8ba317f0d953bf651fed6f75f6a42e8c2a647d7) trên `codex/ogk-handover-19899db`. Ngày 13-12-2026 giờ Việt Nam, macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0. Chỉ dùng cây thử tạm và tệp giả trong Lab. Chưa chạy trên Windows.

**Phạm vi.** Một tệp có thể đọc được nhưng tiến trình khác chưa cho phép xóa. Trước sửa, khi mô phỏng tình trạng này tại `pyvenv.cfg`, trình gỡ đã xóa các tệp sâu hơn rồi mới gặp lỗi. Biên nhận nguyên vẹn không còn khớp với thư mục. Không thể suy ra các tệp còn lại thuộc bản cài chỉ bằng cách rút ngắn biên nhận.

Theo [hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#gỡ-giao-diện-khi-windows-đang-giữ-tệp), [trình gỡ](../../../tools/lab_setup.py) kiểm tra quyền trước lần xóa đầu tiên. [Phần mở tệp](../../../tools/lab_setup_layout.py) yêu cầu quyền DELETE trên mục có sẵn, cho phép chia sẻ đọc, ghi và xóa, đóng từng handle khi kiểm tra xong. Biên nhận được kiểm tra trên chính handle độc quyền. Không đặt cờ xóa khi đóng hoặc sửa thuộc tính. Cách mở thư mục, cờ reparse và chia sẻ theo [Microsoft Learn, CreateFileW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew). Việc mở thành công không bảo đảm tệp sẽ còn xóa được ở bước sau.

Nếu gặp lỗi chia sẻ 32 sau lần kiểm tra, chờ 100 ms và thử lại tối đa một lần khi còn giữ khóa gốc. Xác minh lại gốc, nội dung biên nhận và toàn bộ phần còn lại với danh sách trong RAM. Chỉ bỏ mục sau khi việc xóa chính mục ấy đã thành công. Không thử lại tự động khi đổi cây, mất quyền, đã nhả khóa hoặc chưa có biên nhận. [Thông báo](../../../tools/lab_setup_ui.py) phân biệt chưa xóa được với đã xóa một phần. Không hứa hoàn tác nếu có sự cố sau lần xóa đầu tiên.

| Lần chạy | Kết quả |
|---|---|
| RED · [kiểm thử chia sẻ](../../../tests/unit/test_setup_sharing.py) | 20 lỗi trong 0,40 giây. Có lỗi sau khi đã bắt đầu xóa, thiếu kiểm tra trước, thiếu thông báo đúng trạng thái và thiếu các hàm mở Win32. |
| GREEN và bổ sung | 20/20 đạt trong 1,27 giây. Thêm bốn ca lỗi khi đóng handle hoặc thay gốc và biên nhận. Kiểm tra cả thay đổi nội dung, mất tệp, tệp lạ, lỗi dai dẳng, thiếu quyền và không tiếp tục từ biên nhận cũ. |
| Nhóm cài đặt | 209 đạt, 1 bỏ qua trong 6,40 giây. Dùng `python -B -m pytest -p no:cacheprovider -q tests/unit/test_setup_*.py tests/unit/test_{lab_setup,windows_agent_lock,agent_bundle}.py tests/lab/test_runtime.py -ra --tb=short --show-capture=no`. |
| Hồi quy | `python -B -m pytest -p no:cacheprovider -q tests/unit tests/contract tests/lab -ra --tb=short --show-capture=no` đạt 862, lỗi 0, bỏ qua 3 trong 20,76 giây. Các bài bỏ qua cần Client có giao diện. Không chạy lại toàn bộ tích hợp Server trong lần sửa trình cài này. |
| Trực tiếp trên r23 | Dùng pip ngoại tuyến với đích cp313 win_amd64 và tệp khởi chạy trơ. Ngắt trước tệp nguồn thứ hai bằng ENOSPC, dọn cây, cài lại. Từ cây cài, chạy `tests/integration/test_{service_binding,child_view_freshness,report_ui}.py`, đạt 60/60 trong 20,18 giây. Cả 86 mô-đun Agent và shared đã nạp từ bản cài. Phụ thuộc thực thi là của macOS, IPC Windows mô phỏng. |
| Gỡ trực tiếp trên r23 | Biên nhận chỉ đọc hoặc từ chối quyền xóa `pyvenv.cfg` ở bước kiểm tra đều giữ nguyên cây 1.779 tệp và 197 thư mục. Khi mô phỏng lỗi 32 ở lần xóa thứ hai, đối chiếu đúng 1.975 mục còn lại, thử lại một lần và gỡ sạch. Tổng 1.781 lượt gọi unlink tính cả lần bị từ chối và lần xóa biên nhận. |
| Tk và tính toàn vẹn | Nạp trực tiếp giao diện nhúng trên CPython 3.11, cửa sổ Tk ẩn. Hai thông báo riêng, yêu cầu kích thước 517 × 338, không hiện đường dẫn giả, bốn nút về trạng thái khả dụng. Kiểm tra đầu vào VM nhận đúng 109 mục, từ chối dạng mã băm sai, sai giá trị, đường dẫn tương đối và gói cũ không khớp ba mô-đun. Không kích hoạt bài Client. |

Năm tệp Python dài nhất 480 dòng, hàm dài nhất 40 dòng. SHA-256 của danh sách `shasum -a 256` theo đường dẫn sắp bằng `LC_ALL=C` là `e8450062a87ca6422ea8af63ff0542125f2a9495b762d05709072210d5fb9ade`. Các bộ kiểm thử có phần giao nhau. Không cộng số ca.

**Còn mở.** [Kiểm thử dành riêng cho Client](../../../tests/lab/test_runtime.py) nay giữ tệp cấu hình của chính bản thử ở chế độ đọc, không cho xóa, yêu cầu mã 32 và cây còn nguyên trước khi nhả handle và gỡ lại. Cần chạy theo [hướng dẫn VM](../../windows-agent-handover.md#verify-recovery-in-a-disposable-client-vm) trên cả hai bản Windows. Chưa xác nhận hành vi Win32, thay đổi quyền trong lúc gỡ, gián đoạn nguồn, SCM, gỡ Core, phục hồi mạng hoặc bản cài đầy đủ. Không sửa ACL, không dừng ứng dụng ngoài, không chạy CI hoặc tự duyệt.

### Bản r22 kiểm tra quyền trước khi trả báo cáo

**Bản r22 đã được thay thế bằng r23.** [Góc của em](../parent-child-report-ui/README.md#phản-hồi-đến-muộn-sau-khi-xóa-hoặc-mất-quyền) không nhận báo cáo thuộc thế hệ đã xóa mà Core đã xác minh. Cần dùng cùng phiên bản Core để áp dụng kiểm tra này. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r22.pyz` | 14.649.846 | `1ef599bd915ef7bb1647c2f993d638060f3fe958953c8c5e8594b32787818baa` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r22.zip` | 14.641.997 | `e42375a0945d996581a26cca3254968aeacaafcfd22d8498b3a4794eae0c3091` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 96 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.779 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r21 kết nối giao diện với Core LAN

**Bản r21 đã được thay thế bằng r22.** [Trạng thái và Góc của em](../windows-agent-integration/README.md#kết-nối-core-lan-với-đúng-service) dùng cùng tên Service với Core LAN trong phép thử mô phỏng. Nếu Service thay đổi, kiểm tra trạng thái mới trước khi nhập lại mã. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r21.pyz` | 14.648.524 | `4a15efaac75f11d8a3d8c10f8cde50f5965de8eb65657a665f862113c25d1ead` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r21.zip` | 14.640.709 | `755d029f44712ae7774801d6bdf58bc63f887e412504807a5045ce51b700be6b` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 96 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.779 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r20 khôi phục yêu cầu chưa xác nhận

**Bản r20 đã được thay thế bằng r21.** [Góc của em và Core](../child-request-approval/README.md#khôi-phục-yêu-cầu-chưa-xác-nhận) giữ cùng mã qua gián đoạn, đối chiếu trước khi trẻ chọn gửi lại. Dùng cùng phiên bản với Core và snapshot riêng vì thay đổi kho cục bộ. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r20.pyz` | 14.647.839 | `8091827dd189e006efb6ee160d2a062a78541fe3d85413e47ec7b446788dc1e4` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r20.zip` | 14.639.983 | `78527e8115ba2ddcc0bcb158877db0a34657b1423c002544244d2e75b4bc123a` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 96 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.779 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r19 phục hồi khi sao chép bị gián đoạn

**Bản r19 đã được thay thế bằng r20.** [Phục hồi khi cài hoặc gỡ giao diện gặp lỗi](#phục-hồi-khi-cài-hoặc-gỡ-giao-diện-gặp-lỗi) giúp người dùng thử lại khi bước sao chép thất bại và dừng trước khi xóa nếu có tệp chỉ đọc. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r19.pyz` | 14.644.176 | `4ce22cba5f327357706caa2d91f1148620168427216991c88faffcde6059ab5e` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r19.zip` | 14.636.083 | `8b68d4865ca3e9fd946e9e284057b3b46904653c5e35888da5bd12495839dc46` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 95 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.778 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

#### Phục hồi khi cài hoặc gỡ giao diện gặp lỗi

**P3 bàn giao · PARTIAL.** T002, T009/T020 và T086, phần cài giao diện của FR/AC-008 và 042, I-01, M02 và 2D.2-29. Ngày 13-12-2026 giờ Việt Nam, từ [f17b509](https://github.com/techeback-ctrl/OpenGuard/commit/f17b509e43a8562a45d3ea4670928eae0a6ecf3b) trên nhánh `codex/ogk-handover-19899db`. macOS 26.6 arm64 25G72, CPython 3.14.5, pip 26.1.1, pytest 9.2.0. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#phục-hồi-khi-cài-hoặc-gỡ-giao-diện-gặp-lỗi).

**Sao chép bị gián đoạn.** Trước đây, trình cài chỉ nhận danh sách tệp sau khi chép xong toàn bộ mã. Khi không tạo được tệp thứ hai, thư mục còn dở, không có biên nhận để gỡ và không thể cài lại. [Mã cài đặt](../../../tools/lab_setup.py) nay kiểm tra cây Python trước khi sao chép. Danh sách trong RAM chỉ bổ sung thư mục sau khi tạo riêng thành công và mã băm từ gói tin cậy sau khi đóng tệp vừa ghi. Trước khi hoàn tác, so lại mọi đường dẫn và nội dung với danh sách đó. Không nhận một tệp chưa ghi thành công kể cả khi cùng tên, cùng nội dung. Khi có dữ liệu lạ, tệp dở, sửa đổi, thiếu tệp hoặc biên nhận không mong đợi, giữ nguyên cây để kiểm tra.

**Tệp chỉ đọc.** [Windows từ chối xóa tệp chỉ đọc](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-deletefilew#remarks). Nếu chỉ biên nhận bị đánh dấu, phiên bản trước có thể phát hiện lỗi sau khi đã xóa toàn bộ ứng dụng. Trước thao tác xóa đầu tiên, kiểm tra [FILE_ATTRIBUTE_READONLY](https://docs.python.org/3.13/library/stat.html#stat.FILE_ATTRIBUTE_READONLY) của các tệp thường. Khi có biên nhận, kiểm tra cả trước khi giữ khóa và qua handle đang giữ. Vẫn có thể kiểm tra bản cài. Không sửa cờ hay ACL. [Giao diện](../../../tools/lab_setup_ui.py) báo riêng lỗi chỉ đọc và lỗi hết dung lượng, không in đường dẫn riêng hay kết luận đã dọn khi chưa chắc chắn.

| Lượt | Kết quả |
|---|---|
| RED | [18 lỗi, 10 đạt](../../../tests/unit/test_setup_recovery.py) trong 3,03 giây. Có 12 ca còn thư mục khi không tạo được tệp hoặc thư mục và 6 ca chưa phát hiện tệp chỉ đọc trước khi xóa. |
| Sửa lần đầu | 28 lỗi trong 0,37 giây. Khi tách bước tạo thư mục, thiếu thư mục tạm chứa tệp khóa phụ thuộc nên chưa đến bước sao chép mã. |
| GREEN | Sau khi tạo riêng cả hai thư mục tạm, 28/28 đạt trong 2,89 giây. |
| RED bổ sung | Thông báo khi hết dung lượng chưa chỉ cách xử lý. 1 lỗi, 2 đạt, 28 không chọn trong 0,17 giây. |
| GREEN bổ sung | 31/31 đạt trong 0,62 giây. |
| Hồi quy nhóm | 177 đạt và 1 bỏ qua trong 2,34 giây. Bài thử mới yêu cầu Windows Client. |
| Hồi quy đầy đủ | 1.338 đạt, không lỗi, 32 bỏ qua trong 283,75 giây, mã 0. Có 30 ca cần Windows và 2 ca cần trình duyệt Linux cô lập. Chạy lại riêng 5 kiểm tra Spec Kit và truy vết đều đạt trong 0,53 giây. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/unit/test_setup_recovery.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_setup_recovery.py -k 'io_error or installation_checks' --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_setup_recovery.py tests/lab/test_runtime.py tests/unit/test_setup_preflight.py tests/unit/test_setup_lifecycle.py tests/unit/test_setup_ownership.py tests/unit/test_lab_setup.py tests/unit/test_agent_bundle.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py -ra --tb=no --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=no --show-capture=no
```

**Thử gói đã dựng.** Kiểm tra gói được thực hiện trên hai cây tạm. Mã từ checkout hoàn tất cài, xác minh và gỡ. Mã nạp trực tiếp từ zipapp dùng pip ngoại tuyến với 13 wheel đã khóa và trình chạy trơ. Cả hai lần tạo môi trường của lượt thứ hai có 1.872 mục trước khi chép mã, không có đường dẫn lạ hay sai băm. Lần đầu, gây lỗi ENOSPC trước tệp nguồn thứ hai, kiểm tra không còn cây vừa tạo. Lần sau, cài lại cùng đích, xác minh 1.778 tệp và 197 thư mục. Mô phỏng thuộc tính chỉ đọc trên biên nhận, kiểm tra từ chối gỡ và mọi nội dung vẫn khớp. Bỏ mô phỏng, gỡ lại thành công. Không chạy mã nhị phân Windows.

**Cửa sổ cài đặt.** Trên CPython 3.11.16 với Tk 9.0, nạp trực tiếp giao diện từ zipapp r19 đã kiểm tra băm. Thay hàm thực hiện thao tác bằng hai lỗi tổng hợp để thử thông báo trên cửa sổ thật, không cài vào máy. Trong cửa sổ 517 × 338, hai thông báo hết dung lượng và tệp chỉ đọc đều vừa vùng 469 × 36. Kích thước Tk yêu cầu lần lượt là 436 × 36 và 457 × 36. Cả bốn nút đều hoạt động trở lại sau khi nhận lỗi. Không có đường dẫn trong thông báo hay lỗi callback.

[Kiểm thử Client](../../../tests/lab/test_runtime.py) yêu cầu quyền Lab, Standard User, Windows Client, CPython 3.13 x64, gói cục bộ có mã băm được cấp riêng và ba mô-đun trình cài khớp checkout. Trên macOS, chỉ gọi phần kiểm tra gói của bài này. R19 trả về 108 mục. Từ chối băm ngắn, băm sai, đường dẫn tương đối và r18 có băm hợp lệ nhưng khác mã cài đặt. [Quy trình Client](../../windows-agent-handover.md#verify-recovery-in-a-disposable-client-vm) kiểm tra cả tạo venv, thử lại sau lỗi, kiểm tra nhập thư viện và thuộc tính thật của chính biên nhận thử, trong thư mục riêng của pytest.

SHA-256 danh sách băm bốn tệp Python thay đổi theo thứ tự LC_ALL=C là `cdada547b377c6b4bb372c1041a5069d9369a2ff0fcf7cdc3e08117192bc5df7`. Tối đa 455 dòng/tệp, 37 dòng/hàm. Wheel dự án khớp 180 tệp, SHA-256 `82668ad1614f64bb80ca6ab0fae82e5e1c28b589055d84c73a74993e8be9f1fc`.

**Windows Client NOT RUN.** Chưa có bằng chứng xử lý mất điện, lỗi trước khi xác minh venv, tệp viết dở, khóa phát sinh sau bước kiểm tra hoặc thay đổi đồng thời trong khi xóa trên Windows. Không bảo đảm gỡ nguyên tử. Vẫn cần thử tương tác ở LocalAppData, Core Service, ACL, liên máy, khôi phục mạng và đánh giá độc lập. Không tự thay đổi quyền, cài đặt lên máy thật hoặc đóng gate.

### Bản r18 thông báo khi mở Trạng thái

**Bản r18 đã được thay thế bằng r19.** [Lời nhắc cho trẻ](../windows-agent-integration/README.md#thông-báo-khi-mở-trạng-thái) hiển thị cả khi chưa ghép nối. Giao diện kiểm tra lại bố cục và biểu tượng trước và sau khi lấy mẫu. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r18.pyz` | 14.642.955 | `1134b0f55a4e1fa136afe7e483a63acff4a8bff6814e79b8f4a630c3063cc732` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r18.zip` | 14.635.420 | `50724e6fca6b271ba713154157e65663f49c8ca25e3476d76c525b5c9bc6d180` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 95 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.778 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r17 kiểm tra Python trước khi cài giao diện

**Bản r17 đã được thay thế bằng r18.** Trình cài kiểm tra pip, venv và hai trình chạy trước khi tạo thư mục. [Các ca thiếu thành phần và gói hỏng](#thử-trình-cài-khi-thiếu-thành-phần) gồm cả chạy lại sau khi sửa Python. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r17.pyz` | 14.642.077 | `c9391ad62139a549f9d0f467746706151123b95f45d2a2809af054624dc221a5` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r17.zip` | 14.634.552 | `17dfa6fbb1f41308e2f6860cb64de4abe696f4b7411e02994d1746aa6b56b22b` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 95 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.778 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

#### Thử trình cài khi thiếu thành phần

**P3 bàn giao · PARTIAL.** T002, T009/T020 và T086, liên quan FR/AC-008 và 042, M02, phần gỡ giao diện của 2D.2-29. Đầu vào [34761e0](https://github.com/techeback-ctrl/OpenGuard/commit/34761e065e311a350a93f1bc56a974c179902575) trên `codex/ogk-handover-19899db`, ngày 13-12-2026 giờ Việt Nam. macOS 26.6 arm64 25G72, CPython 3.14.5, pip 26.1.1 và pytest 9.2.0. [Hợp đồng](../../../specs/001-openguard-kids-mvp/contracts/interfaces.md#kiểm-tra-python-trước-khi-cài-giao-diện) và [hướng dẫn](../../windows-agent-handover.md#check-the-per-user-ui-installer).

Bản trước vẫn gọi bước tạo venv khi thiếu wheel pip. Nếu bước này đã ghi `pyvenv.cfg` rồi thất bại, lần cài sau gặp thư mục đã tồn tại, trong khi trình gỡ chưa có biên nhận. [Kiểm thử](../../../tests/unit/test_setup_preflight.py) tái hiện lỗi bằng một hàm ghi đúng một tệp trước khi báo lỗi. Với bản mới, hàm này không được gọi, đích chưa tồn tại. Sau khi sửa thành phần giả trong cùng phiên, có thể cài, kiểm tra và gỡ ở đường dẫn có dấu.

- [Kiểm tra môi trường](../../../tools/lab_setup_layout.py) dùng phiên bản từ [ensurepip.version](https://docs.python.org/3.13/library/ensurepip.html#ensurepip.version) và [quy ước của CPython 3.13](https://github.com/python/cpython/blob/3.13/Lib/ensurepip/__init__.py). Với bản Windows chuẩn trong Lab, kiểm tra có đúng một wheel pip tương ứng, CRC, điểm vào, metadata, venv và hai trình chạy không rỗng. Đọc lại dữ liệu khi thử lại, chỉ dùng lại danh sách tệp nếu nội dung wheel khớp. Việc kiểm tra giả định nguồn Python đáng tin cậy, chưa xác nhận chữ ký hoặc khả năng chạy của từng tệp.
- [Trình cài](../../../tools/lab_setup.py) kiểm tra trước khi tạo thư mục và giữ nguyên quy tắc gỡ, hoàn tác. [Giao diện](../../../tools/lab_setup_ui.py) hướng dẫn sửa bản Python khi thiếu thành phần. Thiếu Tk hoặc không thể tạo cửa sổ thì thử [hộp thoại Windows](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-messageboxw), sau đó dùng luồng lỗi nếu có. Thông báo không chứa lỗi gốc, đường dẫn hoặc dữ liệu phiên. Chế độ kiểm tra gói luôn tách khỏi bước kiểm tra máy đích.
- [Gói chạy được](../../../tools/agent_bundle.py) nhúng mô-đun kiểm tra môi trường. Trong thư mục tạm, tạo ba bản sao giữ nguyên mã khởi động, lần lượt bỏ `payload.zip`, thay bằng byte không phải ZIP và nối thêm một byte. Chạy `python -I -B <bản-sao>.pyz --check` trên từng bản. Cả ba trả 2, chỉ báo kiểm tra SHA-256, không tạo thêm tệp, không in traceback. Phép thử này yêu cầu Python vẫn đọc được phần khởi động của zipapp. Không dùng kiểm tra bên trong gói thay cho mã băm bên ngoài.

| Lượt | Kết quả |
|---|---|
| RED | 20 lỗi, 1 đạt trong 0,26 giây. Gặp thư mục dở, không hướng dẫn khi thiếu Python hoặc để lộ lỗi lúc mở Tk. |
| GREEN | 20 đạt, 1 lỗi do đối tượng giả giữ luồng lỗi trước khi pytest bắt đầu ghi. Sửa fixture, 21/21 đạt trong 2,50 giây. |
| RED bổ sung | 8 lỗi, 2 đạt, 21 không chọn trong 0,31 giây. Có gói hỏng, luồng lỗi không mã hóa được tiếng Việt và thiếu EnvBuilder. |
| GREEN bổ sung | 31/31 đạt trong 0,31 giây. |
| Sau khi tách mô-đun | 151/151 đạt trong 1,77 giây, gồm kiểm tra quyền sở hữu, vòng đời, [môi trường Python giả](../../../tests/unit/test_lab_setup.py), nguồn đóng gói và truy vết. |
| Cài gỡ ngoại tuyến | Hai lượt độc lập bằng mã trong checkout và mã đọc trực tiếp từ zipapp. Cùng dùng pip ngoại tuyến, wheel Windows không thực thi và launcher trơ. Mỗi lượt có 13 dist-info, 1.778 tệp và 197 thư mục được đối chiếu, không có tệp lạ. Gỡ xong không còn thư mục đích. |
| Hồi quy đầy đủ | 1.278 đạt, 0 lỗi và 30 bỏ qua trong 277,26 giây, mã 0. Có 28 ca cần Windows và 2 ca cần trình duyệt Linux trong Lab cô lập. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/unit/test_setup_preflight.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_setup_preflight.py -k 'corrupt_package or usable_console or missing_venv_builder or normal_startup' --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q tests/unit/test_setup_preflight.py tests/unit/test_lab_setup.py tests/unit/test_setup_ownership.py tests/unit/test_setup_lifecycle.py tests/unit/test_agent_bundle.py tests/unit/test_product_ui.py tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py --tb=short --show-capture=no
python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no
```

SHA-256 danh sách băm 6 tệp Python thay đổi, xếp theo LC_ALL=C, là `a954e1ae5ca8676bfb8a36fe7ac7bec34f8eadcaaa5307287eaebd4995f6f1fb`. Tối đa 426 dòng/tệp và 30 dòng/hàm. Wheel dự án khớp 180 tệp, SHA-256 `7cb50bff9db2502fa0c5fdc7714d3589d51dcf50e80948d9689c980954026bc2`.

**Windows Client NOT RUN.** Tk, API Windows và launcher trong bộ thử đều được mô phỏng. Kiểm tra trước khi ghi chỉ loại trừ các lỗi nêu trên. Hỏng đĩa hoặc lỗi trong lúc tạo venv vẫn có thể để lại tệp chưa xác định quyền sở hữu. Giữ nguyên để kiểm tra. Chưa nghiệm thu bộ cài Windows hoàn chỉnh, ACL, vòng đời Service, LAN, khôi phục mạng hay đánh giá độc lập.

### Bản r16 kiểm tra biểu tượng Trạng thái

**Bản r16 đã được thay thế bằng r17.** Status UI [kiểm tra vị trí biểu tượng của cửa sổ hiện tại](../windows-agent-integration/README.md#biểu-tượng-trạng-thái-và-quyền-lấy-mẫu) và dừng cấp quyền lấy mẫu khi mất xác nhận. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r16.pyz` | 14.640.452 | `fb035acb8e416dc84ca3d51495c2cda530751d1aea95edb24c77b87bd109f173` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r16.zip` | 14.634.223 | `b0c036915a418b9e0a8d10a1c6cb249835cef303714f4cdedd862558a07b85b9` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 95 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.778 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r15 dùng chung hàng đợi trong Góc của em

**Bản r15 đã được thay thế bằng r16.** Bốn tab [dùng chung đường ống theo lượt](../windows-agent-integration/README.md#hàng-đợi-cho-các-tab-góc-của-em). Cửa sổ hủy thao tác chưa gửi khi đóng. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r15.pyz` | 14.638.859 | `3ee90aa2643204440204deb681ac35296d5e8d458cc02650b1b8384789cdfc2c` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r15.zip` | 14.632.634 | `5819df32a9736c6b22e29861859c548b1bffed8b5510746eba339b519e7ce15d` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 95 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.778 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r14 xác nhận chính sách trước khi nối lại WSS

**Bản r14 đã được thay thế bằng r15.** Core [xác nhận chính sách khi nối lại WSS](../remote-command-delivery/README.md#xác-nhận-chính-sách-khi-nối-lại-wss) và đối chiếu ACK đã ghi khi chưa thể nhận lệnh mới. Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r14.pyz` | 14.638.306 | `227097d9ce933c8cf2a4397b69f716892166d49b1c944ec0dc17b7921a8ad369` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r14.zip` | 14.632.108 | `96c078836e3d9c5e2a8092646cef781ed545473d867f35aeb28920e704e2f6c4` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 95 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.778 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r13 giữ lệnh chờ khi khởi động

**Bản r13 đã được thay thế bằng r14.** Core cập nhật [thời điểm nhận lệnh WSS](../remote-command-delivery/README.md#lệnh-đang-chờ-khi-khởi-động-lại). Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r13.pyz` | 14.637.377 | `8949540e3b4ce56200f0ef4c0ed9b14d6ca9524cd793925503f8aa6ff00d735c` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r13.zip` | 14.631.252 | `ca5a47275f9c4b0f7f0de4a60c1df57af8d90b421698cd1951132e88faa457f6` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 95 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.778 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r12 xử lý xung đột cổng tạm DNS

**Bản r12 đã được thay thế bằng r13.** Gói nguồn cập nhật [khởi động DNS khi UDP bận](../network-safety-closure/README.md#xung-đột-cổng-tạm-giữa-tcp-và-udp). Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình sử dụng](#sử-dụng-trong-vm-được-phép) yêu cầu giữ đúng gói tương ứng để gỡ từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r12.pyz` | 14.637.036 | `e2063d0066bee5648105142dfbeb2d0455b97cc7b505bd0aa3e34e4ed90b4f35` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r12.zip` | 14.630.910 | `54e461c551edbe0514553d9d901a668079f9df8d91b3b326b533b12ffc39ce63` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lượt trên macOS khớp từng byte, CRC, manifest, ZIP nhúng, 95 tệp dự án và 13 wheel. Lệnh `--check` trả 0, yêu cầu cài trên macOS và `--admin` đều trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, xác minh 1.778 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa triển khai Service hay ký phát hành.

### Bản r11 kiểm tra kho khi khởi động lại

**Bản r11 đã được thay thế bằng r12.** Gói nguồn cập nhật cách [mở lại kho Core](../windows-agent-integration/README.md#mở-lại-kho-khi-thiếu-dữ-liệu) và [hướng dẫn phục hồi](../../windows-agent-handover.md#restart-with-existing-state). Trình cài chỉ cài giao diện cho Standard User. Cần CPython 3.13 x64 có Tk và Core Service riêng. [Khi cài và gỡ](#sử-dụng-trong-vm-được-phép), giữ đúng gói tương ứng với từng bản cài.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r11.pyz` | 14.636.812 | `4a743cec214943d3b30e5c70805188b242945142ee8d146040622db07f7bd1ac` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r11.zip` | 14.630.698 | `3b807b33f9427a95be8dcf9b57b502270dbcfae95328a4d4a63b29195f893e08` |

Ngày 13-12-2026 giờ Việt Nam, dựng mỗi tệp hai lần trên macOS, khớp từng byte, CRC, manifest, ZIP nhúng, 95 tệp dự án và 13 wheel. Có thêm [mã mở tệp SQLite](../../../agent/storage/database.py). Kiểm tra đường dẫn có dấu với `--check` trả 0, chạy cài trên macOS hoặc dùng `--admin` trả 2. [Thử pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến) với launcher mô phỏng, đối chiếu 1.778 tệp và 197 thư mục, gỡ sạch cây thử. Chưa cài trên Windows Client, chưa tích hợp triển khai Service hoặc ký phát hành.

### Bản r10 kiểm tra lại quyền trước khi thực hiện lệnh

**Bản r10 đã được thay thế bằng r11.** Dùng cùng mã Core và Server với gói r10 cho [kiểm thử khi quyền thay đổi](../safe-lock-app-lab/README.md#thay-đổi-quyền-trong-khi-xử-lý). Trình cài chỉ cài phần giao diện cho Standard User. Vẫn cần CPython 3.13 x64 có Tk và Core Service riêng. [Quy trình cài và gỡ](#sử-dụng-trong-vm-được-phép) yêu cầu đúng gói đã dùng khi cài, giữ lại các gói cũ cho bản cài tương ứng.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r10.pyz` | 14.635.437 | `a6015d9aa08e2d08581853b7d20bc406f9ca366b1fdf3cffc892597848731267` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r10.zip` | 14.629.303 | `28d4ec8cef89019bfb33256a0e2334c804b1a4bfde73d2418164487fc00fe63e` |

Ngày 13-12-2026 giờ Việt Nam, dựng hai lần trên macOS, khớp từng byte, CRC, manifest, 94 tệp của dự án và 13 wheel. Đã đối chiếu ZIP nhúng và mã cài với checkout. Chạy `--check` với đường dẫn có dấu trả 0. Chạy cài trên macOS hoặc truyền `--admin` trả 2. [Dựng cây thử bằng pip ngoại tuyến](#kiểm-tra-cài-gỡ-ngoại-tuyến), mô phỏng launcher, đối chiếu 1.777 tệp và 197 thư mục rồi gỡ sạch cây thử. **PARTIAL** cho đến khi chạy quy trình thực trên cả hai bản Windows Client.

### Bản r9 cho nhật ký thu hồi thiết bị

**Bản r9 đã được thay thế bằng r10.** Dùng Server, Core và giao diện cùng phiên bản. Bản r9 cập nhật [hợp đồng nhật ký](../../../shared/audit.py) và [nhãn hiển thị](../../../agent/tray/audit.py) để nhận biết việc [thu hồi quyền ở Server](../device-enrollment/README.md#thu-hồi-thiết-bị-từ-dashboard). Cách cài và gỡ giữ nguyên từ r8. Dùng snapshot sạch và [quy trình trong VM](#sử-dụng-trong-vm-được-phép). Không dùng trình cài r9 để gỡ phiên bản cũ.

| Tệp ngoài Git | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r9.pyz` | 14.634.393 | `baa0e6d2b90a4e322095f6f65fe9c52437de407c7f98bf34847927c297565a62` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r9.zip` | 14.628.216 | `a47985de020313a4e060ae17893330c7c7895cd0d211fa80da4ad9fedcb879fe` |

Ngày 13-12-2026, macOS arm64. Dựng hai lần cho mỗi gói bằng [công cụ đóng gói](../../../tools/agent_bundle.py), so khớp từng byte, CRC và manifest. ZIP nhúng trùng khớp bản riêng, gồm 94 tệp từ checkout, 13 wheel đã khóa và manifest. Chạy `--check` trên đường dẫn có dấu trả 0. Gọi cài trên macOS hoặc truyền `--admin` trả 2. Dùng pip ngoại tuyến giải nén 13 wheel cho cp313-win_amd64, mô phỏng launcher, kiểm tra 1.777 tệp và 197 thư mục, gỡ sạch cây mô phỏng. Lượt đối chiếu ban đầu vẫn trỏ vào r6/r8 nên phát hiện chênh lệch đúng ở mã nhật ký. Chuyển sang đúng hai tệp r9 và kiểm tra lại thành công.

**PARTIAL.** Cần CPython 3.13 x64 có Tk và Service cài riêng. Chưa có chữ ký nhà phát hành, chưa thử cài, khởi động, đóng và khôi phục trên Windows 10/11 x64.

### Bản r8 kiểm tra thư viện và ngăn gỡ khi đang dùng

**Bản r8 đã được thay thế bằng r9.** Bản r7 có thể chấp nhận bộ thư viện thiếu tệp hoặc bắt đầu gỡ sau khi mở lại trình cài dù giao diện cũ vẫn đang chạy. Không gỡ đè thư mục của phiên bản khác. Dùng snapshot sạch theo [hướng dẫn Lab](#sử-dụng-trong-vm-được-phép).

| Tệp | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r8.pyz` | 14.634.343 | `78a1fdc2c4a1f692d75f8fad63f4b5986e9f70f0bdba3554293581f7ec1c6507` |
| ZIP ngoại tuyến r6 nhúng nguyên trạng | 14.628.163 | `e74e123baf8d7f9555fd427e6b8f70c0044a348540b168344a37c06701825108` |

**PARTIAL · P3 bàn giao · T002, T009/T020, T086 · FR/AC-008 và 042.** Bản gốc [9e9286a](https://github.com/techeback-ctrl/OpenGuard/commit/9e9286ad5525e81ba680bf46e042aeaa97ec7fa3) trên `codex/ogk-handover-19899db`. Ngày 13-12-2026 giờ Việt Nam, macOS 26.6 arm64 25G72, CPython 3.14.5, pip 26.1.1 và pytest 9.2.0. Chỉ thử trong thư mục tạm với dữ liệu tổng hợp.

- [Logic cài đặt](../../../tools/lab_setup.py) kiểm tra đủ tệp có SHA-256 cố định từ wheel trước khi chép ứng dụng, cấp biên nhận, kiểm tra, mở và gỡ. Kiểm tra độc lập với danh sách do pip sinh. Phần pip đi cùng Python gốc vẫn theo quy tắc riêng của r7.
- Bước kiểm tra thư viện, mở giao diện và gỡ cùng giữ quyền đọc độc quyền trên biên nhận có sẵn. Trình mở chỉ cho tiến trình con kế thừa handle biên nhận trong danh sách tường minh. Dùng [CreateFileW của Windows](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) và [STARTUPINFO của CPython](https://docs.python.org/3.13/library/subprocess.html#subprocess.STARTUPINFO) làm căn cứ triển khai. Không tạo dịch vụ giám sát, không liệt kê hoặc kết thúc tiến trình của người dùng.
- [Giao diện](../../../tools/lab_setup_ui.py) kiểm tra định dạng tên dịch vụ trước khi gửi, báo khi tệp bận hoặc thiếu quyền, kiểm tra tiến trình ngay khi nhận kết quả mở và một lần sau 1,5 giây. Không suy ra kết nối Service thành công chỉ từ trạng thái tiến trình.

#### Bằng chứng cục bộ của r8

Dùng `python -B -m pytest -p no:cacheprovider -q` với `--tb=short --show-capture=no`. [Các ca mới](../../../tests/unit/test_setup_lifecycle.py) chạy tiến trình Python độc lập trên macOS dùng khóa tệp POSIX để thử tranh chấp, dùng đối tượng giả cho lời gọi Windows và Tk. Không gọi Service, chỉnh mạng, kích hoạt CI hay chạy tệp thực thi Windows.

| Lượt | Kết quả |
|---|---|
| RED | 10 lỗi và 1 đạt trong 0,33 giây. Thiếu module hoặc script của wheel vẫn được cấp biên nhận. Biên nhận rút ngắn vẫn được chấp nhận. Mở hai lần và gỡ khi tiến trình trước còn chạy đều lọt qua. |
| GREEN và RED giao diện | Nhóm đạt 108/108 trong 1,59 giây. Thêm bảy ca về tên dịch vụ, tệp bận và tiến trình thoát sớm. Cả bảy lỗi, sau khi sửa đạt 115/115. |
| Kiểm tra bổ sung | 123/123 đạt trong 1,12 giây. Bao gồm nhả quyền khi khởi chạy lỗi, xử lý kết quả trễ, ngăn gỡ trong khi thử import, kiểm tra cờ mở tệp và giới hạn handle kế thừa kể cả khi tạo tiến trình thất bại. |
| Dựng gói | Dựng hai lần từ cùng nguồn bằng `python -B -m tools.agent_bundle --ui-setup --wheelhouse WHEELHOUSE --output OUTPUT.pyz`. Khớp từng byte, CRC và mã cài đặt khớp checkout. Đường dẫn có dấu và `--check` trả 0. Chạy cài trên macOS hoặc truyền tham số ngoài danh sách trả 2. ZIP chứa 94 tệp khớp checkout và 13 wheel. |
| Cài gỡ mô phỏng | Lặp lại [phép thử pip ngoại tuyến của r7](#kiểm-tra-cài-gỡ-ngoại-tuyến). Có 13 dist-info, 1.777 tệp và 197 thư mục, không sai mã băm, gỡ xong không còn thư mục đích. |
| Hồi quy | `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` đạt 1.047, 0 lỗi, 28 bỏ qua trong 172,08 giây. 26 ca cần Windows, hai ca cần trình duyệt Linux cô lập. Kiểm tra sau khi cập nhật liên kết và truy vết đạt 5/5. |

```sh
python -B -m pytest -p no:cacheprovider -q tests/unit/test_setup_lifecycle.py tests/unit/test_setup_ownership.py tests/unit/test_lab_setup.py tests/unit/test_windows_agent_lock.py tests/unit/test_agent_bundle.py --tb=short --show-capture=no
```

Năm tệp Python thay đổi, tối đa 468 dòng/tệp và 33 dòng/hàm. SHA-256 danh sách băm theo đường dẫn `LC_ALL=C` là `c279014ba5b48c60088217315e4293612c8a48b095aae15e693a2412abe16f5d`.

**Chưa nghiệm thu Windows.** Cần kiểm tra trên cả hai bản Client việc launcher venv thực sự giữ handle đến lúc Trạng thái và Góc của em thoát. Đóng trình cài, mở lại r8 và thử gỡ khi giao diện vẫn chạy. Phải từ chối trước khi mất bất kỳ tệp nào. Đóng giao diện rồi thử lại. Cơ chế này chỉ điều phối các thao tác qua trình cài r8. Tệp bị phần mềm khác giữ, ứng dụng mở trực tiếp, can thiệp giữa các thao tác hoặc sự cố ổ đĩa vẫn có thể làm gỡ dở. Chưa có bộ cài Core Service, cấu hình LAN liên máy, khôi phục hệ điều hành, chữ ký phân phối hoặc nghiệm thu độc lập.

### Bản r7 kiểm tra tệp trước khi cài và gỡ

**Bản r7 đã được thay thế bằng r8.** Các bản trình cài đến r6 có thể nhận nhầm tệp ngoài gói vào biên nhận rồi xóa khi hoàn tác hoặc gỡ. Các lệnh và SHA bên dưới của những bản đó chỉ lưu để đối chiếu. Không ghi đè bản đã cài hoặc xóa cả thư mục nếu còn tệp lạ. Giữ nguyên để quản trị viên kiểm tra.

| Tệp | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r7.pyz` | 14.633.147 | `bf2009108227199abea3a680ef7c1681b2d2969a7c8e14ac01a197623d1b410e` |
| ZIP ngoại tuyến r6 nhúng nguyên trạng | 14.628.163 | `e74e123baf8d7f9555fd427e6b8f70c0044a348540b168344a37c06701825108` |

**P3 bàn giao · T009/T020, T086 · FR/AC-008 và 042 · PARTIAL.** Đầu vào [1e96d7c](https://github.com/techeback-ctrl/OpenGuard/commit/1e96d7cf24f89507d3017eff3679fd808b4347c7), nhánh `codex/ogk-handover-19899db`. Ngày 12-12-2026 UTC trên macOS 26.6 arm64 25G72, CPython 3.14.5, pip 26.1.1 và pytest 9.2.0. Thư mục tạm riêng, tệp giả lập, không tương tác Service hay sửa cấu hình hệ điều hành.

- [Logic cài gỡ](../../../tools/lab_setup.py) tính danh sách đường dẫn trước khi chép mã từ gói đã xác minh, thư mục chuẩn của venv, pip đi kèm Python và nội dung 13 wheel. Kiểm tra thư mục cha, tệp liên kết, đường dẫn lạ và SHA-256 của mã, thư viện cùng hai trình chạy Python. Đối chiếu tệp gốc theo [cách CPython 3.13 tạo venv trên Windows](https://github.com/python/cpython/blob/3.13/Lib/venv/__init__.py#L296-L328). Kiểm tra thư mục Python gốc và tắt kế thừa thư viện hệ thống trong `pyvenv.cfg`.
- Khi chép mã, chỉ chấp nhận bộ tệp đã kiểm tra cộng các tệp ứng dụng dự kiến. Kiểm tra lại trước và sau bước thử thư viện. Nếu việc tạo môi trường chưa hoàn thành thì chỉ dọn thư mục trống. Nếu cây hoặc biên nhận thay đổi, dừng hoàn tác và giữ tệp để kiểm tra. Trước khi gỡ, so lại cây và từng byte biên nhận. Kiểm tra lại thư mục cha và tệp trước từng lần xóa. Biên nhận tự sửa không thể mở rộng danh sách đường dẫn.
- Vẫn phải tin cậy trình cài và bản Python gốc. Tệp sinh khi cài như launcher của pip, metadata và bytecode được giới hạn theo tên rồi so với biên nhận. Chưa chứng minh chống người cùng quyền thay thế đồng thời giữa hai thao tác hệ thống tệp. Tệp bị khóa hoặc thay đổi giữa chừng có thể để lại một phần bản cài. Chưa thử các biến thể môi trường venv, ổ chuyển hướng, ACL và junction thật trên Windows. Dùng đúng bản Python và gói đã cài khi kiểm tra và gỡ.

#### Kiểm tra cài gỡ ngoại tuyến

[Nhóm bảo toàn tệp](../../../tests/unit/test_setup_ownership.py) và [kiểm thử giao diện](../../../tests/unit/test_lab_setup.py) chạy trên hệ thống tệp thật với trình chạy Python giả, không gọi chương trình Windows. Dùng `python -B -m pytest -p no:cacheprovider -q` kèm `--tb=short --show-capture=no`.

| Lượt | Kết quả |
|---|---|
| RED | 34 lỗi trong 0,43 giây. Tệp lạ được nhận vào biên nhận, hoàn tác làm mất ghi chú, liên kết chuyển hướng ghi ra ngoài đích, mở hoặc gỡ không có gói tin cậy. Thêm ca wheel sai nội dung, 2 lỗi, 1 đạt, 34 không chọn. |
| GREEN và RED bổ sung | 88/88 đạt. Thêm 3 ca thay môi trường trong lúc chép mã hoặc đổi biên nhận, cả 3 lỗi. Sau khi sửa, 91/91 đạt. Thay thư mục đích hoặc biên nhận sau bước xác minh, 3 lỗi. Sửa và chạy lại đạt 94/94. Thay trình chạy hoặc cấu hình Python rồi ghi lại biên nhận đúng định dạng, cả 3 ca lỗi trước khi bổ sung đối chiếu nguồn tin cậy. |
| GREEN cuối | `tests/unit/test_setup_ownership.py tests/unit/test_lab_setup.py tests/unit/test_windows_agent_lock.py tests/unit/test_agent_bundle.py` đạt 97/97 trong 0,75 giây. |
| Hồi quy toàn bộ | `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` đạt 996, bỏ qua 28 trong 205,19 giây. 26 ca cần Windows, 2 ca DNS qua trình duyệt cần Linux cô lập. |
| Đóng gói | Dựng r7 hai lần từ cùng checkout bằng `python -B -m tools.agent_bundle --ui-setup --wheelhouse WHEELHOUSE --output OUTPUT.pyz`. Khớp từng byte, kiểm tra CRC, hai mô-đun cài đặt, ZIP nhúng, 107 mục gồm 94 tệp từ checkout và 13 wheel. Đường dẫn có dấu với `--check` trả 0, cài trên macOS hoặc truyền tham số ngoài danh sách trả 2. |

Dùng pip ngoại tuyến với `--target` trong thư mục tạm, `--platform win_amd64 --implementation cp --python-version 3.13.17 --abi cp313 --no-index --no-compile --no-deps --ignore-installed --only-binary=:all: --require-hashes` và đúng lock cùng wheel trong ZIP. Pip tạo 13 thư mục dist-info. Chuyển sáu script từ `bin` sang `Scripts` trong cây giả lập, mô phỏng phần mở rộng của bốn launcher và hai trình chạy Python bằng tệp trơ. Không thực thi wheel Windows. Hai lần đầu xác minh 1.775 tệp và 197 thư mục. Sau khi bổ sung launcher console cùng cấu hình venv, lần cuối có 1.777 tệp và 197 thư mục. Không có đường dẫn thừa hoặc sai SHA-256 ở bước đối chiếu thư viện. Gỡ xong không còn thư mục đích.

Ba tệp Python thay đổi có tối đa 392 dòng/tệp và 29 dòng/hàm. SHA-256 của danh sách mã băm theo đường dẫn `LC_ALL=C` là `c2359c69dee41f2355788434342d4408863c20c4109eb5b6106b3d7aa0945e79`. [Điều kiện thử trên VM](#sử-dụng-trong-vm-được-phép) vẫn yêu cầu Service đã chuẩn bị riêng. Chưa nghiệm thu cài gỡ trên Windows Client, cấp khóa, khôi phục mạng hay review độc lập.

### Bản r6 cho Core và giao diện Lab

Bản r6 bổ sung [mã kết nối Core với Server LAN](../windows-agent-integration/README.md#kết-nối-core-với-server-lan) và [hướng dẫn phân biệt với Service thử nghiệm](../../windows-agent-handover.md#separate-lan-integration-check). ZIP ngoại tuyến và trình cài đều chứa cùng mã nguồn. Trình cài chỉ thiết lập giao diện cho Standard User. Kết nối Core với LAN chưa có trong cấu hình Service v3. Không có địa chỉ, CA riêng, khóa, token, DB hay cơ chế cấp khóa trong gói.

| Tệp | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r6.pyz` | 14.631.647 | `611759ada6ccf50288ef5bb042a70642a44c1307481e38b889840de8cb71f6cd` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r6.zip` | 14.628.163 | `e74e123baf8d7f9555fd427e6b8f70c0044a348540b168344a37c06701825108` |

Dựng hai lần độc lập cho mỗi định dạng trên macOS. Từng cặp khớp từng byte, ZIP nhúng khớp tệp rời. Đã kiểm tra CRC, danh mục 107 tệp, SHA-256 từng tệp, 13 wheel, 94 tệp từ checkout và hai mô-đun cài đặt. Chạy qua đường dẫn tiếng Việt với `--check` trả 0. Trên macOS, mở cài đặt và thử tham số lạ đều trả 2. Chưa cài hay gỡ trên Windows Client.

**Đã thay thế trình cài r6.** Chỉ giữ kết quả cũ để đối chiếu. ZIP nguồn ngoại tuyến r6 vẫn khớp gói bên trong trình cài r7.

### Bản r5 với hai chứng chỉ cấp trước

Bản r5 lưu để đối chiếu. Gói chứa mã Agent và thư viện dùng chung đã [kiểm tra chuyển đổi chứng chỉ](../windows-agent-integration/README.md#đổi-chứng-chỉ-trong-cặp-đã-cấp-trước). [Cấu hình v3 của Core](../../windows-agent-handover.md#trusted-current-and-backup-certificates) cần được chuẩn bị riêng từ cùng checkout. Trình cài giao diện không đăng ký hay cập nhật Service, không cấu hình pin, không mang khóa riêng, chứng chỉ hay thông tin ghép nối.

| Tệp | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r5.pyz` | 14.629.162 | `8ce903b52454e7b1394d516bb2895aae8c91eba5253bba5ba90dafea1212db09` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r5.zip` | 14.625.595 | `94510a78e545812a8b60756098eaca483271c2ae24f432c84aac24eaab9e1117` |

Dựng độc lập hai lần cho từng loại tệp, khớp từng byte. Kiểm tra CRC, manifest với 105 tệp, 13 wheel, hai mô-đun cài đặt và ZIP nhúng. Đã đối chiếu 92 tệp nguồn với checkout. Trên macOS, kiểm tra nội dung qua đường dẫn có dấu trả 0, mở trình cài hoặc đưa đối số lạ đều bị từ chối với mã 2. Chưa chạy cài đặt native.

Theo [điều kiện của VM](#sử-dụng-trong-vm-được-phép), đối chiếu SHA-256 rồi kiểm tra nội dung. Chỉ chạy dòng cuối khi cả hai bước đều đúng và đã có Service Lab cùng phiên bản.

```powershell
Get-FileHash .\OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r5.pyz -Algorithm SHA256
py -3.13 -I -B OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r5.pyz --check
py -3.13 -I -B OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r5.pyz
```

### Bản r4 cho bài thử hết giờ và khôi phục

**Bản đã thử trước r5.** Bản r4 giữ cảnh báo mất ACK của r3 và thêm [kiểm tra trạng thái sau lệnh](../safe-lock-app-lab/README.md#hết-hạn-mức-và-khôi-phục-sau-khi-duyệt-thêm-giờ). Dựng hai lần từng loại tệp, đối chiếu SHA-256, CRC, danh mục và 13 wheel. ZIP nằm trong trình cài khớp từng byte với ZIP bên ngoài. Đã thử đường dẫn tiếng Việt và `--check` trên macOS, mã thoát 0. Chạy cài trên macOS hay truyền tham số không hỗ trợ đều bị từ chối với mã 2.

| Tệp | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r4.pyz` | 14.628.340 | `7c2c4abb6070fc1c53fcedc77c735eba5efc451be3bb8325639fa693f9ac2608` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r4.zip` | 14.624.762 | `3af2f6b2fafdb507339f4a65e91e61a0a76989b8b22e718332d9281e19840536` |

Áp dụng [điều kiện cài trong VM](#sử-dụng-trong-vm-được-phép) với tên tệp r4. Dừng nếu SHA-256 sai hoặc bước kiểm tra nội dung thất bại. Trình cài chỉ cấu hình giao diện người dùng. Không tự cập nhật mã Core của một Service có sẵn. Phép thử tích hợp cần Core cùng phiên bản được chuẩn bị riêng trong Lab.

```powershell
Get-FileHash .\OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r4.pyz -Algorithm SHA256
py -3.13 -I -B OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r4.pyz --check
py -3.13 -I -B OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r4.pyz
```

### Bản r3 lưu để đối chiếu

Đã đưa [cảnh báo khi mất ACK](../child-request-approval/README.md#xác-nhận-cộng-giờ-sau-khi-mất-kết-nối) vào gói. Hai lần dựng độc lập từ cùng mã cho kết quả giống nhau từng byte. Kiểm tra CRC, 105 mục ZIP và 13 wheel, mở zipapp ở đường dẫn tiếng Việt để kiểm tra nội dung. Trên macOS, `--check` trả 0, mở cài đặt và tham số lạ đều trả 2. Không chạy mã Windows.

| Tệp | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r3.pyz` | 14.628.205 | `e57fac6515cf71a1300eed549aad40d22ba7de9e1b467c0b406a708d6d03613f` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-r3.zip` | 14.624.625 | `f89f85c05f50bdd5ed5443db6c1d8f77a5d73694c84fa2b7ec674451a476170e` |

Trên VM sạch đã cấp quyền, áp dụng [điều kiện cài đặt](#sử-dụng-trong-vm-được-phép) bên dưới với **tên và mã băm r3**. Dừng nếu SHA-256 không khớp. Dùng lệnh thứ ba khi đã kiểm tra cả mã băm và nội dung. Hướng dẫn các bản trước được giữ để đối chiếu.

```powershell
Get-FileHash .\OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r3.pyz -Algorithm SHA256
py -3.13 -I -B OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r3.pyz --check
py -3.13 -I -B OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r3.pyz
```

### Bản trước r3

**Bản cập nhật đồng bộ chính sách.** Dùng cùng cách kiểm tra và cài dưới đây với tên tệp mới. [Mã thay đổi](../heartbeat-policy-sync/README.md#hai-lần-sửa-chính-sách-liên-tiếp) được dựng lại hai lần. Mỗi cặp giống nhau từng byte. Kiểm tra CRC, danh mục ZIP 105 mục, 13 wheel và nội dung zipapp. Trên macOS, `--check` trả 0, mở trình cài và tùy chọn không hợp lệ cùng trả 2. Gói mới dùng trên VM sạch, không ghi đè bản trước và không thay cho nghiệm thu Windows Client.

| Tệp | Byte | SHA-256 |
|---|---:|---|
| `OpenGuard-Kids-Lab-UI-Setup-cp313-x64-policy-sync.pyz` | 14.628.067 | `1d9828a90ae49a6562411fd84baeda1aad5c63d5c33649c734a45d81635dd9e2` |
| `OpenGuard-Kids-Agent-Lab-cp313-win-amd64-policy-sync.zip` | 14.624.490 | `1eb763cdbbced99f06561c1e6af6093acf7589d22c8177bd0150a3eafb509c59` |

### Bản dựng ban đầu

**T002, T009/T020, T086 · FR/AC-008, 040 và 042 · PARTIAL.** Bản dựng ngày 12-12-2026 UTC trên macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0, từ [ae3b8e3](https://github.com/techeback-ctrl/OpenGuard/commit/ae3b8e325788f6a73bdab1b59409f6cf247ceb88) và phần mã cài đặt cùng biên bản này. Chỉ dùng tệp tổng hợp, không có tài khoản trẻ, không mở Service hay đổi cấu hình hệ điều hành.

[Trình đóng gói](../../../tools/agent_bundle.py) tạo zipapp `OpenGuard-Kids-Lab-UI-Setup-cp313-x64.pyz` gồm mã khởi động, [logic cài gỡ](../../../tools/lab_setup.py), [giao diện tiếng Việt](../../../tools/lab_setup_ui.py) và bộ ZIP bên dưới. Tạo lại từ checkout đúng phiên bản với thư mục chứa đúng 13 wheel đã được kiểm tra và đích mới nằm ngoài checkout.

```text
python -B -m tools.agent_bundle --ui-setup --wheelhouse WHEELHOUSE --output OUTPUT.pyz
```

Hai lần dựng cho kết quả giống nhau từng byte, 14.627.728 byte, SHA-256 `8005738efec29a242222e3697e8a675f817537369898fe889f7070a4fc58bb8c`. Kiểm tra CRC bốn mục ngoài, 105 mục bên trong, đối chiếu hash của ZIP với bản gốc. Gói không có chữ ký nhà phát hành. Mã băm bên trong không thể xác minh nguồn của chính trình cài.

### Sử dụng trong VM được phép

1. Dùng snapshot sạch, dữ liệu tổng hợp và tài khoản Standard User. Cần Windows 10/11 x64, CPython 3.13 x64 chuẩn với venv, ensurepip và Tcl/Tk. Xác minh bằng `Get-FileHash .\OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r33.pyz -Algorithm SHA256` trước khi thực thi và đối chiếu với biên bản từ nguồn tin cậy. Dừng nếu khác.
2. Chạy `py -3.13 -I -B OpenGuard-Kids-Lab-UI-Setup-cp313-x64-r33.pyz --check` để kiểm tra nội dung nhúng. Kết quả chưa xác nhận máy đã đủ điều kiện. Chạy lại bỏ `--check` để mở cửa sổ. Chọn **Cài giao diện** để tạo môi trường riêng ở `%LOCALAPPDATA%\OpenGuardKidsLabUI`. Không dùng quyền quản trị. Thư mục đích phải chưa tồn tại. Nếu thiếu thành phần Python, nhờ quản trị viên Lab sửa bản Python gốc, mở lại trình cài bằng tài khoản thường và thử lại. Pip chỉ dùng các wheel đã khóa, tiếp theo chạy pip check và thử import bằng Python của bản cài.
3. Chọn **Kiểm tra** để so khớp tệp và chạy lại kiểm tra thư viện. Muốn **Mở giao diện**, cần dịch vụ Lab đã được chuẩn bị riêng theo quyền được cấp. Điền tên dịch vụ được cấp. Kiểm tra kết nối trong cửa sổ Trạng thái. Thao tác mở chỉ khởi chạy tiến trình, không chứng minh đã ghép nối.
4. Đóng Trạng thái và Góc của em trong mọi phiên trước khi chọn **Gỡ giao diện**. Trình gỡ kiểm tra nguồn với gói đã dùng, so cây thư mục, hash và biên nhận, từ chối tệp lạ, liên kết hoặc tệp bị sửa. Khi cài lỗi mà không chắc tệp nào thuộc về bản cài, giữ nguyên cây để quản trị viên kiểm tra. Khi gỡ, tệp đang bị khóa hoặc thay đổi đồng thời có thể gây gián đoạn. Biên nhận cùng tài khoản không phải chứng nhận chống sửa đổi.

### Kết quả kiểm thử trình cài

| Bước | Kết quả |
|---|---|
| RED · [test_lab_setup.py](../../../tests/unit/test_lab_setup.py) | Thiếu đích dựng gói chạy được và 15 ca cài gỡ chưa đạt khi mới có khung. Sau đó 3 lỗi về tệp lạ khi hoàn tác, nguồn bị sửa cùng biên nhận và pip thiếu `--no-deps`. Tái hiện thêm 1 lỗi mở lặp trong cùng cửa sổ. |
| GREEN | `python -B -m pytest -p no:cacheprovider -q tests/unit/test_lab_setup.py tests/unit/test_windows_agent_lock.py tests/unit/test_agent_bundle.py` đạt 51/51 trong 0,36 giây. Hệ thống tệp thật, tiến trình UI, venv và điều kiện phiên Windows dùng mô phỏng. |
| Gói chạy thử | Trên macOS, chạy gói bằng `-I -B` trong thư mục trống. `--check` trả 0, mở cài đặt hoặc truyền `--admin` đều trả 2. Không tạo thêm tệp ở thư mục đó. |
| Hồi quy | `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` đạt 764 trong 120,23 giây, 0 lỗi. Bỏ qua 26 ca Windows và hai ca DNS cần trình duyệt trong Linux cô lập. |
| Tĩnh | Bốn tệp Python, tối đa 264 dòng/tệp và 33 dòng/hàm. SHA-256 danh sách mã băm theo đường dẫn `db876425dd614cb5654f46fe1baf999095fc1f5b28ad5eb2152f05ff8cd61ab8`. |

**NOT RUN trên Windows Client.** Chưa nghiệm thu cài/gỡ native, Service, cấu hình Server liên máy, khóa ghép nối, hoàn nguyên DNS và firewall, khởi động lại hoặc các cổng đánh giá độc lập. Quá trình gỡ giao diện không thay đổi dịch vụ và dữ liệu quản lý, cũng không tạo ACK xóa. Gói chỉ dùng cho phần giao diện trong lab. Không phát hành.

## Bộ ZIP nguồn và phụ thuộc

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
