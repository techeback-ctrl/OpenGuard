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
