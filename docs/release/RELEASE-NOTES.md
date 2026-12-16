# OpenGuard Kids — candidate release notes (draft, not published)

> **Phạm vi nghiệm thu 16/12/2026** · [OpenGuard Kids trên Railway](../final/README.md) · Một máy Windows 11 x64 của trẻ, phụ huynh dùng trình duyệt qua mạng khác, Server trên Railway. Local/LAN phục vụ hồi quy. Chưa triển khai Cloud và chưa đạt C01–C14. Các mốc ngày 14–15/12 bên dưới là lịch sử. Bản 507afd3 đã tích hợp runtime 3.13.18.

Proposed release: v1.0.0 (after acceptance). Build identity is the exact Git SHA in SOURCE.txt. Candidate from the final-acceptance feature branch, no main merge, no release tag or release publication. The OGK EXE is unsigned. The candidate source now targets application-local CPython 3.13.18 from the pinned, attested Astral archive; verify actual CI delivery at the exact revision. This is not a security-current production release.

## Included

- Windows x64 Standard User UI Setup.exe, same verified UI payload as the paired Core/UI archive, automatically prepares the matching bundled Python without a manual interpreter selection.
- Core-Setup.ps1 integrated administrator setup/lifecycle, protected dedicated Python, offline dependencies and existing consent-bound SCM host, per-device HMAC provisioning, DPAPI-backed vault. No automatic elevation, service startup or pairing.
- Offline Server package and installer script, explicit private LAN and pinned HTTPS/WSS.
- SHA-256 receipts, source revision and handover/acceptance documentation.

## Gates before a release

- Actual package build and smoke checks, Linux and Windows regression, all applicable SCM evidence.
- One authorized Windows 11 x64 Client with Railway Cloud and a parent browser on a separate network, actual quota/DNS/command/recovery/uninstall evidence.
- Key lifecycle and cleanup, dependency provenance/independent review, Privacy/Safety/architecture gates, official FR/AC and task traceability, final report and demo from actual installed build.
- Verify the two-stage integrated Core/UI installation on the Windows 11 x64 Client, including rollback and removal. The roles must remain distinct. No single-click elevated UI installer. Confirm Authenticode signing and CPython redistribution notice/license review.
- **Security gate:** require verified patched 3.13.18 integrated artifact, redistribution/dependency review and independent approval. PSF 3.13.18 remains a source-only release; the Windows candidate uses Astral's distinct distribution. No fallback to 3.13.17.
- Only after Owner approval and evidence: create a release tag on exact reviewed commit, attach verified files and receipts, publish the approved release. Do not substitute the CI artifact from an older commit.

Artifacts are CI candidates with limited retention; download and independently verify them. This draft is not a release authorization.

## 14 December 2026 — runtime qualification and release review

A separate, pinned third-party CPython 3.13.18 Windows x64 candidate is being qualified; the PSF source-only statement still applies to PSF binaries. See [reviewer handover and release blockers](final-readiness-review.md). The existing integrated Lab artifact still uses 3.13.17. Qualification-only assets are not integrated installers. The v1.0.0 decision remains NO-GO; actual Windows 11 Cloud C01-C14, independent Privacy/Safety review, patched integrated delivery and real video evidence must be recorded.

## 15 December 2026 — patched integration candidate

The release-candidate workflow now requires exact upstream archive provenance, retained publisher attestation and license notices, exact 3.13.18 native runtime after relocation, offline Core admin kit compatibility and Server install smoke before final patched artifact upload. No CI PASS or Client acceptance is asserted by this source change. Existing 3.13.17 artifacts are historical Lab evidence only. The independent review, signing decision and real Windows 11 Client / Railway Cloud remain release blockers.

## 15 December 2026 — DNS socket reliability follow-up

The patched delivery at fc26f3ae was successfully packaged (GitHub Actions run 49427826622, artifact 16825799217); Windows native recovery run 49427826560 failed before Activity Report ingestion, at UDP bind on a TCP-selected ephemeral port (WinError 10013). The exact competing reservation/owner was not identified. Winsock can return 10013 for an exclusive or unavailable candidate port as well as permission denial. The updated allocator retries only the second bind of a disposable ephemeral loopback pair, at most four candidates, on explicit Winsock 10013/10048 or EADDRINUSE. It never changes privileges, firewall, interface configuration, exclusive ownership, a fixed port or the existing caller's error. All partial handles close; persistent denial is propagated and no incomplete pair is published.

Windows CI requires a baseline RED for both IPv4 and IPv6 10013 controls, GREEN DNS lifecycle and denial/rollback tests, and five independent executed passes per original WSS restart and Activity Report case (10 total, no test retry/skip). These are pending checks for this source revision. Verify exact commit's regression, package and checksum receipts before claiming closure. Real Client/LAN acceptance and independent review remain OPEN; no release authorization.

## 15 December 2026 — Activity pipeline and quota timing reliability

At 3b0c2644 DNS RED/GREEN and all ten targeted runtime repetitions passed, but an additional Activity Report repetition timed out and a stopwatch run measured 17 seconds during 20.016 elapsed seconds (3.016 upper error, limit 2). Sampler and quota IPC gaps reached 1.697 and 1.639 seconds respectively. These observations identify timing correlation, not the unique cause of every historical failure. The new candidate isolates native observations from database waits, reselects the live generation-scoped sample after obtaining the quota writer transaction, and avoids charging unobserved gaps. Activity capture and insertion share the outbox anchor lock; event, deletion and report DB operations leave the shared ASGI loop. Synthetic tests log bounded type/status/count-only diagnostics. Existing authenticated time, durable commit, retention, deletion generation, consent and 900 ms observation lease remain required.

CI must reproduce specifically diagnosed RED controls, run GREEN source/ingest/report/quota regressions, five WSS restarts and at least ten independent Activity Report and ten stopwatch passes with no skips or replacement retries. The original 2-second stopwatch upper bound and all additional regression gates remain unchanged. No PASS is claimed until exact-revision logs and artifacts are verified. Hosted Lab evidence does not close physical Client acceptance or independent production review.

## 15 December 2026 — DNS activity attribution closure candidate

At 619df0a9, runtime RED/GREEN passed (six expected RED, 99 GREEN), WSS restart 5/5, stopwatch 10/10 (maximum upper error 0.012 s), and Activity Report 9/10. The failing run's diagnostic trace recorded locked and blocked_app only, successful ingestion (HTTP 200, two events), empty Outbox and online report counts 0/0/1. This localizes the loss before DNS event emission. Source review identifies a reproducible mismatch: DNS filtering reads a fresh signed policy/command view, while the old attribution callback calls activity_policy(), which can reject the prior sampler reservation at the next-second boundary even with a fresh native sample. This mechanism is not asserted to be the sole cause of the historical failure until actual RED/GREEN and runtime evidence are inspected.

The owned DNS path now binds the original transient native generation, trust epoch, authenticated clock anchor, live service and deletion generation. Attribution re-reads the exact current DNS decision from signed policy and durable command state without granting quota or extending the prior reservation. It requires a fresh collection-enabled native view (unchanged 900 ms lease), the current policy revision and identical DNS snapshot. No event on absent or changed scope, stopped service, public listener, unapproved domain, unsupported query, stale observation or deletion-generation change. The durable writer rechecks the live source after acquiring the transaction and before commit. No new activity fields, subject collection, credentials, history, retention or endpoint. Diagnostics are synthetic booleans/types/status/counts only. DNS filtering behavior, cache invalidation and NT6 are unchanged; missing attribution does not alter DNS enforcement.

Exact-revision CI must demonstrate both baseline second-boundary RED controls, GREEN scope/minimization/deletion and DNS regressions, preserve five WSS restarts, ten independent Activity Report passes and ten independent stopwatch passes (2-second upper bound) plus existing regressions. Release packaging must retain pinned, attested Python 3.13.18 and offline checks. These are pending requirements, not PASS claims. Real Windows Client and independent Privacy/Safety review remain OPEN.

## 15 December 2026 — Windows ephemeral pair allocation hardening

At e236b4c3 all 25 targeted runtime repetitions passed (5 WSS restart, 10 Activity Report, 10 stopwatch; maximum stopwatch upper error 0.019 s). The subsequent original integrated test failed before Agent startup at the fixture resolver's UDP bind (run 49459396002, job 152252453853). The actual historical port reservation/owner is not known. Windows has separately configurable TCP and UDP dynamic pools for each IP family (Microsoft Learn: https://learn.microsoft.com/windows/win32/api/winsock/nf-winsock-bind). Repeating only TCP-selected candidates can repeatedly select UDP-unavailable ports.

The allocator keeps the existing maximum four TCP-selected candidates, then permits at most four UDP-selected candidates on explicit Winsock 10013/10048 exhaustion. Each direction reserves distinct OS-selected first sockets (bound, not activated), immediately closes failed second sockets, and releases every rejected first socket before changing direction or activating the successful pair. Only both successfully bound handles may be activated and published; failures of the first bind, unrelated errors, fixed-port denial, activation failure and caller failure propagate without substitution. Both families remain exclusive and loopback-only, and the explicit fixed-port Lab behavior is unchanged. No network settings or privileges are changed. The bounded fallback does not guarantee availability if both pools are exhausted or permission is genuinely denied.

The hosted recovery gate logs read-only aggregate dynamic pool and parsed exclusion counts, not raw ports, identities or network configuration. It verifies four diagnosed RED controls against e236b4c3, eight GREEN allocation/lifecycle cases, and a receipt for 100 real lifecycle cycles (50 IPv4, 50 IPv6, 100 UDP and 100 TCP exchanges, 200 selected socket handles closed and workers joined). Preserve all earlier DNS, privacy, quota and activity controls, 25 independent runtime repetitions and the additional integrated regression; no skipped or substituted acceptance attempts. Build the pinned Python 3.13.18 candidate with existing offline installation and checksum gates. All new exact-revision acceptance and artifact checks remain pending until CI is inspected; physical Client/LAN acceptance, independent review and release authorization remain OPEN.
