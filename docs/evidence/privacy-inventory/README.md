# SQLite inventory evidence

## Yêu cầu chưa xác nhận trong Core

[Bài kiểm kê mới](../../../tests/contract/test_agent_inventory.py) đối chiếu [bốn DB, mười bảng STRICT và 25 cột](../../../PRIVACY.md#agent-sqlite-columns-in-the-lab). So với ảnh chụp bên dưới, chỉ thêm `pending_request` trong `runtime/outbox.db`. Một hàng gồm `slot` và `sealed` giữ mốc tạo và đúng bốn trường ban đầu khi cần khôi phục. Bộ thử còn tìm UUID và tên ứng dụng của yêu cầu mẫu trong cả 12 tệp DB, WAL, SHM đang mở. Không tìm thấy hai giá trị ở dạng rõ tại thời điểm đọc. Chưa xác minh dấu vết trên đĩa sau khi xóa, DPAPI hoặc quyền của tài khoản Windows. [Lý do lưu, nâng cấp và thử lỗi](../child-request-approval/README.md#khôi-phục-yêu-cầu-chưa-xác-nhận).

## Agent Lab

Ngày 13-12-2026 giờ Việt Nam, từ [295d743](https://github.com/techeback-ctrl/OpenGuard/commit/295d74355c8c159ec846fd86b967cc0eda4fde3f) trên `codex/ogk-handover-19899db`. T076/T083, FR-030/AC-030, 2D.2-30 và T057/T065, FR-012/AC-012. Môi trường macOS 26.6 arm64 25G72, CPython 3.14.5, SQLite 3.54.1, pytest 9.2.0. Dữ liệu tổng hợp, không mở Service, pipe hoặc kết nối mạng trong [bài kiểm kê](../../../tests/contract/test_agent_inventory.py).

[Đối chiếu vật lý](../../../PRIVACY.md#agent-sqlite-columns-in-the-lab) dùng ProductRuntime, build_agent và các lớp ghi thật với phản hồi ghép nối, SID, ACL và cấp khóa Windows mô phỏng. Tạo bốn DB và ghi chính sách có chữ ký, lệnh, một sự kiện và một lô chờ. Kiểm tra chín bảng STRICT, 23 cột, các trường bên trong dữ liệu mã hóa và tham chiếu lô. Năm phép thử âm thêm DB, bảng, trường bị cấm, cột sinh hoặc view đều bị phát hiện sau khi xác nhận mẫu gốc hợp lệ.

Mở đồng thời từng DB để giữ WAL/SHM trong lúc ghi. Không thấy byte của access token, refresh token, fingerprint, tên ứng dụng, miền, khóa ký hoặc bốn khóa lưu trữ tổng hợp trong 12 tệp tại thời điểm đọc. Phép đo này chỉ kiểm tra các mẫu byte đã chọn. Không kết luận mã hóa toàn ổ, xóa tuyệt đối hay bảo vệ bộ nhớ.

[Outbox](../../../agent/sync/outbox.py) giờ kiểm tra UUID, generation trùng khớp với trạng thái trong giao dịch, cấu trúc và giới hạn 1–64 tham chiếu không trùng trước khi dựng lại lô. Khi metadata sai, không gửi, không ACK, giữ nguyên sự kiện để đối soát. Không thêm trường, bảng hoặc TTL.

| Bước | Kết quả |
|---|---|
| RED · `tests/contract/test_agent_inventory.py` | 13 lỗi và 2 đạt trong 0,77 giây. Sáu ca thiếu bản đồ vật lý. Năm lô sai không bị chặn đúng lúc. Hai lô khác bị lỗi khi giải cấu trúc hoặc truy vấn, thiếu chẩn đoán xác thực metadata. |
| GREEN · `tests/contract/test_agent_inventory.py tests/contract/test_privacy_inventory.py tests/unit/test_event_outbox.py tests/unit/test_retention_scheduler.py tests/integration/test_offline_sync.py tests/integration/test_deletion.py` | 114 đạt trong 18,85 giây. |
| Hồi quy · `-ra --tb=short --show-capture=no` | 626 đạt, 0 lỗi, 28 bỏ qua trong 117,88 giây. 26 ca cần Windows và 2 ca cần Linux cô lập. |
| [Cài lại wheel ngoại tuyến](../wheel-install/README.md) | Khớp 171 tệp. SHA-256 `bfbeba7601c0b389bf11b7da634a1851259f4aeba89ce976da28e92118d3bcb3`. Hai cảnh báo bỏ qua bytecode khi dùng -B. |
| Tĩnh | Hai tệp Python, tối đa 323 dòng/tệp và 25 dòng/hàm theo AST. `git diff --check` đạt. SHA-256 danh sách `shasum -a 256` theo đường dẫn là `912335c83cce226b661ceab38ad1dc931c1a59e6ff54eeb1961623b88a212b72`. |

Các đối số pytest trên dùng `python -B -m pytest -p no:cacheprovider -q`. Không chạy CI hay triển khai. Vẫn cần xác minh quyền SYSTEM/Standard User, DPAPI, khởi động lại, vòng đời khóa, API/IPC, lưu trữ ngoài DB, quyền gỡ, thời hạn dọn và review độc lập. Không đóng PQG hoặc task.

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
