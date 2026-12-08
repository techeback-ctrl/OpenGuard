# USE-CASES.md — OpenGuard Kids · UX v0.1
Status: Designer/QA handoff proposal, functional baseline 3a8a3f0 / Constitution v0.1.34, AGENTS handoff 8b513d8. These UC IDs are presentation/test-navigation references, not new requirements or tasks. Preserve all existing FR/AC/Task IDs and blockers. No runtime result. See [DESIGN.md](../../DESIGN.md), [Screen catalog](SCREENS.md), [QA matrix](QA-MATRIX.md), [original specification](../../specs/001-openguard-kids-mvp/spec.md), [traceability](../../specs/001-openguard-kids-mvp/traceability.md), [contracts](../../specs/001-openguard-kids-mvp/contracts/interfaces.md), [decision log](../decisions.md).
Roles: Parent authorized scope; Child-view own scope; Device authenticated Windows Core Service; Windows Administrator legitimate OS controls; application admin only assigned operational privileges, no default access to activity. QA adult role-play + synthetic fixtures; no actual children, emergency calls, or adult content. All UX cases NOT RUN.
## Case index
| UC | Actor | Screens | Existing FR/AC | Phase |
|---|---|---|---|---|
| [UC01](#uc01) | Parent | [P01](SCREENS.md#p01), [P13](SCREENS.md#p13) | FR-035/AC-035, FR-037/AC-037, FR-041/AC-041 | US1 / P2 |
| [UC02](#uc02) | Parent + Child + Device | [P02](SCREENS.md#p02), [P03](SCREENS.md#p03), [C01](SCREENS.md#c01) | FR-009/AC-009, FR-031/AC-031, FR-039/AC-039 | US1 / P2 |
| [UC03](#uc03) | Child + Windows Administrator | [C01](SCREENS.md#c01), [C02](SCREENS.md#c02), [C05](SCREENS.md#c05), [S01](SCREENS.md#s01) | FR-001/AC-001, FR-007/AC-007, FR-008/AC-008, FR-042/AC-042 | US1 / P2 |
| [UC04](#uc04) | Parent + Device + Child | [P02](SCREENS.md#p02), [P04](SCREENS.md#p04), [P09](SCREENS.md#p09), [S03](SCREENS.md#s03) | FR-011/AC-011, FR-031/AC-031, FR-032/AC-032 | US4 / P4 |
| [UC05](#uc05) | Parent + Device | [P05](SCREENS.md#p05), [P06](SCREENS.md#p06) | FR-014/AC-014, FR-015/AC-015, FR-032/AC-032, FR-033/AC-033 | US2 / P3 |
| [UC06](#uc06) | Child + Device | [P05](SCREENS.md#p05), [C02](SCREENS.md#c02), [S01](SCREENS.md#s01) | FR-014/AC-014, FR-016/AC-016, FR-018/AC-018, FR-044/AC-044 | US2 / P3 |
| [UC07](#uc07) | Child + Device + Parent | [P04](SCREENS.md#p04), [P06](SCREENS.md#p06), [C02](SCREENS.md#c02), [S02](SCREENS.md#s02), [S03](SCREENS.md#s03) | FR-006/AC-006, FR-014/AC-014, FR-015/AC-015, FR-017/AC-017 | US2 / P3 |
| [UC08](#uc08) | Parent + Child + Device | [P07](SCREENS.md#p07), [S04](SCREENS.md#s04) | FR-004/AC-004, FR-021/AC-021, FR-022/AC-022 | US3 / P3 |
| [UC09](#uc09) | Parent + Child + Device | [P08](SCREENS.md#p08), [S04](SCREENS.md#s04) | FR-004/AC-004, FR-023/AC-023, FR-024/AC-024, FR-025/AC-025 | US3 / P3 |
| [UC10](#uc10) | Child + Parent | [P09](SCREENS.md#p09), [C02](SCREENS.md#c02), [C04](SCREENS.md#c04), [S04](SCREENS.md#s04) | FR-003/AC-003 | US4 / P4 |
| [UC11](#uc11) | Parent + Child + Device | [P02](SCREENS.md#p02), [P04](SCREENS.md#p04), [C02](SCREENS.md#c02), [S01](SCREENS.md#s01), [S05](SCREENS.md#s05) | FR-010/AC-010, FR-012/AC-012, FR-013/AC-013, FR-044/AC-044 | US4 / P4 |
| [UC12](#uc12) | Parent + Device | [P04](SCREENS.md#p04), [P07](SCREENS.md#p07), [P08](SCREENS.md#p08) | FR-032/AC-032, FR-033/AC-033, FR-034/AC-034 | US4 / P4 |
| [UC13](#uc13) | Parent + Child | [P02](SCREENS.md#p02), [P10](SCREENS.md#p10), [C03](SCREENS.md#c03) | FR-002/AC-002, FR-005/AC-005, FR-026/AC-026, FR-027/AC-027, FR-028/AC-028 | US5 / P5 |
| [UC14](#uc14) | Parent + Child | [P10](SCREENS.md#p10), [P11](SCREENS.md#p11), [C05](SCREENS.md#c05) | FR-005/AC-005, FR-034/AC-034 | US5 / P5 |
| [UC15](#uc15) | Parent + Child + Device | [P12](SCREENS.md#p12), [C03](SCREENS.md#c03), [C05](SCREENS.md#c05) | FR-002/AC-002, FR-029/AC-029, FR-030/AC-030 | US5 / P5 |
| [UC16](#uc16) | Parent + Windows Administrator + Device | [P04](SCREENS.md#p04), [P13](SCREENS.md#p13), [S01](SCREENS.md#s01), [S05](SCREENS.md#s05) | FR-001/AC-001, FR-008/AC-008, FR-039/AC-039, FR-042/AC-042 | US1 / P2 + P4 |
| [UC17](#uc17) | Parent | [P02](SCREENS.md#p02), [P06](SCREENS.md#p06), [P10](SCREENS.md#p10) | FR-043/AC-043 | US4 / P4 |
| [UC18](#uc18) | Parent + Child + Device | [P05](SCREENS.md#p05) | FR-019/AC-019 | US2 / P6 |
| [UC19](#uc19) | Parent + Child + Device | [P15](SCREENS.md#p15) | FR-020/AC-020 | US4 / P6 |
| [UC20](#uc20) | Parent | [P01](SCREENS.md#p01), [P13](SCREENS.md#p13), [P14](SCREENS.md#p14) | FR-036/AC-036 | US1 / P6 |
| [UC21](#uc21) | Server + Device + QA | [S05](SCREENS.md#s05) | FR-007/AC-007, FR-026/AC-026, FR-033/AC-033, FR-037/AC-037, FR-038/AC-038, FR-039/AC-039, FR-040/AC-040, FR-041/AC-041, FR-042/AC-042, FR-044/AC-044 | US1/US4/US5 / P2–P7 |

## Detailed scenarios

<a id="uc01"></a>
### UC01 — Đăng nhập và kết thúc phiên
- Actor: Parent. Phase: US1 / P2.
- Design: [P01](SCREENS.md#p01), [P13](SCREENS.md#p13); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-035/AC-035, FR-037/AC-037, FR-041/AC-041.
- Existing tasks/tests: AC-035: T012, T023 `tests/integration/test_auth.py`; AC-037: T013, T024 `tests/integration/test_session.py`; AC-041: T011, T022 `tests/integration/test_ownership.py`.
- Preconditions: Tài khoản parent lab hợp lệ, Server TLS, dữ liệu giả; phiên chưa tồn tại.
- Main flow: 1. P01 nhập tài khoản/mật khẩu; gửi một lần. 2. Server kiểm tra Argon2id, rate limit, quyền. 3. Phiên hợp lệ chuyển P02 với phạm vi được cấp. 4. Đăng xuất P13, revoke phiên, về P01.
- Alternative/error/negative flow: Sai credentials: lỗi chung, không lộ tài khoản; sau 5 sai khóa 15 phút; session 12h hết hạn yêu cầu login; CSRF/IDOR bị từ chối, không mất dữ liệu hoặc ghi trái quyền. Không tự đăng nhập lại.
- Postcondition / QA expected: P01/P13 trạng thái đúng, phiên cũ không dùng lại. Cookie HttpOnly/Secure/SameSite=Lax, CSRF và hash được xác minh kỹ thuật.
- Contract boundary (logical, not new API): POST /auth/login; POST /auth/logout.
- Dependencies/blockers: S07/A03 (scope/auth), QA03. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc02"></a>
### UC02 — Quản lý phạm vi và ghép đôi
- Critical state detail frames: [C01-refused](mockups/C01-refused.svg).
- Actor: Parent + Child + Device. Phase: US1 / P2.
- Design: [P02](SCREENS.md#p02), [P03](SCREENS.md#p03), [C01](SCREENS.md#c01); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-009/AC-009, FR-031/AC-031, FR-039/AC-039.
- Existing tasks/tests: AC-009: T010, T021 `tests/integration/test_enrollment.py`; AC-031: T011, T022 `tests/integration/test_ownership.py`; AC-039: T015, T026 `tests/integration/test_device_auth.py`.
- Preconditions: Parent authenticated, child thuộc quyền, Windows lab có đồng ý, thiết bị chưa ghép đôi.
- Main flow: 1. Chọn trẻ ở P02, mở P03, tạo mã 8 ký tự/10 phút. 2. C01 nhập mã, hiển thị phạm vi và đồng ý riêng. 3. Server xác minh mã/consent/device, cấp device_id và tokens. 4. P02 chỉ hiện thiết bị sau xác nhận, C02 hiện trạng thái khi gate đạt.
- Alternative/error/negative flow: Mã sai/hết hạn/đã dùng/sai scope: không ghép đôi; từ chối consent hoặc mất mạng: không quản lý; refresh cũ/revoked/sai device bị từ chối, không lộ token; không coi parent tạo mã là consent.
- Postcondition / QA expected: Mã một lần, quan hệ 1:n:m đúng, receipt consent và credential hợp lệ; UI pending khi chưa đủ gate. No hidden collection.
- Contract boundary (logical, not new API): POST /enroll/code; POST /enroll; POST /auth/device/refresh.
- Dependencies/blockers: S01/A03, R10. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc03"></a>
### UC03 — Minh bạch, consent và trạng thái Agent
- Actor: Child + Windows Administrator. Phase: US1 / P2.
- Design: [C01](SCREENS.md#c01), [C02](SCREENS.md#c02), [C05](SCREENS.md#c05), [S01](SCREENS.md#s01); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-001/AC-001, FR-007/AC-007, FR-008/AC-008, FR-042/AC-042.
- Existing tasks/tests: AC-001: T007, T018 `tests/lab/test_visibility.py`; AC-007: T008, T019 `tests/lab/test_safety_scope.py`; AC-008: T009, T020 `tests/lab/test_runtime.py`; AC-042: T009, T020 `tests/lab/test_runtime.py`.
- Preconditions: Lab Windows 10/11 x64, Standard User được quản lý và consent; Service chưa bật restriction trái gate.
- Main flow: 1. Sau consent hiển thị thông báo startup, icon tray S01 thật. 2. Mở C02/C05 xem phạm vi và quy định. 3. Đóng Child Dashboard; chỉ tiếp tục nếu Status UI thật sự hiển thị/gate đạt. 4. Mất icon: dừng collection/restriction, bounded public recovery; không phục hồi được safe stop.
- Alternative/error/negative flow: Session switch/logoff/Explorer crash/IPC unauthorized; process alive không chứng minh icon; child không có quyền sửa ProgramData; không khởi động ẩn; khi UI không hiện không giả toast, parent thấy chưa xác minh; admin stop tôn trọng.
- Postcondition / QA expected: Native kiểm tra icon, session, quyền LocalSystem vs Standard User, ACL, phục hồi công khai và không dữ liệu cấm. Không phụ thuộc giao diện mock để kết luận.
- Contract boundary (logical, not new API): Named Pipe (logical allowlist); Windows SCM.
- Dependencies/blockers: S09–S12, A01/A02, QA04. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc04"></a>
### UC04 — Điều khiển thiết bị từ xa
- Critical state detail frames: [P04-unknown](mockups/P04-unknown.svg), [P04-unlock-quota](mockups/P04-unlock-quota.svg), [S03-manual](mockups/S03-manual.svg).
- Actor: Parent + Device + Child. Phase: US4 / P4.
- Design: [P02](SCREENS.md#p02), [P04](SCREENS.md#p04), [P09](SCREENS.md#p09), [S03](SCREENS.md#s03); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-011/AC-011, FR-031/AC-031, FR-032/AC-032.
- Existing tasks/tests: AC-011: T056, T064 `tests/integration/test_commands.py`; AC-031: T011, T022 `tests/integration/test_ownership.py`; AC-032: T059, T067 `tests/integration/test_propagation.py`.
- Preconditions: Parent đúng scope, device xác thực, WSS online, safety gates và NT6 đạt.
- Main flow: 1. P04 chọn thiết bị, xem trạng thái thực. 2. Xác nhận LOCK/UNLOCK/ADD15 với đúng target. 3. P04 hiện pending command, Agent kiểm tra scope, NT6 và dedup. 4. ACK hiệu lực thực; cập nhật P04/S03. ADD15 chỉ target device.
- Alternative/error/negative flow: Offline pending tối đa 5 phút; expired không execute; lost ACK chưa xác minh, reconcile không cấp lại; UNLOCK chỉ bỏ manual lock, quota/lịch còn chặn thì báo đúng lý do; NT6 conflict/partial state không báo thành công; command unauthorized từ chối.
- Postcondition / QA expected: Đúng target, online <5s đo từ gửi tới hiệu lực được xác minh, không duplicate/replay, no false unlock/lock. P09 duyệt request theo UC10, không nhầm grant với manual unlock.
- Contract boundary (logical, not new API): POST /commands; WS /commands; POST /heartbeat.
- Dependencies/blockers: R04/S02/S03/S08, QA03/04. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc05"></a>
### UC05 — Cấu hình quota và lịch tuần
- Actor: Parent + Device. Phase: US2 / P3.
- Design: [P05](SCREENS.md#p05), [P06](SCREENS.md#p06); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-014/AC-014, FR-015/AC-015, FR-032/AC-032, FR-033/AC-033.
- Existing tasks/tests: AC-014: T031, T037 `tests/lab/test_quota.py`; AC-015: T032, T038 `tests/lab/test_schedule.py`; AC-032: T059, T067 `tests/integration/test_propagation.py`; AC-033: T060, T068 `tests/contract/test_policy_integrity.py`.
- Preconditions: Đã chọn child/device, policy revision hợp lệ, agent authorized.
- Main flow: 1. P05 nhập weekday/weekend phút, giữ used time. 2. P06 chỉnh 7×48 slot 30 phút, keyboard/day list. 3. Save revision-bound; Server ghi audit và trả version. 4. UI saved-pending rồi applied khi device xác nhận; 00:00 UTC+7 reset đúng một lần.
- Alternative/error/negative flow: Giá trị không hợp lệ/negative: lỗi; quota 0 vẫn NT6; 409 conflict tải revision mới, không ghi đè; offline lưu Server pending; đổi policy không reset consumed time; ngoài lịch không grace, <=5s.
- Postcondition / QA expected: Hai thiết bị độc lập, 7×48 đúng, weekday/weekend, không carryover, online policy <=60s. Lưu và applied tách biệt.
- Contract boundary (logical, not new API): PUT /policy/{device_id}; GET /policy; POST /heartbeat.
- Dependencies/blockers: R03/S03/A04/QA03. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc06"></a>
### UC06 — Đếm thời gian và khôi phục quota
- Actor: Child + Device. Phase: US2 / P3.
- Design: [P05](SCREENS.md#p05), [C02](SCREENS.md#c02), [S01](SCREENS.md#s01); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-014/AC-014, FR-016/AC-016, FR-018/AC-018, FR-044/AC-044.
- Existing tasks/tests: AC-014: T031, T037 `tests/lab/test_quota.py`; AC-016: T033, T039 `tests/lab/test_usage.py`; AC-018: T035, T041 `tests/lab/test_clock.py`; AC-044: T017, T028 `tests/integration/test_persistence.py`.
- Preconditions: Policy và thời gian đáng tin; fixture clock/foreground/idle; quota 90 phút mỗi device.
- Main flow: 1. C02/S01 hiển thị remaining thực. 2. Foreground monotonic tính lần đầu 300s idle, dừng khi >=300s; lock/sleep/background/out-of-scope không tính riêng. 3. SQLite checkpoint <=5s và chuyển trạng thái. 4. Restart/reconnect/midnight đánh giá lại; device khác không bị trừ.
- Alternative/error/negative flow: Rollback 3h/forward bất thường/reboot/clock uncertain không regrant/reset sai; anomaly minimal; crash mất checkpoint phải test, không claim no-loss; uncertain cache theo Q2; grace và Safe Lock không trừ thêm.
- Postcondition / QA expected: Stopwatch 60 phút sai số tuyệt đối <=30s; idle 10 phút chỉ 5 phút hợp lệ; 10 phút lock/30 phút sleep không tính; independent quotas, không tăng do rollback/restart.
- Contract boundary (logical, not new API): Local quota/clock; heartbeat quota state.
- Dependencies/blockers: R03/R10/S03/A04/QA03/04. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc07"></a>
### UC07 — Cảnh báo, ân hạn và Safe Lock
- Critical state detail frames: [S02-warning-5m](mockups/S02-warning-5m.svg), [S03-schedule](mockups/S03-schedule.svg).
- Actor: Child + Device + Parent. Phase: US2 / P3.
- Design: [P04](SCREENS.md#p04), [P06](SCREENS.md#p06), [C02](SCREENS.md#c02), [S02](SCREENS.md#s02), [S03](SCREENS.md#s03); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-006/AC-006, FR-014/AC-014, FR-015/AC-015, FR-017/AC-017.
- Existing tasks/tests: AC-006: T030, T036 `tests/lab/test_safety.py`; AC-014: T031, T037 `tests/lab/test_quota.py`; AC-015: T032, T038 `tests/lab/test_schedule.py`; AC-017: T034, T040 `tests/lab/test_warnings.py`.
- Preconditions: Policy authorized, NT6 verified in lab, time/grace/schedule fixture.
- Main flow: 1. Warn 10/5/1 phút, bỏ ngưỡng đã qua (quota 3 phút chỉ 1 phút). 2. Quota 0 bắt đầu grace 60s một lần; S02 nhắc lưu bài. 3. Hết grace hoặc ngoài lịch (<=5s, không grace) hoặc LOCK nhận hợp lệ, S03 lý do/actor và NT6. 4. Release khi các điều kiện hợp lệ; C02/P04 hiển thị actual.
- Alternative/error/negative flow: Grace qua sleep/restart không gia hạn; lịch cấm cắt grace; manual lock giữ khi lịch mở; NT6 không đảm bảo: không áp unsafe rule, không ACK false; trường học/111/OS emergency fixture, không gọi thật; process termination nguy cơ mất dữ liệu.
- Postcondition / QA expected: Quota demo 3 phút + grace 60s theo Q1, warn thresholds, NT6, app/network restriction và actual unlock native; instructor equivalence/grace pending.
- Contract boundary (logical, not new API): Local Safe Lock; WSS commands.
- Dependencies/blockers: R04/S02/S03/S05/QA04. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc08"></a>
### UC08 — Quản lý và chặn ứng dụng
- Actor: Parent + Child + Device. Phase: US3 / P3.
- Design: [P07](SCREENS.md#p07), [S04](SCREENS.md#s04); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-004/AC-004, FR-021/AC-021, FR-022/AC-022.
- Existing tasks/tests: AC-004: T043, T048 `tests/lab/test_explanations.py`; AC-021: T044, T049 `tests/lab/test_app_rules.py`; AC-022: T044, T049 `tests/lab/test_app_rules.py`.
- Preconditions: Lab app fixtures được phép, policy integrity/consent/safety đạt.
- Main flow: 1. P07 tạo rule tên + SHA-256 cho app lab, xem người đặt. 2. Save policy, chờ applied. 3. Mở app bị chặn, Agent nhận diện/kết thúc tiến trình thuộc scope. 4. S04 hiện tên/lý do/actor, cho báo chặn nhầm.
- Alternative/error/negative flow: Đổi tên executable fixture vẫn nhận diện hash; system/admin tool/other session ngoài scope không terminate; không lưu full path/title; chặn giả do process chưa dừng phải fail; không làm yếu MUST ở FR-022.
- Postcondition / QA expected: Native xác minh ứng dụng lab bị chặn thuộc phiên trẻ đã thực sự kết thúc, thấy lý do và người đặt luật; system/admin/other-session và NT6 không bị ảnh hưởng; không báo thành công khi chưa xác minh terminate. S04 không thay bằng lỗi giả. AC-022/T044/T049; NOT RUN.
- Contract boundary (logical, not new API): PUT /policy/{device_id}; GET /policy; POST /requests.
- Dependencies/blockers: S04/QA07, R04. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc09"></a>
### UC09 — Lọc DNS, danh mục và SafeSearch
- Actor: Parent + Child + Device. Phase: US3 / P3.
- Design: [P08](SCREENS.md#p08), [S04](SCREENS.md#s04); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-004/AC-004, FR-023/AC-023, FR-024/AC-024, FR-025/AC-025.
- Existing tasks/tests: AC-004: T043, T048 `tests/lab/test_explanations.py`; AC-023: T045, T050 `tests/lab/test_dns.py`; AC-024: T046, T051 `tests/unit/test_categories.py`; AC-025: T047, T052 `tests/lab/test_safesearch.py`.
- Preconditions: DNS/Firewall test lab có consent, safe fixtures, resolver configured; không domain adult thật.
- Main flow: 1. P08 chọn mặc định 6 nhóm, rule domain/subdomain, SafeSearch. 2. Agent UDP/TCP loopback normalize; NT6 > deny > allow > category > default. 3. REFUSED cho blocked trước upstream; S04 hiển thị domain được phép lưu + reason/actor. 4. Allowed forward đúng resolver; SafeSearch Google/Bing DNS rewrite.
- Alternative/error/negative flow: Invalid/full URL từ chối; NT6 deny reject; CNAME/dependency, cache/DoH/DoT/IPv6/direct IP/existing connections phải kiểm tra, không hứa absolute bypass; resolver lỗi không fallback ngoài cấu hình; unknown DNS session không gán activity trẻ.
- Postcondition / QA expected: >=48/50 blocked safe fixtures, 0/20 education riêng, >=200 entries/6 groups, Wireshark + nslookup + browser; no forbidden payload/attribution; managed browser scope native pending.
- Contract boundary (logical, not new API): PUT /policy/{device_id}; GET /policy; local DNS UDP/TCP.
- Dependencies/blockers: R06/S05/A06/QA03/04. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc10"></a>
### UC10 — Xin thêm giờ và báo chặn nhầm
- Actor: Child + Parent. Phase: US4 / P4.
- Design: [P09](SCREENS.md#p09), [C02](SCREENS.md#c02), [C04](SCREENS.md#c04), [S04](SCREENS.md#s04); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-003/AC-003.
- Existing tasks/tests: AC-003: T054, T062 `tests/integration/test_requests.py`.
- Preconditions: Child đúng scope, parent đúng ownership, device hiện hành.
- Main flow: 1. C04/S04 chọn structured request loại xin giờ hoặc báo chặn nhầm, thời lượng/subject hợp lệ. 2. Gửi, nhận request ID; offline hiển thị pending-local. 3. P09 parent xem scope và duyệt/từ chối, phản hồi cấu trúc được phép. 4. C04 xem quyết định, grant một lần theo ngày/device và Q1/Q5.
- Alternative/error/negative flow: Offline/retry không tạo grant trùng; request đã quyết định không xử lý lại; sai scope deny; không lưu full URL, free-text không được duyệt, không lấy request approval làm bằng chứng unlock nếu điều kiện khác còn chặn.
- Postcondition / QA expected: Request trạng thái local/server/decided rõ; phản hồi child thấy được; grant không trùng, không vượt manual/schedule/group constraints.
- Contract boundary (logical, not new API): POST /requests; GET /requests; POST /requests/{id}/decision.
- Dependencies/blockers: S08/A03. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc11"></a>
### UC11 — Mất mạng, hết hạn policy, reconnect
- Critical state detail frames: [S05-offline-valid](mockups/S05-offline-valid.svg).
- Actor: Parent + Child + Device. Phase: US4 / P4.
- Design: [P02](SCREENS.md#p02), [P04](SCREENS.md#p04), [C02](SCREENS.md#c02), [S01](SCREENS.md#s01), [S05](SCREENS.md#s05); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-010/AC-010, FR-012/AC-012, FR-013/AC-013, FR-044/AC-044.
- Existing tasks/tests: AC-010: T055, T063 `tests/integration/test_heartbeat.py`; AC-012: T057, T065 `tests/integration/test_offline_sync.py`; AC-013: T058, T066 `tests/unit/test_expiry.py`; AC-044: T017, T028 `tests/integration/test_persistence.py`.
- Preconditions: Policy confirmed v12, authenticated anchor, SQLite outbox, network fault fixture.
- Main flow: 1. Ngắt mạng; UI offline + last sync + cache expiry; local quota/app/lịch theo valid policy. 2. Từ 72h fail-open ngừng restriction và thu mới, S05 thông báo khi xác nhận. 3. Reconnect TLS/pin/token; consent/revoke/deletion check trước upload. 4. Validate policy mới, apply, sync eligible batch durable ACK, WSS và heartbeat60s.
- Alternative/error/negative flow: Token hết hạn offline khác cache expiry; reboot/rollback không kéo dài; unknown validity safe stop; stale command expired; tampered policy/revoke/pin mismatch reject; duplicate batch không tăng report; lost ACK reconcile.
- Postcondition / QA expected: Expiry đúng 72h, no false apply, no duplicate sync, no resurrect, heartbeat/version mismatch đúng; offline không báo online giả.
- Contract boundary (logical, not new API): POST /heartbeat; GET /policy; POST /events; WS /commands; POST /auth/device/refresh.
- Dependencies/blockers: R05/R08/S01/S06/A05/QA04. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc12"></a>
### UC12 — Lưu, phát hành và xác minh policy
- Actor: Parent + Device. Phase: US4 / P4.
- Design: [P04](SCREENS.md#p04), [P07](SCREENS.md#p07), [P08](SCREENS.md#p08); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-032/AC-032, FR-033/AC-033, FR-034/AC-034.
- Existing tasks/tests: AC-032: T059, T067 `tests/integration/test_propagation.py`; AC-033: T060, T068 `tests/contract/test_policy_integrity.py`; AC-034: T077, T084 `tests/integration/test_audit.py`.
- Preconditions: Authenticated ownership, current revision, HMAC per-device.
- Main flow: 1. Policy edit lưu revision-bound. 2. Server transaction policy + audit. 3. Heartbeat/WSS thông báo version mới; Agent xác minh scope/version/HMAC. 4. UI saved → pending → applied với timestamp thực.
- Alternative/error/negative flow: 409 stale revision: refresh, không overwrite; invalid HMAC/old version reject; pending/timeout không success; không log key, payload hay token; offline update latest version, không apply stale.
- Postcondition / QA expected: <=60s online policy; reject tamper/rollback; audit actor/IP/time/old-new đúng scope; effective version hiển thị đúng.
- Contract boundary (logical, not new API): PUT /policy/{device_id}; GET /policy; POST /heartbeat; GET /audit.
- Dependencies/blockers: S08/A07/R10. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc13"></a>
### UC13 — Báo cáo đồng nhất theo ngày/tuần
- Critical state detail frames: [C03-stale](mockups/C03-stale.svg).
- Actor: Parent + Child. Phase: US5 / P5.
- Design: [P02](SCREENS.md#p02), [P10](SCREENS.md#p10), [C03](SCREENS.md#c03); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-002/AC-002, FR-005/AC-005, FR-026/AC-026, FR-027/AC-027, FR-028/AC-028.
- Existing tasks/tests: AC-002: T071, T078 `tests/contract/test_events.py`; AC-005: T072, T079 `tests/integration/test_report_parity.py`; AC-026: T071, T078 `tests/contract/test_events.py`; AC-027: T073, T080 `tests/integration/test_reports.py`; AC-028: T074, T081 `tests/lab/test_child_reports.py`.
- Preconditions: Fixture 7-field/9-type, two devices, known UTC+7 day/week totals and synced dataset.
- Main flow: 1. P10 chọn child/day/week/device hoặc all devices; C03 chọn cùng kỳ/scope. 2. Shared report tổng hợp valid duration, observed DNS query counts, blocked counts, requests. 3. So sánh parent/child cùng dataset; show last sync/pending local riêng (chỉ Child thấy số phút local chưa ACK; Parent chỉ thấy snapshot Server và freshness đã biết; mất ACK phải đối chiếu trước khi xóa queue, không đếm trùng). 4. Pagination, chart + text/table.
- Alternative/error/negative flow: No data khác zero; stale/failed show timestamp; expired/deleted excluded; invalid fields/type/URL/path/duration reject; tie by name, total overlapping devices = device minutes, không suy diễn website visits/time.
- Postcondition / QA expected: Top10 apps/dns khớp tính tay, same-scope parity, privacy schema strict; mobile readable; no double-count; units labeled explicitly.
- Contract boundary (logical, not new API): GET /reports; POST /events; GET /requests.
- Dependencies/blockers: R08/A05/A10/QA03/04. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc14"></a>
### UC14 — Xem lịch sử thay đổi quy định
- Actor: Parent + Child. Phase: US5 / P5.
- Design: [P10](SCREENS.md#p10), [P11](SCREENS.md#p11), [C05](SCREENS.md#c05); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-005/AC-005, FR-034/AC-034.
- Existing tasks/tests: AC-005: T072, T079 `tests/integration/test_report_parity.py`; AC-034: T077, T084 `tests/integration/test_audit.py`.
- Preconditions: Audit records synthetic đúng child/scope, retention hợp lệ.
- Main flow: 1. P11 mở lịch sử/chi tiết. 2. Hiện ai/khi nào/IP nguồn/old-new trong quyền. 3. C05 cùng bản ghi lịch sử thuộc mình, read-only, gồm actor, timestamp, IP nguồn, old/new (fixture quota 60 → 90 phút như P11); không có nút sửa/xóa trong UI sản phẩm. 4. Filter/page; report navigation trở lại.
- Alternative/error/negative flow: Other child ID deny; expired audit exclude; pending policy khác applied; no credential/secret; empty/stale rõ; child không sửa audit.
- Postcondition / QA expected: Audit mọi đổi policy, transaction/scoped, parent-child parity với cùng tập dữ liệu, không log bí mật.
- Contract boundary (logical, not new API): GET /audit.
- Dependencies/blockers: R07/A03/A10. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc15"></a>
### UC15 — Retention và xóa lịch sử
- Critical state detail frames: [P12-confirm](mockups/P12-confirm.svg), [P12-complete](mockups/P12-complete.svg).
- Actor: Parent + Child + Device. Phase: US5 / P5.
- Design: [P12](SCREENS.md#p12), [C03](SCREENS.md#c03), [C05](SCREENS.md#c05); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-002/AC-002, FR-029/AC-029, FR-030/AC-030.
- Existing tasks/tests: AC-002: T071, T078 `tests/contract/test_events.py`; AC-029: T075, T082 `tests/integration/test_deletion.py`; AC-030: T076, T083 `tests/contract/test_privacy_inventory.py`.
- Preconditions: Hai thiết bị, một offline, fixture trước/tại/sau cutoff, 89/90/91d, scope authorized.
- Main flow: 1. Xem countdown/expiry từ ts. 2. P12 xác nhận đúng trẻ, cảnh báo không cấp quota; Server tăng generation + cutoff và xóa thuộc scope. 3. Hiện receipt server + từng device. 4. Agent xóa/cache/outbox trước ACK; reconnect check trước upload; refresh reports. 5. Chỉ all ACK mới complete.
- Alternative/error/negative flow: Child delete denied; offline pending, revoke/uninstall không phải ACK; retry/restore/race không resurrection; post-cutoff giữ khi xác minh, unverifiable không auto-import; no regrant; retention 90d không reset do upload.
- Postcondition / QA expected: 89/90/91d đúng trên Server/Agent, no stale report/upload, pending/ACK thật; PRIVACY inventory actual, no 3rd-party forbidden data; verify actual storage not only UI.
- Contract boundary (logical, not new API): POST /children/{id}/delete-data; GET /deletions/{id}; POST /events; GET /reports.
- Dependencies/blockers: R02/R07/R08/R09/A05/QA04, AC-030/T076/T083. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc16"></a>
### UC16 — Thu hồi, safe stop và uninstall
- Actor: Parent + Windows Administrator + Device. Phase: US1 / P2 + P4.
- Design: [P04](SCREENS.md#p04), [P13](SCREENS.md#p13), [S01](SCREENS.md#s01), [S05](SCREENS.md#s05); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-001/AC-001, FR-008/AC-008, FR-039/AC-039, FR-042/AC-042.
- Existing tasks/tests: AC-001: T007, T018 `tests/lab/test_visibility.py`; AC-008: T009, T020 `tests/lab/test_runtime.py`; AC-039: T015, T026 `tests/integration/test_device_auth.py`; AC-042: T009, T020 `tests/lab/test_runtime.py`.
- Preconditions: Device paired, authorized parent; Windows lab Administrator; snapshot rollback.
- Main flow: 1. P13 xác nhận thu hồi target device. 2. Server revoke tokens ngay, show server revoked và Agent pending nếu offline. 3. Agent nhận revoke dừng collection/restriction, restore OGK-owned config; cache offline max72h. 4. Admin stop/uninstall hợp lệ qua OS; reinstall ghép đôi/consent mới.
- Alternative/error/negative flow: Agent offline không hứa stop ngay; expiry fail-open; SCM không restart admin/safe-stop trái quyền; không xóa firewall admin hoặc cấu hình không thuộc OGK; uninstall không ACK deletion; parent không tự elevate.
- Postcondition / QA expected: Token reject, actual stop/recovery/uninstall native, DNS/firewall restoration before/after, no hidden reinstall; UI accurate.
- Contract boundary (logical, not new API): POST /auth/device/refresh; Windows SCM; revocation interface details per Contracts/Plan (not new route).
- Dependencies/blockers: S01/S09/S10/S11/S12, R10. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc17"></a>
### UC17 — Responsive và thao tác có thể tiếp cận
- Actor: Parent. Phase: US4 / P4.
- Design: [P02](SCREENS.md#p02), [P06](SCREENS.md#p06), [P10](SCREENS.md#p10); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-043/AC-043.
- Existing tasks/tests: AC-043: T061, T069 `tests/lab/test_dashboard_mobile.py`.
- Preconditions: Desktop + mobile browser fixtures, same session/scope; responsive rules DESIGN.md.
- Main flow: 1. Mở 1280/1024/768/390/320; navigate, select scope, P06 day slots, P10 chart/table. 2. Thực hiện cấu hình và request decision theo P05/P07/P08/P09 ở viewport mobile. 3. Keyboard, zoom 200%, focus, labels, error.
- Alternative/error/negative flow: No page-wide horizontal scroll, no clipped reason/NT6, no drag-only grid, no button relying on color; wrong scope blocked even if UI hidden, retry nonduplicate.
- Postcondition / QA expected: FR-043 mobile functional check and proposed UX visual checks separate; verify screenshot actual build with viewport/DPI and interaction.
- Contract boundary (logical, not new API): Same approved contracts, no new mobile API.
- Dependencies/blockers: QA03/04, A01. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc18"></a>
### UC18 — Quota nhóm ứng dụng · SHOULD
- Actor: Parent + Child + Device. Phase: US2 / P6.
- Design: [P05](SCREENS.md#p05); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-019/AC-019.
- Existing tasks/tests: AC-019: T088 `tests/unit/test_category_quota.py`.
- Preconditions: All MUST PASS, Owner authorizes optional; test fixture groups and total.
- Main flow: 1. P05 optional group variant set game 45, study unlimited group, total 120. 2. Agent counts total once and one group. 3. Group exhausted blocks only group; other group if total/lịch valid.
- Alternative/error/negative flow: Unlimited group does not bypass total except NT6; overlapping group classification resolved per policy; no duplicate count; not available before MUST.
- Postcondition / QA expected: AC-019 independent group counters; group UI distinct from device quota.
- Contract boundary (logical, not new API): Existing policy contract; detail per Plan.
- Dependencies/blockers: P6 gated / T088. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc19"></a>
### UC19 — Thưởng thêm giờ · BONUS
- Actor: Parent + Child + Device. Phase: US4 / P6.
- Design: [P15](SCREENS.md#p15); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-020/AC-020.
- Existing tasks/tests: AC-020: T089 `tests/integration/test_rewards.py`.
- Preconditions: All MUST PASS and optional authorization; synthetic task completion, selected device.
- Main flow: 1. Parent verifies completion, P15 chooses time and device. 2. Confirm reward, idempotent grant. 3. Receipt and updated actual quota after device confirms.
- Alternative/error/negative flow: Duplicate/retry one grant; expires current policy day; no manual/schedule/group override; no monitoring task content; no bonus before MUST.
- Postcondition / QA expected: AC-020 approved task adds time exactly once, target/device/date correct.
- Contract boundary (logical, not new API): Existing reward/command semantics; endpoint detail pending Plan.
- Dependencies/blockers: P6 gated / T089. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc20"></a>
### UC20 — TOTP · BONUS
- Actor: Parent. Phase: US1 / P6.
- Design: [P01](SCREENS.md#p01), [P13](SCREENS.md#p13), [P14](SCREENS.md#p14); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-036/AC-036.
- Existing tasks/tests: AC-036: T090 `tests/integration/test_totp.py`.
- Preconditions: All MUST PASS, optional authorized, current authenticated parent session.
- Main flow: 1. P14 enable setup in secure session. 2. Verify valid TOTP before enabling. 3. Future P01 challenge; valid code logs in.
- Alternative/error/negative flow: Invalid/expired/replayed code rejected per chosen implementation; no seeds/tokens in evidence, no QR secret in mock; no bypass recovery invented; optional disabled before gate.
- Postcondition / QA expected: AC-036 valid/invalid tests; secret not logged; session remains scoped.
- Contract boundary (logical, not new API): Auth endpoints and TOTP detail pending Plan.
- Dependencies/blockers: P6 gated / T090. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

<a id="uc21"></a>
### UC21 — Bảo mật và integrity bên dưới UI
- Actor: Server + Device + QA. Phase: US1/US4/US5 / P2–P7.
- Design: [S05](SCREENS.md#s05); each link includes vector reference and required variants. Use the corresponding components/states in DESIGN.md.
- Existing requirement/acceptance: FR-007/AC-007, FR-026/AC-026, FR-033/AC-033, FR-037/AC-037, FR-038/AC-038, FR-039/AC-039, FR-040/AC-040, FR-041/AC-041, FR-042/AC-042, FR-044/AC-044.
- Existing tasks/tests: AC-007: T008, T019 `tests/lab/test_safety_scope.py`; AC-026: T071, T078 `tests/contract/test_events.py`; AC-033: T060, T068 `tests/contract/test_policy_integrity.py`; AC-037: T013, T024 `tests/integration/test_session.py`; AC-038: T014, T025 `tests/lab/test_tls.py`; AC-039: T015, T026 `tests/integration/test_device_auth.py`; AC-040: T016, T027 `tests/unit/test_crypto.py`; AC-041: T011, T022 `tests/integration/test_ownership.py`; AC-042: T009, T020 `tests/lab/test_runtime.py`; AC-044: T017, T028 `tests/integration/test_persistence.py`.
- Preconditions: Consented synthetic lab, test secrets/fixtures, threat model, roles, storage and transport.
- Main flow: 1. Tamper policy, credential, TLS pin, schema and scoped IDs in authorized fixtures. 2. Validate reject before collection/apply/upload. 3. Check AES-GCM/nonce/DPAPI/ACL, Argon2id/token digest, transaction/persistence and sanitized logs. 4. S05 shows safe error if actual visible UI available; parent surfaces show unknown/failure, no secrets.
- Alternative/error/negative flow: No fallback insecure TLS, unauthorized IPC, out-of-scope DB/file/OS command; crash/retry no stale resurrection; no raw payload/log, no cross-child access; safe stop on unsafe state. No new admin screen.
- Postcondition / QA expected: Backend/native/contract receipts required independent of design; mock or screen review cannot prove encryption/pinning/auth/ACL/no forbidden data.
- Contract boundary (logical, not new API): Existing auth/policy/events/IPC/transport contracts; no new route.
- Dependencies/blockers: R08/R10/S07/A02/A07/A08/QA04. Full list in Decision Log; these references do not close or replace any gate.
- Status: NOT RUN. QA records actual build, fixture, variant, steps and evidence.

## State transition rules (cross-use-case)
- Enrollment: code-issued → consent pending → enrolled (only valid consent/auth) → revoked; do not infer enforcement from enrolled.
- Policy: draft → saved Server → pending device → applied verified; rejected/conflict/unknown distinct. 
- Commands: requested → queued/pending → effective confirmed OR expired/failed/unknown; clearing manual lock can leave quota/schedule restriction. Never resend ADD15 with new ID on unknown result without reconcile.
- Connectivity: online → offline-valid → expired safe fail-open; reconnect auth/revoke/deletion preflight → sync → confirmed. Connectivity, policy validity, actual restriction and consent independent.
- Quota: active → warn10/5/1 as applicable → grace60 (quota only) → restriction; schedule/manual restrictions don't wait grace. Release only when authorized and actual conditions permit. NT6 and valid/visible scope above all.
- Deletion: confirmation → Server deleted → Agent pending/ACK per device → all confirmed; offline/uninstall/revoked not automatic ACK. Report exclusion immediate per scope, no restore/regrant.

## Handoff and acceptance
Designer: create editable Figma frames (not included), cover all named variants and responsive breakpoints, identify components/UC IDs in frames; get Owner visual review. QA: use [QA matrix](QA-MATRIX.md) to link defect/evidence to screen variant, UC, FR/AC/T, native/backend layer, build and expected vs actual. Product QA must independently verify all existing AC and gates, not only this UX subset. No new product behavior is authorized by mockups.
