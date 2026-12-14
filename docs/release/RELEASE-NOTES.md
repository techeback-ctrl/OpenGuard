# OpenGuard Kids — candidate release notes (draft, not published)

Proposed release: v1.0.0 (after acceptance). Build identity is the exact Git SHA in SOURCE.txt. Candidate from the final-acceptance feature branch, no main merge, no release tag or release publication. The OGK EXE is unsigned. The candidate includes an application-local CPython runtime derived from the pinned PSF offline installer; this is not a security-current production release.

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
- **Security BLOCKER:** PSF 3.13.17 was the final 3.13 binary installer; 3.13.18 is a newer source-only security release. Candidate is limited to the isolated synthetic Lab, with no public Internet. Provide a reproducibly verified patched Windows runtime (or an approved migration with a fresh dependency lock) before publishing v1.0.0. See https://www.python.org/downloads/release/python-31318/ and https://www.python.org/downloads/release/python-31317/.
- Only after Owner approval and evidence: create a release tag on exact reviewed commit, attach verified files and receipts, publish the approved release. Do not substitute the CI artifact from an older commit.

Artifacts are CI candidates with limited retention; download and independently verify them. This draft is not a release authorization.

## 14 December 2026 — runtime qualification and release review

A separate, pinned third-party CPython 3.13.18 Windows x64 candidate is being qualified; the PSF source-only statement still applies to PSF binaries. See [reviewer handover and release blockers](final-readiness-review.md). The existing integrated Lab artifact still uses 3.13.17. Qualification-only assets are not integrated installers. The v1.0.0 decision remains NO-GO; actual Windows 10/11 C01-C14, independent Privacy/Safety review, patched integrated delivery and real video evidence must be recorded.
