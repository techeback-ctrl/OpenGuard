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
