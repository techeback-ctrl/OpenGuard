# OpenGuard Kids — candidate release notes (draft, not published)

Proposed release: v1.0.0 (after acceptance). Build identity is the exact Git SHA in SOURCE.txt. Candidate from the final-acceptance feature branch, no main merge, no release tag or release publication. The OGK EXE is unsigned. The candidate source now targets application-local CPython 3.13.18 from the pinned, attested Astral archive; verify actual CI delivery at the exact revision. This is not a security-current production release.

## Included

- Windows x64 Standard User UI Setup.exe, same verified UI payload as the paired Core/UI archive, automatically prepares the matching bundled Python without a manual interpreter selection.
- Core-Setup.ps1 integrated administrator setup/lifecycle, protected dedicated Python, offline dependencies and existing consent-bound SCM host, per-device HMAC provisioning, DPAPI-backed vault. No automatic elevation, service startup or pairing.
- Offline Server package and installer script, explicit private LAN and pinned HTTPS/WSS.
- SHA-256 receipts, source revision and handover/acceptance documentation.

## Gates before a release

- Actual package build and smoke checks, Linux and Windows regression, all applicable SCM evidence.
- Windows 10 and 11 Client installation with two-machine authorized LAN, actual quota/DNS/command/recovery/uninstall evidence.
- Key lifecycle and cleanup, dependency provenance/independent review, Privacy/Safety/architecture gates, official FR/AC and task traceability, final report and demo from actual installed build.
- Verify the two-stage integrated Core/UI installation on both real Client OS versions, including rollback and removal. The roles must remain distinct. No single-click elevated UI installer. Confirm Authenticode signing and CPython redistribution notice/license review.
- **Security gate:** require verified patched 3.13.18 integrated artifact, redistribution/dependency review and independent approval. PSF 3.13.18 remains a source-only release; the Windows candidate uses Astral's distinct distribution. No fallback to 3.13.17.
- Only after Owner approval and evidence: create a release tag on exact reviewed commit, attach verified files and receipts, publish the approved release. Do not substitute the CI artifact from an older commit.

Artifacts are CI candidates with limited retention; download and independently verify them. This draft is not a release authorization.

## 14 December 2026 — runtime qualification and release review

A separate, pinned third-party CPython 3.13.18 Windows x64 candidate is being qualified; the PSF source-only statement still applies to PSF binaries. See [reviewer handover and release blockers](final-readiness-review.md). The existing integrated Lab artifact still uses 3.13.17. Qualification-only assets are not integrated installers. The v1.0.0 decision remains NO-GO; actual Windows 10/11 C01-C14, independent Privacy/Safety review, patched integrated delivery and real video evidence must be recorded.

## 15 December 2026 — patched integration candidate

The release-candidate workflow now requires exact upstream archive provenance, retained publisher attestation and license notices, exact 3.13.18 native runtime after relocation, offline Core admin kit compatibility and Server install smoke before final patched artifact upload. No CI PASS or Client acceptance is asserted by this source change. Existing 3.13.17 artifacts are historical Lab evidence only. The independent review, signing decision and real Windows 10/11 Client / two-machine LAN remain release blockers.

## 15 December 2026 — DNS socket reliability follow-up

The patched delivery at fc26f3ae was successfully packaged (GitHub Actions run 49427826622, artifact 16825799217); Windows native recovery run 49427826560 failed before Activity Report ingestion, at UDP bind on a TCP-selected ephemeral port (WinError 10013). The exact competing reservation/owner was not identified. Winsock can return 10013 for an exclusive or unavailable candidate port as well as permission denial. The updated allocator retries only the second bind of a disposable ephemeral loopback pair, at most four candidates, on explicit Winsock 10013/10048 or EADDRINUSE. It never changes privileges, firewall, interface configuration, exclusive ownership, a fixed port or the existing caller's error. All partial handles close; persistent denial is propagated and no incomplete pair is published.

Windows CI requires a baseline RED for both IPv4 and IPv6 10013 controls, GREEN DNS lifecycle and denial/rollback tests, and five independent executed passes per original WSS restart and Activity Report case (10 total, no test retry/skip). These are pending checks for this source revision. Verify exact commit's regression, package and checksum receipts before claiming closure. Real Client/LAN acceptance and independent review remain OPEN; no release authorization.

## 15 December 2026 — Activity pipeline and quota timing reliability

At 3b0c2644 DNS RED/GREEN and all ten targeted runtime repetitions passed, but an additional Activity Report repetition timed out and a stopwatch run measured 17 seconds during 20.016 elapsed seconds (3.016 upper error, limit 2). Sampler and quota IPC gaps reached 1.697 and 1.639 seconds respectively. These observations identify timing correlation, not the unique cause of every historical failure. The new candidate isolates native observations from database waits, reselects the live generation-scoped sample after obtaining the quota writer transaction, and avoids charging unobserved gaps. Activity capture and insertion share the outbox anchor lock; event, deletion and report DB operations leave the shared ASGI loop. Synthetic tests log bounded type/status/count-only diagnostics. Existing authenticated time, durable commit, retention, deletion generation, consent and 900 ms observation lease remain required.

CI must reproduce specifically diagnosed RED controls, run GREEN source/ingest/report/quota regressions, five WSS restarts and at least ten independent Activity Report and ten stopwatch passes with no skips or replacement retries. The original 2-second stopwatch upper bound and all additional regression gates remain unchanged. No PASS is claimed until exact-revision logs and artifacts are verified. Hosted Lab evidence does not close physical Client acceptance or independent production review.
