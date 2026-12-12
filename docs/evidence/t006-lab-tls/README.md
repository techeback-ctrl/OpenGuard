# T006 Foundation receipt

Source: 3752ef25f0bb49f700d3847d578fecc3d86fa984.
Runner: https://github.com/techeback-ctrl/OpenGuard/actions/runs/48458366608
Job 148852163384, completed 2026-12-10 02:40:44 UTC.
Python 3.13.18; hash-locked pytest; loopback-only network namespace.
Actual: 156 passed in 3.45s. HTTPS TLS 1.2/1.3, pin and CA/hostname rejection, legacy TLS rejection, temporary certificate cleanup/recovery and minimal WSS wire exchange covered.
Foundation implementation complete. Native Windows stop/uninstall remains a documented runbook, not executed acceptance. Production WebSocket integration, independent review and release gates remain open.

## Strict certificate generation across OpenSSL versions, 2026-12-12 UTC

T006 Lab fixture maintenance supporting T014/T025, FR-038/AC-038 and 2C-08. Baseline `aed3e9fdfa1e71681e5f029558c808cc7c4e5d48`. macOS 26.6 arm64 (25G72), CPython 3.14.5 linked to OpenSSL 3.6.2, pytest 9.2.0. Synthetic localhost only, temporary one-day CA and leaf. No system trust, production TLS policy, pin or dependency changes.

- RED with the OpenSSL 4.1.0 CLI, `python -m pytest -q -p no:cacheprovider --tb=short tests/lab/test_tls_loopback.py tests/lab/test_wss_wire.py` produced 4 failures and 4 passes. Both HTTPS versions, WSS and the wrong-pin check failed during certificate verification. The leaf lacked Authority Key Identifier. A separate X.509 extension lookup raised `ExtensionNotFound`.
- GREEN with [tools/lab_tls.py](../../../tools/lab_tls.py) blob `e6ef4ad605367c57fc9c406edd670ddea7874f08`. Explicit subject key identifiers and a leaf issuer key reference replace reliance on CLI defaults. The same command passed 8/8 with OpenSSL 4.1.0 (0.49s) and 3.6.2 (1.10s). These tests include wrong CA, hostname and pin, legacy protocol rejection and failure cleanup.
- Both CLIs passed `openssl verify -x509_strict -purpose sslserver -verify_hostname localhost -CAfile ca.pem server.pem` in the disposable directory with normal configuration and with `OPENSSL_CONF=/dev/null`. The issuer identifier matched the CA key identifier and differed from the leaf key identifier. The issuer signature was verified separately.
- Regression with the default 4.1.0 CLI, `python -m pytest -q -p no:cacheprovider --tb=short` yielded 530 passed, 38 skipped, 0 failures in 86.78s. Skips include platform-specific, isolated browser and hosted Lab cases. No Windows client or independent acceptance inferred.
