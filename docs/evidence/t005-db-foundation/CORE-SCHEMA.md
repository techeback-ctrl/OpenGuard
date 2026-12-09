# T005 — Core schema increment

Baseline: 5363e9cce090743c10a6944d87b1d80535071b9e. Actual local isolated Linux Python 3.13.5, SQLite 3.46.1, pytest 9.0.2. Only synthetic temporary SQLite files. Direct Git checkout failed DNS; the two existing contract source blobs were reconstructed and Git object SHA checked against the baseline (server/db.py 2ee782969bb6609b7e5ead1312a7757721fe2212; tests/contract/test_schema.py f0485499f4fdd0e01573067d685088bded01ccca).

- RED: empty MIGRATIONS, 27 failed (0.27s); GREEN 27 passed (0.27s).
- Additional RED (policy rollback and generation without cutoff): 2 failed, 31 passed (0.34s).
- Final GREEN: `python -m pytest -q tests/contract`: 33 passed (0.30s), 29 new and four baseline contract tests.
- Tested source blobs: server/schema.py f89b88473b893fd4ccff56131b039ef9d418c245; tests/contract/test_core_schema.py a1b5905e6ac2d085c4584760a2a50cb663c4826d. 93 and 130 lines respectively; all functions under 40 lines.
- Seven STRICT candidate tables; scoped composite foreign keys, exact seven activity columns and nine types, duration only for app_stop, opaque subject storage, immutable and increasing device policy revisions, monotonic deletion generation/cutoff and per-device receipt uniqueness. Scope linkage is not authenticated ownership enforcement.
- Physical choices for this lab increment: integer UTC epoch microseconds, opaque BLOB fields with minimum size checks, keyed 32-byte login lookup candidate, 336-bit schedule encoded as 336 binary characters, quota JSON object. No claim of encryption/authentication from BLOB or digest shape; synthetic placeholders only. Nested policy validation, actual AES-GCM, Argon2id, lookup/key lifecycle, policy lifecycle, retention and transactional anti-resurrection remain open. Do not use this schema with real data or as a frozen wire contract.
- Remaining logical Server entities: Enrollment, Session, DeviceCredential, ChildRequest, RemoteCommand, AuditEntry, DeletionReceipt. Receipt retention metadata, schema integration, independent review and complete repository regression remain pending. No task checkbox or product AC changed. No Windows client, CI, deploy or restriction execution.
