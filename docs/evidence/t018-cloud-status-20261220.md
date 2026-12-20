# T018 / T086 · FR-001 / AC-001 · Partial status diagnostics

2026-12-20T16:56:36.4205014+07:00 · Windows 10.0.22631.0 · local codex/railway-windows-installer 58bb538.
Read-only SetupClient.status via SCM PID, no identifiers retained. Windows session active, default desktop.
Earlier heartbeat offline, then 30/30 reads (~120 ms spacing) online, observation_unavailable,
policy_version None, dns_ready false. No policy fetch or enforcement conclusion.
Cloud installer source passes dns_port=None. Protected installed config unreadable.
No session samples injected, no configuration or service changes.

Synthetic tests/unit/test_product_ui.py via View Python -B, direct calls to test_safe_stop_reasons
and all zero-argument test functions via inspect.signature. RED time_or_visibility_unavailable,
intermediate assertion policy_unconfirmed, GREEN 7 reason cases. Regression 6 passed including new test.
unittest discovered zero, pytest unavailable, two monkeypatch tests not run.
git diff --check clean for source/tests. No native acceptance, independent review or gate closure.
