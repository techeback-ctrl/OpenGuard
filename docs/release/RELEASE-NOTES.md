# OpenGuard Kids — candidate release notes (draft, not published)

Proposed release: v1.0.0 (after acceptance). Build identity is the exact Git SHA in SOURCE.txt. Candidate from the final-acceptance feature branch, no main merge, no release tag or release publication. No Authenticode signature or bundled CPython yet.

## Included

- Windows x64 Standard User UI Setup.exe, same verified UI payload as the paired Core/UI archive.
- Separate Core administrator staging toolkit, existing consent-bound SCM installer/host and per-device HMAC provisioning, DPAPI-backed vault.
- Offline Server package and installer script, explicit private LAN and pinned HTTPS/WSS.
- SHA-256 receipts, source revision and handover/acceptance documentation.

## Gates before a release

- Actual package build and smoke checks, Linux and Windows regression, all applicable SCM evidence.
- Windows 10 and 11 Client installation with two-machine authorized LAN, actual quota/DNS/command/recovery/uninstall evidence.
- Key lifecycle and cleanup, dependency provenance/independent review, Privacy/Safety/architecture gates, official FR/AC and task traceability, final report and demo from actual installed build.
- Decide signed installer / CPython redistribution and complete end-to-end Core+UI installer. Current EXE only installs UI with a separately supplied interpreter; administrator Core staging is still distinct.
- Only after Owner approval and evidence: create a release tag on exact reviewed commit, attach verified files and receipts, publish the approved release. Do not substitute the CI artifact from an older commit.

Artifacts are CI candidates with limited retention; download and independently verify them. This draft is not a release authorization.
