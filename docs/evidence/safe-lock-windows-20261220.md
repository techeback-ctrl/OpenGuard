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
