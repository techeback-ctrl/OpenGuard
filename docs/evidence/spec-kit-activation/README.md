# T001 / QA06 — isolated official CLI check

On 2026-12-12 at 11:36–11:38 UTC the [2026-12-08 DNS failure](../pre-development-2026-12-08/README.md#3-p1--official-spec-kit-activation-blocked) no longer reproduced. The input was [OpenGuard c649404](https://github.com/techeback-ctrl/OpenGuard/commit/c6494047ae3edb81f08517c814bb6e86e1acb2aa), Constitution v0.1.34 and the existing 001 feature. This is tooling evidence with no product FR/AC result.

## Source and execution

- macOS 26.6 arm64, build 25G72, CPython 3.14.5, Git 2.50.1, uv 0.10.0 and Codex CLI 0.167.0. PowerShell was absent. The test used Bash.
- The [upstream release](https://github.com/github/spec-kit/releases/tag/v1.4.8) annotated tag object `c205618db54b2b99ede5395386bc093dc430177b` pointed to [4ffb98d](https://github.com/github/spec-kit/commit/4ffb98d96e958f51492544e31a6edeee2f029cfd). The clean source checkout's `pyproject.toml` blob `cd51e7afce346b71d7382e8753a9a4a6eaf929bf` matched the earlier receipt. The tag was unsigned. This check establishes source identity only.
- In an isolated tool directory, `uv tool install --python /opt/homebrew/bin/python3.14 --from "$OGK_SPEC_WORK/upstream" specify-cli` succeeded. `uv tool list` reported `specify-cli v1.4.8`. `specify version`, `specify check` and `specify init --help` exited 0. Codex CLI was available.
- `specify init openguard-kids --integration codex --script sh --non-interactive` exited 0 in a fresh scratch directory. `specify integration list` reported Codex as installed and default. SHA-256 checks matched all nine Codex skill files and 13 shared files against the generated manifests. The bundled SDD workflow was left idle.
- The sole overlap was `.specify/memory/constitution.md`, a 50-line placeholder. After reviewing the diff, the scratch overlay received the 402-line project Constitution and ten files in `specs/001-openguard-kids-mvp/` from `git archive HEAD`. All 11 files matched Git byte for byte after the checks. The temporary project had one feature directory.

## Feature check

Before the overlay the prerequisite check failed with exit 1. After the overlay, setting only `SPECIFY_FEATURE=001-openguard-kids-mvp` still failed with “Feature directory not found”. The [pinned resolver](https://github.com/github/spec-kit/blob/v1.4.8/scripts/bash/common.sh) needs an explicit directory or a local feature pointer. In the initialized scratch project these commands both exited 0.

```sh
export SPECIFY_FEATURE_DIRECTORY=specs/001-openguard-kids-mvp
export SPECIFY_FEATURE_NO_PERSIST=1
.specify/scripts/bash/check-prerequisites.sh --json --paths-only
.specify/scripts/bash/check-prerequisites.sh --json --require-spec --require-tasks --include-tasks
```

The first result identified `001-openguard-kids-mvp` and resolved spec.md, plan.md and tasks.md in that directory. The second listed research.md, data-model.md, contracts/, quickstart.md and tasks.md. No feature.json was persisted.

T001/QA06 remain open for integration into the working checkout, agent execution and applicable review. No API key, account entitlement check, agent invocation, official analyze/converge, product acceptance or T087 result. Keep the approved Q1–Q5 decisions and existing task IDs. Do not regenerate the project from the template.
