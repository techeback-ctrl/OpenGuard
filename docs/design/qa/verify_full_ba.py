"""Offline Chromium acceptance of the EXACT repository BA HTML.
Requires Playwright in a local authorized environment. No product/native test or CI.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path,
        default=Path(__file__).resolve().parents[1] / "BA-USE-CASE-SIMULATOR.html")
    parser.add_argument("--expected-blob", required=True, help="git rev-parse HEAD:docs/design/BA-USE-CASE-SIMULATOR.html")
    parser.add_argument("--output", type=Path, default=Path("ba-browser-evidence"))
    parser.add_argument("--browser-executable")
    args = parser.parse_args()
    raw = args.html.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if blob != args.expected_blob.lower():
        raise SystemExit("Blob mismatch: " + blob)
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"source_blob": blob, "scope": "exact standalone BA HTML, targeted UI paths; not native or API acceptance",
              "checks": [], "errors": [], "external_requests_blocked": [], "result": "FAIL"}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.browser_executable)
        report["browser"] = browser.version
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.set_default_timeout(4000)
        page.on("pageerror", lambda error: report["errors"].append(str(error)))
        def deny(route):
            report["external_requests_blocked"].append(route.request.url)
            route.abort()
        page.route("http://**/*", deny)
        page.route("https://**/*", deny)
        def check(ok, label):
            if not ok:
                raise AssertionError(label)
            report["checks"].append(label)
        def start(case):
            page.locator("#modeSim").click()
            page.locator("#search").fill("")
            page.locator(f"#caseList button[data-case='{int(case[2:]) - 1}']").click()
            check(state()["id"] == case, "Start " + case)
        def state():
            return page.evaluate("window.OGK_DEMO.get()")
        def act(label):
            page.locator(".stepcard .choices button[data-take]").filter(
                has_text=label).click()
        def role(r):
            page.locator(".lanes button[data-role='" + r + "']").click()
        def screen():
            return page.locator(".preview .screen .content").inner_text()
        def capture(name):
            page.screenshot(path=str(args.output / (name + ".png")), full_page=True)
        def pair(parent_text, child_text, pending=False):
            role("P")
            check(parent_text in screen() and "pending local" not in screen(),
                  "Parent " + parent_text + "; pending absent")
            role("C")
            check(child_text in screen() and ("Em có 5 phút pending local" in screen()) == pending,
                  "Child " + child_text + "; pending=" + str(pending))
        try:
            page.set_content(raw.decode("utf-8"))
            page.wait_for_function("window.OGK_DEMO && window.OGK_DEMO.caseCount === 21")
            for i in range(1, 22):
                start(f"UC{i:02d}")
            for width in (1280, 390, 320):
                page.set_viewport_size({"width": width, "height": 900})
                start("UC13")
                act("Chuyển Child cùng scope")
                pair("80 phút thiết bị", "80 phút thiết bị")
                act("Mô phỏng 5 phút pending local")
                pair("80 phút thiết bị", "80 phút thiết bị", True)
                capture(f"uc13-child-pending-{width}")
                act("Mô phỏng lỗi upload")
                check(state()["state"]["pendingMinutes"] == 5, "Failed upload retains pending")
                act("Server commit, mất ACK")
                pair("85 phút thiết bị", "80 phút thiết bị", True)
                role("C")
                act("Retry cùng batch / đối chiếu ACK")
                role("P")
                act("Retry cùng batch")
                act("Xem Child cùng dữ liệu")
                pair("85 phút thiết bị", "85 phút thiết bị")
                capture(f"uc13-child-synced-{width}")
                act("Về Parent đối chiếu")
                act("Chỉ Laptop")
                role("P")
                check("65 phút thiết bị" in screen(), "Laptop filter preserves 65")
                act("Tuần này · cùng phạm vi")
                check("110 phút thiết bị" in screen(), "Week Laptop 110")
                check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"),
                      f"No document horizontal overflow {width}")
                start("UC14")
                act("Xem audit")
                p_text = screen()
                act("Chuyển sang Child")
                c_text = screen()
                for value in ("60 phút → 90 phút", "192.0.2.10", "08/12/2026 14:20", "Phụ huynh"):
                    check(value in p_text and value in c_text, f"UC14 parity {value} at {width}")
                check("Chỉ đọc" in c_text, "Child read only")
                check(page.locator(".preview .screen button").filter(has_text="thử sửa audit").count() == 0,
                      "QA negative probe outside simulated Child UI")
                capture(f"uc14-child-{width}")
                act("QA: thử sửa audit (bị từ chối)")
                check(len(state()["state"]["auditRecords"]) == 2, "Audit unchanged after denied write")
                check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"),
                      f"Audit no document horizontal overflow {width}")
            page.set_viewport_size({"width":1280,"height":900})
            start("UC12")
            act("Revision cũ 409")
            check(len(state()["state"]["auditRecords"]) == 0, "UC12 stale revision no audit")
            act("Lưu revision đúng")
            check(state()["state"]["desired"] == 13 and state()["state"]["applied"] == 12,
                  "UC12 save not applied")
            act("Chuyển Agent xác minh")
            act("HMAC sai hoặc rollback")
            check(state()["state"]["applied"] == 12, "UC12 tamper rejection")
            act("Kiểm tra bản hợp lệ")
            act("HMAC đúng, version mới")
            act("Mở Audit")
            check("Cho phép → Chặn" in screen(), "UC12 Parent audit exists")
            act("Chuyển Child xem quy định")
            check("Cho phép → Chặn" in screen() and "Chỉ đọc" in screen(), "UC12 Child audit")
            start("UC11")
            act("Ngắt mạng")
            act("Đủ 72 giờ")
            check("fail-open" in state()["reason"], "UC11 expiry")
            start("UC15")
            act("Xóa lịch sử của An")
            act("Xác nhận xóa")
            s = state()["state"]
            check(s["deleteStarted"] and not s["ackA"] and not s["ackB"], "UC15 server delete incomplete")
            page.locator("#modeGuide").click()
            check(page.locator("#guide-UC13").count() == 1, "Guide UC13")
            page.locator("#modeCatalog").click()
            check(page.locator(".catalog-card").count() > 0, "UI catalog")
            check(not report["errors"], "No uncaught browser JS exceptions")
            check(not report["external_requests_blocked"], "No network requests in offline navigation")
            report["result"] = "PASS"
        except Exception as exc:
            report["failure"] = str(exc)
            capture("failure")
        finally:
            (args.output / "receipt.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
            browser.close()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["result"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
