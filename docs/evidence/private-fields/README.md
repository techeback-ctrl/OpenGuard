# Server SQLite private fields — 2026-12-12

T016/T027, FR-040/AC-040 and T076/T083, FR-030/AC-030. Scoped cases 2B-09, 2C-11/12/17, 2D.1-02/11/12/20 and the Server sidecar portion of 2D.4-08. See [Owner scope and rationale](../../decisions.md) and the [physical inventory](../../../PRIVACY.md#server-sqlite-columns-in-the-lab). Baseline [eef7cb2](https://github.com/techeback-ctrl/OpenGuard/commit/eef7cb2aeaca904cab5144b377d1ecea2a0639c6). No real database was opened or migrated.

## Why these fields move together

The original schema treated the age band as text and used a readable parent ID as both the F4 actor and a foreign key. Command retry, history, delivery and ACK all depended on that ID. Replacing it with today's owner could authorize an old command after reassignment. The [writers and scoped queries](../../../server/audit_store.py) keep the original issuer distinct from the current owner. They must ship together with the schema and readers.

- [PrivateFields](../../../server/crypto.py) derives separate keys from the existing externally provided enrollment secret. AES-256-GCM binds the band to the child and the issuer to the audit ID, child, device and UTC timestamp. No new API fields or plaintext search index. Existing encrypted IP, old/new values, alias and command receipts are copied unchanged.
- F4 history needs a readable issuer after authorization. A deletion receipt needs only equality with the requesting parent, even after the independent 90-day audit purge. The [receipt reference](../../../server/deletion_refs.py) stores an HMAC over receipt digest, child, generation and issuer. The current parent must still own the child. Pending and completion-based retention remain unchanged.
- Randomized ciphertext and per-receipt proofs cannot serve as foreign keys to a text ID. The migration checks the old references before conversion. Scoped writes check the current parent role and ownership in the existing transaction. Command queries join the active device, child, current parent and matching audit timestamp before verifying the original issuer. Scope, device and receipt foreign keys remain. Future account removal and key rotation require review of these historical references.

## Lab handover

Use a disposable synthetic database with the original secrets and a single startup writer. Keep the existing enrollment key stable. It now protects historical fields as well as pairing and CSRF operations. A different key cannot authenticate those ciphertexts or reproduce issuer proofs. No rotation or fallback to plaintext is implemented.

| Configuration | Old user_version | Protected user_version | Tables | Columns |
|---|---:|---:|---:|---:|
| Enrollment | 6 | 9 | 20 | 106 |
| Parent authentication | 7 | 10 | 21 | 108 |
| Activity and deletion | 8 | 11 | 24 | 121 |

1. Use the existing [Lab factory](../../../server/app.py) with the intended configuration. The [updated operator CLI](../family-onboarding/README.md) supports both protected versions 10 and 11. The optional modules remain gated by their keys. Downgrades are rejected. The old schema definitions are required to reproduce and upgrade old snapshots. Do not edit the version header by hand.
2. [Migration code](../../../server/private_schema.py) compares table definitions and checks for extra indexes or triggers before replacing tables. SQLite FK enforcement is suspended only on the private rebuild connection. It checks links before and after conversion and restores enforcement even on exceptions. The transaction includes verification of legacy deletion references and removal of unbound child sessions when entering the activity schema.
3. A failure before commit rolls back DDL, rows and version. Inspect mismatched schema or restore the correct Lab configuration before retrying. A busy WAL checkpoint occurs **after** commit and stops startup. Close other database users and retry with unchanged keys. Reopen verifies the protected schema and retries the checkpoint without encrypting the rows again.

## Reproduction and results

Local tests ran at 11:43–12:03 UTC on macOS 26.6 arm64 build 25G72, CPython 3.14.5, SQLite 3.54.1 and pytest 9.2.0. Disposable synthetic files, reserved test domains, real HTTPS/WSS loopback and synthetic command effects only.

| Check | Observed result |
|---|---|
| RED on the original implementation | Six populated upgrades retained text age bands. One invalid legacy issuer passed through. The HTTPS command test observed readable issuers. Eight intended failures. |
| First GREEN | 14 crypto and migration cases passed. 100 focused unit, contract and integration cases passed after connecting all four F4 writers and their readers. |
| Schema drift and rollback | Five negative controls initially failed. Two extra columns, an unexpected index, a trigger and a false protected version are now rejected. A fault after both profile and audit rebuilds restored the old rows, schema, FK mode and version. All 14 then-current migration cases passed. |
| Live storage | A unique synthetic age label was visible in the original DB and an updated value was visible in the original WAL. After upgrade and truncation the label was absent from the DB, live WAL and SHM files. Scope IDs still exist where needed for joins. No claim of forensic erasure. |
| Receipt failure | The first full suite passed 572 with 38 skipped. An additional invalid v7 deletion ciphertext then exposed a late failure that left user_version 11. Moving backfill inside the transaction restored v7 and the original session, issuer and age rows. The valid v7 case recovers pending receipts after audit purge and denies a different owner. |
| Recovery and provisioning | A held reader made checkpointing fail after commit. Closing the reader and retrying preserved both ciphertexts byte for byte and truncated the WAL. The interactive provisioning tool rejected v7 and created one synthetic parent on v10 without printing the password. |
| Final GREEN | 141 targeted tests passed in 40.06s. Full suite passed 575 with 38 skipped in 90.96s. No failures or warnings. Skips cover ten browser cases without a matching executable on PATH, two Linux browser cases and 26 Windows-specific cases. |
| Structural checks | 21 changed Python files, at most 336 lines per file and 36 lines per function or method by AST span. No static Server import cycles found among 61 modules. 90 distinct task IDs, T005/T006 checks unchanged. A09 remains open. |

Run the focused suite from the repo root. Full local command was `python -m pytest -q -p no:cacheprovider --tb=short`. The prior 573-pass run also used `-rs` to review the same 38 skips.

```sh
python -m pytest -q -p no:cacheprovider --tb=short \
  tests/unit/test_crypto.py tests/contract/test_field_migration.py \
  tests/integration/test_commands.py tests/integration/test_audit.py \
  tests/integration/test_dashboard_policy.py tests/integration/test_deletion_receipt_lifecycle.py \
  tests/integration/test_deletion.py tests/integration/test_requests.py \
  tests/integration/test_parent_auth.py tests/integration/test_enrollment.py \
  tests/contract/test_privacy_inventory.py tests/contract/test_migration_integration.py \
  tests/contract/test_schema.py tests/unit/test_parent_password.py tests/integration/test_retention_lifecycle.py
```

Git blobs for reproduction include [migration](../../../server/private_schema.py) `cbbc9befbd8c4a31fd9577e6faafd6e2db63b10c`, [migration tests](../../../tests/contract/test_field_migration.py) `495c93f5752a550307e4dd0e173c66243de4fb40`, [crypto tests](../../../tests/unit/test_crypto.py) `5c32270d39496768797d6dbaee6160832d4f6e36`.

Acceptance remains partial. The test does not certify all data sinks, global nonce uniqueness, operator key custody or rotation, an authorized Windows client, Agent DPAPI/ACL, independent review, PQG or release. No new task or design approval is claimed.

## Verified revision and CI

The branch head and all 29 changed GitHub blobs matched [428135d](https://github.com/techeback-ctrl/OpenGuard/commit/428135d26614a8ba73e3c65c09fa814720ab5291), tree `234a34fe5cc1cd5402bdb5a8699e840facafa1c9`. Existing push workflows ran automatically on 2026-12-12. No manual dispatch or deployment.

| Workflow at 428135d | Observed result |
|---|---|
| [Foundation regression](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48973392551/job/150629145201) | SUCCESS. Isolated Ubuntu regression, 587 passed and 26 skipped in 171.48s. |
| [Windows SCM lifecycle Lab](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48973392531/job/150629145321) | SUCCESS. Six passes across service lifecycle, recovery, quota, DNS and product bootstrap on the hosted runner. |
| [Windows native foundation](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48973392523/job/150629145312) | SUCCESS. 341 loopback tests passed in 2304.53s. All focused steps passed, including three repetitions each of UI, quota timing and WSS lifecycle. The whole job took 48m23s of its 50-minute limit. |

The focused Windows selections overlap with loopback. Do not sum their counts. These runners use Windows Server 2022. Windows 10/11 client acceptance remains open. GitHub annotated the pinned checkout and setup-python actions for their Node 20 target and execution on Node 24. No workflow, permissions or timeout edits were made.

For provenance, [Windows at aed3e9f](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48967598131) was cancelled by a newer push. The later [c649404 run](https://github.com/techeback-ctrl/OpenGuard/actions/runs/48968895726/job/150614981570) finished successfully with 340 loopback passes before the migration push. The earlier intermittent DNS/WSS close did not recur in 20 separate local `python -m pytest -q -p no:cacheprovider --tb=short tests/integration/test_dns_network.py::test_live_dns_safe_lock_and_https_routes` runs at 428135d. Root cause remains unconfirmed. ACK criteria were unchanged.

## Cross-revision replay

An additional one-time local check used separate processes with `server/` and `shared/` extracted by `git archive` at eef7cb2, then 428135d twice. The same disposable SQLite file went through 8 → 11 → 11. Random synthetic credentials and keys stayed in the test processes. No listener, production data or Agent effects were used.

1. At eef7cb2, seed two synthetic parent sessions, pair one device, publish a policy, approve an extra-time request and leave its ADD15 command offered but unacknowledged. Create a pending deletion receipt.
2. Read the authorized parent and device entries and compare the SHA-256 digest of their canonical JSON at each revision. All four entries (policy, command, request and deletion) matched. The other parent was denied audit, receipt and command access throughout. The pending receipt and published version remained unchanged.
3. At 428135d, verify the encrypted age round trip and absence of its plaintext canary in the database. Confirm the previously offered command and repeat the identical ACK after reopen. Both ACKs returned 200, the original receipt matched and no command was reoffered. SQLite integrity and foreign-key checks passed at all three opens.
