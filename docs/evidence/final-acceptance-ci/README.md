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

## Package and acceptance checkpoint

[Lab UI build job](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49095953302/job/151022848485) PASS; [artifact 16668721028](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49095953302/artifacts/16668721028), 29,317,688 bytes, ZIP SHA-256 `620ebc399b6ca6fa05457756b9488f1bf49a138843b53fdff5a8c98b2522acf5`. Built from exact 4fd422e, twice independently on hosted Linux with 13 hash-locked Windows wheels. Standalone Agent Lab ZIP and nested ZIP identical; checked CRC, manifest and 112 entries excluding manifest. The package hashes match existing r33 exactly:

| Package | SHA-256 |
|---|---|
| OpenGuard-Kids-Agent-Lab-4fd422e-cp313-win-amd64.zip | 6fb37dda17a00c49f4adc33fb5499b8d7f16480abb426c31e1ba8d357aad5a4d |
| OpenGuard-Kids-Lab-UI-Setup-4fd422e-cp313-x64.pyz | d714cd6ed255830e3b26705d5ea1d43963a2773992a0e0379f5c4ecaee33c30b |

Artifact downloaded into local container, ZIP checksum and both SHA256SUMS verified, `python -I -B ...pyz --check` exit 0. No Windows install, Service registration, package signing or release. This recovers the existing r33 deliverable without making a new product revision.

Additional pinned local tests under socket guard after fixture fix: `test_product_lan.py::test_product_pairs_once_and_reopens_pinned_vault_for_the_same_machine`, `::test_absent_device_key_leaves_paired_vault_but_no_runtime`, `::test_lost_runtime_is_not_a_new_device_waiting_for_its_key`: **3 passed in 10.81s**. Combined non-overlapping local selected cases: 335 contract/setup + 2 resolver/journey + 1 Service journey + 3 key/restart = 341 PASS across four completed invocations. The earlier 47 tests overlap; do not add them. Not full regression or physical LAN.

Commit 9f5d522 fixture blob on GitHub verified identical to the local edited blob. [Linux full](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49096300947) and [native Windows three jobs](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49096300693) running at this checkpoint. Prior native e312877 cancelled by concurrency after the fixture fix, not PASS. [SCM e312877](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49095444990) 6/6 PASS; subsequent changes only Linux jobs, evidence and synthetic LAN fixture, no SCM product changes. Original baseline and Codex branch untouched.

### Remaining release blockers, in order

1. Finish the exact updated CI results and repair failures without lowering acceptance criteria.
2. Owner-reviewed device key delivery and trusted Core host: existing L01 approval explicitly excludes changing HMAC key handoff. Current LAN factory receives a scoped callback in RAM and does not register a Service. Do not invent persistent storage or send master keys; no secrets in UI, logs, Git, or artifacts. The UI kit must not be executed as SYSTEM.
3. Authorized disposable Windows 10 and 11 x64 Client environments, snapshots, independent administrator and dedicated Standard User; physical isolated LAN to a separately trusted Server. Hosted Windows Server ProductType 3 cannot substitute.
4. Actual approved native app/network adapters and scope-limited foreground/DNS attribution: current AppController only cooperative owned fixtures; DNS listener and connected-session gate are Lab-only. Implement/review only within approved safety and NT6 boundary; prove normal stop, restoration, lack of impact outside scope, no stealth or anti-uninstall. Existing simulation PASS is not native enforcement.
5. Complete Core + UI installer with trusted separate paths and integrity; normal uninstall, rollback and recovery verified on both client OSs.
6. Independent dependency/privacy/security review, then T086/T087 actual measurements, final Spec Kit Analyze/Converge and task/AC reconciliation. Actual client video and final report reflect verified product, no fabricated runtime PASS. 90 tasks, 44 FR/AC and existing official statuses remain unchanged.

No main/Codex branch edits, production deployment, real-child data or OpenAI API key. Work performed: actual local checkout, restored CI, offline locked environment, local regression and test fixture fix, recovered UI package. Product delivery remains blocked by the conditions above.


## CI recovery checkpoint — 2026-12-13

- [Linux latest 3712f15](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49096471589/job/151024527498): **1762 passed, 11 failed, 12 errors, 32 skipped**. All 23 failures/errors involve actual Chromium dashboard readiness. The dashboard deliberately retires its view when offline; the loopback-only Linux namespace is a plausible cause, not yet proven by browser telemetry. Do not remove the offline, visibility, CSRF or session-binding checks.
- [Native Windows 9f5d522](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49096300693): focused and loopback jobs PASS. Handover hit its 50-minute job boundary, with errors and failures before cancellation; no complete pytest verdict. [SCM e312877](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49095444990) PASS. Source product code unchanged.
- Candidate: keep a new disposable Linux network namespace with no peer, no default routes and a synthetic dummy carrier with a /32 documentation IP; check unreachable external IPv4/IPv6 routes before starting the unchanged full pytest selection. Add fixed boolean-only browser timeout diagnostics, never cookies, page contents, URLs or credentials. The actual HTTPS session verification and existing offline/online tests are unchanged. If carrier creation or isolation checks fail, CI fails closed. The change is infrastructure-only and not evidence of physical LAN acceptance.
- Split the existing Windows handover selection into four independent shards (contract/unit and three integration groups), keeping the 50-minute per-job budget and fail-fast disabled. Report test names and slowest durations so failed/cancelled cases can be repaired. The exact Chromium revocation test is kept in full Linux regression rather than spawning an unisolated browser from the Windows Python-only socket guard. All other prior Windows handover selections remain. Client-only gate unchanged.
- RED is recorded above; candidate GREEN remains pending real GitHub jobs. No actual Windows Client/physical LAN acceptance, production deploy, main edit, real-child data, key-provisioning change or gate closure.


## T086 Windows Final Regression Recovery — 2026-12-13

Baseline HEAD fc39148. [Linux run 49106690151](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49106690151/job/151056840275) **1784 passed, 33 skipped**, exit 0; namespace external-route checks PASS. This resolves the previous Chromium regression at the test environment level. [Windows run 49105151309](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49105151309) on 8cd041f: focused and handover-c PASS (handover-c 164 passed, 1 skipped); four jobs failed, totaling 5 failures and 8 errors. These are not duplicate suite verdicts; no aggregate count across overlapping suites.

| RED | Observed failure | Candidate correction |
|---|---|---|
| [Contract/unit 151051954864](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49105151309/job/151051954864) | 8 setup errors in test_aux_schema: sqlite unable to open aux.db | AUX is a reserved Windows device basename; use aux-schema.db in the temporary fixture only. Keep SQLite WAL, migration, constraints and ACL behavior unchanged. |
| [Handover A 151051954914](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49105151309/job/151051954914) and [B 151051954839](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49105151309/job/151051954839) | 3 changed-files-before-consent cases plus chain root case report invalid public bundle | These four fixtures converted LF to CRLF without first handling an already-CRLF CA. Construct canonical CRLF from either input; add LF/CRLF idempotence and double-CR malformed CA/leaf rejection tests. No change to production chain/pin, consent, file identity, trust or key validation. Confirmation requires actual Windows rerun. |
| [Loopback 151051954807](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49105151309/job/151051954807) | 1 integrated owned app assertion: not_restricted after manual-lock ACK and Tray observation, reason not reported | The observation lease (900 ms) and previous sampler decision's one-second boundary are intentionally strict. A synchronous test probe may cross the boundary. Exercise the actual owned gate in a worker while Tk pumps; require actual reason-bearing manual denial within a bounded five-second test observation window, and fail immediately on a conflicting live decision. Only explicit scope_unavailable permits a new probe; it is never counted as a denial or a valid unlocked decision. Require ordinary_allowed after unlock, NT6 exemption and explicit scope loss. Add negative helper tests and deterministic stale-manual-view test. Keep all product authorization, expiry, session checks, DNS and actual stop assertions unchanged. Runtime defect not ruled out until fresh native evidence. |

Commits c0320a6 (SQLite/PEM fixtures), b1da50d (owned app test harness and safety regression). Run a separate Windows recovery matrix job containing every original failing case plus new tests. All six previous native Windows matrix selections and the full Linux workflow remain active. No test is removed, no runtime timeout or lease is extended; no actual restriction outside the owned synthetic Lab. Current execution container cannot resolve github.com for git checkout; repository changes prepared through the GitHub connector, no local full-suite verdict. Existing RED logs establish failures; new GREEN status must be obtained from GitHub Actions. Do not close T086 or any release gate yet.

## T086 Recovery GREEN and Trusted Core/UI candidate — 2026-12-13

[6df4d3a](https://github.com/techeback-ctrl/OpenGuard/commit/6df4d3a7e04f41f06190f6b22eff1971e4ab778c): all three workflows passed. [Linux](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49114105951) 1789 passed, 35 skipped; [Windows](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49114105950) all seven jobs passed, targeted recovery 67/67 including all 13 original failures and all seven new cases; [SCM](https://github.com/techeback-ctrl/OpenGuard/actions/runs/49114105946) 6/6 on hosted Server 2022. Overlapping test selections are not added. This is closure of the regression recovery subphase, not completion of official T086 Client acceptance.

New source candidate:
- eea36c6 and 000b2f4: trusted native SCM dispatch entrypoint behind the Windows Client/LocalSystem/session-zero guard; ACL revalidation of the CA and required leaf files at initial creation and consent. Test rejects non-SYSTEM and wrong Service name before dispatcher; denied leaf ACL cannot create runtime or consume code. Existing scope-bound callback is unchanged: no new transport/storage of HMAC keys, no secrets in CLI, package, UI or receipt. Existing tests cover missing key, wrong key, cross-scope rejection, L01 and reopening the same vault.
- 7866b17: deterministic paired offline Core source and UI installer candidate with external digest, exact matching revision, identical locked dependency bytes and verified role separation. Tests use inert wheels for structural checks; the CI build uses the existing 13 hash-locked wheels. Core does not contain Tray modules or an installer; UI remains Standard User only. Rebuild twice and verify the actual embedded UI zipapp in a separate CI artifact job; no deployment.
- Existing full Linux, Windows seven suites and SCM workflows remain enabled. The recovery job now also selects existing trusted-host/IPC, key-binding, setup, rollback and removal tests and new package checks. Native SCM lifecycle fixture is loopback-only. Real LAN/Client host and Core installation/removal not run.
- Current local container has no repository checkout and git remote resolution failed. Changes prepared via GitHub connector. New test and artifact results are pending; no GREEN claim for successor commit.

Remaining gates: approve the actual device-key delivery method separately from L01; trusted administrator-controlled native launcher/service registration and installer with verified interpreter/paths; verify real install/restart/rollback/uninstall and LAN on authorized Windows 10/11 x64 Client VMs. Preserve ordinary uninstall, original state, NT6 and visible consent. No new persistence, machine restrictions, real child data, production release or main branch changes. No official task/AC status changed.
