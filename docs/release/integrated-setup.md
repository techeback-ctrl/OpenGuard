# OpenGuard Kids — Quy trình cài đặt tích hợp (ứng viên Lab)

> **Hồ sơ Lab lịch sử** · [OpenGuard Kids trên Railway](../final/README.md) · Tài liệu dưới đây mô tả bản cũ hoặc quy trình LAN riêng. Đợt nghiệm thu Cloud dùng duy nhất Windows 11 x64 và bảng C01–C14 trong tài liệu liên kết.

**Phạm vi:** Windows 10/11 Client x64 và một máy Server/Parent trong mạng Lab cô lập được phép; chỉ dữ liệu tổng hợp. Đây là hướng dẫn chạy thật, chưa phải kết quả nghiệm thu. Không dùng trên máy trẻ thật hoặc mạng Internet. Giữ nguyên yêu cầu consent, NT6, LocalSystem/Standard User, certificate pinning và khả năng dừng/gỡ bình thường. Không thay DNS adapter, firewall, kho CA hệ thống, PATH hoặc cài launcher Python.

Bộ giao hàng: OpenGuard-Kids-Setup.exe, OpenGuard-Python-Runtime.zip, Core-Setup.ps1, OpenGuard-Core-Admin-Tools.zip, OpenGuard-Kids-Core-UI-Lab.zip, OpenGuard-Server.zip, server_setup.py, SOURCE.txt, SHA256SUMS và các hướng dẫn. Setup.exe không ký Authenticode; kiểm tra digest và revision từ kênh độc lập trước khi chạy.

Python: ứng viên tích hợp chuyển sang CPython 3.13.18 x64 (Astral Python Build Standalone, release 20261211, SHA-256 upstream b2beeb6595d743546592a04c476f80b0f840073c04f281993b07499f7c80fa9e). CI yêu cầu attestation của repository upstream trước khi thực thi, kiểm tra notice theo Git blob ID, lưu OGK-UPSTREAM-ATTESTATION.json và licenses/ trong Runtime ZIP. Đây không phải binary PSF có chữ ký Authenticode; EXE OpenGuard vẫn chưa ký. Chỉ sử dụng candidate nếu CI tại đúng revision xác nhận đủ build, offline smoke và SHA-256; độc lập review giấy phép, dependency, Privacy/Safety và Windows Client thật vẫn OPEN.

## Bước 1 — Server/Parent

Tải gói đúng revision, xác minh SHA-256 của từng tệp và SHA-256 của chính SHA256SUMS từ GitHub CI bằng kênh tin cậy. Giữ Setup.exe và Runtime.zip cạnh nhau. Mở PowerShell thường từ thư mục giao hàng đã kiểm tra, chọn thư mục riêng mới trên ổ cứng cục bộ cho Server. Ví dụ:

```powershell
$Delivery = (Get-Location).Path
$BasePython = Join-Path $env:LOCALAPPDATA 'OpenGuardServerLabPython'
$ServerRoot = Join-Path $env:LOCALAPPDATA 'OpenGuardServerLab'
$Revision = (Get-Content "$Delivery\SOURCE.txt" -Raw).Trim()
$ServerSHA = '<sha256 độc lập của OpenGuard-Server.zip>'
$p = Start-Process "$Delivery\OpenGuard-Kids-Setup.exe" -ArgumentList @('--prepare-runtime', ('"'+$BasePython+'"')) -Wait -PassThru
if ($p.ExitCode -ne 0) { throw 'Runtime not confirmed' }
& "$BasePython\python.exe" -I -B "$Delivery\server_setup.py" --package "$Delivery\OpenGuard-Server.zip" --sha256 $ServerSHA --revision $Revision --destination $ServerRoot
if ($LASTEXITCODE -ne 0) { throw 'Server not installed' }
$Python = "$ServerRoot\runtime\Scripts\python.exe"
```

Không ghi đè thư mục. Lần sau dùng runtime đã xác minh bằng --check-runtime, không tạo lại DB. Chưa có dịch vụ Server chạy nền; Server chỉ chạy foreground.

Chuẩn bị thư mục dữ liệu riêng được cấp quyền, OpenSSL đáng tin cậy, bộ bảy khóa Server độc lập từ nguồn quản trị đã bảo vệ. Không in hoặc ghi các khóa vào tài liệu/script/repo. Tạo CA/leaf riêng cho đúng IP Server theo docs/evidence/server-runtime/README.md; chuyển private CA key khỏi thư mục TLS, chỉ chuyển CA/leaf công khai sang Client. Đặt IP/cổng và đường dẫn tuyệt đối từ Lab đã cấp; ví dụ PowerShell:

```powershell
$ServerIP = '<private IPv4 đã được cấp cho Server>'
$ClientIP = '<private IPv4 đã được cấp cho Client>'
$DB = '<absolute private Lab DB path>'
$TLS = '<absolute private TLS directory>'
$LabArgs = @('--db',$DB,'--tls-dir',$TLS,'--port','8443','--lab-ip',$ServerIP,
              '--allow-peer',$ServerIP,'--allow-peer',$ClientIP,'--provision-policy-keys')
& $Python -I -B -m server.runtime --init @LabArgs
& $Python -I -B -m tools.provision_parent --db $DB
& $Python -I -B -m server.runtime --serve @LabArgs
```

Chỉ --init trên DB mới. Với DB hiện có dùng khóa gốc và --serve, không sinh danh tính lại. Mở Dashboard /ui/login và /health bằng đúng HTTPS/IP, kiểm tra CA qua hồ sơ trình duyệt Lab được phép; không bỏ qua lỗi chứng chỉ. Tạo hồ sơ tổng hợp và mã ghép một lần. Giữ Server ở foreground, dừng bằng Ctrl+C.

## Bước 2 — Client: Core (quản trị viên)

Từ Windows PowerShell 5.1 x64 được mở thủ công bằng quyền quản trị, tạo **một parent mới** trong Program Files. Các thư mục Base, Delivery, Config, Config/public chỉ SYSTEM và Administrators full control, DACL bảo vệ, owner BA hoặc SYSTEM. Không dùng Downloads, LocalAppData của trẻ hoặc thư mục share cho Core. Không thay ACL của thư mục cũ. Ví dụ tạo đúng các thư mục mới trong Lab:

```powershell
$Base = Join-Path ([Environment]::GetFolderPath('ProgramFiles')) 'OpenGuardKidsLab'
$acl = New-Object Security.AccessControl.DirectorySecurity
$acl.SetSecurityDescriptorSddlForm('O:BAD:P(A;OICI;FA;;;BA)(A;OICI;FA;;;SY)')
foreach ($Path in @($Base,"$Base\Delivery","$Base\Config","$Base\Config\public")) {
    if (Test-Path -LiteralPath $Path) { throw 'Existing directory; preserve and review' }
    [IO.Directory]::CreateDirectory($Path,$acl) | Out-Null
}
```

Quản trị viên sao chép **các tệp đã kiểm chứng** vào Delivery, kiểm tra owner/DACL kế thừa đúng, và đối chiếu SHA256SUMS của chính script Core-Setup.ps1 trước khi thực thi. Chuẩn bị Config/core.json theo mẫu chính xác trong CORE-HANDOVER.md với tên Service Lab duy nhất, IP/cổng Server, pin của leaf, SID/session của Standard User được cấp, miền synthetic và cổng DNS upstream loopback tùy chọn. Lấy SID/session trên tài khoản đã được cấp, không dùng SID quản trị hoặc SYSTEM, không đưa secret. Đặt public/ca.pem, server.pem (server-next.pem nếu hai pin) theo chứng chỉ đã đối chiếu. Không cần cài Python thủ công.

```powershell
$Root = "$Base\Core"
$ReceiptSHA = '<sha256 độc lập của SHA256SUMS>'
$Revision = (Get-Content "$Base\Delivery\SOURCE.txt" -Raw).Trim()
& "$Base\Delivery\Core-Setup.ps1" -Action Install -CoreRoot $Root -ConfigDir "$Base\Config" -ReceiptSha256 $ReceiptSHA -Revision $Revision -AuthorizedLab
& "$Base\Delivery\Core-Setup.ps1" -Action Start -CoreRoot $Root -AuthorizedLab
& "$Base\Delivery\Core-Setup.ps1" -Action Status -CoreRoot $Root -AuthorizedLab
```

Install xác minh package và chuẩn bị venv staging riêng, trích runtime vào Core/python với ACL riêng, cài 13 dependency offline, xác minh Core stage receipt rồi mới đăng ký SCM (demand-start). Không tự khởi động hoặc ghép. Start là thao tác riêng rõ ràng, giữ consent và IPC. Trạng thái SCM RUNNING không phải chứng nhận đã quản lý thành công. Nếu có lỗi dừng, giữ nguyên phần staging hoặc state và kiểm tra rollback SCM; không tự ghi đè, xóa vault hoặc ép kill.

## Bước 3 — Client: Tray UI (Standard User)

Đăng nhập vào đúng Standard User đã được cấp. Dùng bản sao ứng viên dành cho người dùng trong thư mục riêng, giữ Setup.exe cạnh Python-Runtime.zip. Không cho người dùng quyền ghi vào Delivery/Core của quản trị viên. Double click Setup.exe; nó kiểm tra SHA và tự chuẩn bị Python tại LocalAppData/OpenGuardKidsLabPython. Trong giao diện chọn Cài giao diện, nhập tên Service được cấp, mở Trạng thái, nhập mã ghép một lần và xác nhận đồng ý. Không chạy bằng quyền quản trị. Không tự đăng ký Service, không đưa khóa HMAC vào UI.

Kiểm tra quota, LOCK/UNLOCK, DNS .test, báo cáo, mất mạng và khởi động lại theo CLIENT-LAN-ACCEPTANCE.md. Bảo toàn NT6. Chỉ đánh PASS khi có bằng chứng trên chính Client/Server đã cài, không dựa vào journal synthetic hoặc Server runner.

## Bước 4 — Rollback và uninstall

- Nếu runtime archive sai hoặc đích tồn tại: dừng trước staging, không ghi đè. Nếu trích xuất gián đoạn, thư mục tạm riêng OGK-runtime-stage-* được giữ cho kiểm tra; thư mục Python hoạt động chỉ được tạo bằng rename sau khi đủ hash. Không tự xóa file lạ.
- Nếu Core chưa hoàn thành stage: chưa đăng ký SCM. Lỗi đăng ký sử dụng rollback đúng handle mới tạo của core_installer; nếu không xác nhận xóa, báo lỗi, giữ nguyên bằng chứng. Không tự xóa partial Python, config, DPAPI vault hoặc marker.
- Gỡ bình thường: đóng cửa sổ Tray/Child, thu hồi đúng device từ Dashboard. Trong Standard User, mở Setup.exe, chọn Gỡ giao diện. Sau khi xác minh UI đã gỡ và không còn tiến trình dùng runtime, gọi từ cùng bản ứng viên:
```powershell
$p = Start-Process .\OpenGuard-Kids-Setup.exe -ArgumentList '--remove-user-runtime' -Wait -PassThru
if ($p.ExitCode -ne 0) { throw 'Runtime removal not confirmed' }
```
Chỉ xóa file thuộc archive khớp SHA, không xóa dữ liệu người dùng; từ chối nếu UI vẫn cài, runtime đã thay đổi hoặc file bị khóa. Nếu partial removal, giữ phần còn lại.
- Quản trị viên dùng Core-Setup.ps1 -Action Stop hoặc -Action Remove với đúng CoreRoot và -AuthorizedLab. Remove disable recovery đang chờ, stop, delete và xác nhận SCM đã vắng mặt. Giữ Core/python, configuration, receipt, vault và staging riêng cho xử lý dọn được phép; không tự xóa lịch sử hoặc coi uninstall là deletion ACK. Dọn các thư mục staging sau khi review bằng quy trình quản trị thông thường.
- Server Ctrl+C, kiểm tra listener đã đóng. Không tự xóa DB, TLS keys hoặc gỡ runtime khi Server venv còn cần nó.

## Hồ sơ nghiệm thu

Ghi Git SHA, SHA256SUMS, Windows edition/build, kiến trúc, hai IP Lab, thời lượng, trạng thái PASS/FAIL/NOT RUN cho C01-C14 trên cả Windows 10 và 11. Không chụp mã ghép, token, mật khẩu, SID hoặc khóa. Chỉ có video từ bản cài thật khi đã chạy. Hosted Windows Server 2022 chỉ chứng minh build/runtime/SCM fixture, Linux veth chỉ chứng minh giao thức qua IP; không thay Client. Nghiệm thu, runtime đã vá, review Privacy/Safety và owner approval là gate trước tag/release v1.0.0.

### CI provenance of the portable runtime

The dedicated runtime-provision worker verifies the immutable Astral release, exact archive size/SHA-256 and publisher attestation before extraction or execution; it preserves pinned upstream notices. The independent windows-delivery worker accepts only the revision-bound portable archive and RUNTIME-PROVENANCE.json using the producer's independent job outputs. Setup.exe binds that exact ZIP. The consumer verifies relocation, native CPython 3.13.18, offline Core bootstrap from the delivered admin kit and Server offline install and TLS/login smoke. No fallback to 3.13.17, no overwrite of existing installed runtimes. These are required CI checks, not a claim of PASS until logs and final artifact at this revision are verified. The intermediate transfer is not the full installer. Windows Client C01-C14 and independent production sign-off remain OPEN.
