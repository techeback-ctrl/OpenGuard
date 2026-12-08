# Supplemental Pre-Development Readiness — independent extended regression, 2026-12-08

Source branch `001-openguard-kids-mvp`, pre-run receipt commit `8c5ded7aeb4fbe5c3b63bc72e9a77adc8c312c75`. Existing 101-assertion receipt remains historical and is corroborated by this independent extended local rerun. **Targeted BA browser PASS; V2 local bytes verified; P1 BLOCKED; P2 NOT STARTED.** No change to Constitution v0.1.34, FR/AC/task IDs, product gate status or approved scope.

## Browser actual execution

- Exact HTML Git blob `65ea38ffba426f56621375f8b501a20a39d74c35`, 160642 bytes, SHA-256 `e77a25d9ff48e14f65901f81289771d9dd18103f480f51c9d12fb373b31d5a72`. No modification of HTML.
- Chromium 144.0.7559.96 / Playwright 1.57.0. Local command: `python verify_readiness.py` from directory containing the byte-verified HTML.
- First attempts exposed test-probe errors (word boundary in adjacent sidebar text; pending fixture action button mistaken for report data). Locator corrected to data-case index; pending assertion reads report card, not simulated action controls. No change to product/simulator logic.
- Final actual output: `{"result":"PASS","browser":"144.0.7559.96","source_blob":"65ea38ffba426f56621375f8b501a20a39d74c35","errors":[],"blocked_requests":[]}`, `ASSERTIONS 123 SCREENSHOTS 13`. No failed assertion in final run.
- All 21 UC opened. UC13/UC14 tested at 1280, 390 and 320 px; initial 80, local pending 5, failed upload, lost ACK (Server 85/Child cache 80), successful retry 85 once, Laptop 65 and week 110, normal ACK; audit 60→90, same actor/time/IP, no Child write control, denied write and cross-scope fixture unchanged, no document horizontal overflow in the tested paths.
- Additional tests: UC12 stale revision and HMAC reject, save audit and Parent/Child record parity; UC11 expiry, lost ACK and idempotent retry; UC15 server deletion plus one/two ACKs and old batch rejection; UC08 blocked/allowed lab fixture, undo/reset, search; 21 guide cards and 37 catalog frames.
- Scope: targeted actual browser regression, not all 243 choices, accessibility conformance, independent product security review, Windows termination, real network or 44 product ACs. Simulated UC08 is not proof of actual process termination.

## Local evidence archive (delivered separately to Owner)

`OpenGuard_Pre_Development_Readiness_Evidence.zip`, 3535873 bytes, SHA-256 `449e3f57e5554ebede2ff84576693222400cf8c28c121512a1710eaa60d1b5ea`. ZIP integrity verified; 22 entries containing original HTML, extended runner, JSON receipts, logs, 13 screenshots and V2 manifest. Extended runner SHA-256 `8e513ef58d29779cd1e806fe825d1e874f81e7c05d01e05ec7b06fcef4953ebc`; final receipt SHA-256 `6dc0d0e7b5e5adc5d3de5b235ac7bf36e70858b2e92a58bda035aae9bb7240c2`. Archive/screenshot binaries are local deliverables, not claimed present in Git.

## V2 repeated verification

All four local file SHA-256s and lengths match the preceding README manifest. ffprobe: H.264, 264 seconds, 1600×900, 20 FPS, 5280 frames. DOCX ZIP CRC integrity verified; SRT 40 contiguous cues, 00:00:00,000 to 00:04:24,000. No regeneration. Fresh connector checks of the four exact V2 filenames under both NFC and NFD forms of reports/báo cáo v2 at pre-run commit returned HTTP 404. Other filenames/local folder contents are not proven absent; binary upload remains unverified.

## P1 repeated attempt — BLOCKED

Official upstream `github/spec-kit@v1.4.8` pyproject blob `cd51e7afce346b71d7382e8753a9a4a6eaf929bf` confirms `specify-cli` 1.4.8, Python >=3.11. Local Python 3.13.5, Git 2.47.3, uv 0.10.0; specify/codex/pwsh absent. An isolated uv cache/tool/bin directory under /tmp was selected.
- `git ls-remote https://github.com/github/spec-kit.git refs/tags/v1.4.8`: exit 128, "Could not resolve host: github.com".
- `uv tool install --from git+https://github.com/github/spec-kit.git@v1.4.8 specify-cli`: timed out (exit 124) after bounded 9-second network attempt.
- Same pinned command with `UV_OFFLINE=1`: exit 2; remote fetch not allowed offline, no cached source.
No fabricated CLI installation, init, Codex integration or official analyze/converge. T001/QA06 OPEN. Network-capable authorized environment required. Do not substitute mock scripts, use API keys or overwrite approved documents.

## P2 decision

Not unconditionally ready to implement: P1 remains blocked, product safety/native prerequisites and all relevant R/S/QA/A blockers remain open; G1 conditional/blocked, G2/G3 NOT RUN. Per AGENTS.md the Owner may explicitly authorize independent non-enforcing T002/T003 while P1 is blocked, with T004 dependent on contract/dependency review. T005/T006 and native activation require applicable reviewed contracts and authorized lab/safety gates. No code implementation, task checkbox update, CI/deploy/release or main modification in this readiness rerun.
