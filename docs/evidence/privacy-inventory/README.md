# SQLite inventory evidence

The tables below describe the initial inventory at c649404. See [protected fields and the 6/7/8 to 9/10/11 upgrade](../private-fields/README.md) for the subsequent Lab change and remaining review limits.

## Server Lab, 2026-12-12 UTC

T076/T083, FR-030/AC-030, 2D.1-02 and the field documentation part of 2D.1-20. Baseline [e0ec0a3](https://github.com/techeback-ctrl/OpenGuard/commit/e0ec0a3526b24fa4d5938382ba2b207d63e1e57d). Local macOS 26.6 arm64 (25G72), CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. Disposable databases created by the actual FastAPI app factory without a listener. Synthetic keys and reserved test domains only.

The [contract tests](../../../tests/contract/test_privacy_inventory.py) compare SQLite table names, STRICT mode and column names and types with the [physical mapping](../../../PRIVACY.md#server-sqlite-columns-in-the-lab). They read the existing 80 logical Server entries, require their purpose, protection, access and lifecycle, and check coverage of the 69 K and five M fields. Six conditional entries remain subject to necessity review. The check does not approve technical fields or change any classification.

| Actual Server configuration | SQLite version number in user_version | Tables | Columns |
|---|---:|---:|---:|
| Enrollment | 6 | 20 | 106 |
| Parent authentication enabled | 7 | 21 | 108 |
| Full synthetic Lab with activity | 8 | 24 | 121 |

### Reproduction and results

- RED with `python -m pytest -q -p no:cacheprovider --tb=short tests/contract/test_privacy_inventory.py -k fresh`. Four failures, five deselected. Real tables were present without a physical column mapping in the canonical inventory. The existing logical inventory parsed successfully.
- GREEN after documenting the mapping. Nine cases passed in 1.18s, including checks for an extra table, a missing ticket table, an unexpected generated column and two forbidden columns. Each negative control first verifies the unmodified schema.
- Additional checks for missing purpose, protection, access, lifecycle or mapping and invalid ActivityEvent changes yielded 16 passed and two failures. A missing section could return an empty mapping to a direct caller. The eighth-field check already rejected the field but lacked a specific diagnostic. Both now fail explicitly.
- Final targeted run with the same command without `-k fresh` passed 18/18 in 1.18s. Database sequences were 6→7→8, 6→8, 7→8 and 8→8, with foreign-key checks at each step. Full `python -m pytest -q -p no:cacheprovider --tb=short` passed 548 with 38 platform and browser skips in 89.39s. No errors or warnings. Test blob `7a74ab3caee107fe8b4d9c382e275307746d8ae4`, inventory blob `879c1b75dddca70b97a79e8ec80e7dc43737482b`.

### Remaining gates

FR-040/AC-040, T016/T027 remain open. At the baseline, [audit_entry.actor](../../../server/schema_aux.py#L57) is a plaintext parent identifier used in ownership queries, and [child.age_band](../../../server/schema.py#L20) is a required text slot populated with plain synthetic labels. Both logical fields carry the ENC requirement. Keep historical integrity and scoped authorization through any approved migration. No real database was accessed or changed.

The Server currently uses SQLite statements. No SQLAlchemy model coverage is claimed for 2D.1-01. Other limits include nested payloads, lifetimes and cleanup, actual encryption, WAL/SHM and other sinks, Agent storage, API/IPC, infrastructure, Windows client and independent review. PQG and formal task/AC acceptance remain open.
