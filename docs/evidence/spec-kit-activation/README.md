# T001 / QA06 — isolated official CLI check

## Đối chiếu task và bài kiểm thử

Ngày 12-12-2026 UTC, từ [0530f65](https://github.com/techeback-ctrl/OpenGuard/commit/0530f65b4d4186956dad96f82dd69da708d23abf) trên `codex/ogk-handover-19899db`. T001/QA06 và T086/T087, kiểm tra hồ sơ của FR/AC-001–044. macOS 26.6 arm64 25G72, CPython 3.14.5, pytest 9.2.0. Dữ liệu tổng hợp, không truy cập VM hoặc kích hoạt CI.

- Chạy bước chuẩn bị của skill Codex `speckit-tasks` 1.4.8 trong bản sao tạm. Kiểm tra 22/22 tệp theo manifest trước khi chép 11 tệp từ Git. Biến feature giống biên bản phía dưới. `.specify/scripts/bash/setup-tasks.sh --json` trả mã 0, đúng thư mục tuyệt đối, bốn đầu vào bổ sung và template khớp nội dung theo đường dẫn. SHA-256 template `b0f527d41e546af0c31903e04f9b20965b6b497b573792198f663a64ce128863`. Không có tệp hooks trước hoặc sau. Cả 11 đầu vào giữ nguyên sau lệnh, không sinh feature.json.
- Theo [prompt tinh chỉnh](../../../prompts.md), tích hợp thủ công vào [checklist hiện có](../../../specs/001-openguard-kids-mvp/tasks.md). Giữ nguyên tiền tố đầy đủ của từng dòng gốc gồm ID, checkbox, nhãn và nội dung. Bổ sung liên kết cho 80 thuộc tính của 15 thực thể vào 13 task hiện thực. Giữ nguyên tên logic và khoảng trắng. Có mục tiêu, phép thử độc lập, ví dụ chia fixture cho cả năm story và thứ tự tích hợp trong Plan. Không dùng template ghi đè dự án.
- Có 27 dòng MUST nhắc 24 tệp dự kiến chưa có. [Chỉ mục](../../../specs/001-openguard-kids-mvp/traceability.md) bổ sung 63 tệp thật cho 41 MUST. Tên tệp được kiểm tra bằng AST, phạm vi được đối chiếu với nội dung bài. Phần tùy chọn vẫn hoãn. [Báo cáo](../../report.md) ghi kết quả runtime theo revision, không thay thế video hay nghiệm thu.

| Bước với `python -B -m pytest -p no:cacheprovider -q` | Kết quả |
|---|---|
| RED · [tests/contract/test_delivery_trace.py](../../../tests/contract/test_delivery_trace.py) | Lần đầu 3 lỗi, trong đó một giả định sai về thứ tự AC theo số thay vì theo story. Sau khi sửa phép so sánh, 1 đạt và 2 lỗi đúng mục tiêu do thiếu chỉ mục và trích dẫn trường. |
| GREEN · cùng tệp | 3 đạt trong 0,17 giây. Kiểm tra hai chiều, đường dẫn thật và trích dẫn không dùng bí danh. |
| Hồi quy · `-ra --tb=short --show-capture=no` | 662 đạt, 0 lỗi, 28 bỏ qua trong 118,93 giây. 26 ca cần Windows, 2 ca cần trình duyệt Linux cô lập. |
| Kiểm tra tĩnh | 90/90 dòng checklist có đường dẫn hoặc thư mục đích. T005 và T006 giữ dấu đã xong. Tệp kiểm thử mới có 71 dòng, hàm dài nhất 20 dòng. SHA-256 `e319fb927c13a56aab05e39b630faf79c674ab7d029a7200bb0e3ded6e449e4b`. |

Phạm vi là tinh chỉnh và kiểm tra liên kết. Không có xác nhận Converged, reviewer độc lập hay thay đổi gate. Các kết quả chạy CLI ban đầu dưới đây thuộc lần kiểm tra trước.

## Lần cài CLI ban đầu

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
