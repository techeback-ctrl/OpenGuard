# Lab safety — T003 setup

## Đối chiếu DNS trong phiên cài và gỡ

Chỉ dùng trong VM Windows Client được phép, theo [điều kiện, bộ cài và lệnh kiểm tra](windows-agent-handover.md#verify-recovery-in-a-disposable-client-vm). Giữ bản chụp VM và đường phục hồi độc lập. Không bật cờ dành cho runner trên Client. Sau khi xác minh gói, [bài thử](../tests/lab/test_runtime.py) đọc danh sách DNS bằng Windows PowerShell hệ thống, không nâng quyền. Không chỉnh DNS để làm cho bài thử đạt. Để xem các mốc trên máy thử, thêm `-s --tb=short` vào lệnh pytest trong hướng dẫn. Chỉ chép các dòng DNS đã kiểm tra vào biên bản.

| Mốc | Thao tác ngay trước khi đối chiếu |
|---|---|
| baseline | Đã xác minh nền tảng, tài khoản, gói và thư mục trống. Nếu không lấy được mốc, chưa thử cài. |
| interruption | Đã mô phỏng hết chỗ và kiểm tra hoàn tác. |
| installed, checked | Lần lượt sau khi cài và sau khi kiểm tra môi trường. |
| read-only, shared | Sau khi thử gỡ với biên nhận chỉ đọc và với tệp đang bị giữ. |
| exit | Sau khi thoát khỏi phần thử, kể cả khi có lỗi. Đối chiếu riêng việc gỡ và thư mục còn lại. |

`MATCH` chỉ áp dụng tại mốc ghi trên dòng. `CHANGED` cho biết IPv4, IPv6 hoặc cả hai đã khác mốc đầu. `BLOCKED` báo không thể xác minh. Ghi **mọi** sai lệch dù mốc cuối khớp, dừng ca thử và để quản trị viên xác minh nguyên nhân trước khi tiếp tục. Không ghi hoặc gửi địa chỉ. Không suy ra DNS do OGK đổi. Không chép cấu hình cũ đè lên thay đổi của quản trị viên. Hai phiên trước và sau khởi động lại có mốc riêng. Xem [kết quả và giới hạn](evidence/network-safety-closure/README.md#đối-chiếu-dns-trong-phiên-cài-và-gỡ).

**Default today: non-enforcing, synthetic, local-only.** No active Windows restrictions, real child accounts/data, external DNS, emergency calls, service activation, CI or deployment is authorized by this document. Follow Constitution II/III/IV/V and PRIVACY.md. Keep T002 dependency/Windows client runbook and risk decisions open.

## Practical lab boundaries

- Logic/unit tests: temporary files/DB, fake clock, fake OS/transport adapters when implemented, loopback or in-process simulation. No host DNS/firewall/registry/service/process changes. No network requests to real domains. Use reserved .test names and simulated emergency endpoint.
- Windows native tests: only explicit Owner-authorized Windows 10/11 x64 client VM, adult role-play with dedicated Standard User and separate Administrator, isolated network and synthetic data; verify consent, VM identity/OS, baseline state and rollback access before any privileged changes. Windows Server runner is not a substitute.
- Before a future authorized native enforcement run: use a disposable VM snapshot, record only OGK-owned changes, verify independent admin recovery, NT6/safety paths, Status UI visibility and ability to stop/uninstall normally. If recovery or emergency access cannot be guaranteed, do not start restriction; stop on unexpected scope, privacy, safety, visibility or network failure. Never disable the network adapter or call a real emergency service.
- After an authorized run: stop OGK, remove only OGK-created rules/configuration, verify baseline network and access restored, purge temporary synthetic data and record outcome. If restoration fails, isolate and revert the disposable VM; do not resume tests until investigated.
- T006 will supply concrete lab TLS/cert and rollback procedure; this setup guide does not claim that a native rollback or isolation control has been tested. For dependency-only Windows checks use the current [T002 runbook](evidence/t002-readiness-consolidation/WINDOWS-CLIENT-RUNBOOK.md).

## One evidence convention

Use the existing [evidence ledger](evidence/README.md): one concise receipt per meaningful increment, exact task/FR/AC when applicable, source SHA/blob and fixture version, timestamp, platform, command, expected/actual, result and sanitized log; reviewer/Owner decision only when real and required. RED/GREEN and regression are distinct from native/product acceptance. Do not add a second checklist or duplicate the same evidence for every gate. Preserve all mandatory gates. No PASS for skipped, blocked or unrun tests.

For T003, no native or enforcement run is needed to prepare synthetic fixtures. Other tasks may progress only within the Owner-authorized scope and applicable dependencies. Treat tooling/admin blockers as scoped; keep unresolved release-critical conditions visible without re-reviewing accepted designs.


## T006 disposable TLS lab recovery

Run the foundation regression on the authorized isolated Linux runner. Generate
a fresh one-day CA and localhost leaf in a private temporary directory; never
install the CA globally or commit keys. Verify CA, hostname and SHA-256 leaf
pin before application bytes. On failure close sockets, stop the test worker,
remove the temporary directory and generate fresh credentials before retrying.
No production certificate or host network settings are changed.

For a future authorized Windows client VM, use an independent administrator
session and snapshot before activation. Stop the OGK service through normal
SCM controls, uninstall through the supported installer, remove only recorded
OGK-owned settings, and verify baseline DNS, connectivity and access. If
verification fails, revert the disposable VM snapshot. These native steps
are a runbook, not executed acceptance; no service is activated by this lab.


## Opt-in Windows Client native network actuator — T030/T045/T050/T086

Candidate source only; the default installer and hosted Runner do not activate this adapter. No Windows Client PASS is implied by a syntax check or mocked transaction. The fixed test network uses documentation IP ranges, not real Internet destinations. Do not use it on a daily-use computer or a real child account.

Before the operator runs [the native Client test](../tests/lab/test_client_network_native.py), verify all of the following locally:

- Disposable Windows 10/11 x64 VM, independent admin console, verified snapshot, adult role-play and authorization. No external network/default gateway; only one active dedicated NIC named OGK-Lab, with recorded InterfaceGuid, static 192.0.2.10/24 and 2001:db8::10/64, static DNS 192.0.2.53 and 2001:db8::53. Do not reconfigure an existing production adapter to satisfy this fixture.
- Local Standard User OGK-LabChild, a separate Administrator, fixed test executable at C:\OGK-Lab\client.exe, independently checked SHA-256, administrator-controlled directory (Standard User read/execute only, no writes, no reparse points). Synthetic school/emergency/Core peers must be distinct from blocked test endpoints. Verify safety/management paths and independent recovery before activation.
- Set the local fixture variables OGK_CLIENT_NETWORK_LAB=1, OGK_CLIENT_NETWORK_CONFIRM=ISOLATED-CLIENT-SNAPSHOT-AND-CONSOLE-RECOVERY, OGK_CLIENT_ADAPTER_GUID, OGK_CLIENT_RUN_GUID (fresh UUID, distinct from adapter), OGK_CLIENT_CHILD_SID, OGK_CLIENT_PROGRAM_SHA256. Keep the scope locally, do not publish SID or raw cmdlet output. Run only as the independent local admin from the matching trusted source checkout; do not relax the PowerShell execution policy. The existing pinned test dependencies are required.
- Run the exact test `python -m pytest -q -s --tb=short --no-showlocals tests/lab/test_client_network_native.py::test_client_native_cmdlet_apply_and_restore`. It exercises actual DNS/Firewall cmdlets and read-back, with synthetic quota states. Port 53 must be unoccupied on both loopback addresses; do not stop another service to obtain it. The test never runs on hosted CI, and does not itself establish effective peer traffic or WSS acceptance.

The opt-in composition is [client_network_session](../tools/windows_client_network.py). It owns both fixed-port DNS listeners, requires trusted live local callbacks for the authenticated quota snapshot and authorization, and restores its lease before normal listener shutdown. The rule scope is the one fixed test executable, local child SID, dedicated NIC and disjoint ordinary/alternate-resolver synthetic destinations. No global block/allow override, default firewall policy change, DHCP reset, browser-wide policy or TLS inspection is added. Native cmdlets do not offer an atomic compare-and-swap here; concurrent admin edits are unsupported. Changes are compared and verified; foreign drift stops acceptance.

Before each mutation, the bridge records an attempted operation under a protected local C:\OGK-Lab\Recovery receipt. After exact baseline read-back the corresponding marker is retired. On interruption, retain the receipt, do not start a new run, and use the same authorized Administrator and recorded adapter/run/child/program scope with `tools.windows_client_network.recover(plan, child_sid, program_hash, CONFIRMATION)`. This restores only marked operations whose native state still matches, and reports incomplete restoration if foreign state/identity is detected. If recovery fails, use the independent VM console/snapshot. Never delete all firewall rules, overwrite unrelated DNS or use a new run ID to adopt an existing lease.

Remaining acceptance: actual Client test above on both OS versions, Standard User/noncooperative peer TCP/UDP tests for ordinary/direct IP/DoH/DoT and IPv6, NT6 and Core WSS connectivity throughout, authenticated LOCK/ADD15/UNLOCK timing via a locally bound runtime, visibility/session loss and crash/reboot recovery, unrelated app/account negative controls, static and DHCP restoration in any future expanded scope. The current actuator supports only the static synthetic fixture; it is not an OS-wide Internet/app restriction and does not add a general process-killing mechanism.
