# T009/T020 · T010/T021 · T014/T025 · T086 — bộ cài Railway Lab

Ngày 20/12/2026. Nhánh `codex/railway-windows-installer`, nền `5d566c1c90e1b69cba126f6954bddc2dbbf6b816`, thiết kế `3a8a3f0`. Phạm vi FR/AC-008, 009, 038, 042 và C01–C03, C12–C13. [Cách cài và gỡ](../../release/railway-installer.md). Chỉ mục này ghi một lần tích hợp bộ cài. Không đổi FR/AC, quyền người dùng hoặc phê duyệt release.

## Bản giao cục bộ đã kiểm tra

Kiểm tra lúc 10 giờ 59 ngày 20/12/2026, UTC+7. [Commit nguồn cf99071741eaa6059f10bdc0dc01ed42bbd22742](https://github.com/techeback-ctrl/OpenGuard/commit/cf99071741eaa6059f10bdc0dc01ed42bbd22742). Tệp `OpenGuard-Kids-Railway-Setup.exe` ở Desktop và `appinstall/railway/` có cùng SHA-256, 61.836.800 byte. EXE không nằm trong Git, chưa ký, chưa phát hành.

| Đối tượng | SHA-256 |
|---|---|
| EXE | `6d99cbbe6114d771c61c13552f37bbd4f3f57f569b6912a0a822e1531c69bb89` |
| Gói ghép Core và UI | `d41b6abd6bf4a37f5a4f7bb19617c5296ac2737c2d6cf3e99f789e537b36aed6` |
| ZIP CPython | `613e905b2ac5623d2a1c686cad5274aa2bf8d088eae8493ae87cdbe143d40797` |
| Chứng chỉ leaf DER | `3dda5543f6c6f30a4532f859c0da5201e3d7b82b04cfefacba56d16abd6d447d` |

Chứng chỉ quan sát được có hạn đến 03 giờ 01 phút 42 giây UTC ngày 24/02/2027 và có thể được thay trước mốc đó. Phải xác minh lại khi Railway đổi chứng chỉ. Không bỏ qua lỗi pin hoặc đổi pin trong kho đang dùng.

- `--check` và `--check-server` trả 0. Tùy chọn lạ và bản sao cố ý đổi một byte trong runtime nhúng đều trả 2. Kiểm tra ngoại tuyến với tên máy khác và với pin sai đều bị từ chối.
- Từ đúng gói đã trích xuất, `PinnedContext` kiểm tra TLS 1.3, hostname và pin trước khi gửi GET. `/health` trả 200 với trạng thái ok, `/ui/login` trả 200 với biểu mẫu đăng nhập. Không lưu nội dung phiên.
- [Kiểm tra EXE](../../../tests/lab/CloudSetupChecks.cs) nạp trực tiếp assembly, thử bộ lọc token, tên dịch vụ, hành động, mã hủy 1223 và mã lỗi mô phỏng. Kiểm tra cờ Python, mặc định chưa đồng ý, nút cài chỉ được bật khi xác nhận và bảy tài nguyên đúng danh sách. Dựng hình cửa sổ bằng tên giả. Không thử UAC thật.
- [Thử ngoại tuyến](../../../tests/lab/cloud_setup_smoke.py) với chính bảy tài nguyên đó, kiểm tra 13 wheel, nhập mô-đun Core và chuỗi chứng chỉ, đối chiếu bố cục giao diện và runtime trong thư mục tạm. [Kết quả thô](staging.txt) và [hồi quy unit và hợp đồng](regression.txt). Các bước này không đăng ký dịch vụ, mở phiên quản lý hoặc chứng nhận cài đặt hoàn chỉnh.

## Phạm vi và giới hạn

- Trên Windows 11 Home x64 build 22631, dùng CPython 3.13.18, pytest 9.2.0, .NET Framework x64 csc, tài khoản hiện có mang token quản trị đã lọc. Dùng dữ liệu thử, thử giao diện bằng tài khoản hiển thị giả lập. Không đăng nhập phụ huynh, không xin mã, không cài, không gọi UAC, không thay SCM, DNS hay tường lửa trên máy làm việc. Không có dữ liệu trẻ thật.
- EXE asInvoker tách hai phần. Cửa sổ người dùng cài giao diện riêng. Quản trị viên xác nhận hành động trên đúng phiên Windows. Phần quản trị giải nén tài nguyên nhúng tại đường dẫn cố định trong Program Files với ACL riêng. Phần này dùng lại `integrated_core`, bộ xác minh Core và SCM của Lab. Không chạy mã lấy từ thư mục giao diện bằng quyền quản trị.
- Gói giữ chế độ Lab, khởi động Core theo yêu cầu, chỉ nhận tên miền mẫu và không tự chỉnh DNS. Cấu hình cloud v2 dùng HTTPS/WSS 443, chứng chỉ công khai, SHA-256 của leaf và kiểm tra hostname. Không tự nhận chứng chỉ thay thế. Khi đổi pin cần quy trình xoay pin và xác minh kho đã liên kết.
- [Trạng thái Railway](../../../ops/railway/README.md). Theo hồ sơ máy chủ dùng `9b75a07`. So sánh Git với nền cho thấy `agent/` và `shared/` không đổi. Kết nối công khai chỉ đọc `/health`. Việc nhận mã, lấy khóa, heartbeat, lệnh và tác động thực tế qua Internet chưa được thử ở đây.

## Kiểm thử trước khi bàn giao

| Bước | Kết quả thực tế |
|---|---|
| RED | `python -B -m pytest -p no:cacheprovider -q tests/unit/test_cloud_setup.py -k single_file_builder_has_a_cloud_entrypoint` thất bại tại assertion thiếu bộ tạo EXE tích hợp. |
| GREEN | 54/54 ca trong `test_cloud_setup.py`, `test_core_delivery.py`, `test_integrated_core.py`, `test_core_installer.py` đạt. Dùng mô phỏng, không thực thi SCM. |
| Hồi quy | Lần đầu phát hiện định dạng AC-041 ở bảng cũ làm mất một MUST khi đọc. Khôi phục cột mã và mức ưu tiên, giữ giải thích hai vai trò, khớp bài kiểm tra chính với T011/T022 và giữ ba liên kết bổ sung trong chỉ mục. 4/4 kiểm tra traceability đạt. |
| Môi trường | Hai lần thu thập lỗi do gói tools của Server che namespace checkout và đường dẫn fixture native bị thiếu. Lần chạy rộng với đường dẫn TEMP 8.3 có 1 lỗi chọn tệp thủ công. Chạy lại với TEMP/TMP chuẩn hóa, ưu tiên tools của checkout và thêm tests/integration cho fixture. Không sửa ca kiểm thử hoặc kích hoạt CI. |
| Hồi quy cuối | `tests/unit tests/contract` đạt 1.097, bỏ qua 7, 0 lỗi hoặc thất bại, 185,72 giây. Ba ca IPC cần Windows Lab riêng, ba ca xung đột tệp dành cho hệ không phải Windows, một ca cần POSIX Bash. |
| Thử đóng gói | Gói thử ban đầu tạo thêm 167 tệp bytecode khi venv gọi ensurepip. Đặt PYTHONDONTWRITEBYTECODE cho tiến trình con, đối chiếu lại toàn bộ 2.290 tệp runtime và 3.087 mục giao diện trong thư mục tạm. Không bỏ qua kiểm tra tệp ngoài danh mục. |
| TLS | Một lần thử kho CA mặc định của Python gặp lỗi thời hạn, sau đó có lỗi DNS tạm thời. Windows xác minh đầy đủ chuỗi đến ISRG Root X1. Bộ xác minh của Agent chấp nhận đúng CA, chuỗi và pin. Một kết nối Python độc lập kiểm tra lại leaf và HTTP 200. Không bỏ qua lỗi chứng chỉ. |

## Tái tạo ngoại tuyến

Dùng checkout đúng commit nguồn, máy xây dựng có CPython 3.13 x64, thư viện kiểm tra của Agent, packaging và .NET Framework csc x64. Cấp 13 wheel từ lock Agent, ZIP runtime đã kiểm chứng, thư mục chỉ gồm `ca.pem` và `server.pem` công khai đã đối chiếu với người vận hành. Các giá trị băm phải đến từ nguồn tin cậy. Không đưa khóa riêng vào bộ cài. Mã băm EXE ở trên định danh bản giao cụ thể. Khi biên dịch lại, lấy biên nhận mới của bản đó.

```powershell
$revision = (git rev-parse HEAD).Trim()
& $python -B -m tools.build_cloud_setup --compiler $compiler --wheelhouse $wheels --runtime $runtime --runtime-sha256 $runtimeHash --trust $publicCertificates --pin $leafHash --revision $revision --output $newExe
& $compiler /nologo /target:exe /platform:x64 /reference:System.Windows.Forms.dll /reference:System.Drawing.dll "/out:$checker" tests/lab/CloudSetupChecks.cs
& $checker $newExe $preview $newExtractFolder
& $python -B -m tests.lab.cloud_setup_smoke --root $newExtractFolder --revision $revision --runtime-sha256 $runtimeHash --pair-sha256 $pairHash
```

## Nghiệm thu còn mở

EXE Lab chưa ký Authenticode. Cần VM đã được phép, snapshot và khôi phục, tài khoản Standard User và Administrator khác nhau. Cần cài mới, hủy UAC thật, thử mất mạng và gián đoạn, khởi động, ghép nối có đồng ý, kiểm tra hai mạng và gỡ đúng phiên bản. [C01–C14](../../final/windows11-cloud.csv), kiểm tra độc lập và quyết định phát hành vẫn mở. Không đánh dấu AC hay task đã hoàn thành từ các kiểm tra đóng gói.

## T086 · FR/AC-008, 009, 038, 042 · Giao diện bộ cài

20/12/2026 12:43 UTC+7, nền 814f378, Windows $([Environment]::OSVersion.Version), .NET Framework x64. [Cài mới](install.png) và [quản lý](management.png) được dựng bằng DrawToBitmap trên tài khoản giả. Không chạy Core, UAC, mạng hoặc thao tác cài gỡ.

- Biên dịch từ gốc repo bằng csc /codepage:65001 /main:SetupPreview /out:%TEMP%\preview.exe tests\lab\SetupPreview.cs tools\cloud_setup\SetupWindow.cs rồi chạy %TEMP%\preview.exe %TEMP% trong cmd.
- RED với giao diện cũ, FAIL state 2 (thiếu nút chính khi đã cài và thanh tiến trình hiện lúc rảnh). GREEN và regression PASS state 2, 1, 0 (đã cài, dang dở, mới). Kiểm tra số nút, màu nút chính, trạng thái đồng ý, ẩn tiến trình và chiều rộng nút khi thu nhỏ.
- Biên dịch thư viện tools/cloud_setup/*.cs cùng RuntimePack.cs và BuildInfo giả, /define:CLOUD_SETUP /warnaserror+ PASS. Lần đầu thiếu define gây CS0117, đã sửa lệnh. Không đóng gói EXE. Kiểm thử Windows Client đầy đủ, DPI, nghiệm thu và reviewer độc lập vẫn mở.

### T086 · 20/12/2026 · Câu chữ và quyền riêng tư

Cùng phạm vi, môi trường và lệnh ở trên, nền local c8b9f7d và GitHub 3889877 cùng tree 2933f78. RED FAIL wording state 2. GREEN và regression PASS 2, 1, 0 sau khi thay nhãn trong cửa sổ và giữ giới hạn người lớn, dữ liệu giả lập. Cập nhật hai ảnh tại chỗ. Biên dịch thư viện CLOUD_SETUP PASS. Không chạy hộp thoại quản trị thật, không đổi tên shortcut đã dùng để nhận diện bản cài hoặc địa chỉ máy chủ. Chưa đóng gói hay nghiệm thu.

### T086 · 20/12/2026 · Thông báo quyền và dữ liệu

Theo yêu cầu Owner, bỏ câu về đối tượng và dữ liệu giả lập trong giao diện cài đặt và hộp thoại quản trị. Giữ điều kiện vận hành trong hướng dẫn lab, không thay đổi phạm vi cho phép, ghép nối hay cơ chế đồng ý. Cùng môi trường và lệnh trên, nền 9c453a3 / 8f9d148 cùng tree cee2f7e. RED mã 4 tại ValidCopy. GREEN và regression PASS 2, 1, 0 với kiểm tra nội dung quyền riêng tư và đồng ý. Hai ảnh được cập nhật. Thư viện CLOUD_SETUP PASS, chưa chạy UAC thật, đóng gói EXE hay nghiệm thu.

## T086 · Wizard Windows · 20/12/2026

Nhánh codex/railway-windows-installer, nền GitHub cc0d21d và local 5b483aa cùng tree 2b324fa. FR/AC-008, 009, 038, 042. Windows x64, .NET Framework csc và CPython 3.13.18, dữ liệu tổng hợp. Thay bước cài và bàn giao sang Trạng thái. Mã và đồng ý ghép nối chỉ đi qua kênh hiện có. WinForms không nhận mã. Chỉ dùng tên shortcut để chọn nút mở, không suy diễn ghép nối hay kết nối mạng. Khi thiếu service.txt, chỉ cho phép khởi tạo ở thư mục trống hoặc chỉ có thư mục giải nén dở đúng mẫu tên, không dùng lại hoặc xóa nội dung đó.

- RED SetupPreview mã 1, SetupFolderChecks mã 1 và hai ca test_setup_wizard thiếu hàm chọn bước. Hồi quy phát hiện xóa mã hai lần khi mất PID, đã hợp nhất điều kiện xóa.
- GREEN csc /codepage:65001 với SetupWindow.cs + tests/lab/SetupPreview.cs đạt mới, tiếp tục, đã cài, nâng cao, quay lại, thu nhỏ. tests/lab/SetupFolderChecks.cs chạy với thư viện CLOUD_SETUP đạt 4 trường hợp trong thư mục tạm. tests/lab/wizard_widgets.py đạt khi chạy ngoài màn hình với Tk thật và phản hồi trong bộ nhớ. Có xác nhận riêng, xóa mã khi quay lại, ẩn mã sau khi ghép và bỏ bước hoàn tất khi mất xác nhận.
- python -m pytest -q -p no:cacheprovider tests/unit/test_setup_wizard.py tests/unit/test_pairing_panel.py tests/unit/test_product_ui.py tests/unit/test_startup_notice.py tests/unit/test_ui_wording.py tests/unit/test_cloud_setup.py tests/unit/test_integrated_core.py tests/unit/test_core_delivery.py tests/unit/test_core_installer.py --tb=short --show-capture=no đạt 109/109, không bỏ qua. Dùng môi trường tạm như biên bản ui-wording, chỉ định namespace tools của checkout và DLL pywin32 đúng lock.
- Đóng gói theo lệnh ở trên, biên nhận theo từng EXE tại thư mục giao cục bộ. Chưa kiểm tra UAC, cài thật, SCM, ghép nối thật, DNS, tường lửa hay nghiệm thu độc lập. Không thay các giới hạn vận hành và gate hiện có.

## T086 · Tiến độ Wizard · 20/12/2026 14:00 UTC+7

Nền GitHub 3f73b6a và local 1312469 cùng tree 7757670. Windows x64, nhánh codex/railway-windows-installer, FR/AC-008, 009, 038, 042. Tỷ lệ nguyên làm tròn xuống theo số bước xong trên tổng số, không dự báo thời gian còn lại. Stopwatch đo từ lúc nhấn nút. 12 bước cài mới, các thao tác khác có số bước riêng. Tiến trình quản trị chỉ báo các mốc cố định qua sự kiện tạm thời trong phiên Windows, không truyền lệnh hoặc dữ liệu người dùng. Kết quả vẫn phụ thuộc mã thoát và hoàn thành thao tác.

- RED SetupPreview trả 10 vì thanh cũ chạy vô định. GREEN csc /codepage:65001 /main:SetupPreview với tests/lab/SetupPreview.cs, tools/cloud_setup/SetupWindow.cs và SetupProgress.cs. WinForms với hành động mô phỏng đạt 3 trạng thái cài, dừng tại UAC 33% và bỏ chọn đồng ý, lỗi bước môi trường giữ 66%, thành công 100%. [Ảnh mô phỏng](progress.png).
- csc /codepage:65001 với tests/lab/ProgressChecks.cs và SetupProgress.cs. Đạt 6 luồng, đồng hồ trên 60 phút, hai tiến trình cùng quyền, tách tín hiệu giữa phiên thao tác, không lặp mốc. Không kiểm tra UAC thật.
- Hồi quy cùng lệnh pytest của wizard ở trên đạt 109/109. Bản dựng và SHA-256 theo biên nhận cục bộ cùng EXE. Không cài thật, thay đổi dịch vụ, ghép nối hay chạy CI. Chưa nghiệm thu độc lập.

## T007/T018 · T086 · Menu vùng thông báo · 20/12/2026 14:20 UTC+7

Nền GitHub 5743f5c, local b4c23af cùng tree b994a37. Windows x64, nhánh codex/railway-windows-installer. FR/AC-008, 009, 038, 042. [Khiên thương hiệu](tray-shield.png) được tạo trực tiếp dưới dạng biểu tượng Windows. Chuột trái mở Trạng thái. Chuột phải có bốn mục mở ứng dụng, Góc của em, trạng thái kết nối và thông tin phiên bản. Không thêm lệnh thoát hoặc thay đổi điều kiện hiển thị trên taskbar. Vấn đề phân biệt nút hiển thị biểu tượng ẩn còn mở. Thông tin phiên bản dùng số trong pyproject và mã nhận diện của bốn mô-đun giao diện, không phải mã phiên bản Core.

- RED 3 ca bắt biểu tượng hệ thống cũ và thiếu menu. GREEN và hồi quy 148/148 trong môi trường pytest nêu trên với test_tray_info, test_notification_visibility, test_product_ui và bộ wizard. Kiểm tra kích thước, alpha và mask ở 16, 20, 24, 32, 48, 64, 128 pixel.
- tests/lab/tray_controls.py tạo và giải phóng HICON thật, kiểm tra bốn lệnh Tk, trạng thái kết nối và bản dựng, chặn mở Góc của em khi chưa đủ điều kiện. Dùng mô phỏng dịch vụ, không đăng ký tray hoặc bấm chuột thật. CloudSetupChecks cũ lỗi mã 2 vì máy có sẵn ứng dụng. Đã phân biệt nút Mở ứng dụng với nút Cài đặt và kiểm tra xác nhận khởi động dịch vụ trên giao diện nâng cao, kiểm tra lại đạt mã 0.
- Không sửa bản đang chạy, không thay đổi quyền, không nhận dữ liệu thật, chưa nghiệm thu SCM hay tương tác Explorer trực tiếp. Biên nhận gói cục bộ đi kèm EXE. Dùng csc /codepage:65001 khi biên dịch CloudSetupChecks.

## 20/12/2026 · Vùng biểu tượng mở rộng Windows · T007/T018, T086, FR/AC-001,008

Nền bfa51d2 trên GitHub và 3a41c09 tại máy Windows 11 build 22631. Chủ dự án yêu cầu hỗ trợ biểu tượng trong bảng ^ và trên thanh tác vụ. Đo Shell_NotifyIconGetRect cho đúng HWND của ứng dụng trên máy được phép. Khi đóng bảng, Explorer trả S_OK và hình chữ nhật trong TrayNotifyWnd. Khi mở bảng, Explorer trả S_OK nhưng vị trí thuộc TopLevelWindowForOverflowXamlIsland. Điều kiện cũ trả False khi bảng mở. Cả hai cửa sổ thuộc cùng tiến trình Explorer.

- RED 3 ca test_notification_visibility trước sửa. Hai lớp cửa sổ vùng mở rộng và trường hợp đăng ký trùng đều thất bại. Kiểm tra mới yêu cầu đúng vùng hiển thị, cùng tiến trình với thanh tác vụ, có đăng ký, kiểm tra tâm và bốn góc. Khi phục hồi cùng thanh tác vụ, ưu tiên làm mới trước khi đăng ký lại. Giữ thời hạn và dừng an toàn khi không chứng minh được. Không đổi quyền, quy tắc thu thập hoặc điều khiển.
- GREEN 151/151. Chạy tools/windows_lab_pytest.py với nhóm 109 bài wizard phía trên cùng test_notification_visibility, test_tray_info, test_product_ui. Đã sửa mô phỏng NIM_MODIFY, lời nhắc bị nhận trùng tiêu đề và đường dẫn DLL pywin32 của tiến trình kiểm thử. tests/lab/tray_controls.py đạt cho HICON và lệnh Tk với dịch vụ mô phỏng.
- Kiểm tra này chưa xác minh nhấp chuột vật lý trên bản mới. Không đóng gate native hoặc phê duyệt phát hành. Kết quả cài máy được ghi riêng.

## 20/12/2026 · Đóng cửa sổ và giữ khay · T007/T018 T086 FR/AC-001,008,017

Chủ dự án yêu cầu X không thoát và giữ bốn lệnh khay. Nền GitHub 94225e3, local 184cae0 cùng tree e33c610. Cài thực tế trên Windows 11 build 22631 cho thấy viền cửa sổ khác chạm 7 pixel đầu nút khay 32×48, không chạm biểu tượng 16×16. Kiểm tra vùng giữa đúng kích thước biểu tượng thay vì lề trong nút chữ nhật. Vẫn kiểm tra Explorer, điểm giữa và các góc, trạng thái khởi động, phiên và quyền. Chỉ thu về khay sau khi hiển thị thông báo. Nếu mất biểu tượng khi thu, mở lại cửa sổ, không cho phép thu thập không có chỉ báo. Thoát từ cửa sổ chính, không có nút thoát trên menu. Khi có cảnh báo mới hoặc chuyển sang ân hạn/hạn chế, mở lại Trạng thái.

RED 6 ca về nút X, khôi phục, viền nút, menu sau dừng và cảnh báo. GREEN Windows 11, tools/windows_lab_pytest.py, cùng 12 mô-đun của lần trước (không lặp test_product_ui) đạt 157/157, không bỏ qua. tests/lab/tray_controls.py đạt kiểm tra Tk/HICON với dịch vụ mô phỏng. Không suy từ đây ra nghiệm thu máy thật hoặc quyền phát hành.

### 2026-12-20 16:07 UTC+7 · T086 · FR/AC-008,042 · Gỡ cài đặt

Nền GitHub 7b41998, local 963fb13 cùng tree a957026. Theo yêu cầu của chủ dự án, bỏ câu hỏi lặp sau UAC chỉ khi gỡ. Giữ xác nhận ban đầu về dữ liệu, UAC và kiểm tra phiên, gói, dịch vụ. RED CloudSetupChecks.RemovalChecks thất bại trên EXE 7b41998. GREEN trên Windows 11 build 22631, biên dịch lại C# với tài nguyên cũ và chạy CloudSetupChecks đạt. ProgressChecks đạt cả 6 luồng, riêng gỡ còn 6 bước. tools/windows_lab_pytest.py cùng phạm vi lần trước đạt 157/157, tests/lab/tray_controls.py đạt. Chưa gỡ thật bằng bản mới, chưa nghiệm thu độc lập.

### 2026-12-20 16:15 +07:00 · T086 · FR/AC-008,042 · Cài đặt

Nền GitHub 679d0f0 và local 29f933e cùng tree e65e7d4. Chủ dự án yêu cầu bỏ câu hỏi cài và khởi động sau UAC. Giữ ô đồng ý, kiểm tra phiên quản trị, xác minh gói và máy chủ. Khởi động và dừng riêng vẫn có xác nhận. RED CloudSetupChecks.ConfirmationChecks thất bại trên EXE 679d0f0. GREEN Windows 11 build 22631, CloudSetupChecks đạt khi biên dịch C# với tài nguyên cũ, ProgressChecks đạt 6 luồng gồm 11 bước cài, tools/windows_lab_pytest.py đạt 157/157 cùng phạm vi lần trước, tests/lab/tray_controls.py đạt. Chưa chạy cài đặt thật hoặc nghiệm thu độc lập.

## 2026-12-21 · T009/T020, T010/T021, T086 · FR/AC-008,009,042

Base e56e335, Windows x64, CPython 3.13, .NET Framework x64 csc. Owner requested a Lab update.
The observed installer waited behind an elevated error dialog while the existing service ran.
The original routing decision was not reproducible afterwards. A synthetic incomplete UI reproduced
the incorrect install route with tests/lab/InstallerDetectionChecks.cs against Lab 2 (exit 3).
Candidate checks via the same harness passed (exit 0), including missing UI recovery, cancellation,
retained service marker and error 183. CloudSetupChecks.cs passed on temporary fixtures (exit 0),
including Core/UI rollback, synthetic paired state, token guards and consent. Build --check passed.
The wizard checks existing UI evidence and rechecks registered services before fresh setup.
Only the elevated update path can authorize replacement after verifying the existing binding.
Install collisions return to the main window. No new data fields, enrollment or service registration on update.

Run python -B -m pytest -p no:cacheprovider -q on tests/unit/test_{cloud_update,cloud_setup,
setup_wizard,domain_update,core_installer,integrated_core,core_delivery}.py (expand names).
Initial 64 passed, one TLS fixture failed due to missing OpenSSL / configuration.
65 passed, no skips after configuring portable Git OpenSSL. No real UAC, service replacement,
live pairing, network enforcement, native acceptance or independent sign-off. Gates remain open.
