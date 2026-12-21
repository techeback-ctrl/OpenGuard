# Safe Lock · Windows Lab · 20/12/2026

T018, T035/T041, T049/T050, T086. FR/AC-001, 018, 021–023. Base 734efcea5f62e07bf42ea96867d3fc6b08f1faa6.
Windows 11 22631, Standard User, synthetic session and quota, no real browsing, system restrictions or children.

Owner requested .edu, .edu.vn and parent allow rules during Safe Lock. Reviewed exact NT6 hosts take precedence.
A parent deny overrides other allows, including education. The signed include_subdomains flag still applies.
The previous test denying a parent-allowed host during lock now checks the explicit exception and its unlisted subdomain.
A public suffix alone does not verify a school. Network and browser enforcement beyond owned test sockets remains open.

- RED four new cases in tests/integration/test_safe_lock_domains.py failed on denied exceptions and missing stream control.
- GREEN 37 focused DNS tests passed. Added connection cancellation and ownership tests.
- Initial regression 215 passed, one stale tray fixture missing app_picker. Updated fixture. 220 passed in 91.28s.
- Additional overlapping package and picker checks 39 passed, one WinError 1314. Real NTFS junction fallback when the test account lacks symlink privilege. 40 passed in 3.59s.
- Checked real elapsed time with tests/integration/windows_lock_elapsed.py, PYTHONPATH including tests/unit and repo. Elapsed 59.94s from first sampled grace tick, restriction at elapsed >=63 and <65 seconds from start for 3s quota. Real Tk test HWND closed, synthetic ordinary application admission denied. Dedicated socketpair labelled www.youtube.com closed. UDP/TCP with local fake upstream. No access to YouTube or external safety services in this test.
- Prior tray recovery changes carried from ce0ba4e and dc5188b. No global process or socket inspection, no browser extension, no changes to DNS, firewall, Edge or registered Core. No production browser automatically registers streams. Cloud has no resolver by default. G1/G2/G3 and independent acceptance remain open.

Commands with temporary pinned test tooling

    python -B -m pytest -p no:cacheprovider -q --tb=short tests/unit/test_app_rules.py tests/unit/test_notification_visibility.py tests/unit/test_startup_notice.py tests/unit/test_product_ui.py tests/unit/test_native_quota.py tests/unit/test_quota_engine.py tests/integration/test_dns_proxy.py tests/integration/test_dns_service.py tests/integration/test_dns_safesearch.py tests/unit/test_cloud_setup.py::test_cloud_config_uses_verified_user_and_never_the_admin_or_a_secret tests/integration/test_safe_lock_domains.py tests/unit/test_categories.py
    python -B -m pytest -p no:cacheprovider -q --tb=short tests/unit/test_core_delivery.py tests/unit/test_app_picker_agent.py tests/unit/test_cloud_setup.py tests/integration/test_safe_lock_domains.py
    python -B tests/integration/windows_lock_elapsed.py

## Package and isolated installation · Windows 11 · 18:07 UTC+7

- Source 43940ac87af76b295095e9a3e2d19fbd5542e5d8. tools.build_cloud_setup with 13 lock-verified wheels, public trust bundle and runtime SHA-256 613e905b2ac5623d2a1c686cad5274aa2bf8d088eae8493ae87cdbe143d40797.
- OpenGuard-Kids-Safe-Lock-Lab-43940ac.exe, 61883392 bytes, SHA-256 2af58cff5b27919468ae6d50a3885d57568b884a4d2bde66b6b2d41e804dd0ba. Local only. EXE --check exit 0.
- Verified embedded pair.zip with core_delivery.verify_bytes. Installed the UI payload with tools.lab_setup.install and check_runtime under a new per-user OpenGuardKids-SafeLock-Lab-43940ac directory. No SCM/UAC install, no migration or replacement of registered service.
- Installed interpreter -I -B with test tooling and test helpers appended. Verified agent.policy.web_sessions imported under installed prefix and file SHA-256 equals source. Repeated windows_lock_elapsed.py. PASS, 60.089 s since first grace sample. Deadline check based on elapsed time from start. Simulated user observations and upstream DNS. No arbitrary app enforcement or Edge traffic interception.
- EXE --check-server exit 2 on retries. Intermittent hostname lookup errors including 11003. Separate HTTPS health lookup returned 200 once, and TLS hostname validation with independently resolved A record yielded matching pinned certificate. Installer online verification still FAILED. Do not replace active installation.
- Remaining gates include Windows Client rollback, NT6 dependency validation, actual browser and app integration, session attribution and independent acceptance. No CI or release.

## Direct Windows recheck, T035/T041, T049/T050, T086 · FR/AC-018, 021–023

Owner requested a physical-machine test. Windows 11 build 22631, Standard User, isolated Edge profile,
public video, synthetic quota and policy. No registry, adapter, firewall or installed service mutations.
Baseline fc6ccf5. The real Core independently reported online, paired, version 4, quota_exhausted,
dns_ready false. Read-only SCM access probes for STOP and CHANGE_CONFIG both returned WinError 5.
CoreActions rejects an existing Core directory and removal would require a new binding.

- RED tests/integration/test_media_session.py failed twice for absent media gate functions.
  GREEN 10 media and domain tests passed. Tray assertion for unconfirmed enforcement failed before UI change.
- Opt-in windows_lock_elapsed.run(Path(temp), edge=True), with tests/unit and tests/integration on sys.path.
  Edge UI indicated Audio playing for the dedicated player. At 63.097s (3s quota plus 60s grace)
  the window was visible. Cooperative close verified process exit, followed by rejected Lab re-launch.
  End of synchronous checks 62.361s after first grace observation. No exact audio cessation timestamp measured.
  The Tk fixture closed as well. This does not affect existing tabs, unmanaged applications or general browser launches.
- python -B -m windows_dns_exceptions with tests/integration on sys.path, explicit ephemeral loopback DNS.
  UDP and TCP each resolved mit.edu, hcmus.edu.vn and synthetic parent allowance example.org via Windows.
  Four negative tests per transport (YouTube, GoogleVideo and two misleading suffixes) REFUSED without forwarding.
  No machine redirection, no HTTP availability claim and no actual emergency requests.
- EdgeLabPlayer is an opt-in test adapter. It cannot be used as a browser-wide policy, including after navigation.
  Machine enforcement, verified NT6 and recovery, independent acceptance and Core upgrade remain open.
- Regression suite above plus tests/integration/test_media_session.py, 223 passed in 88.65s.

### Windows server lookup, T018/T086

e1a004d setup SHA256 a9def2d721ec8c5b03e19cac930873b3360c745da916bd6f7b9843ed8f3f872f.
Isolated installed package recheck via -I passed UDP/TCP and owned player at 63.026s. Exit and
follow-up checks completed 61.22s from observed grace. Setup --check 0, --check-server 2.
Default address selection and IPv6 lookup returned 11003 while IPv4 via same OS resolver succeeded.
Direct IPv4 TLS with original SNI, hostname validation, pinned certificate and GET /health returned 200.
Added IPv4 selection only for that lookup error, keeping TLS identity and no request replay.
RED 4 missing-function failures, GREEN tests/unit/test_windows_resolution.py and test_cloud_setup.py
21 passed. Local C# address helper and Python connector returned HTTP 200. Server-dependent
test_pin_rotation, test_heartbeat, test_cloud_edge could not collect in Agent environment (missing
server dependencies including uvicorn). No WSS change or Core activation.

### Package 2831068, recheck 2026-12-20 18:26 local

OpenGuard-Kids-Safe-Lock-Lab-2831068.exe SHA256
329942e648a8bd89f015ecd5a38fab5e2f16065023f671a32c08912bd32fa379.
--check and --check-server both exited 0. Isolated installation and check_runtime passed
under LocalAppData OpenGuardKids-SafeLock-Lab-2831068 (Windows redirected local cache).
Installed connector with original server identity and checked leaf hash returned HTTP 200.
UDP/TCP exceptions passed again. The Edge player code is unchanged from e1a004d and imported
from this package. The two real player runs were on e1a004d source and isolated install.
Registered service untouched, sampled online v4 quota exhausted and dns_ready false.
No general enforcement or native acceptance. Windows admin service replacement and verified
rollback, DNS routing, other account isolation and active browser coverage remain outstanding.

### Cross-version removal, T086 / installer lifecycle, 20 December 2026

Owner requested complete local removal independent of package revision. Previous path compared ui.pyz
and core.pyz with the launching build, then archived the protected directory. New remove action uses
the service marker, UAC, Windows service registration and exact product path. It does not execute
installed Python, require server availability, or compare the installed distribution with the new build.
Explicit confirmation now includes permanent deletion of current installation data and unsynced local
state. No server deletion, no scan of historical archives, no deletion of unrelated user files.
The matched Start menu shortcut is removed only when it is the saved product shortcut.

- RED updated CloudSetupChecks.ConfirmationChecks against 2831068 exited 2 at the previous progress plan.
- GREEN compiled C# guard, progress and temporary file checks. Mismatched bridge files, partial runtime,
  protected component layout in a fixture, unrelated user file and invalid service target tested.
  Read-only ServiceRemoval.Owned matched the installed Windows 11 service. No stop or removal performed.
- python -B -m pytest -p no:cacheprovider -q tests/unit/test_cloud_setup.py tests/unit/test_windows_resolution.py
  21 passed, six warnings during pytest cleanup of older temporary test directories.
- Real UAC, service deletion and full uninstall/reinstall not yet verified. Removal is irreversible locally.
- Final 7bbd3c8 EXE SHA256 e9e00c1e71f00ac2d3e538150831ec33cbd13119291617cdb8c916e8c7934826. Both --check and --check-server returned 0. CloudSetupChecks against the final assembly returned 0 including temporary cleanup and UI consent checks.

### T086 removal target recovery · 2026-12-20

Owner supplied a failed ownership message from 7bbd3c8. The visible user-side marker matched the
single running Core when sampled here. The failed elevated process and its protected JSON were not
available to this Standard User, so the precise discrepancy is unconfirmed.
RED old assembly missing SelectTarget in CloudSetupChecks. GREEN compiled Windows C# checks
recover a stale marker from protected account and service configuration plus the exact registered
Core command, reject other accounts, unrelated services and duplicates, and retry after unregister.
Read-only probe matched the one real service to synthetic protected configuration with a stale UI
marker. Six progress plans passed. No actual service or installation data modified by these tests.
No new server dependency or version check. Elevated uninstall still requires local verification.
Final EXE 227a32b SHA256 970b516e16f0ab18e4bdf70214cc58a13529d503533585f12fccffa5a339692c. Both setup checks and compiled CloudSetupChecks exited 0. Read-only live registry fixture repeated against the final EXE successfully.

### T086 partial removal after service deregistration

The Windows service was already absent (SCM 1060) while Program Files and user artifacts remained.
After UAC, 227a32b reported UnauthorizedAccessException at remove. SYSTEM-created private directories
only permit SYSTEM. Owner authorized scoped cleanup of inaccessible Core/state directories only.
RED previous EXE lacks StateDirectory. GREEN compiled path boundary, temporary removal and guard tests.
Only after verified removal, retry denied directory enumeration inside the fixed protected state path
with non-recursive Administrators ownership and non-inherited listing/deletion rights. No file content
access grant or change to other installs. Elevated native result pending.

### T049/T050/T086 · Windows Cloud DNS and 227a32b native reinstallation

8da63c6 cleanup removed the protected current-install Core directory after UAC. No archived
directories targeted. A previous UI receipt failed verification. Removed only the matching UI
components and reinstalled 227a32b. Service Running, newly paired. Initially no confirmed policy,
then observed online policy v1 and quota_available. Existing 227a32b had no DNS listener.
Installed isolated player run failed window-count assertion once, second run closed the owned Edge
window at 63.121s and denied Lab relaunch. General Edge and ordinary apps remain outside that test.

RED seven config and missing Windows resolver failures. GREEN new Cloud installs select port 53.
The Windows worker reads the first OS IPv4 DNS resolver, no public fallback, no network settings edits.
It probes loopback UDP/TCP on IPv4/IPv6. Setup status also requires a managed quota state.
Readiness means listener health, not NIC routing. No loopback user attribution. External wire support
limited to A, AAAA, CNAME. Not suitable for system-wide routing or automated adapter changes yet.
Windows physical Standard User, python -B -m tests.integration.windows_cloud_listener, synthetic
restricted policy. Both loopbacks port 53, UDP/TCP each returned 3 REFUSED and 3 public A answers.
Workers released ports. Focused regression 105 passed with three warnings, including test_cloud_setup,
test_core_installer, test_product_ui, test_windows_cloud_dns, test_dns_proxy, test_dns_service,
test_dns_safesearch and test_safe_lock_domains. Live Core update and routing pending.

### Windows 11 physical install 7804856 · T049/T050/T086

Build SHA256 4ae404b6aada8b235bf30dbbf2ee8026e9f92d9b6984ca9a6eb42422fe75c7eb.
--check, --check-server and C# CloudSetupChecks exited 0. User approved local data removal,
UAC and reinstallation, retained previous archives and server history. Removal reported 100 percent.
Fresh setup began about 19:11:27 local. UAC accepted at about 19:13:05, Windows Core Running at
19:15:55, user UI launched around 19:16:02. User handled pairing. Verified four port 53 endpoints
owned by the new SCM process (IPv4/IPv6 UDP/TCP). Direct listener A requests for two schools and
YouTube returned answers during safe stop. Three timeouts on a repeated twelve-query pass.
NIC still uses existing resolver, no adapter or Edge policy writes. No full-machine acceptance.
19:18:42 local and subsequent samples confirmed policy version 1, quota_available and dns_ready true.
At four seconds client timeout, all twelve direct A probes returned NOERROR with positive answers
(mit.edu, hcmus.edu.vn, www.youtube.com with quota available). Four additional queries for the
blocked game fixture game-01.games.test returned REFUSED and zero answers. No live quota exhaustion
test on the new pairing. NIC routing is unchanged. Do not infer Edge blocking from these probes.

### T049 / T086, FR/AC-022 partial, Windows 11 Home 22631, 2026-12-20 19:33 +07
Baseline ece5bd5. Installed 7804856 connected policy 1 quota_exhausted. Direct port 53
v4/v6 UDP/TCP refused YouTube, video.googlevideo.com, Poki, Roblox and incorrectly
the Cloud control host. Original Wi-Fi v4/v6 unchanged. RED control/pin, transition
and listener wording tests. GREEN pytest -q tests/unit/test_{cloud_setup,core_installer,product_ui,game_guard}.py
tests/integration/test_{windows_cloud_dns,dns_proxy,dns_service,dns_safesearch,safe_lock_domains}.py
111 passed, 3 warnings. Source WindowsProxy with synthetic locked policy, real upstream A/AAAA
returned NOERROR for control (A positive), mit.edu, hcmus.edu.vn and allowed example.org,
REFUSED for the four entertainment names. No emergency service calls.
Native isolated windows_lock_elapsed.run(edge=True) with temporary poll harness driving GraceTransition
from domain mode and close_browsers restricted to owned Edge PID. At 63.066s WM_CLOSE requested,
Edge exited, 62.655s elapsed since grace including exit wait. Lab relaunch denied only.
No playback assertion, no other profiles targeted. Optional UI action off at startup, six game
names minimize only. NT6/session routing, recovery, full app enforcement, review and acceptance OPEN.

### Installed 0faac7d, Windows 11 Home 22631, 2026-12-20 +07, T049/T086 partial
OpenGuard-Kids-Safe-Lock-Lab-0faac7d.exe SHA256
30b0b991626afd810c52457efa3554983dd16eaadae5a1586c167ed60974ef1f.
--check and --check-server exit 0, CloudSetupChecks OK. Owner approved clean removal,
reinstall and confirmed UAC. 19:35 old SCM, View and Core gone. Installed module import -I OK.
Isolated windows_lock_elapsed harness using real quota views and installed GraceTransition,
only_pid restricted to dedicated test Edge. At 63.168s due true, exited 62.538s since grace.
19:39 service waiting. Owner paired. At 19:41:49 online policy 1 quota_available and
four listener sockets owned by Core, UI session option observed checked. Dedicated Edge test
profile launched 19:41:50, YouTube playhead advanced 1 to 4 to 10s, last samples unchanged at
10s. Test process exited independently 19:43:35 before harness cleanup. Precise cause and
uninterrupted playback at transition not independently confirmed. 19:43:43 quota_exhausted,
direct A probes via installed Core IPv4/IPv6 UDP and TCP all REFUSED for www.youtube.com,
video.googlevideo.com, poki.com, roblox.com. All four NOERROR with answers for mit.edu,
hcmus.edu.vn and exact Cloud control host. 19:43:58 system GetHostAddresses for www.youtube.com
still returned 16 addresses. No Wi-Fi routing changes. Reopening prevention and full Windows
enforcement NOT achieved. No live emergency calls, no independent acceptance.

### T045/T050/T086, FR/AC-023, Windows 11 Home 22631, 2026-12-20 +07
Baseline 4b13c57. Owner approved bounded real-machine trials and requested Windows DNS, not Edge
policy. The Edge-only trial (private registry test passed) created temporary rules but edge://policy
reported no policies after refresh. YouTube opened. Keys removed. No Edge policy in the installer.
The DNS trial used a temporary NRPT root suffix rule to 127.0.0.1 and ::1 with separate cleanup.
First run ended early code 6. Retry 20:10:31, :38, :43 one effective rule. Default Windows
GetHostAddresses reported HostNotFound for www.youtube.com and poki.com, positive answers for
mit.edu, hcmus.edu.vn and Cloud control. At 20:10:55 Google and Roblox were also denied.
At 20:11:18 exit 0, zero rules, 16 YouTube addresses again. No changes to static adapter DNS.
Implemented scoped Core heartbeat, private helper and cleanup, live status, cache flush and
bounded DNS workers. Owner requested ChatGPT connectivity. Cloud-only label matching plus
exact sign-in dependencies, no general CDN exemption. No collection from unowned loopback.
RED signal, indicator, concurrent lookup and chat exceptions. GREEN 221 passed, 3 warnings
in test_cloud_setup, test_core_installer, test_product_ui, test_windows_cloud_dns,
test_dns_proxy, test_dns_service, test_dns_safesearch, test_safe_lock_domains, test_game_guard,
test_cloud_route, test_client_network_lease, test_windows_dns_snapshot, test_dns_ephemeral.
Additional DNS network/session TLS fixtures blocked on missing OpenSSL CLI. No independent
acceptance. DoH, existing streams, reboot, multi-user safety and full Windows lock remain open.

## Native recheck on 20 December 2026, 20:27–20:37 UTC+7

T035/T041, T045/T049/T050, T086, FR/AC-018, 021–023. Windows 11 Home 22631,
Standard account on the owner-approved physical test PC. Build c1ece3d88254616ac9080bfa44033a99be01df29,
installer SHA-256 A1AA36E68594C95642127BCFE0D1FA3C582EEF967B37702E64CB27AA92D20F75.
The owner confirmed local deletion and UAC. Old service and active installation directories
absent before reinstall. First install UAC expired, retry succeeded. Owner paired and published.

- SetupClient.status and Get-DnsClientNrptPolicy -Effective at 20:33 and 20:35 showed
  policy 1 online, quota_exhausted, dns_ready and dns_routed true, namespace dot to both
  loopback addresses. Core owned all four UDP/TCP port 53 sockets. Grace countdown observed
  through zero. Exact 60-second duration NOT MEASURED.
- Windows GetHostAddresses failed for www.youtube.com and poki.com. Direct A queries via
  agent.dns.wire.exchange on IPv4 and IPv6 loopback over UDP and TCP returned REFUSED for
  www.youtube.com and video.googlevideo.com, NOERROR for chatgpt.com, www.berkeley.edu
  and hcmus.edu.vn, SERVFAIL for web.mit.edu and www.stanford.edu.
- PASS for new EdgeLabPlayer process with temporary profile and normal tab in that process.
  Video and YouTube homepage both showed ERR_NAME_NOT_RESOLVED. ChatGPT public page,
  Berkeley and HCMUS rendered. Control server health returned OK. No login or chat sent.
  Owner confirmed no custom allowed domains in policy 1. Custom exceptions NOT RUN.
- FAIL for MIT after redirect and Stanford. Replayed education A answers using the installed
  resolve_windows and checked_answers with restricted synthetic state and empty parent rules.
  WindowsProxy rejects the edgekey.net and netlifyglobalcdn.com aliases as blocked targets.
  Berkeley control had no alias and passed. No CDN exemption added.
- Existing Edge windows remained open. Session close option not confirmed enabled.
  Interruption of an existing stream, restart of the normal user profile and whole-machine
  app blocking remain unverified. No Edge policy edits or manual closure of user windows.
  GitHub DNS refused under quota. No independent review or acceptance.

## T045/T050 Windows exception chain correction, 20 December

At fcf1632, test_exception_cname_chain_scoped_to_original_question reproduced SERVFAIL.
WindowsProxy now checks the admitted question and validated answer chain together.
Explicit parent blocks still win. No standalone CDN exemption or new DNS attribution.
All 11 tests in test_windows_cloud_dns.py passed. Native retest pending.

## T035/T041 T049 T086 Windows trial, 20 December

Base 97c5249. Scope limited by owner to the sample app and temporary Edge profile.
Quota status explains the reason and extra time action. TrialWindows observes the
first 60-second sample through restriction, requests close only for its own processes,
checks actual exit and refuses new test launches while restricted. Optional reviewed
foreground minimization and personal browser handling remain off during testing.
Initial test_game_guard.py run had 3 failures including missing trial APIs and reason text.
Targeted Windows, DNS, installer, quota and UI regression via python -m pytest yielded
255 passed with 3 warnings. After refining duplicate notices and the app list,
test_game_guard.py and test_product_ui.py yielded 17 passed.
Windows native process smoke with synthetic grace then restriction observed both
owned processes running and both exited. Video playback and actual quota not tested
in that smoke. No acceptance of arbitrary app blocking or ordinary browser profiles.

## T007/T018 T035 T086 tray regression

Windows 11 physical lab. Installer eb7eb5d SHA-256
47d7ee3935bbc9080c13af795cd0c3c9d6b23a568a83f0709a07d4faae689dc2.
Old version removed in 30 seconds with owner approval. Core started and paired,
policy 2 and Windows routing enabled. Trial app and Edge player opened. Visibility
check failed when Explorer icon could no longer be verified. Playback started but
actual expiry test inconclusive. Core reported observation_unavailable.
The owner explicitly requires continued management with the status window visible.
RED 2 failures in test_startup_notice. ProductWindow now validates the displayed notice
or the verified tray when hidden. If the tray fails, restore the window. A completely
hidden session remains unauthorized. GREEN 81 passed with 3 warnings in test_startup_notice,
test_notification_visibility, test_product_ui, test_game_guard and test_windows_cloud_dns.

## T007/T018 T009/T020 T086 · X returns to tray without automatic restore

Base 6752add. Windows 11 22631, Standard account. Owner retained X to tray.
No automatic raise for icon loss, status transitions or quota alerts. The product
verifies its Explorer tray entry even when the overflow panel is closed.
RED included an unwanted deiconify call and missing resident behavior. Separate
offline Windows dependencies were used after the installed View became unavailable.
With OGK_TASKBAR_TEST=1, python -m pytest on the previous five files plus
tests/integration/test_taskbar_status.py returned 85 passed and 3 warnings.
The interactive Tk test used a real minimized and withdrawn window and a simulated
tray. It did not restart Explorer, test a live paired quota or establish acceptance.
Rerun with test_resident_entry_in_real_explorer included returned 86 passed and
3 warnings. The real Explorer entry was reachable before and after the X handler
with the Tk window withdrawn. The test removed only its own temporary tray entry.

## Windows 11 physical test · b8ca549 · 20 December 2026 UTC+7

T007/T018 T035/T041 T045/T049/T050 T086. FR/AC-001, 008, 018, 021–023.
Owner approved cleanup, installation, Windows DNS, synthetic profile and a test
limited to the sample application and an isolated Edge player. Installer SHA-256
8f3b644a867573049cd3b3fbe83ffa2da2effa3e945765c1a0d357cf5ed7ca6c.
Old uninstall had stopped at 75%. Installer retry completed in 14 seconds.
New Core started, nine installed UI package files matched the checkout.
Dashboard paired a new profile. Publication first showed version 1, then both
Dashboard and Core showed version 2. Weekday and weekend 180 seconds, default
schedule and example.org allowed. SetupClient.status sampled about once per second.

- 21:33:16 policy 2, DNS routed. Sample score changed from 0 to 1. Real Edge trial
  played a video past 2m45s. The option to extend testing to personal windows was
  unchecked during setup. No personal windows were selected as test targets.
- 21:36:10 reserved_second, 21:36:11 quota_exhausted, 21:36:12
  time_or_visibility_unavailable with no confirmed version and both DNS flags false.
  21:37:12 quota_exhausted, version 2 and DNS restored. Both trial windows disappeared
  without a manual close. Observed new launch attempts denied with the quota reason.
  Continuous grace countdown and exact close at 60s NOT VERIFIED. DNS continuity FAIL.
- New temporary Edge process and its regular tab returned ERR_NAME_NOT_RESOLVED for
  the YouTube video and homepage. MIT, Stanford, HCMUS, ChatGPT public page and
  example.org rendered. Direct loopback A queries via agent.dns.wire.exchange over
  IPv4 and IPv6, UDP and TCP returned REFUSED for www.youtube.com and
  video.googlevideo.com, NOERROR for all five allowed sites and Berkeley.
- At 21:39:21 Core was online, quota exhausted, policy 2, four port 53 sockets and
  effective root NRPT rule for both loopbacks. Last UI observation showed personal
  window option checked, changed outside the test steps. No whole-desktop acceptance.
  No user data, pairing codes or browser history included. Independent review pending.
