# Windows Agent — source handover and authorized Lab lifecycle

> **Hồ sơ Lab lịch sử** · [OpenGuard Kids trên Railway](final/README.md) · Tài liệu dưới đây mô tả bản cũ hoặc quy trình LAN riêng. Đợt nghiệm thu Cloud dùng duy nhất Windows 11 x64 và bảng C01–C14 trong tài liệu liên kết.

**Status: source integration candidate, not a production installer.** The target product remains Windows 10/11 x64; current native CI uses Windows Server 2022, synthetic accounts and loopback only. This document does not authorize real child monitoring or arbitrary host restrictions. See [Lab safety](lab-safety.md) and [final acceptance checklist](evidence/final-product-acceptance.md).

## Prepare an inspectable package

### Check the per-user UI installer

On the authorized Windows Client VM, verify the external SHA-256 of the supplied `.pyz` against the [package receipt](evidence/windows-agent-package/README.md#trình-cài-giao-diện-lab). Use the same version for installation and removal. Running it with `--check` verifies the embedded package only. It does not test the local interpreter or the Service. Stop if verification fails.

For interactive setup, use the standard CPython 3.13 x64 installation with Tcl/Tk, venv and its bundled pip. If the installer reports missing components, have the Lab administrator repair that Python installation, then reopen the same installer as the Standard User. The installer checks the bundled wheel and both venv launchers before creating the UI folder. It never fetches missing tools. If a previous installation left files, preserve them for inspection. Do not grant elevated privileges to the per-user installer or remove the directory by hand.

### Verify recovery in a disposable Client VM

If a source copy fails, the installer can undo the verified runtime and completed writes only while the entire tree still matches. A partial file, unexpected entry or interrupted Python setup can require administrator inspection. On a low-space warning, retry after freeing space only if the installation directory is absent. A read-only file, including the receipt, stops removal before the first deletion when detected during preflight. The installer never clears attributes. Preserve the directory and ask the Lab administrator to check it. Do not elevate the installer, force removal or delete the receipt.

Before uninstalling, close both windows in every session. The installer also checks for files and folders that Windows cannot open for deletion, including the receipt. If sharing changes during removal, it can retry once while holding the receipt and only after verifying the remaining tree. If it reports partial removal, leave the directory intact for the Lab administrator. Do not edit the receipt, launch the incomplete UI or reinstall over the remaining files.

For the [isolated installation test](../tests/lab/test_runtime.py), use a dedicated snapshot, an approved Standard User, CPython 3.13 x64 with pytest and pywin32, the matching checkout with LF line endings and a local temporary directory. Set `OGK_WINDOWS_LAB=1` only after authorization. Set `OGK_LAB_UI_SETUP` to the absolute path of the verified local zipapp and `OGK_LAB_UI_SHA256` to the independently supplied digest. From the checkout run `python -B -m pytest -p no:cacheprovider -q tests/lab/test_runtime.py -ra`. The test compares the three installer modules byte for byte, uses the embedded payload and installs only into its fresh temporary directory. It interrupts the second source write, retries, checks imports, makes its own receipt read-only, verifies that removal refuses, and restores that test attribute. It then opens the test copy of `pyvenv.cfg` for reading without allowing deletion, expects a sharing violation and verifies the tree again. After closing that handle it uninstalls. It does not touch the installed UI, Service or network settings.

Record the two OS builds separately. Also repeat installation and removal interactively with the verified package. The automated check does not establish installation into LocalAppData, Service provisioning, rollback after power loss or correct handling of access changes during deletion. See the [recovery results](evidence/windows-agent-package/README.md#phục-hồi-khi-cài-hoặc-gỡ-giao-diện-gặp-lỗi).

### Windows AMD64 offline Lab kit

For a lab review, start from a trusted checkout. Use **CPython 3.13 x64 with Tcl/Tk** on Windows 10/11. The optional offline ZIP contains the Agent and shared source, a neutral category fixture, this guide, the single `requirements/agent-lab-windows-amd64-cp313.lock`, the corresponding Windows-compatible wheels under `wheels/` and `MANIFEST.json`. It does not contain a Python interpreter, credentials, parent Server, real endpoint, configured Service or a product installer.

Before extraction verify the entire ZIP SHA-256 against the value delivered separately. Use a new empty lab directory. Do not trust an embedded hash list by itself. The 13 candidate wheels cover the runtime Python dependencies. They still require independent review and native validation. Do not point the existing SCM fixture at an untrusted checkout, run these files elevated, or install from unpinned package names.

From a checkout with the existing packaging tools, reproduce the offline checks on the build host. Use new destinations outside the repository. These commands are for staging only.

```sh
python -m pip download --only-binary=:all: --no-deps --require-hashes --platform win_amd64 --implementation cp --python-version 3.13.17 --abi cp313 --dest "$WHEELS" -r requirements/agent-lab-windows-amd64-cp313.lock
python tools/check_dependency_lock.py --profile agent-lab --windows-cp313 --wheelhouse "$WHEELS" --lock requirements/agent-lab-windows-amd64-cp313.lock
python -m tools.agent_bundle --wheelhouse "$WHEELS" --output "$ARCHIVE"
```

Download does not follow additional dependencies. The second and third commands independently require all transitive dependencies according to Windows package metadata. The cross-check cannot certify the Windows client OS, successful imports, signature provenance or a working installation. See the [candidate evidence](evidence/windows-agent-package/README.md) in the project checkout.

### Python wheel and source-only ZIP

The [offline wheel installation check](evidence/wheel-install/README.md) tests Python packaging, including the DNS service, the 216-entry synthetic catalog and the Server UI. The wheel contains both Agent and Server code, has no declared runtime dependencies and does not configure or register Windows services. Use an isolated environment with no other package named `fixtures`. The independent source ZIP below is still available for inspection.

From a trusted checkout use `python -m tools.agent_bundle --output ogk-agent-source.zip`. It writes a new source-only ZIP and SHA-256 manifest from an explicit allowlist (Agent, shared modules, category fixture, this runbook and existing dependency candidate locks). No private state, tokens, keys, CA private material, generated logs, arbitrary files or scripts for automatic installation are included. Do not mistake the ZIP for an MSI/EXE or dependency bundle. Python x64 / pywin32 / Tk and platform-specific dependency closure must be prepared and verified in the authorized client VM; inherit the pinned candidate lock procedure, do not install from an unpinned list.

### Paired Core and UI Lab delivery

The candidate delivery from one exact source revision contains `OpenGuard-Kids-Core-Lab.zip`, the existing Standard User `OpenGuard-Kids-Lab-UI-Setup.pyz`, and a role/revision/SHA-256 receipt. The Core archive excludes Agent Tray modules; the UI zipapp retains its existing unprivileged package. The same 13 pinned wheels and shared/core source bytes are checked across both packages. The Core archive is **not** an installer or a registered service. Never execute the UI installation or user-writable code as SYSTEM.

From a trusted checkout, use the existing locked offline wheelhouse and a new output path:

```sh
python -m tools.core_delivery --wheelhouse "$WHEELS" --revision "$REVISION" --output "$NEW_ARCHIVE"
python -m tools.core_delivery --revision "$REVISION" --output "$NEW_ARCHIVE" --expected-sha256 "$INDEPENDENT_SHA256"
```

The revision is the exact 40-character Git commit. Verify the externally communicated digest before inspecting or extracting either component. The checker reads archive bytes only; it does not provision Windows, register SCM, install a CA, fetch a key, or modify networking. A matching receipt does not establish signer identity or Windows installation success.

The trusted native host entrypoint `agent.service.scm.dispatch_lan_service` accepts the existing explicit LAN configuration and an already authorized in-memory device key resolver from administrator-controlled code. It requires Windows 10/11 x64 Client, LocalSystem session zero and the approved Lab service name before calling the native SCM dispatcher. The Core rechecks the administrator-only ACL of the public CA directory and all required certificate files at first creation and at consent; on a paired restart it continues to require the protected CA and original binding without requiring retired leaf copies. The normal stop and restart rules, IPC identity and one-time L01 grant remain unchanged.

This entrypoint has no CLI, registration, automatic restart configuration or key-file import. A separate trusted host launcher and normal install/uninstall procedure require the authorized key source and a disposable Windows Client. Decision L01 does not authorize a new HMAC key transfer or storage method. Do not build a launcher around a shared fixture key, Server master key, UI callback, command-line secret or untrusted path.

### Cấp khóa và staging Core Service (ứng viên, không tự động cài máy)

Bản mới chọn phương thức chuyển giao khóa theo scope đã ghép. Khởi động Server Lab LAN bằng cấu hình cũ (IP riêng, danh sách peer được phép, TLS và 7 khóa môi trường độc lập), thêm `--provision-policy-keys` khi phục vụ. Không bật trên loopback/default. Sau khi ghép và đồng ý, Core lấy đúng HMAC của device bằng HTTPS pin và bearer token, commit trong vault AES-GCM với khóa DPAPI/ACL. Không nhập hoặc sao chép khóa HMAC vào cấu hình, UI, lệnh hoặc thư mục công khai. Giữ bộ khóa Server cũ. Không thay khóa đã cấp, không reset kho. Nếu mất mạng trước khi lấy khóa, sửa kết nối và khởi động lại Core với vault pending gốc; không ghép lại.

**Chuẩn bị tách biệt.** Dùng Windows 10/11 Client x64 trong snapshot Lab được phép, tài khoản quản trị viên và Standard User đã được cấp SID/session. Từ trusted checkout, xác minh gói Core/UI và SHA độc lập; admin chuẩn bị một thư mục cha và thư mục cài riêng với DACL bảo vệ, chỉ Administrators và SYSTEM có full control. Chuẩn bị CPython 3.13 x64 đầy đủ, pip đi kèm, mới và độc lập tại `<root>\python`, không dùng venv, Python trong LocalAppData hoặc thư mục UI. Kiểm tra owner và ACL toàn bộ cây Python; không có junction/hardlink hoặc nguồn ngoài cây. Công cụ staging không phân phối CPython và không cấp quyền admin.

Chạy từ trusted checkout/môi trường quản trị riêng đã chuẩn bị dependency của công cụ (không chạy từ gói UI), trong Lab được phép:

```powershell
python -B -m tools.core_stage --root $Root --package $VerifiedPackage --sha256 $IndependentSHA --revision $Revision --authorized-lab
```

Chỉ stage từ gói đúng revision, 13 wheel hash-locked, không mạng, không ghi đè. Nếu pip/copy/ACL/receipt không đạt, giữ phần còn lại để quản trị viên kiểm tra, không đăng ký dịch vụ. Không tự sửa ACL rộng hoặc xóa đệ quy để thử lại. Receipt thành công mới cho phép đăng ký.

Trong root tạo `public\ca.pem`, `public\server.pem` (và `server-next.pem` nếu hai pin) theo quy trình đối chiếu trước đó; chỉ public certificate, thư mục và tệp riêng cho SYSTEM/Administrators. Admin tạo `core.json` với đúng schema sau (giá trị minh họa; thay bằng cấu hình được cấp, không đưa secret):

```json
{
  "version": 1,
  "service_name": "OpenGuardKidsLab-11111111111111111111111111111111",
  "host": "192.168.37.8",
  "port": 8443,
  "pin": "<64 lowercase hex from approved public leaf>",
  "sid": "<approved standard-user SID>",
  "session": 1,
  "domains": ["school.test", "game.test"],
  "dns_port": null
}
```

Giữ `core.json` trong root bảo vệ. Từ cửa sổ admin, dùng chính Python đã stage:

```powershell
& "$Root\python\python.exe" -I -B -m agent.service.core_installer install --config "$Root\core.json" --authorized-lab
& "$Root\python\python.exe" -I -B -m agent.service.core_installer start --config "$Root\core.json" --authorized-lab
```

Sau đăng ký, xác minh tên Service, trạng thái SCM, mở UI bằng Standard User đã cấp cùng tên Service và kiểm tra Setup thực sự sẵn sàng trước khi ghép. SCM RUNNING không chứng minh policy đã xác thực. Chỉ một lần crash-restart, không auto-start, không sửa DNS adapter/firewall. Lệnh `status`, `stop`, `restart`, `remove` dùng cùng cú pháp. Khi gỡ đóng UI, thu hồi đúng thiết bị trên Server, dùng `remove`; tool xác minh record, disable ngăn crash-restart đang chờ, stop bình thường, rồi xác minh SCM đã xóa. Nếu không xác nhận stop/remove, dừng và kiểm tra; không force kill. Tool chỉ gỡ đăng ký Core, giữ Python, code, cấu hình, receipt và state đã bảo vệ cho quy trình dọn/thu hồi được phép; gỡ UI bằng bộ cài UI riêng. Không tái sử dụng root cũ để cấp quota/danh tính mới. Chưa phải MSI/EXE one-click và chưa kiểm chứng full Client hoặc dọn dữ liệu vật lý.

## Lab operation (existing disposable SCM harness)

### Verify Status UI before collecting a sample

When Status opens, check the startup notice above the pairing form. The first heading confirms that the window has opened. After pairing, the service heading requires a running Core response. It does not establish that management is active. The explanation of Lab data, reports and requests must remain readable without entering a code or accepting anything. Check it after a Service restart, after closing the Dashboard and with the network unplugged. If it is missing or clipped, stop the trial and record the display settings.

The [interactive checks](../tests/lab/test_visibility.py) include a separate notice test using synthetic inputs at three window sizes. It hides and restores its own fixture window, then removes the notice body to exercise the sampling boundary. It does not simulate user consent or verify the actual taskbar in that test. See the [startup evidence](evidence/windows-agent-integration/README.md#thông-báo-khi-mở-trạng-thái).

On an authorized Windows 10/11 x64 Client VM, use the dedicated interactive Standard User with a visible taskbar and consented adult operator. Verify that the OGK icon is actually visible on the taskbar and that the Status window is open. Record the Windows build, display scaling and result without recording other applications or personal data. Include a separate negative check with the icon hidden or obscured. A taskbar handle or a successful icon registration alone cannot establish visibility.

The Lab UI checks the icon's rectangle and taskbar at the center and corners before and after sampling. It suspends management if the check fails. The UI allows one registration retry after two seconds and stops management for this UI session if it cannot verify recovery within the following two seconds. A stopped UI does not silently resume. Check visibility and reopen Status manually in the authorized Lab. This does not stop SCM or prove native policy rollback. Test auto-hide, overflow, display changes and Explorer restart separately.

In the trusted checkout with the Windows Lab environment already authorized, run the isolated `python -B -m pytest -p no:cacheprovider -q tests/lab/test_visibility.py -ra` check. It requires the existing `OGK_WINDOWS_LAB=1` opt-in. It removes only its own temporary notification icon, verifies that sampling stops while the taskbar remains present and checks the bounded recovery. It does not change taskbar settings. A skipped check or geometry result cannot establish human visibility. See [local checks and limits](evidence/windows-agent-integration/README.md#biểu-tượng-trạng-thái-và-quyền-lấy-mẫu).

### Restart with existing state

An explicitly reopened, paired SCM Lab fixture needs the original runtime directory. If the credential vault, quota counters, command receipts, policy store or outbox are missing or inconsistent, stop the run. Preserve the protected files and let the authorized lab administrator investigate. Never delete the remaining state, copy a database from another device or request a fresh quota to get past the error.

Before resuming, check that an existing LOCK, exhausted quota, expired grace period and the pending batch survive together. UNLOCK alone must leave an exhausted device restricted. Simulate missing files only in disposable synthetic fixtures.

The [encrypted L01 binding](evidence/windows-agent-integration/README.md#quyền-khởi-tạo-kho-một-lần-trong-l01) permits first creation only after a fresh pairing. A LAN client waiting for its first policy key can reopen without a runtime while that grant is pending. Core consumes it before creating any runtime files. Changing a refresh token never issues a second grant. If an interruption occurs between that commit and a complete runtime, stop and preserve the remaining state for investigation. Do not edit the binding or reset the vault.

Older paired Lab vaults have no proof that creation is still pending. They require their complete original runtime even if the previous build was waiting for a key. Older unpaired vaults can still pair. Keep the exact software and protected state together for the trial. If the credential database is absent but a key or sidecar remains, stop. An old valid encrypted pending record could still be replayed after loss of the runtime. These local checks cannot establish snapshot freshness.

### Đối chiếu Server trước khi cấu hình Core

Sau khi cài giao diện, đóng Trạng thái và Góc của em. Trong cùng trình cài, chọn **Đối chiếu Server ngoại tuyến** bằng tài khoản Standard User. Không cần tên dịch vụ. Nhập địa chỉ IPv4 riêng và cổng HTTPS được cấp. Nhập đường dẫn tuyệt đối đến thư mục cục bộ chứa hai tệp công khai do quản trị viên chuẩn bị. Dán dấu vân tay SHA-256 của chứng chỉ máy chủ nhận qua kênh tin cậy, gồm 64 ký tự hex thường, rồi chọn **Đối chiếu**.

- `ca.pem` chỉ chứa một chứng chỉ CA hợp lệ. `server.pem` chứa chứng chỉ máy chủ trước, tiếp theo là các chứng chỉ trung gian theo thứ tự cấp nếu có. Có thể kèm lại đúng CA ở cuối chuỗi. Mỗi tệp tối đa 64 KiB trên ổ cố định. Không sao chép khóa riêng hoặc dùng thư mục chứa bí mật của Server.
- Nếu dữ liệu không khớp, nhờ quản trị viên kiểm tra lại từng tệp và nguồn dấu vân tay. Sửa một ô sẽ xóa kết quả cũ. Khi tệp thay đổi, bấm **Đối chiếu** lại. Với chứng chỉ dự phòng, kiểm tra riêng bằng đúng chuỗi và dấu vân tay tương ứng.
- Kết quả khớp xác nhận chuỗi chứng chỉ, thời hạn, mục đích máy chủ, IP trong SAN và dấu vân tay chứng chỉ đích. Với cổng, chỉ kiểm tra khoảng 1024–65535. Cửa sổ không truy cập mạng, không lưu cấu hình, không cấp khóa HMAC và không xác minh dịch vụ đang dùng bộ này. Đóng cửa sổ trước khi mở Trạng thái hoặc gỡ giao diện.

Để tái lập bằng dòng lệnh trong môi trường Agent đã kiểm tra, dùng dữ liệu công khai được cấp. Ví dụ dưới đây dùng một IP Lab giả định. Thay IP, cổng và đường dẫn theo bộ thử. Không đưa khóa riêng, mã ghép hoặc token vào dòng lệnh.

```powershell
$pin = Read-Host 'SHA-256 do quản trị viên cấp'
& "$env:LOCALAPPDATA\OpenGuardKidsLabUI\Scripts\python.exe" -I -B -m agent.sync.server_bundle --host 192.168.37.8 --port 8443 --ca C:\Lab\ca.pem --server C:\Lab\server.pem --pin $pin
```

Mã thoát 0 cho biết dữ liệu khớp. Dừng nếu lệnh trả về mã khác 0. Dòng lệnh không xác minh cây cài và không giữ biên nhận. Chỉ chạy khi đã xác minh bản cài và không có thao tác gỡ đang diễn ra.

### Separate LAN integration check

The trusted host can now construct a Service class through `agent.service.scm.lan_service_class`. This library call takes explicit synthetic Lab inputs in memory and returns a class. It does not register, start, recover or remove a Service. Never run code from the Standard User installation as SYSTEM. The existing disposable v3 host still targets loopback. See [the simulated Service run](evidence/windows-agent-integration/README.md#vòng-đời-service-với-core-lan).

Use only a separately trusted host and a verified Windows Client x64 environment. The process must be LocalSystem in session zero. Supply the interactive user SID and session separately. The state parent and public CA directory require protected private ACLs for SYSTEM and Administrators. The CA file must also pass the private file check. All three LAN pipes reject Administrators membership, including deny-only membership. Verify the actual account and visibility on the Client. After pairing, an explicit reopen requires the original runtime. An unpaired vault can reopen and wait for consent without sending a request. If Windows fails to restore a pipe worker's identity, stop the trial and investigate before any restart. During initial setup a pending L01 grant can wait for the approved key source. No automatic retry, key source or persistent Service configuration is supplied.

Before opening a new vault, the Core checks its local inputs without contacting the Server. The Lab administrator must supply one public CA certificate in PEM format, at most 64 KiB, on a fixed local drive. Use a regular file with no links or redirected directories. Keep the directory and file under administrator control. Never transfer the CA key or the Server key to the Agent. Do not use the Server chain as the trust store. Verify the time range, CA role and signing usage. Place the approved public Server chain in `server.pem` alongside the CA. Put the leaf first, followed by any intermediates in issuer order. The same 64 KiB and local file restrictions apply to each chain. Before creating the vault and again before sending the pairing code, Core checks its own copy against the approved digest, Server IP, CA, validity and server purpose. The UI result cannot authorize this operation. This check does not confirm port reachability. TLS still checks the live peer on every connection.

For the event allowlist use only the approved lowercase, two-label synthetic names under `.test` or `.example`. When using the DNS fixture, check the six-category catalog and the dedicated loopback resolver at `127.0.0.1` on a port from 1024 through 65535. Leave Windows adapter settings unchanged. Core checks the files again before submitting a valid code with consent. If local validation failed before submission, the administrator can correct the inputs and retry with a still-valid code. For an uncertain result, follow [the recovery procedure](#if-the-pairing-result-is-uncertain). Never reset a paired vault to correct a configuration error.

The Windows SCM v3 fixture below remains loopback-only. The source API `ProductRuntime.for_lan_lab` connects Core components to the [isolated Lab Server](evidence/server-runtime/README.md#cấu-hình-server-cho-lab-lan-cô-lập) with an explicit private IPv4 address, port, local CA certificate and one or two preapproved leaf digests. Only a trusted Core caller can supply the device key lookup. It receives the paired device and child IDs. It must return only that device's 32-byte policy key, never a Server master key. A missing key stops startup. Preserve the paired vault and investigate provisioning before restarting.

The LAN factory now requires `service_name` in place of the old raw `pipe` argument. Use exactly the name of the approved Service for Core and both UIs. The Lab mapping accepts `OpenGuardKidsLab` or the same name followed by a hyphen and 32 lowercase hexadecimal characters. The disposable v3 host still requires the suffixed form. A matching name alone does not authorize a client.

In the approved Client trial, check Trạng thái before pairing. Use a synthetic code. If the Service stops or restarts, confirm that the form clears the code and consent. Check status again before entering the code. A lost response does not establish whether the Server received the operation. Check that a different Service or session cannot receive samples, read reports or submit a request. Do not record codes, SIDs, credentials or IPC frames.

The [transport test](evidence/windows-agent-integration/README.md#kết-nối-core-với-server-lan) and [UI binding test](evidence/windows-agent-integration/README.md#kết-nối-core-lan-với-đúng-service) supply synthetic keys in memory and substitute loopback for the physical network. The second test uses the actual UI clients with simulated Win32 handles. The child browser handoff stays disabled for remote hosts. The UI setup does not configure this API, install a Service or distribute a key. No native LAN setup is ready to run. An approved key source, trusted local files on a fixed disk without redirects, device authorization and the Windows client checks below are still required.

### Trusted current and backup certificates

For the LAN API with two pins, also supply `server-next.pem` next to `server.pem`. Both public chains must already be valid for the same IP and CA. The two distinct leaf digests must match the complete approved set in either order. On a paired restart the LAN Core still requires the configured CA file and the original pin set, but no local copies of the Server leaves. Keep private keys on the Server. These file requirements apply only to the LAN API.

The protected v3 product fixture accepts the existing single `network.pin` string or a JSON array of **two distinct preapproved SHA-256 digests**, one per exact DER-encoded Server leaf certificate. Use 64 lowercase hexadecimal characters per digest. Provision both before the first pairing if the Server will change its leaf. The administrator obtains the two fingerprints through a trusted source. Never copy a fingerprint from a failed connection, accept a certificate prompt to override a mismatch, or put Server private keys in the Agent package. The existing CA file, hostname and TLS requirements apply to both certificates. The endpoint stays on loopback.

The credential vault authenticates the configured host, port and entire pin set. Reversing the same pair is safe. Adding, dropping or replacing a member on an existing vault causes opening to fail. Do not delete the vault to resolve a configuration error. Stop the test and have the lab administrator verify the original approved configuration and investigate. The Agent does not automatically remove an old pin or approve a replacement. Revoking a compromised pin, changing the trusted set on a paired device and native recovery still require a separate controlled procedure. See [the rotation evidence](evidence/windows-agent-integration/README.md#đổi-chứng-chỉ-trong-cặp-đã-cấp-trước) in the checkout.

**Pairing.** Enter the eight characters shown by the parent. Letters are case-insensitive at entry. The alphabet excludes I, O, 0 and 1. The Service must be waiting, and the user must explicitly consent before submitting. Once submitted, the code and consent are cleared. After a rejection, wait for the countdown and use an unexpired, unused code. If the connection is lost, check the pairing status before retrying. [Callback and IPC checks](evidence/windows-agent-integration/README.md#ghép-nối-có-xác-nhận-trên-status-ui) still need native confirmation.

The new product fixture marker OGK-disposable-SCM-lab-v3 is accepted by the existing LocalSystem host only with the private fixture configuration and approved loopback TLS. Unlike the previous v2 network fixture it contains no pre-issued access token, refresh token or device/child identity. The test harness uses a fixed synthetic signing key, not a production secret provisioning method.

The dedicated hosted test `tests/integration/test_scm_product.py` registers a unique demand-start fixture, starts it, pairs via trusted SID/session/PID setup IPC, checks fresh request endpoint, stops, restarts using protected credential state, verifies refresh rotation and removes only its own service/state. Existing SCM runner permission and cleanup restrictions apply. Do not copy the fixture registration onto a real machine or reuse fixture keys.

For the visible UI of an already registered and explicitly authorized Lab service:
`python -m agent.tray.product --service OpenGuardKidsLab-<fixture-id>`

1. Parent logs into Server Dashboard, selects the child and consents to create a one-time eight-character code. Child/operator sees the Status UI, enters code and explicitly consents. Pairing is performed in the Service, not UI. Never put code or credentials in a command line, log or shared file.
2. Once the product runtime is ready, the Status UI shows credential state, verified heartbeat, confirmed policy version when available, and DNS Lab listener readiness; these are separate from effective OS enforcement. Parent publishes a policy; the existing pinned heartbeat/sync obtains it. An unavailable Status UI or notification icon prevents the product sampler from granting visible scope.
3. Open Góc của em from the visible Status UI using a dedicated interactive Standard User account. The CLI checks membership in Administrators, including filtered tokens, and refuses session zero. The child dashboard runs in a separate Python process. A second click focuses the same instance. Close it and verify the Status UI and its notification icon remain visible. Closing or minimizing Status UI or losing notification readiness releases the short observation lease. Normal close removes the icon.
4. Operator stops the explicitly owned service using normal SCM controls, waits for all workers and sockets to exit, verifies no residual OGK-owned service or test state, and performs approved cleanup. No service self-start, forced reboot, process-hiding, host DNS/firewall/registry change, or automatic uninstall of unrelated software.

### If the pairing result is uncertain

If the connection fails or the Agent cannot verify a reply, the Server may already have used the code. Do not submit it again. Check the parent device list and the local Status window together. Ask the Lab administrator to check the trusted Server configuration if verification failed. Do not copy credentials, delete the vault, edit a saved ID or reset an existing installation.

In a fresh isolated trial, if the parent can identify a new unclaimed device with certainty, use the parent confirmation to revoke **only that device**. If there is any ambiguity, stop and reconcile it with the administrator. After resolving the cause, verify the local Service is waiting and unpaired. Create a fresh code and obtain consent again. Check that the new entry matches the active Client, remains the same after a Service restart and receives its own policy. An invalid stored identity needs administrator review. See the [fault-injection results](evidence/device-enrollment/README.md#xác-minh-mã-thiết-bị-trước-khi-lưu).

## Verify the child process on an authorized client

Record the three distinct process IDs and roles for Core, Status UI and Góc của em. Verify the two UIs run as the intended standard account in the same interactive session. Never include pairing codes, tickets or credentials in evidence. Inspect the four dashboard tabs. Test closing, reopening and losing the child process while Status UI remains visible. Verify no automatic relaunch. Close Status UI and verify the dashboard and any in-flight requests have ended. Repeat with loss of authorization and a Service restart. A stale dashboard must close before a new one opens on the new Service. A transient disconnect alone should not reassign the device.

The UI panel fixture in `tests/integration/test_windows_product.py` uses one Tk interpreter so it can inspect widget callbacks. Only the actual CLI above exercises the two UI processes with SCM. See [current evidence and limits](evidence/windows-agent-integration/README.md#tiến-trình-góc-của-em).

## Check an interrupted request in the authorized Lab

Use matching Core and UI versions. Opening the new outbox upgrades its SQLite version from 0 to 1. Return to the VM snapshot for rollback. Do not mix binaries or restore an old database into an active enrollment. The [Windows request test](../tests/integration/test_windows_requests.py) reopens a DPAPI-backed store and a real Named Pipe with a synthetic session and a controlled link interruption.

In Góc của em, try a 15-minute request and a mistaken-block report separately. Use the controlled Lab transport to interrupt a send before delivery, then repeat after the Server commits but before the reply arrives. Close and reopen the Dashboard and restart the authorized Core between attempts. Wait for authentication and time synchronization. An unavailable list must hide the previous details. A pending local request is separate from a Server decision. Refresh must never send it. Only use the retry button for the displayed original. Confirm one request, one parent decision and at most one 900-second grant. A second request must not overwrite an unconfirmed one. Do not capture credentials or request contents in diagnostic logs.

## Check report deletion and session changes

In the authorized two-machine Lab, use a fresh synthetic account and a distinct test application name. Verify a successful device report and the pending count. Use the controlled test transport to delay that report while keeping the separate event synchronization channel available. Delete activity in the parent view and confirm the Agent receipt before releasing the delayed response. Check that the child view does not show the removed application or the previous pending count. Refresh to check the new generation. Opening a report alone must never acknowledge deletion.

Repeat with a failed connection between the state query and the report, and after a Service restart. Test loss of authorization during a report and an audit read. Check the one-use ticket case only on the separate loopback setup. A delayed reply must not grant access or invalidate a replacement session. Inspect the displays directly without recording any passwords, codes, tokens, IPC frames or private identifiers. [Local test evidence](evidence/parent-child-report-ui/README.md#phản-hồi-đến-muộn-sau-khi-xóa-hoặc-mất-quyền) covers Core response handling. Measure the time until existing windows clear separately.

## Check older history after a large change

In the authorized synthetic Windows Lab, run `python -B -m pytest -p no:cacheprovider -q tests/integration/test_audit_pagination.py -ra` with the existing Lab prerequisites and `OGK_WINDOWS_LAB=1`. Confirm that the Windows Named Pipe and Tk case actually ran. It uses a temporary local Server and a pipe owned by the test process. It does not verify the installed Service.

On the paired Client, repeat with the [synthetic policies and procedure](evidence/activity-audit-integration/README.md#xem-lịch-sử-sau-một-mục-quá-lớn). Open **Góc của em → Lịch sử**. A single change that exceeds the device limit must show an explanation and stay there after the 15-second refresh. Select **Cũ hơn** once. Check the two older versions against the parent view, then select **Mới nhất**. Repeat with lost authorization. Older history must remain unavailable until a fresh authorized read. Record only version numbers, sizes, status and timing. The LAN setup does not issue a child web ticket.

## Final installer and client acceptance still required

- Independent administrator, consented dedicated Standard User, disposable Windows 10/11 VM identity and snapshot, signed/package-integrity review, install/uninstall and rollback receipts.
- Native shell/Notification Area on actual client including Explorer restart, standard-user pairing and visible Status UI/Child Dashboard interaction, recovery after reboot/crash, correct credential expiry/revocation, secure production key provisioning and rotation/re-pair procedure.
- Real approved OS app/network controls, safe NT6 exceptions, adapter rollback and full product acceptance. Current AppController is only a cooperative owned-fixture gate; DNS binds loopback Lab listeners; no OS-wide process termination or networking changes. 
- Production build/installer signing and final release are not done. Existing Lab-only ACL, platform-specific dependency and independent review gates remain open.
