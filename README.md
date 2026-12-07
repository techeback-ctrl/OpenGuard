# OpenGuard Kids — Spec Kit SDD starter overlay

**Current approval (2026-12-07):** II.9.1–II.9.10 APPROVED BY OWNER — PRINCIPLE AND DESIGN ONLY (2026-12-07, II-2D-FINAL-RATIFICATION). Whole Principle II and Constitution NOT RATIFIED; II.4 conditional on instructor confirmation; Q1–Q5 OPEN. No physical/wire schema, new TTL, provider or quota algorithm freeze; no Cloud Backup/Restore; Railway internal Logs/provider retention OUT OF SCOPE, OGK-controlled log sanitation and F4 audit remain. G1 overall CONDITIONAL/BLOCKED for dependent scope; G2/G3, AC-030, T076/T083 and 111 applicable 2D cases NOT RUN; 2D.4-17 OUT OF SCOPE — NOT PASS. No implementation, runtime test, official speckit-analyze, CI/deploy/release authorized.

Earlier dated approval snapshots are historical; prior II.9 pending/unapproved wording is superseded only as to principle/design approval. All other decisions and gates remain unchanged.

Bộ hồ sơ **draft** cho đồ án 7 tuần, 3 sinh viên, Windows 10/11 x64; không có mã ứng dụng. Được soạn theo các template Spec Kit và tài liệu v1.4.8 đã kiểm tra qua GitHub connector. **Specify CLI chưa cài/chạy trong phiên này** (môi trường không phân giải github.com). Hồ sơ đã commit lên nhánh `001-openguard-kids-mvp` của `techeback-ctrl/OpenGuard`. Nguyên tắc I và II.9 cấp nguyên tắc/thiết kế đã được Owner duyệt; xem [docs/decisions.md](docs/decisions.md). Chưa duyệt toàn bộ Constitution hoặc triển khai. Không ghi vào repository AI App Factory.

## Cài official Spec Kit bằng Codex
Tạo thư mục/repository riêng, cài uv/Python 3.11+ và Codex CLI; chọn tài khoản ChatGPT có quyền dùng Codex. Không tạo OpenAI API key. Việc xác thực Codex và quota là tùy tài khoản; chưa xác minh từ môi trường này.

```bash
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git@v1.4.8
specify version
specify init openguard-kids --integration codex
cd openguard-kids
```

Khởi tạo vào thư mục mới trước, rồi chép các file từ gói này vào thư mục vừa init; **review diff**, giữ scripts/skills do CLI cài, không ghi đè constitution đã có mà chưa review. Tạo branch `001-openguard-kids-mvp` và xác nhận feature path `specs/001-openguard-kids-mvp/` theo cấu hình Spec Kit. Không tự push/merge/deploy. Tài liệu `docs/source/` chứa bản trích xuất 8 trang và provenance; DOCX gốc chưa chuyển được lên repo. Không đưa lên repo công khai nếu chưa có quyền chia sẻ.

## Workflow in Codex chat (not terminal)
Dùng các skills đã được CLI cài. Xem prompts.md. Chúng chưa được gọi thực tế trong phiên này; các file là dự thảo đầu vào để review, không phải output đã chạy của official agent skills. Giữ ID và traceability; nếu skill tạo thư mục feature khác thì reconcile, không nhân bản spec hoặc đánh mất nguồn.

- Constitution: `.specify/memory/constitution.md`
- Spec / clarifications / plan / research / data-model / contracts / quickstart / checklist / tasks / traceability: `specs/001-openguard-kids-mvp/`
- Privacy: `PRIVACY.md`
- Source: `docs/source/`; evidence ledger: `docs/evidence/README.md`

Mọi MUST là phạm vi nghiệm thu. Q1–Q5 phải chốt, không dùng mô phỏng để báo native pass. Chỉ lab có đồng ý. Bắt đầu code sau review an toàn. Không kích hoạt CI/deploy tự động.

Official references: https://github.com/github/spec-kit/releases/tag/v1.4.8 ; https://github.com/github/spec-kit/blob/v1.4.8/docs/integrations/codex.md ; https://github.com/github/spec-kit/blob/v1.4.8/docs/reference/agentic-sdd.md ; https://github.com/github/spec-kit/blob/v1.4.8/docs/installation.md .
