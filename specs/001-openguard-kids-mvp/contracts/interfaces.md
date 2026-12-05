# Interface contracts (design draft)

Đề bài quy định các nhóm endpoint `/auth`, `/enroll`, `/policy`, `/events`, `/commands`, `/reports`, `/audit` và heartbeat/WebSocket. Các đường dẫn chi tiết dưới đây là đề xuất để review, không phải API đang chạy. Tất cả thao tác truy cập dữ liệu phải kiểm tra scope; state-changing session requests phải có CSRF; thiết bị dùng credential riêng.

| Method / route | Actor | Input / output semantic | Errors / acceptance |
|---|---|---|---|
| POST /auth/login | parent | login -> server session | 401/429, khóa tạm, cookie flags |
| POST /auth/logout | parent/child-view | CSRF -> revoke session | phiên cũ không dùng lại |
| POST /enroll/code | parent | selected child -> short-lived code + consent context | invalid scope denied |
| POST /enroll | lab device | code + device fingerprint -> device_id and tokens | expired/used denied |
| POST /auth/device/refresh | device | refresh credential -> new access | revoked/wrong device denied |
| POST /heartbeat | device | state, used quota, policy_version -> latest version, waiting command summaries | auth, scope; offline pending |
| GET /policy | device | identity -> verified versioned policy | mismatch/replay rejected by agent |
| PUT /policy/{device_id} | parent | revision-bound policy -> new version | 403/409; audit transaction |
| WS /commands | device | scoped command messages + ACKs, version notifications | no arbitrary commands; authenticated; replay/expiry |
| POST /commands | parent | lock/unlock/add15 (fixed allowlist) -> command_id/status | Q1 safety gate; under 5s online measured |
| POST /events | device | strict 7-field activity events + batch idempotency envelope | 400/409/429; dedup and deletion generation |
| POST /requests | child-view/device | structured request type and safe subject -> request ID | scoped; no raw free-text collection by default |
| GET /requests | parent/child-view | page, own scope -> pending and decided items | 403 on cross-scope |
| POST /requests/{id}/decision | parent | granted/denied + response -> status | no duplicate grant |
| GET /reports | parent/child-view | own child and range -> same aggregates | authorization, pagination |
| GET /audit | parent/child-view | scoped policy revisions -> old/new, actor, IP, ts | no credentials; IDOR denied |
| POST /children/{id}/delete-data | parent | explicit confirmation -> receipt | server deletion + pending offline ack |
| GET /deletions/{id} | parent | status -> pending/confirmed | no false completion |

## Cross-cutting
- HTTPS TLS1.2+; lab certificate validation/pinning; no insecure fallback. Token/session expiration as F5. Error bodies omit secrets and activity outside scope.
- No general remote shell or arbitrary process command. Only enumerated policy functions in authorized lab.
- No endpoint to capture content, keystrokes, screenshots or messages. Events cannot contain full URLs or titles. Local IPC is scoped to approved UI/service messages; threat model/review before enabling active restriction.
- Stable idempotency envelope is transport metadata, not additional ActivityEvent fields. Exact JSON schema and OpenAPI generated/validated during implementation; not claimed complete here.

## Local IPC boundary — I-01
Status UI và Child Dashboard là hai client Standard User trong phiên người dùng; Core Service LocalSystem. IPC cục bộ có xác thực/phân quyền, chỉ cung cấp trạng thái, quota, lý do, báo cáo/nhật ký đúng scope và yêu cầu có cấu trúc; không lệnh tùy ý/nâng quyền. Khi không thể hiển thị, không tiếp tục thu thập hoặc hạn chế. Trạng thái vận hành dùng heartbeat hiện có; không bổ sung ActivityEvent fields/types ngoài F3. Chi tiết schema IPC chờ thiết kế/kiểm thử lab.
