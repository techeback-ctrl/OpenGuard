# Final acceptance execution — baseline 4fd422e

Parent: 4fd422edb7f24504d5da8adfb9a9c6530a8753cb, tree 67b6002a085156ee14d85f1507037ce3b8142410. Integration branch: `feature/ogk-final-acceptance-4fd422e`. The source branches and main are not changed. Local Git remote check returned "Could not resolve host: github.com"; direct source archive retrieval was unavailable. GitHub connector verified the complete tree; first CI push includes a read-only baseline-checkout job that verifies the exact commit and tree, exports a Git bundle, and checks a fresh clone of that bundle. Until the job succeeds, neither local clone nor bundle verification is claimed.

## Checklist (do not infer acceptance from implementation)

| Sequence | Existing scope | Evidence required | Current status |
|---|---|---|---|
| 1 | Source checkout | exact Git HEAD/tree and clean checkout | local blocked; hosted checkout requested |
| 2 | T086 regression | current Linux full, Windows native focused and loopback, new handover suites, SCM | workflow enablement implemented; run pending |
| 3 | T009/T020, T010/T021, T014/T025, T016/T027 | trusted LAN Service host, distinct device-key provisioning, consent, visible Standard User IPC and lifecycle | PARTIAL; simulated host only |
| 4 | T086 remote management | two isolated authorized machines, live TLS/pin, heartbeat, signed policy and ACK | NOT RUN physical LAN |
| 5 | T086 Windows 10 and 11 x64 client | four journeys; NT6, app/network scope, reboot, offline and measured restoration | NOT RUN |
| 6 | T009/T020, T086 | separate trusted Core and UI install/uninstall, rollback and provenance; no persistent system changes outside authorization | UI r33 simulated; Core installer OPEN |
| 7 | T002, T076/T083 | dependency residual disposition, keys, privacy/safety and independent review | OPEN |
| 8 | T001, T087 | evidence-backed task and FR/AC reconciliation, Analyze and convergence | 2/90 checked; 6 PARTIAL, 38 NOT RUN |
| 9 | T085/T087 | final Word/report, actual client demo, installer digest and handover | working report and Core Lab video; client evidence OPEN |

Historical recorded evidence: r33 macOS 1782 passed, 34 skipped (32 Windows and two isolated Linux); source commit f89e2ac; 349 passed/1 skipped on simulated installed tree; 32 focused simulated SCM cases; 21 related tests after video. Latest exact 4fd422e contains documentation only over f89e2ac. No GitHub workflow existed for the Codex branch. Do not aggregate overlapping test results.

## CI scope

- Existing Linux workflow: same locked dependencies and network namespace, full collection, increased **job budget** 15 to 30 minutes for expanded test count. No product/test timeout, acceptance threshold, privacy or safety condition changed.
- Existing native Windows workflow: same hosted Server 2022 x64 and locked dependencies; separate matrix jobs for all original focused checks and repetitions, original full loopback selection, additional handover contract/unit/LAN/storage/installer tests. No live Client fixture bypass. Browser tests with isolated subprocesses remain in Linux network namespace. Actual client-only setup test remains gated on Windows ProductType 1, explicit authorization and verified external installer. New SCM adapter tests simulate SCM/tokens/ACL; not native LAN proof.
- Existing SCM workflow: retain explicit disposable loopback fixtures, record ProductType and source SHA, install existing pinned authentication candidate. No real host networking modifications beyond existing authorized synthetic fixtures.
- Git bundle: exact public repository ancestor and history only, no workspace secrets or runtime DB; read-only checkout, checksum and verified clone on runner. Artifact expiry seven days. Original branch and main remain untouched.
- No real-child data, production deployment, release, actual host enforcement or unapproved client setup. GitHub-hosted Windows Server is not Windows 10/11 Client. Preserve all original task IDs, AC statuses and independent approval gates.

## Follow-up

Link exact run IDs, job results and any failing tests after they exist. Fix genuine regression without loosening product constraints; do not claim ALL PASS or independent approval before evidence. The remaining native Client lab requires an explicitly authorized isolated VM with snapshot and appropriate administrative/Standard User access. This is an execution checklist, not a new normative task list.

## Verified local checkout — 2026-12-13

The [baseline-checkout job](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49095445110/job/151021279980) passed. [Artifact 16668117347](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49095445110/artifacts/16668117347), 3,840,768 bytes; ZIP SHA-256 `150528219e22763d7fe65077341c6bf3fa9649c5ae35ac1355eee291a8183d13`. Git bundle verified complete history on Runner and clone. Artifact downloaded to local Linux container, SHA256SUMS passed, clone at /mnt/data/OpenGuard-local. `git rev-parse HEAD HEAD^{tree}` matched exact requested 4fd422edb7f24504d5da8adfb9a9c6530a8753cb and 67b6002a085156ee14d85f1507037ce3b8142410, clean tree. No access to Owner's physical Mac.

Local structural regression at original 4fd422e: CPython 3.13.5 Linux, installed pytest 9.0.2, `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no tests/contract/test_delivery_trace.py tests/contract/test_spec_kit_checkout.py tests/contract/test_core_schema.py tests/contract/test_aux_schema.py tests/contract/test_schema.py` — **47 passed in 6.98s**, exit 0. This is structural evidence only: installed environment lacks dnslib, differs from locked pytest/runtime versions, and cannot unshare network namespace. Add a short-lived Linux CPython 3.13 offline wheelhouse artifact validated against the existing five locks and clean offline pip check. Local subsequent tests must use hash-verified wheelhouse and only explicit loopback Python guard / safe pure tests; full Chromium/network namespace regression stays on hosted Linux. No dependency lock changes, no new data or machine restriction.

CI e312877: [Linux and source checkout](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49095445110), [Windows three jobs](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49095445016), [SCM](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49095444990). Source job passed; regression jobs were running at this checkpoint. This commit changes only Linux workflow and evidence, not product code; Windows source coverage remains e312877. Do not count in-progress runs.
