# Lab safety — T003 setup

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
