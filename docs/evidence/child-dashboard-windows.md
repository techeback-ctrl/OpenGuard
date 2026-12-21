# Góc của em · dashboard Windows

2026-12-21 UTC+7, Windows 11 x64 22631, synthetic fixtures and loopback.
Owner approved implementation of the interactive mock. Base c6a9837 includes main 2888f30,
the DNS increment and the hidden web tab. No service, server, wire format or policy changes.

- T054/T062 FR/AC-003. Request forms with explicit submit, existing retry by ID,
  pending, parent decision and device confirmation shown separately.
- T072/T079, T073/T080, T074/T081 FR/AC-005, 027, 028. Local rendering of existing
  report totals, daily chart, top application durations and DNS counts, blocked lists,
  synchronization and expiry. Times on the overview use UTC+7.
- T077/T084 FR/AC-034. History summaries and expandable original details. Existing pagination retained.

RED tests/unit/test_child_cards.py found missing filtering and renderers. Synthetic Tk GREEN
covers chart creation, domain filtering, pending versus applied, expansion, clearing on
unavailable reads and explicit button sends to a fake client. The first expanded regression
had 242 passed, 14 failed and one skipped. Pagination fixtures bypassed constructor state
and read a superseded display method. Updated them to inspect rendered text, retaining
server positions, history and navigation checks. Focused rerun 19 passed, one skipped.

Final regression 306 passed, 1 skipped in 96.09s. Command below used a fresh temporary directory, OPENSSL_CONF=NUL
and localhost mapped to IPv4 in the test process.

    python -m pytest -q tests/unit/test_dashboard_queue.py tests/unit/test_dashboard_lifecycle.py tests/unit/test_dashboard_process.py tests/integration/test_child_web_session.py tests/unit/test_cloud_setup.py tests/unit/test_cloud_update.py tests/unit/test_web_popup.py tests/unit/test_browser_dns.py tests/unit/test_child_cards.py tests/unit/test_reporting.py tests/unit/test_report_inputs.py tests/unit/test_application_popup.py tests/unit/test_request_retry.py tests/unit/test_request_ipc.py tests/unit/test_audit_ipc.py tests/integration/test_requests.py tests/integration/test_reports.py tests/integration/test_report_parity.py tests/integration/test_audit_pagination.py tests/integration/test_child_view_freshness.py tests/integration/test_audit.py tests/integration/test_report_ui.py

T086 pending. No authorized Windows Lab pipe run for oversized history, live installation,
production data, independent review, gate change or cloud deploy.
