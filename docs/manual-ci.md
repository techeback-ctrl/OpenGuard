# Manual CI — OpenGuard
Only `workflow_dispatch` on this branch. No automatic push, PR, merge or schedule trigger.
Do not run any workflow unless the owner explicitly requests it. Choose the current branch and exact scope in Actions.

| Workflow | Input / scope |
|---|---|
| Foundation regression | targeted + one existing tests/...py or pytest node ID; full-regression only explicitly; explicit legacy source/wheel/UI delivery jobs |
| Windows native foundation | targeted + exact test, or one of the seven native suites; all explicitly |
| Windows SCM lifecycle Lab | lifecycle, security, readiness, quota, dns, product, all |
| NT3 Acceptance | A03, A04, A05 or all |
| Lab release candidate packaging and isolated LAN | isolated-lan, runtime-provision, packaging (requires verified runtime producer), all |
| Patched Windows runtime qualification | single qualification chain |
| Runner smoke | single smoke check |

Targeted tests use the existing isolated Linux namespace or Windows loopback guard, pytest verbose and JUnit XML, and do not fall back to the full suite when the path is missing/invalid. Existing acceptance workflows keep their checks and evidence; historical one-shot RED controls can be explicitly enabled through historical_red where applicable. Group runs include their safety prerequisites.
NT3 artifacts and Windows Client gates are unchanged. No deploy/release. Workflows must be registered on the default branch for GitHub manual dispatch availability; this PR does not modify or merge main.
