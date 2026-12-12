# T001 / QA06 — Spec Kit 1.4.8 và Codex

## Tích hợp vào checkout

**PARTIAL · T001/QA06 và T087.** Ngày 13-12-2026 giờ Việt Nam, từ [d23fcaa](https://github.com/techeback-ctrl/OpenGuard/commit/d23fcaa352259f37421858e5cafd251f591ed40e) trên `codex/ogk-handover-19899db`. Đây là công cụ cho IV.9 và IV.15, không có FR/AC sản phẩm nào được nghiệm thu. macOS 26.6 arm64 25G72, Python 3.14.5, pytest 9.2.0, Git 2.50.1, Codex CLI 0.167.0. Không có dữ liệu người dùng.

### Phạm vi và nguồn

Từ [lần cài trong thư mục tạm](#source-and-execution), kiểm tra lại upstream sạch tại `4ffb98d96e958f51492544e31a6edeee2f029cfd`. Đọc danh sách sau khi đối chiếu SHA-256 của cả hai manifest. Chỉ tạo tệp mới nếu đường dẫn chưa tồn tại, không đi qua symlink và nội dung đúng mã băm.

| Thành phần | Kết quả |
|---|---|
| [Manifest Codex](../../../.specify/integrations/codex.manifest.json) | 9/9 skill khớp. SHA-256 manifest `949b208db122373fd132229ad6354005e289619c26adbbe2f08aadaacef7fdb9`. |
| [Manifest dùng chung](../../../.specify/integrations/speckit.manifest.json) | 13/13 tệp khớp. SHA-256 manifest `e44ad22d8ec7758c2f4190f06b6d966a23e1edc18541188e786d2d4273c494fe`. Sáu tệp Bash có quyền thực thi. |
| Cấu hình và giấy phép | Hai manifest, hai tệp cấu hình, mã băm template gốc và [giấy phép MIT](../../../.specify/LICENSE). Tổng cộng 28 tệp, 247.741 byte. SHA-256 danh sách `shasum -a 256` xếp theo đường dẫn bằng `LC_ALL=C` là `75e49814dd26f6bdcee06d9a90288301f8f6f952a1b3da5200d277f49ef41ff1`. |
| Hồ sơ đã duyệt | Không chép thư mục specs hoặc Constitution từ bản tạm. SHA-256 Constitution dự án `1b86497c739b3a4642cb6b24ada85440877c565e1e1de4bf3c51cce87d969146`. Tệp `.constitution-template.json` chỉ định mã băm của mẫu gốc. |

Theo V.8, `common.sh` (974 dòng), `create-new-feature.sh` (510 dòng) và `markdown_sections.py` (hàm dài nhất 87 dòng) là công cụ bên thứ ba nguyên bản được đối chiếu bằng manifest. Quy tắc LF trong [thuộc tính Git](../../../.gitattributes) chỉ áp dụng cho bộ công cụ, tránh thay đổi mã băm khi checkout có chuyển đổi CRLF. Chưa thử Git trên Windows Client.

### Kiểm tra tại thư mục gốc

1. RED với [kiểm thử bản cài](../../../tests/contract/test_spec_kit_checkout.py) cho hai lỗi do thiếu `codex.manifest.json`. GREEN với cùng tệp và [đối chiếu hồ sơ](../../../tests/contract/test_delivery_trace.py) đạt 5/5 trong 1,65 giây. Chạy lại sau khi cập nhật liên kết hồ sơ đạt 5/5 trong 0,41 giây. Tệp kiểm thử mới có 84 dòng, hàm dài nhất 18 dòng, SHA-256 `9392031ad82ab10dab1ba3d322653517aac34daeffad6ae6d91a298aa99364ac`.
2. `specify integration list` trả về Codex đã cài và là mặc định. Dùng [lệnh tại thư mục gốc](../../../README.md#kiểm-tra-spec-kit-trong-checkout) cùng `.specify/scripts/bash/setup-tasks.sh --json`. Cả ba lệnh Bash trả mã 0. Trường BRANCH trả về tên feature `001-openguard-kids-mvp` dù nhánh Git là nhánh bàn giao. Đúng đường dẫn tuyệt đối của spec, plan, tasks, bốn tài liệu bổ sung và nội dung template. Khi yêu cầu tasks, danh sách có thêm tasks.md.
3. Trước khi cập nhật trạng thái bằng tay, `git diff --exit-code HEAD -- .specify/memory/constitution.md specs` trả mã 0. Cả 11 tệp đầu vào giữ nguyên qua các lệnh. Không sinh feature.json, hook, extension hay workflow. Phần tài liệu sau đó chỉ thêm trạng thái và liên kết trong tasks và traceability, giữ nguyên 90 dòng checklist.
4. Kiểm tra bằng `codex app-server --stdio` cục bộ với HOME và CODEX_HOME tạm biệt lập. Chỉ gửi `initialize`, `initialized` và `skills/list` với thư mục checkout và `forceReload=true`. Cả 9 skill đều có `scope=repo`, `enabled=true`, đường dẫn khớp manifest, không lỗi đọc, tiến trình kết thúc mã 0. CLI cảnh báo không tạo bí danh PATH trong thư mục tạm. Không gửi prompt, không cần API key hoặc xác thực người dùng. Phép này chỉ chứng minh Codex tìm thấy skill.

**Hồi quy.** `python -B -m pytest -p no:cacheprovider -q -ra --tb=short --show-capture=no` đạt 999, lỗi 0, bỏ qua 28 trong 166,60 giây. Trong đó 26 bài cần Windows và hai bài DNS cần trình duyệt Linux cô lập. Không chạy CI.

**Giới hạn.** Không chạy lại init trên checkout. Chưa có bằng chứng chạy Implement trên danh sách hiện hành. [Converge 1.4.8](../../../.agents/skills/speckit-converge/SKILL.md) yêu cầu bước này và sẽ ghi thêm ID khi còn thiếu chức năng. Giữ 90 ID theo chỉ đạo của Owner. Cần hoàn tất phân tích trên bản cuối, xử lý phát hiện và đối chiếu bằng chứng với reviewer. Không đánh dấu hội tụ, T001, QA06 hoặc T087.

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
