# Independent review packet — T002 (PENDING, not signed)

Baseline b067d555007b9a2d0be461dcaa1d4010c82d74d0; evidence commit containing this file plus latest actual candidate lock digests below. Reviewer must be a separate qualified person/agent under existing reviewer rule, not the implementer declaring self-review independent. Owner signs only after required evidence. Review of risk is not a waiver of a mandatory gate.

## Inputs and integrity

- [Dependency run](../t002-runner/run-48273938657/README.md), [cryptographic run](../t002-privacy-provenance/README.md), [residual risk matrix](residual-risk.json).
- Server/runtime lock Git blob 9c5ad92edb6b0855dd73ac5ad310a1e8c01763d3; agent/runtime 48e531c16bb730cb479513dda387964e922712c9; server/tooling 225fd8e7a049f19ce764a12ab17fe2081412ae27; agent/tooling b522907c69b83652c326b9260b5a20bcf42c2089. Git object IDs identify exact lock contents, package SHA-256 values are inside locks.
- 17 available publish attestations verified in prior actual run; 11 missing entries remain unverified. Compare each exact wheel with current registry, signed evidence where available, source/release and known-advisory audit; review tool trust root separately.
- Assess dependency coverage including WSS transport gap; privacy factory ASGI evidence not wire acceptance.

## Package decision worksheet (all pending)

For each exact version/hash row below, reviewer chooses REQUIRE MORE EVIDENCE / PROPOSE KEEP WITH documented controls consistent with gates / REPLACE through approved change control. No blanket exemption or approval to install. Reassess after digest/version/source/advisory changes. Duplicate Pygments target entries require scope-specific coverage, may share source review.
| Target | Package/version | Proposed disposition | Reviewer finding/evidence | Owner decision |
|---|---|---|---|---|
| server/runtime | annotated-doc 0.0.7 | PENDING | PENDING | PENDING |
| server/runtime | annotated-types 0.8.0 | PENDING | PENDING | PENDING |
| server/runtime | fastapi 0.166.0 | PENDING | PENDING | PENDING |
| server/runtime | h11 0.16.0 | PENDING | PENDING | PENDING |
| server/runtime | opentelemetry-api 1.46.1 | PENDING | PENDING | PENDING |
| server/runtime | pydantic-core 2.50.5 | PENDING | PENDING | PENDING |
| agent/runtime | psutil 7.2.2 | PENDING | PENDING | PENDING |
| agent/runtime | pywin32 312 | PENDING | PENDING | PENDING |
| server/tooling | pygments 2.21.0 | PENDING | PENDING | PENDING |
| agent/tooling | colorama 0.4.6 | PENDING | PENDING | PENDING |
| agent/tooling | pygments 2.21.0 | PENDING | PENDING | PENDING |
See risk matrix for digest and alternatives. Higher-priority native code: obtain binary inspection/credible source-build evidence; pure Python: compare full wheel source/payload with versioned source, inspect unexpected entry points, scripts or native payload, no install during static review. Record limitations; evidence does not imply safety solely from origin. Review actual audit scope and time (refresh before lab). Review candidate dependencies against least privilege/data minimization; do not accept unauthorized exporter/SDK or unnecessary extras.

## Review receipt (blank)

Reviewer name/role and independence: PENDING  
Reviewed commit and lock hashes: PENDING  
Reviewer evidence IDs/links: PENDING  
Per-package disposition and residual risks: PENDING  
Transport dependency / actual wire TLS and WSS evidence disposition: PENDING  
Privacy/egress/log evidence and existing gates: PENDING  
Windows 10/11 client lab approval/receipt: PENDING  
Outstanding corrections: PENDING  
Independent decision (PASS/FAIL/BLOCKED with reasons): PENDING  
Owner decision and date: PENDING  

No signature implied. If any mandatory evidence missing or fails, leave corresponding gate/task OPEN. No self-approval or closure by editing checkbox.

## Current candidate delta (2026-12-09, all independent decisions still PENDING)

Review [network transport receipt](../t002-network-transport/README.md), [current Linux runtime lock](../t002-network-transport/server/runtime/requirements.lock) and [current Windows runtime lock](../t002-network-transport/agent/runtime/requirements.lock); corresponding tooling locks in the same evidence folder. One shared universal wheel websockets 17.4, SHA-256 c6bd2c9781915592b209160d0f017d4c7c82ad53075e6b0c24d2a89299e7f9e9, added to two profiles; no earlier runtime pin changed. Actual publisher verification and two negative controls passed. This new artifact still requires reviewer disposition for compatibility/data boundary/lock selection; previous 11 missing-attestation rows remain PENDING. The prior base WSS dependency gap is addressed for tested synthetic Linux transport only: actual HTTPS TLS 1.2/WSS TLS 1.3 with negative checks in loopback namespace. No product/Windows native acceptance; no reviewer or Owner signature. Update reviewed lock hashes and evidence IDs to current exact candidate before any decision.


## Current authoritative handover pointer (2026-12-09)

Historical checklist/lock references above retained as evidence. For the next actual review/lab use [consolidated readiness receipt](../t002-readiness-consolidation/README.md), [residual decisions](../t002-readiness-consolidation/RESIDUAL-DECISIONS.md) and [current Windows client runbook](../t002-readiness-consolidation/WINDOWS-CLIENT-RUNBOOK.md). Do not execute the older base-lock commands. All approval and execution fields remain pending; no gate waived.
