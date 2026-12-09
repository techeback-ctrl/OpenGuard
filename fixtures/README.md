# Synthetic fixtures — T003

One small, deterministic scenario seed: [scenarios.json](scenarios.json). It is a test input, NOT production configuration, schema, policy, or wire contract. Use test-only actors and reserved .test names; never resolve/forward these names to an external resolver. Loopback only for this seed; map names locally in a future authorized lab. No genuine child data, real identifiers, secrets, emergency calls or active restrictions.

| Seed | Reuse in existing tasks |
|---|---|
| Demo actors | Pairing, identity, ownership (US1); use synthetic UUIDs in contract-specific tests |
| Allow/deny and emergency alias | DNS policy/NT6 (US2/US3); emergency alias is simulated, not actual 111 or school URL |
| Clock thresholds | Quota, 60s grace, idle, 72h cache, 5min command TTL, 90d retention (US2/US4/US5) |
| Privacy markers | Negative leakage tests against OGK-controlled traffic/log/cache; never capture personal content |
| Lab flags | Declaration of intended scope, not an enforcement mechanism or evidence of network isolation |

All fields are fixture-only. For ActivityEvent tests use exactly the approved seven fields/nine types from PRIVACY.md and logical contracts; no new event field or physical/wire freeze. More detailed DNS datasets (including the specified 200 entries and 50/20 evaluation sets), fake clock/OS/transport adapters and schema fixtures belong to their existing tasks, not extra T003 subtasks.

Run from repo root: `python -m pytest -q --strict-markers --strict-config tests/unit/test_synthetic_fixtures.py`. This is integrity validation, not a product AC, actual network test or Windows native acceptance. See [lab safety](../docs/lab-safety.md) and [evidence ledger](../docs/evidence/README.md).
