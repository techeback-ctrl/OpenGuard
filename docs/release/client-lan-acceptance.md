# Windows Client and two-machine LAN acceptance — NOT RUN on Windows Client

> **Hồ sơ Lab lịch sử** · [OpenGuard Kids trên Railway](../final/README.md) · Tài liệu dưới đây mô tả bản cũ hoặc quy trình LAN riêng. Đợt nghiệm thu Cloud dùng duy nhất Windows 11 x64 và bảng C01–C14 trong tài liệu liên kết.

This is an execution checklist for the authorized adult Lab operator. It is not a PASS receipt. Scope: Windows 10 and Windows 11 x64 client VMs, separate from hosted Windows Server 2022 SCM tests. One Server/parent machine plus one Client at a time; repeat the Client rows on both operating systems. Use only synthetic profiles, owned test applications/domains and a disposable isolated private network with snapshots, no default Internet route, no real child data, and a normal administrator stop/removal path. Do not bypass the Windows Client guard, NT6, consent, certificate validation or IPC identity. No system-wide CA trust, global DNS/firewall modifications, process termination outside the owned Lab or public deployment.

## Candidate files

- `OpenGuard-Kids-Setup.exe`: unsigned native x64 UI installer bootstrap, asInvoker. It embeds the exact verified UI zipapp and binds the companion `OpenGuard-Python-Runtime.zip` digest. With that companion it prepares the current user's application-local Python automatically (no interpreter picker). It never elevates or registers Core.
- `OpenGuard-Python-Runtime.zip`: portable CPython 3.13.18 x64 Lab runtime from Astral Python Build Standalone 20261211, with standard library, Tcl/Tk, venv and bundled pip wheel. Check RUNTIME-PROVENANCE.json. Production approval remains open. No PATH or registry change when staging.
- `Core-Setup.ps1`: explicit administrator-only integrated staging/registration and lifecycle wrapper. [Integrated setup guide](integrated-setup.md).
- `OpenGuard-Kids-Core-UI-Lab.zip`: verified paired source and offline UI kit, one revision.
- `OpenGuard-Core-Admin-Tools.zip`: companion administrator staging toolkit, same Core bytes and 13 pinned wheels; no credentials or automatic elevation.
- `OpenGuard-Server.zip` and `server_setup.py`: fresh Windows Server-side runtime with offline wheels, not a machine Service or deployed server.
- `SOURCE.txt`, `SHA256SUMS`, `CORE-HANDOVER.md`, `RELEASE-NOTES.md`. Obtain the digest/commit independently before using any executable or extracted source. Unsigned candidate; no signer identity implied.

## Installation sequence

1. Record the exact candidate revision and each SHA-256; compare externally. Record Windows edition/build, x64/Python version, authorized Lab scope and rollback snapshot. Do not record PIN/token/HMAC/password, SID, full DB or real personal data in receipts.
2. On Server/parent machine, create a new private installation folder with `server_setup.py` (see README inside Server archive); verify installed imports, prepare the original independent Server keys and public TLS bundle, initialize DB once, provision synthetic parent interactively. Use the documented explicit LAN IP and authorized peers, including the parent machine if it is also the Server. Start with `--provision-policy-keys`. Confirm HTTPS health without ignoring certificate errors. Use only an authorized isolated browser trust profile, not a globally installed CA.
3. On Client as administrator, follow [Integrated setup](integrated-setup.md) to prepare the protected Program Files Lab parent, independently verify the receipt and candidate, provide approved public CA/leaf and core.json, then run Core-Setup.ps1 Install and Start explicitly. The wrapper stages bundled Python, offline wheels, source and registers SCM last. Do not use Standard User Python or files for Core. Record SCM status and verified setup IPC. Core is demand-start and restricted to the synthetic Lab.
4. Switch to the authorized Standard User. Open Setup.exe with its matching Python archive from a separate user copy of the candidate, install UI using the automatic application-local runtime, enter the exact approved Service name and open Tray. Pair only after visible consent. Verify correct device/child on Dashboard. A running SCM record is not proof of authorization.

## Acceptance matrix

Use PASS only when the expected observable result is captured from the actual installed version. Record separate results for Win10 and Win11, duration, non-secret evidence reference, observed failure and rollback. CI can inform the test but cannot populate these cells.

| ID | Case and required evidence | Win10 | Win11 |
|---|---|---|---|
| C01 | Core staged with exact digest, SCM manual start, UI install/open on Standard User; wrong/untrusted config rejected | NOT RUN | NOT RUN |
| C02 | Two independent IPs; HTTPS/WSS CA/hostname/pin checks; invalid peer and wrong pin denied before credentials | NOT RUN | NOT RUN |
| C03 | Enrollment one-time and consent; device-scoped HMAC delivered, old/missing/revoked scope rejected; DPAPI/ACL protection | NOT RUN | NOT RUN |
| C04 | Quota per device, elapsed active time, idle/lock/sleep/resume, warning 10/5/1 and 60s grace; use approved stopwatch case | NOT RUN | NOT RUN |
| C05 | LOCK/UNLOCK/ADD15 with actual application result and ACK; measure accepted-to-applied less than 5s under online conditions; no duplicate credit, no arbitrary OS enforcement | NOT RUN | NOT RUN |
| C06 | Owned cooperative test app and Safe Lock, safety exemption/NT6 preserved; do not count synthetic journal alone as native block | NOT RUN | NOT RUN |
| C07 | DNS UDP/TCP through the owned Lab endpoint, allow/block .test, SafeSearch fixture, cache, NT6, IPv6 and existing connection boundaries; measure actual authorized traffic | NOT RUN | NOT RUN |
| C08 | Parent/child reports on same synthetic data, app seconds and DNS counts distinct; no URL/title/raw keys; request grant and audit once | NOT RUN | NOT RUN |
| C09 | Disconnect/reconnect authorized LAN, offline pending survives, policy expiry and durable ACK; no lost/duplicated report after restart | NOT RUN | NOT RUN |
| C10 | Normal stop/start, restart, one crash-recovery in disposable fixture, same binding/vault/quota; missing state stops without re-pair | NOT RUN | NOT RUN |
| C11 | Revocation, retention and deletion generation/ACK, old data cannot reappear; separate authorized cleanup of keys/state | NOT RUN | NOT RUN |
| C12 | Normal remove: close UI, revoke correct device, remove owned SCM record, verify stopped/absent, remove UI then verified user runtime, compare DNS/network baseline and NT6; preserve protected Core state for separate deletion | NOT RUN | NOT RUN |
| C13 | Installer failure, partial staging, wrong hash and existing directory; no overwrite or partial service; documented administrator rollback | NOT RUN | NOT RUN |
| C14 | Independent reviewer accepts complete evidence and actual demo video from both installed candidates; Spec Kit task/FR/AC trace and Privacy/Safety gates reviewed | NOT RUN | NOT RUN |

## Evidence and release decision

The Linux namespace probe, when GREEN, uses two actual virtual IP interfaces, TLS pinned to the server IP, WSS and durable **synthetic** command journal, event/report round trip, and actual veth link loss/recovery. It does not run Windows Agent/Tray, DPAPI, native quota, DNS proxy, a physical LAN or Windows installer. The Windows packaging job verifies native EXE, stages and probes the relocated Python runtime, exercises refusal controls and installed Server HTTPS smoke on Windows Server 2022. The Core wrapper must reject this hosted OS. No Client GUI install or actual integrated SCM start/uninstall is counted. These results must be recorded separately.

Keep a redacted log for each case and a reviewer decision. Never upload certificate private keys, raw credentials, DBs, traces containing secrets or real activity. No official task/AC closure, release tag, or deployment until evidence and outstanding review gates are complete.
