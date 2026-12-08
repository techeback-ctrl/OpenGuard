# DESIGN.md — OpenGuard Kids · Calm Family Workspace
Version: UX v0.1 (handoff proposal, 2026-12-08). Product baseline: Constitution v0.1.34, design commit 3a8a3f0, handoff commit 8b513d8. This is a UI/UX specification for Designer and QA, not new functional requirements, toolkit selection or evidence of implementation. Owner design review pending for these new visual choices. See [screen catalog](docs/design/SCREENS.md), [use cases](docs/design/USE-CASES.md), [QA mapping](docs/design/QA-MATRIX.md), [AGENTS.md](AGENTS.md).

## 1. Reference and intent
Primary inspiration: [Basecamp DESIGN.md analysis](https://github.com/VoltAgent/awesome-design-md/blob/7bbe41f49bf73c902d5825b4374976c3be3f3f62/design-md/basecamp/DESIGN.md), analyzed by getdesign.md, source https://getdesign.md/design-md/basecamp, reference license https://getdesign.md/license. Also examined [Intercom](https://github.com/VoltAgent/awesome-design-md/blob/7bbe41f49bf73c902d5825b4374976c3be3f3f62/design-md/intercom/DESIGN.md) and [Loom](https://github.com/VoltAgent/awesome-design-md/blob/7bbe41f49bf73c902d5825b4374976c3be3f3f62/design-md/loom/DESIGN.md). We adopt the idea of calm paper-like workspaces, a single blue action accent, restrained marker-like warning backgrounds and plain language; create original tokens/layout, no copied brand assets, proprietary fonts, code or third-party design file. Not affiliated with Basecamp.
- Parent: clear hierarchy, manage a selected child/device, evidence before success. No surveillance aesthetic.
- Child: friendly, age-appropriate Vietnamese, no shame, no competitive scoring, no fake operating-system messages. Make "why", "who set rule", "when", "what I can do" obvious.
- Status UI: visible actual tray presence per I-01, startup notification, distinct transient notices and persistent status. Never design hidden monitoring, simulated OS lock or irreversible barrier to NT6. No native implementation yet.
- Light-first MVP; respect Windows high contrast, zoom and reduced motion. Full custom dark theme is not assumed mandatory. Original functional design/Constitution/PRIVACY.md and approved Q/SC decisions override this UX proposal if conflict.

## 2. Tokens
All values proposed. CSS px for web; Windows DIPs at 100% scaling. No library/toolkit decision (A01 remains open). Local system fonts only; no tracking pixels or external font calls.

| Token | Hex | Role |
|---|---|---|
| primary | #1759B7 | Primary CTA / links |
| primary-hover | #124A98 | Hover/pressed |
| on-primary | #FFFFFF | On primary |
| canvas | #F4F7F4 | Page |
| surface | #FFFFFF | Content |
| ink | #20343D | Text |
| muted | #52666F | Secondary text |
| border | #CBD7D4 | Structural hairline |
| control-border | #758982 | Input boundary |
| selected | #E9F1FC | Selected / info background |
| success | #187447 | Valid/confirmed |
| success-bg | #E7F4EA | Status background |
| warning | #754608 | Warning text |
| warning-bg | #FFF2C7 | Time warning/offline |
| danger | #A32929 | Error/destructive |
| danger-bg | #FBE9E7 | Error/restricted surface |
| focus | #1759B7 | 2px focus ring + 2px offset |
| chart-neutral | #91A6AE | Secondary series only with label/pattern |

Do not use green/red alone, never use success green for pending. Pair icon + explicit state label. Verify WCAG 2.2 AA text contrast >=4.5:1 (large >=3:1), nontext controls >=3:1, actual rendered states incl high contrast; decorative borders not control boundaries. These are proposed UX review targets, not replacement for existing gates. Check all combinations incl disabled/read-only, focus and error. No gradients, glass, heavy shadows or multicolor status decoration.

## 3. Type and layout
Font Segoe UI (Windows), system-ui fallback; 400/600/700. Vietnamese diacritics required. Page 28/36, section 20/28, body 16/24, label 14/20, helper 13/20, metric 32/40, child quota 48/56, child body 18/28; tabular digits for timer/count. Never truncate critical reason, actor, error or expiry. Numerals and date examples synthetic. Use 4,8,12,16,24,32,48 spacing. Radius 8 inputs/buttons, 12 cards, 16 child hero; 1px borders, modest shadow only popover/dialog. Touch/action target >=44×44, child primary >=48 high; keyboard operability on all controls. No icon-only destructive actions.
Parent desktop >=1024px: 224px left nav + top context bar, 24px gutters, 12-column main grid, content max 1280. Tablet 768–1023: compact nav and two-column cards. Mobile 320–767: single column, menu with text labels, sticky context not covering content, no page-wide horizontal scroll; table rows become labeled cards; schedule day tabs + 48 slots/list, no tiny 7×48 grid on mobile. Desktop 7×48 matrix is an overview; offer equivalent keyboard-accessible per-day slot editor with full-size controls on desktop too. Windows Child Dashboard target 800×600 with resize/scroll at 640×480; native popup target 420–480 wide, fit work area, never obscure OS emergency paths. Test 100/125/150/200% DPI and 200% zoom. Use actual OS tray icon in native build; mockup is not proof of visibility.
Navigation: Parent Overview, Devices, Time, Apps & Web, Requests, Reports, Privacy, Account. Child Today, Report, Requests, Rules/Privacy. Do not add admin surveillance UI. Parent selected child and device always visible for mutation; reports may choose "all devices" and must label aggregate device minutes. Child only own authorized scope.

## 4. Components and interaction contract
| Component ID | Specification |
|---|---|
| CMP-01 ScopeHeader | Child/device selection, freshness, policy desired/applied revision; hide other family data from child |
| CMP-02 StateLabel | Icon + text + semantic token; online does not mean applied; show last sync absolute UTC+7 |
| CMP-03 QuotaMeter | Used/limit/remaining with text, per-device; current day, no negative or fake values; grace separate timer |
| CMP-04 ActionButton | Primary/secondary/danger, hover/focus/loading/disabled, reason when unavailable, protect duplicate submit; success only actual confirmation |
| CMP-05 ConfirmDialog | Exact device/child + effect + reversibility + cancel default for destructive action; keyboard focus trap/return; no NT6 override |
| CMP-06 CommandReceipt | Pending/confirmed effective state/expired/failed/unknown; requested vs actual, timestamp; never auto-repeat grant after lost ACK |
| CMP-07 PolicyEditor | Current revision, draft, save, pending propagation, applied/error/409 conflict; visible NT6 immutable exceptions; no secret fields |
| CMP-08 WeekSchedule | 7×48 half-hour slots, day labels and accessible per-cell toggles; mobile per-day list; no forced drag-only |
| CMP-09 DataTable | Header labels, pagination, empty/loading/error/stale, responsive stacked rows; no hidden or sensitive fields |
| CMP-10 ReportChart | Unit labels (minutes of devices / observed DNS queries), textual table, date range, filters, accessible alternative |
| CMP-11 AlertPanel | What happened, why, actor, time, next action; safe links visible; persistent if needed, no reliance on color |
| CMP-12 RequestCard | Structured request type, target, state, reply; no unapproved free-text or full URL collection |
| CMP-13 DeletionReceipt | Confirm scope, server and per-device ACK separately, countdown and pending status; no false completion |
| CMP-14 ConsentCard | Explain what managed/collected/not collected, consent action separate from pairing code, refuse/cancel safely |
| CMP-15 NT6Panel | School / 111 / OS emergency access; always available per safety scope; not a claim that external connectivity exists |
| CMP-16 TrayMenu | Real tray icon, open status/dashboard, request, policy freshness; no child privilege elevation |
| CMP-17 Field | Label + helper + validation, password masking and accessible toggle, keyboard/focus; no storing secrets in logs |
| CMP-18 EmptyState | Empty vs unavailable vs offline/stale, show retry where appropriate; never label missing data as zero |
| CMP-19 OptionalFeature | Clearly optional, hidden/disabled until authorized after MUST acceptance; not shipped as default |

## 5. State semantics and Vietnamese copy
Actual enforcement state, connectivity, consent/visibility, policy revision, command status and report freshness are independent axes; do not merge into one green status. Use server/agent-confirmed state, not optimistic UI. If unknown show "Chưa xác minh", not "Đã mở khóa". Examples:
- Online: "Đang kết nối · Đồng bộ lần cuối 14:20"; policy saved: "Đã lưu trên máy chủ · Chờ thiết bị áp dụng"; applied: "Thiết bị xác nhận v12".
- Offline valid: "Đang dùng quy định đã lưu · Có hiệu lực đến 11/12, 14:20"; expiry: "Quy định ngoại tuyến đã hết hạn. Đã ngừng hạn chế và ghi hoạt động mới" only when local actual state confirmed.
- Remote command: "Đã gửi · Chờ thiết bị xác nhận"; expired: "Lệnh hết hạn, chưa xác nhận thực thi"; uncertain ACK: "Chưa xác minh kết quả. Kiểm tra lại trạng thái"; manual unlock with zero quota: "Đã gỡ khóa thủ công. Thiết bị vẫn bị giới hạn vì hết giờ."
- Child warning: "Còn 5 phút"; grace: "Em có 60 giây để lưu bài"; Safe Lock: "Đã hết thời gian sử dụng" or actual schedule/manual reason; "Quy định do Phụ huynh đặt"; "Xin thêm giờ"; "Truy cập an toàn". No "Máy Windows đã khóa" or punitive copy.
- DNS/app block: app name or permitted registrable domain only, reason/actor and "Báo chặn nhầm"; never URL path, window title or fake network failure. Use structured request/approved metadata only.
- Deletion: "Máy chủ đã xóa · 1/2 thiết bị xác nhận"; offline pending, no fake 100%; countdown from event ts; "Xóa lịch sử không cấp lại thời gian". Child read-only.
- Safety: if NT6 not assured show "Không thể áp dụng hạn chế an toàn"; if lost actual icon visibility stop collection/restriction per I-01; cannot require nonexistent notification when UI invisible. Show safe stop explanation when surface is visible again; parent may show unknown until verified. No admin bypass or fake OS UI.
- Reports: "80 phút thiết bị", "32 truy vấn DNS quan sát được" not visits/time on site; no report parity promise if cache/pending differs. Empty "Chưa có dữ liệu hợp lệ"; stale "Dữ liệu đến…".

## 6. Delivery and design QA
Every frame name is Screen ID + variant + viewport (e.g. P04-pending-390). Keep IDs in Figma/artifacts and issue titles. [Screen catalog](docs/design/SCREENS.md) contains static vector references, variant instructions and linked UC IDs. Designer creates actual editable components/prototype later; no Figma file claimed. QA tests by UC + Screen + existing FR/AC/T, separates visual review from actual runtime. Screen/UC/CMP/UX check IDs are supplemental, not new formal FR/AC/T or changed thresholds. No product implementation, CI/deploy, P1 activation, gate pass or independent review in this handoff.
