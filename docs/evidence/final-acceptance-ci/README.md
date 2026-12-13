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

## Offline environment and local regression

[Offline wheelhouse job](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49095660953/job/151021975467) PASS. Artifact 16668805288: 15,540,065 bytes; ZIP SHA-256 `3ef800aa781ada1648f3bb8c101b230a412b545844243dc826021683b3f6e357`. All 27 wheel hashes verified in local container; clean venv installed offline against original five locks with `--require-hashes --only-binary=:all:`; pip check clean, pytest 9.2.0. No lock change. Source remains exact 4fd422e. Existing Python socket guard used with its negative control, no OS namespace privileges.

- `python -B -m tools.windows_lab_pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no tests/contract tests/unit/test_setup_*.py tests/unit/test_lab_setup.py tests/unit/test_agent_bundle.py tests/unit/test_windows_agent_lock.py`: **335 passed in 19.17s**, exit 0. Includes schema, privacy, inventory, delivery trace, setup, ownership, sharing, recovery and package contracts. Overlaps 47 earlier structural checks; do not add them.
- Project wheel isolated build/install check: `python -I -B tests/lab/check_installed_wheel.py <builder-python>`. Builder installed setuptools 82.0.1; pinned venv used offline target installation. **184 files verified**; SHA-256 `331977174266992194891063e684e082c60197329183315ab028334c1fa6d3d3`, two byte-compilation-disabled warnings, exit 0.
- [SCM e312877](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49095444990/job/151021279655) **6/6 PASS** on hosted Windows Server 2022 (1+1+1+2+1). Exact source commit contains the original 4fd422e product code. Current Linux and three native Windows jobs pending at this checkpoint.
- Added one-time build of the existing Lab UI kit from exact 4fd422e and the existing 13-wheel Windows lock, verified twice and output as downloadable artifact. This is a reproducible candidate, not a new product revision or signed release; result pending. No Core installation, real system restrictions or Windows client testing.

## T086 — isolated LAN fixture regression (local)

The expanded hosted Windows selection uses the existing Python socket audit guard. On the exact local checkout and locked Linux venv, the original `test_product_journey.py::test_single_core_from_enrollment_to_restored_access_and_consistent_history` failed at pairing (paired=False, 1 failed in 5.65s). The fixture previously mapped only socket.connect/connect_ex, so the logical private Lab IP reached getaddrinfo first; the guard correctly rejected it. A new resolver test reproduced the failure before the fix (1 failed in 1.27s).

Change **test fixture only**, not production transport: `tests/integration/test_product_lan.py::loopback_only` maps exactly the synthetic HOST:8443 to the already bound loopback fixture at resolution, retains the existing connection guard, and rejects all unrelated non-loopback resolutions. TLS identity, certificate verification, Host header, pin and vault AAD continue to use the logical address. The negative guard control remains PASS. No real LAN or external DNS access is enabled.

Local GREEN (pinned CPython 3.13 venv; `python -B -m tools.windows_lab_pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no`):
- `tests/integration/test_product_lan.py::test_lan_fixture_never_resolves_logical_address tests/integration/test_product_journey.py::test_single_core_from_enrollment_to_restored_access_and_consistent_history`: **2 passed in 11.20s**.
- `tests/integration/test_lan_scm_adapter.py::test_four_scenarios_under_service_lifecycle`: **1 passed in 11.75s**.
- Larger combined local invocations reached the container command deadline; partial progress is not counted as a complete run. Exact changed local file Git blob 203b88045184e95359fb0a40911cd46c7852e339; `git diff --check` clean. Run full regression on the pushed fixture fix, keeping all product acceptance thresholds, guard and actual client gates. No normative status or source product code changed.
