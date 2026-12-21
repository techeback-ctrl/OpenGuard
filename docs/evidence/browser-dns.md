# Browser DNS and quota requests

2026-12-21 UTC+7, Windows 11 x64 22631, synthetic only, base ac99bd19a57e25d062411178f51fe3138bba9a03.
T045/T050 FR/AC-023, T054/T062 FR/AC-003, T071/T078 and T073/T080 FR/AC-026/027.
Owner approved DNS correlation only for browser processes in the managed child session. See PRIVACY.md.

RED 11 failed, 70 passed for scope, popup and reporting inputs. GREEN 81 passed.
First expanded regression 219 passed and one workspace filter failure (two rows after click).
Waited for document completion before clicking, retaining the original row and name assertions.
Regression 221 passed in 91.06s including Chrome, reports, requests and setup. Run with isolated temporary folder,
OPENSSL_CONF=NUL and localhost mapped to IPv4 in the test process.

    python -m pytest -q tests/unit/test_web_signal.py tests/unit/test_web_popup.py tests/unit/test_report_inputs.py tests/unit/test_browser_dns.py tests/unit/test_dns_activity_scope.py tests/unit/test_application_popup.py tests/unit/test_reporting.py tests/unit/test_windows_resolution.py tests/unit/test_cloud_route.py tests/unit/test_domain_update.py tests/unit/test_cloud_setup.py tests/integration/test_report_browser.py tests/integration/test_report_ui.py tests/integration/test_parent_workspace.py tests/integration/test_reports.py tests/integration/test_report_parity.py tests/integration/test_windows_dns_continuity.py tests/integration/test_dns_service.py tests/integration/test_requests.py

After restricting listener startup to installed browser mode, skipping unmatched buffers when idle
and adding delayed reply coverage, final focused regression 107 passed in 17.25s.

    python -m pytest -q tests/unit/test_web_signal.py tests/unit/test_web_popup.py tests/unit/test_report_inputs.py tests/unit/test_browser_dns.py tests/unit/test_windows_resolution.py tests/unit/test_dns_activity_scope.py tests/integration/test_windows_dns_continuity.py

Synthetic shared DNS packet produced one seven-field encrypted outbox record for example.org.
Synthetic quota denial exposed the registered domain only after matching and required explicit submission.
Local provider metadata confirmed 3011 v1/v2 ClientPID. No live trace, real browser attribution,
installation, cloud deployment, T086 or independent acceptance. Gates remain open.
