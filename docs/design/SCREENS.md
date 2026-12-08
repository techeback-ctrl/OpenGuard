# Screen Catalog · OpenGuard Kids UX v0.1
Status: proposed design handoff, all mockups synthetic and static. No runtime claim. See [DESIGN.md](../../DESIGN.md), [Use Cases](USE-CASES.md), [QA Matrix](QA-MATRIX.md) and [baseline AGENTS.md](../../AGENTS.md).
## Navigation
Parent: P01 → P02 → P03/P04/P05/P06/P07/P08/P09/P10/P11/P12/P13; optional P14/P15 and group variant P05 after MUST. Child: C01 → C02 ↔ C03/C04/C05. Native Status UI S01 → S02/S03/S04/S05 → C02/C04 as permitted; S01 tray visibility is actual OS requirement, not the mockup.
Parent mutations require selected authorized child/device and actual Server enforcement. Reports can aggregate all devices, never controls. Child view is read-only except structured requests/consent. Application admin uses restricted operational interfaces, not activity dashboard; native Windows admin stop/uninstall through normal OS, no new admin UI assumed.
## Screen index
| Screen | Surface | Name | Use Cases | Reference |
|---|---|---|---|---|
| [P01](#p01) | Parent | Đăng nhập | [UC01](USE-CASES.md#uc01) [UC20](USE-CASES.md#uc20) | [SVG](mockups/P01.svg) |
| [P02](#p02) | Parent | Tổng quan gia đình | [UC02](USE-CASES.md#uc02) [UC04](USE-CASES.md#uc04) [UC11](USE-CASES.md#uc11) [UC13](USE-CASES.md#uc13) [UC17](USE-CASES.md#uc17) | [SVG](mockups/P02.svg) |
| [P03](#p03) | Parent | Ghép đôi thiết bị | [UC02](USE-CASES.md#uc02) | [SVG](mockups/P03.svg) |
| [P04](#p04) | Parent | Điều khiển thiết bị | [UC04](USE-CASES.md#uc04) [UC07](USE-CASES.md#uc07) [UC11](USE-CASES.md#uc11) [UC12](USE-CASES.md#uc12) [UC16](USE-CASES.md#uc16) | [SVG](mockups/P04.svg) |
| [P05](#p05) | Parent | Hạn mức thời gian | [UC05](USE-CASES.md#uc05) [UC06](USE-CASES.md#uc06) [UC18](USE-CASES.md#uc18) | [SVG](mockups/P05.svg) |
| [P06](#p06) | Parent | Lịch sử dụng trong tuần | [UC05](USE-CASES.md#uc05) [UC07](USE-CASES.md#uc07) [UC17](USE-CASES.md#uc17) | [SVG](mockups/P06.svg) |
| [P07](#p07) | Parent | Quy định ứng dụng | [UC08](USE-CASES.md#uc08) [UC12](USE-CASES.md#uc12) | [SVG](mockups/P07.svg) |
| [P08](#p08) | Parent | Website & SafeSearch | [UC09](USE-CASES.md#uc09) [UC12](USE-CASES.md#uc12) | [SVG](mockups/P08.svg) |
| [P09](#p09) | Parent | Yêu cầu của trẻ | [UC10](USE-CASES.md#uc10) [UC04](USE-CASES.md#uc04) | [SVG](mockups/P09.svg) |
| [P10](#p10) | Parent | Báo cáo sử dụng | [UC13](USE-CASES.md#uc13) [UC14](USE-CASES.md#uc14) [UC17](USE-CASES.md#uc17) | [SVG](mockups/P10.svg) |
| [P11](#p11) | Parent | Lịch sử thay đổi quy định | [UC14](USE-CASES.md#uc14) | [SVG](mockups/P11.svg) |
| [P12](#p12) | Parent | Quyền riêng tư & xóa dữ liệu | [UC15](USE-CASES.md#uc15) | [SVG](mockups/P12.svg) |
| [P13](#p13) | Parent | Tài khoản & thiết bị đã ghép đôi | [UC01](USE-CASES.md#uc01) [UC16](USE-CASES.md#uc16) [UC20](USE-CASES.md#uc20) | [SVG](mockups/P13.svg) |
| [P14](#p14) | Parent | Bảo mật hai lớp · BONUS | [UC20](USE-CASES.md#uc20) | [SVG](mockups/P14.svg) |
| [P15](#p15) | Parent | Thưởng thêm giờ · BONUS | [UC19](USE-CASES.md#uc19) | [SVG](mockups/P15.svg) |
| [C01](#c01) | Child | Ghép đôi và đồng ý | [UC02](USE-CASES.md#uc02) [UC03](USE-CASES.md#uc03) | [SVG](mockups/C01.svg) |
| [C02](#c02) | Child | Hôm nay của em | [UC03](USE-CASES.md#uc03) [UC06](USE-CASES.md#uc06) [UC07](USE-CASES.md#uc07) [UC10](USE-CASES.md#uc10) [UC11](USE-CASES.md#uc11) | [SVG](mockups/C02.svg) |
| [C03](#c03) | Child | Hôm nay em đã dùng gì | [UC13](USE-CASES.md#uc13) [UC15](USE-CASES.md#uc15) | [SVG](mockups/C03.svg) |
| [C04](#c04) | Child | Yêu cầu của em | [UC10](USE-CASES.md#uc10) | [SVG](mockups/C04.svg) |
| [C05](#c05) | Child | Quy định & quyền riêng tư | [UC03](USE-CASES.md#uc03) [UC14](USE-CASES.md#uc14) [UC15](USE-CASES.md#uc15) | [SVG](mockups/C05.svg) |
| [S01](#s01) | Status | Trạng thái khay hệ thống | [UC03](USE-CASES.md#uc03) [UC06](USE-CASES.md#uc06) [UC11](USE-CASES.md#uc11) [UC16](USE-CASES.md#uc16) | [SVG](mockups/S01.svg) |
| [S02](#s02) | Status | Cảnh báo & ân hạn | [UC07](USE-CASES.md#uc07) | [SVG](mockups/S02.svg) |
| [S03](#s03) | Status | Safe Lock | [UC04](USE-CASES.md#uc04) [UC07](USE-CASES.md#uc07) | [SVG](mockups/S03.svg) |
| [S04](#s04) | Status | Ứng dụng hoặc website bị chặn | [UC08](USE-CASES.md#uc08) [UC09](USE-CASES.md#uc09) [UC10](USE-CASES.md#uc10) | [SVG](mockups/S04.svg) |
| [S05](#s05) | Status | Ngoại tuyến / dừng an toàn | [UC11](USE-CASES.md#uc11) [UC16](USE-CASES.md#uc16) [UC21](USE-CASES.md#uc21) | [SVG](mockups/S05.svg) |

Additional responsive refs: [P02-mobile](mockups/P02-mobile.svg), [P06-mobile](mockups/P06-mobile.svg). Other parent views follow responsive rules in DESIGN.md; mobile frames for every view not yet produced. Designer creates missing variants using the specifications below. Reference SVGs are editable vectors, not Figma components or interactive app. All values fictitious. Mockup button labels do not authorize operations.

## Frame specifications

<a id="p01"></a>
### P01 — Đăng nhập
**Surface:** Parent · **Use cases:** [UC01](USE-CASES.md#uc01), [UC20](USE-CASES.md#uc20) · **Components:** CMP-17 CMP-04 CMP-11

![P01 Đăng nhập](mockups/P01.svg)

**Layout/behavior:** Nhập tài khoản và mật khẩu; không tiết lộ tồn tại tài khoản. Primary action label: Đăng nhập. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** empty, invalid, locked15m, session-expired, TOTP-optional. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p02"></a>
### P02 — Tổng quan gia đình
**Surface:** Parent · **Use cases:** [UC02](USE-CASES.md#uc02), [UC04](USE-CASES.md#uc04), [UC11](USE-CASES.md#uc11), [UC13](USE-CASES.md#uc13), [UC17](USE-CASES.md#uc17) · **Components:** CMP-01 CMP-02 CMP-03 CMP-10

![P02 Tổng quan gia đình](mockups/P02.svg)

**Layout/behavior:** Tóm tắt trẻ, thiết bị, quota và yêu cầu; thao tác phải chọn thiết bị. Primary action label: Xem thiết bị. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** loading, no-child, offline, unknown, all-devices-readonly. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p03"></a>
### P03 — Ghép đôi thiết bị
**Surface:** Parent · **Use cases:** [UC02](USE-CASES.md#uc02) · **Components:** CMP-01 CMP-14 CMP-17

![P03 Ghép đôi thiết bị](mockups/P03.svg)

**Layout/behavior:** Chọn trẻ được phép; mã 8 ký tự dùng một lần, 10 phút. Primary action label: Tạo mã mới. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** no-child, code-valid, used, expired, denied, pending-consent. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p04"></a>
### P04 — Điều khiển thiết bị
**Surface:** Parent · **Use cases:** [UC04](USE-CASES.md#uc04), [UC07](USE-CASES.md#uc07), [UC11](USE-CASES.md#uc11), [UC12](USE-CASES.md#uc12), [UC16](USE-CASES.md#uc16) · **Components:** CMP-01 CMP-02 CMP-03 CMP-05 CMP-06 CMP-15

![P04 Điều khiển thiết bị](mockups/P04.svg)

**Layout/behavior:** Tách lệnh yêu cầu và trạng thái hiệu lực; UNLOCK chỉ bỏ manual lock. Primary action label: Khóa ngay. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** online, manual-lock, quota-lock, schedule-lock, pending, expired, unknown-ACK, denied, partial-apply. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p05"></a>
### P05 — Hạn mức thời gian
**Surface:** Parent · **Use cases:** [UC05](USE-CASES.md#uc05), [UC06](USE-CASES.md#uc06), [UC18](USE-CASES.md#uc18) · **Components:** CMP-01 CMP-03 CMP-07 CMP-17 CMP-19

![P05 Hạn mức thời gian](mockups/P05.svg)

**Layout/behavior:** Quota độc lập theo thiết bị; ngày thường/cuối tuần, không reset số đã dùng. Primary action label: Lưu quy định. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** draft, invalid, conflict, saved-pending, applied, zero, optional-group. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p06"></a>
### P06 — Lịch sử dụng trong tuần
**Surface:** Parent · **Use cases:** [UC05](USE-CASES.md#uc05), [UC07](USE-CASES.md#uc07), [UC17](USE-CASES.md#uc17) · **Components:** CMP-01 CMP-07 CMP-08 CMP-15

![P06 Lịch sử dụng trong tuần](mockups/P06.svg)

**Layout/behavior:** 7 × 48 ô 30 phút; ngoài lịch không có ân hạn. Primary action label: Lưu lịch. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** draft, saved-pending, applied, conflict, outside-slot, mobile-day. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p07"></a>
### P07 — Quy định ứng dụng
**Surface:** Parent · **Use cases:** [UC08](USE-CASES.md#uc08), [UC12](USE-CASES.md#uc12) · **Components:** CMP-01 CMP-07 CMP-09 CMP-15

![P07 Quy định ứng dụng](mockups/P07.svg)

**Layout/behavior:** Danh sách theo tên và SHA-256; không đọc lịch sử path; NT6 bất biến. Primary action label: Lưu quy định. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** empty, allow, deny, invalid, conflict, pending, applied. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p08"></a>
### P08 — Website & SafeSearch
**Surface:** Parent · **Use cases:** [UC09](USE-CASES.md#uc09), [UC12](USE-CASES.md#uc12) · **Components:** CMP-07 CMP-09 CMP-15

![P08 Website & SafeSearch](mockups/P08.svg)

**Layout/behavior:** 6 nhóm, domain/subdomain, SafeSearch hỗ trợ; không nhập full URL. Primary action label: Lưu bộ lọc. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** default-categories, allow, deny, NT6-reject, invalid-domain, pending, applied. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p09"></a>
### P09 — Yêu cầu của trẻ
**Surface:** Parent · **Use cases:** [UC10](USE-CASES.md#uc10), [UC04](USE-CASES.md#uc04) · **Components:** CMP-01 CMP-09 CMP-12 CMP-05

![P09 Yêu cầu của trẻ](mockups/P09.svg)

**Layout/behavior:** Xin thêm giờ và báo chặn nhầm; phản hồi có trạng thái. Primary action label: Xem yêu cầu. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** empty, pending, approved, denied, duplicate, offline. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p10"></a>
### P10 — Báo cáo sử dụng
**Surface:** Parent · **Use cases:** [UC13](USE-CASES.md#uc13), [UC14](USE-CASES.md#uc14), [UC17](USE-CASES.md#uc17) · **Components:** CMP-01 CMP-09 CMP-10 CMP-18

![P10 Báo cáo sử dụng](mockups/P10.svg)

**Layout/behavior:** Đơn vị phút thiết bị và số truy vấn DNS; không suy diễn lượt truy cập. Chỉ snapshot đã đồng bộ theo kỳ/scope, last sync đã biết; không hiện số pending local của Child. Primary action label: Chọn khoảng thời gian. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** day, week, device, all-devices, empty, loading, stale, expired, deleted. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p11"></a>
### P11 — Lịch sử thay đổi quy định
**Surface:** Parent · **Use cases:** [UC14](USE-CASES.md#uc14) · **Components:** CMP-01 CMP-09 CMP-18

![P11 Lịch sử thay đổi quy định](mockups/P11.svg)

**Layout/behavior:** Ai, khi nào, IP nguồn, cũ/mới trong phạm vi quyền; không token. Primary action label: Xem chi tiết. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** empty, pagination, denied, stale, expired. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p12"></a>
### P12 — Quyền riêng tư & xóa dữ liệu
**Surface:** Parent · **Use cases:** [UC15](USE-CASES.md#uc15) · **Components:** CMP-05 CMP-13 CMP-09 CMP-11

![P12 Quyền riêng tư & xóa dữ liệu](mockups/P12.svg)

**Layout/behavior:** Xóa theo trẻ; hiển thị expiry/countdown và ACK mỗi thiết bị. Primary action label: Xóa lịch sử. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** before-confirm, confirm, server-deleted, pending-device, all-ACK, failed, no-regrant. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p13"></a>
### P13 — Tài khoản & thiết bị đã ghép đôi
**Surface:** Parent · **Use cases:** [UC01](USE-CASES.md#uc01), [UC16](USE-CASES.md#uc16), [UC20](USE-CASES.md#uc20) · **Components:** CMP-01 CMP-05 CMP-09 CMP-11 CMP-19

![P13 Tài khoản & thiết bị đã ghép đôi](mockups/P13.svg)

**Layout/behavior:** Thu hồi quyền thiết bị, đăng xuất; khác với xóa lịch sử. Primary action label: Thu hồi thiết bị. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** active, revoke-confirm, revoked-server, offline-pending, session-expired. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p14"></a>
### P14 — Bảo mật hai lớp · BONUS
**Surface:** Parent · **Use cases:** [UC20](USE-CASES.md#uc20) · **Components:** CMP-17 CMP-19 CMP-11

![P14 Bảo mật hai lớp · BONUS](mockups/P14.svg)

**Layout/behavior:** TOTP chỉ sau MUST; seed/QR không lưu trong log hay mockup thật. Primary action label: Xác minh mã. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** disabled-until-MUST, setup, verify, invalid, enabled. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="p15"></a>
### P15 — Thưởng thêm giờ · BONUS
**Surface:** Parent · **Use cases:** [UC19](USE-CASES.md#uc19) · **Components:** CMP-01 CMP-12 CMP-19

![P15 Thưởng thêm giờ · BONUS](mockups/P15.svg)

**Layout/behavior:** Phụ huynh xác nhận nhiệm vụ; cộng giờ một lần cho thiết bị đã chọn. Primary action label: Xác nhận thưởng. Keep selected authorized scope and distinct requested/applied state where applicable; validate all writes server-side. On mobile use single-column forms/cards.

**Required variants:** disabled-until-MUST, pending, approved, duplicate, expired. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="c01"></a>
### C01 — Ghép đôi và đồng ý
**Surface:** Child · **Use cases:** [UC02](USE-CASES.md#uc02), [UC03](USE-CASES.md#uc03) · **Components:** CMP-14 CMP-17 CMP-11 CMP-15

![C01 Ghép đôi và đồng ý](mockups/C01.svg)

**Layout/behavior:** Trẻ thấy rõ phạm vi, dữ liệu được/không được thu; đồng ý riêng. Primary action label: Đồng ý và kết nối. Use child-safe plain language, visible NT6 entry, no write controls outside approved requests/consent.

**Required variants:** code-invalid, expired, consent-refused, granted, no-network. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="c02"></a>
### C02 — Hôm nay của em
**Surface:** Child · **Use cases:** [UC03](USE-CASES.md#uc03), [UC06](USE-CASES.md#uc06), [UC07](USE-CASES.md#uc07), [UC10](USE-CASES.md#uc10), [UC11](USE-CASES.md#uc11) · **Components:** CMP-03 CMP-02 CMP-11 CMP-12 CMP-15

![C02 Hôm nay của em](mockups/C02.svg)

**Layout/behavior:** Quota, lý do, người đặt quy định, xin thêm giờ và NT6. Primary action label: Xin thêm giờ. Use child-safe plain language, visible NT6 entry, no write controls outside approved requests/consent.

**Required variants:** active, warning, grace, restricted, offline, expiry, unknown. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="c03"></a>
### C03 — Hôm nay em đã dùng gì
**Surface:** Child · **Use cases:** [UC13](USE-CASES.md#uc13), [UC15](USE-CASES.md#uc15) · **Components:** CMP-10 CMP-09 CMP-18

![C03 Hôm nay em đã dùng gì](mockups/C03.svg)

**Layout/behavior:** Cùng dữ liệu đã đồng bộ với parent theo cùng kỳ/scope/freshness, ngôn ngữ dễ hiểu; last sync và pending local riêng, không cộng trùng; chỉ xóa pending sau ACK hợp lệ. Primary action label: Xem tuần này. Use child-safe plain language, visible NT6 entry, no write controls outside approved requests/consent.

**Required variants:** day, week, same-scope, stale, pending-local, empty, expired, deleted. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="c04"></a>
### C04 — Yêu cầu của em
**Surface:** Child · **Use cases:** [UC10](USE-CASES.md#uc10) · **Components:** CMP-12 CMP-17 CMP-11

![C04 Yêu cầu của em](mockups/C04.svg)

**Layout/behavior:** Gửi yêu cầu cấu trúc và xem phản hồi; không nhập URL đầy đủ. Primary action label: Gửi yêu cầu. Use child-safe plain language, visible NT6 entry, no write controls outside approved requests/consent.

**Required variants:** new-time, misblock, pending-local, pending-server, granted, denied, duplicate. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="c05"></a>
### C05 — Quy định & quyền riêng tư
**Surface:** Child · **Use cases:** [UC03](USE-CASES.md#uc03), [UC14](USE-CASES.md#uc14), [UC15](USE-CASES.md#uc15) · **Components:** CMP-09 CMP-11 CMP-13 CMP-15

![C05 Quy định & quyền riêng tư](mockups/C05.svg)

**Layout/behavior:** Xem quy định, người đặt, cùng lịch sử thay đổi thuộc mình với P11 (actor/time/IP/old-new), hạn lưu; chỉ đọc, không nút sửa/xóa. Primary action label: Xem lịch sử quy định. Use child-safe plain language, visible NT6 entry, no write controls outside approved requests/consent.

**Required variants:** read-only, audit, expiry-countdown, deletion-pending, no-history. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="s01"></a>
### S01 — Trạng thái khay hệ thống
**Surface:** Status · **Use cases:** [UC03](USE-CASES.md#uc03), [UC06](USE-CASES.md#uc06), [UC11](USE-CASES.md#uc11), [UC16](USE-CASES.md#uc16) · **Components:** CMP-16 CMP-02 CMP-03 CMP-15

![S01 Trạng thái khay hệ thống](mockups/S01.svg)

**Layout/behavior:** Minh họa menu tray; cần xác minh icon thật trong Windows. Primary action label: Mở bảng của em. Use native window/work area, accessible focus; actual tray and enforcement are separately verified.

**Required variants:** startup, active, offline, visibility-lost, restored, safe-stop. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="s02"></a>
### S02 — Cảnh báo & ân hạn
**Surface:** Status · **Use cases:** [UC07](USE-CASES.md#uc07) · **Components:** CMP-03 CMP-11 CMP-15

![S02 Cảnh báo & ân hạn](mockups/S02.svg)

**Layout/behavior:** Timer ân hạn riêng; không phát lại ngưỡng cũ. Primary action label: Lưu bài ngay. Use native window/work area, accessible focus; actual tray and enforcement are separately verified.

**Required variants:** 10m,5m,1m,60s-grace, resumed, no-repeat. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="s03"></a>
### S03 — Safe Lock
**Surface:** Status · **Use cases:** [UC04](USE-CASES.md#uc04), [UC07](USE-CASES.md#uc07) · **Components:** CMP-11 CMP-12 CMP-15

![S03 Safe Lock](mockups/S03.svg)

**Layout/behavior:** Nói rõ lý do, người đặt; không fake Windows lock; NT6 luôn tiếp cận. Primary action label: Xin thêm giờ. Use native window/work area, accessible focus; actual tray and enforcement are separately verified.

**Required variants:** quota, schedule, manual, NT6, partial-failed, effective-release. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="s04"></a>
### S04 — Ứng dụng hoặc website bị chặn
**Surface:** Status · **Use cases:** [UC08](USE-CASES.md#uc08), [UC09](USE-CASES.md#uc09), [UC10](USE-CASES.md#uc10) · **Components:** CMP-11 CMP-12 CMP-15

![S04 Ứng dụng hoặc website bị chặn](mockups/S04.svg)

**Layout/behavior:** Thông báo thực tế, không full URL/path hoặc lỗi mạng giả. Primary action label: Báo chặn nhầm. Use native window/work area, accessible focus; actual tray and enforcement are separately verified.

**Required variants:** app, domain, rule-reason, false-positive, unknown, allowed-exception. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

<a id="s05"></a>
### S05 — Ngoại tuyến / dừng an toàn
**Surface:** Status · **Use cases:** [UC11](USE-CASES.md#uc11), [UC16](USE-CASES.md#uc16), [UC21](USE-CASES.md#uc21) · **Components:** CMP-02 CMP-11 CMP-15

![S05 Ngoại tuyến / dừng an toàn](mockups/S05.svg)

**Layout/behavior:** Phân biệt offline hợp lệ, fail-open, revoke, safe stop và unknown. Primary action label: Xem trạng thái. Use native window/work area, accessible focus; actual tray and enforcement are separately verified.

**Required variants:** valid-cache, expired, revoke, invalid-pin, uncertain-time, visibility-recovery. Designer must draw each applicable variant and annotate focus, disabled reason, copy and transitions. QA follows the linked UC expected behavior, not just the happy-path picture.

## Critical state detail frames
These additional vector frames are focused state/detail panels to integrate into their base screen, not separate product pages. P14/P15 SVGs illustrate post-MUST optional workflows, not enabled pre-MUST controls.

| State variant | Base screen | Use case | Reference |
|---|---|---|---|
| P04-unknown | [P04](#p04) | [UC04](USE-CASES.md#uc04) | [SVG](mockups/P04-unknown.svg) |
| P04-unlock-quota | [P04](#p04) | [UC04](USE-CASES.md#uc04) | [SVG](mockups/P04-unlock-quota.svg) |
| P12-confirm | [P12](#p12) | [UC15](USE-CASES.md#uc15) | [SVG](mockups/P12-confirm.svg) |
| P12-complete | [P12](#p12) | [UC15](USE-CASES.md#uc15) | [SVG](mockups/P12-complete.svg) |
| C01-refused | [C01](#c01) | [UC02](USE-CASES.md#uc02) | [SVG](mockups/C01-refused.svg) |
| C03-stale | [C03](#c03) | [UC13](USE-CASES.md#uc13) | [SVG](mockups/C03-stale.svg) |
| S02-warning-5m | [S02](#s02) | [UC07](USE-CASES.md#uc07) | [SVG](mockups/S02-warning-5m.svg) |
| S03-schedule | [S03](#s03) | [UC07](USE-CASES.md#uc07) | [SVG](mockups/S03-schedule.svg) |
| S03-manual | [S03](#s03) | [UC04](USE-CASES.md#uc04) | [SVG](mockups/S03-manual.svg) |
| S05-offline-valid | [S05](#s05) | [UC11](USE-CASES.md#uc11) | [SVG](mockups/S05-offline-valid.svg) |

## Visual QA and change control
Frame names: Screen ID + variant + viewport. Confirm role, target scope, state, copy, responsive wrapping, keyboard/focus, no prohibited data or fake success. Link proposed design edits to affected UCs and existing FR/AC/T. Do not change product behavior through visual mockup. All visual/native checks NOT RUN; independent reviewer not assigned.
