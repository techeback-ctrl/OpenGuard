"""Record the existing BA design prototype, NOT Windows Agent acceptance."""
from pathlib import Path
import hashlib, json, os, platform, shutil, subprocess, time
from playwright.sync_api import sync_playwright
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs/design/BA-USE-CASE-SIMULATOR.html"
OUT = ROOT / "demo-output"
SCENES = [
    ("UC02", "01 · Ghép đôi thiết bị và sự đồng ý", [
        ("select",0,"Phụ huynh chọn Laptop của An."),
        ("code",0,"Mã ghép đôi 8 ký tự, dùng một lần, có hạn 10 phút."),
        ("enter",0,"Trẻ nhập mã và đọc phạm vi quản lý."),
        ("consent",0,"Trẻ đồng ý; mã ghép đôi không thay thế consent."),
        ("verify",0,"Giả định Agent đã xác minh điều kiện an toàn và minh bạch."),
        ("parent",0,"Thiết bị đã ghép đôi; trẻ xem quota.")]),
    ("UC05", "02 · Thiết lập hạn mức và lịch tuần", [
        ("quota",0,"Đổi quota ngày thường từ 90 lên 120 phút."),
        ("schedule",0,"Lịch tuần gồm 7 × 48 khung nửa giờ."),
        ("save",0,"Máy chủ lưu phiên bản mới; chưa đồng nghĩa Agent áp dụng."),
        ("pending",0,"Mô phỏng xác nhận phiên bản hợp lệ trên Agent.")]),
    ("UC07", "03 · Hết giờ, Safe Lock và xin thêm giờ", [
        ("start",0,"Demo rút gọn: quota 3 phút, sử dụng 2 phút."),
        ("warn",0,"Hết quota: bắt đầu ân hạn 60 giây để lưu bài."),
        ("grace",0,"Mô phỏng 30 giây đã trôi qua."),
        ("grace",1,"Hết ân hạn: hạn chế ứng dụng và Internet; giữ NT6."),
        ("lock",0,"Trẻ chuyển đến màn hình yêu cầu thêm thời gian."),
        ("request",0,"Gửi yêu cầu cho phụ huynh."),
        ("parent",0,"Phụ huynh duyệt 15 phút cho đúng thiết bị."),
        ("grant",0,"Mô phỏng ACK cấp thêm giờ; trẻ xem quota mới.")]),
    ("UC04", "04 · Điều khiển từ xa và xác nhận lệnh", [
        ("device",0,"Phụ huynh yêu cầu LOCK qua kênh lệnh khẩn."),
        ("ack",0,"Mô phỏng Agent nhận và xác nhận hiệu lực."),
        ("result",0,"Chuyển góc nhìn trẻ để kiểm tra trạng thái."),
        ("child",0,"Quay lại phụ huynh để yêu cầu mở khóa."),
        ("device",1,"UNLOCK chỉ gỡ khóa thủ công; quota và lịch vẫn có hiệu lực."),
        ("ack",0,"Agent xác nhận trạng thái thực trong mô hình."),
        ("result",0,"Xem trạng thái sau khi mở khóa.")]),
    ("UC09", "05 · DNS Proxy, SafeSearch và quyền truy cập an toàn", [
        ("rules",0,"Lưu chính sách lọc tên miền và SafeSearch."),
        ("apply",0,"Mô phỏng Agent áp dụng quy tắc."),
        ("browse",0,"Thử game.example: tên miền giả lập cần chặn."),
        ("blocked",1,"Hiện lý do và người đặt luật; không giả lỗi mạng."),
        ("browse",1,"Thử school.example: ngoại lệ NT6.")]),
    ("UC11", "06 · Mất mạng, hết hạn cache và đồng bộ", [
        ("online",0,"Mô phỏng ngắt kết nối mạng."),
        ("offline",0,"Sau 24 giờ: policy cache vẫn còn hiệu lực."),
        ("offline",2,"Đủ 72 giờ: fail-open, ngừng hạn chế và thu mới."),
        ("expiry",0,"Kết nối lại; xác thực trước khi gửi dữ liệu."),
        ("auth",0,"Mô phỏng xác thực, policy và deletion state hợp lệ."),
        ("sync",1,"Mất ACK sau khi máy chủ đã commit."),
        ("retry",0,"Retry cùng batch ID: không ghi nhận trùng."),
        ("report",0,"Đối chiếu trạng thái phía trẻ.")]),
    ("UC13", "07 · Báo cáo minh bạch hai chiều", [
        ("parent",2,"Cùng phạm vi và dữ liệu đồng bộ ở cả hai vai trò."),
        ("child",0,"5 phút pending local được hiển thị riêng."),
        ("stale",0,"Mô phỏng đồng bộ dữ liệu hợp lệ."),
        ("synced",0,"Trẻ xem lại cùng dữ liệu; DNS đếm truy vấn, không phải lượt truy cập.")]),
    ("UC15", "08 · Xóa dữ liệu và xác nhận từng thiết bị", [
        ("privacy",1,"Phụ huynh chọn xóa lịch sử của An."),
        ("confirm",1,"Xác nhận đúng phạm vi; quota không được cấp lại."),
        ("server",0,"Máy chủ đã xóa; chuyển Agent Laptop online."),
        ("ackA",0,"Laptop xác nhận; Desktop offline nên vẫn đang chờ."),
        ("waiting",2,"Desktop kết nối lại và kiểm tra generation/cutoff."),
        ("ackB",0,"Chỉ hoàn tất khi cả hai thiết bị đã xác nhận."),
        ("complete",0,"Trẻ xem quyền riêng tư và biên nhận xóa.")])
]
def banner(page, title, caption):
    page.evaluate("""([title, caption]) => {
      let e=document.getElementById('video-caption');
      if(!e){e=document.createElement('div');e.id='video-caption';
        e.style.cssText='position:fixed;bottom:0;left:0;right:0;z-index:99999;background:#15354b;color:white;padding:12px 24px;font:18px/1.4 Segoe UI,Arial,sans-serif;pointer-events:none;box-shadow:0 -2px 12px #0002';
        document.body.append(e);}
      e.replaceChildren();
      let h=document.createElement('div');h.style.cssText='font-size:14px;font-weight:bold;color:#b9d7ff';h.textContent='DESIGN PROTOTYPE DEMO · '+title;
      let p=document.createElement('div');p.textContent=caption;e.append(h,p);
    }""",[title, caption])
def state(page):
    return page.evaluate("window.OGK_DEMO.get()")
def click_choice(page, index):
    loc = page.locator(".stepcard .choices .choice").nth(index)
    loc.scroll_into_view_if_needed()
    loc.click(timeout=5000)
    page.evaluate("window.scrollTo(0,0)")
def record():
    OUT.mkdir(exist_ok=True)
    src = SOURCE.read_bytes()
    errors, receipts = [], []
    with sync_playwright() as p:
        exe = os.environ.get("OGK_CHROMIUM_PATH")
        options = {"headless": True}
        if exe: options["executable_path"] = exe
        browser = p.chromium.launch(**options)
        ctx = browser.new_context(viewport={"width":1600,"height":1000},
            device_scale_factor=1, record_video_dir=str(OUT / "raw"),
            record_video_size={"width":1600,"height":1000})
        ctx.route("http://**/*", lambda route: route.abort())
        ctx.route("https://**/*", lambda route: route.abort())
        page = ctx.new_page()
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.set_content(src.decode("utf-8"), wait_until="domcontentloaded")
        page.wait_for_function("window.OGK_DEMO && window.OGK_DEMO.caseCount === 21")
        page.add_style_tag(content="body{padding-bottom:82px!important}")
        for uc, title, steps in SCENES:
            page.evaluate("(id)=>window.OGK_DEMO.start(id)",uc)
            page.evaluate("window.scrollTo(0,0)")
            banner(page,title,"Bắt đầu tình huống với dữ liệu giả lập độc lập.")
            page.wait_for_timeout(1300)
            for node, action, note in steps:
                before = state(page)
                assert before["node"] == node, (uc,node,before["node"])
                banner(page,title,note)
                page.wait_for_timeout(450)
                click_choice(page,action)
                after = state(page)
                receipts.append({"case":uc,"before":node,"action":action,"after":after["node"],
                    "role":after["role"],"remaining":after["remaining"],"reason":after["reason"]})
                page.wait_for_timeout(950)
            page.screenshot(path=str(OUT/(uc+".png")))
            page.wait_for_timeout(1000)
        banner(page,"Kết thúc","8 luồng nghiệp vụ · minh bạch, an toàn, dữ liệu tối thiểu · kiểm thử Windows thật vẫn NOT RUN.")
        page.wait_for_timeout(2200)
        video=page.video
        ctx.close()
        raw=Path(video.path())
        browser.close()
    assert not errors, errors
    target=OUT/"OpenGuard_Kids_Design_Prototype_Demo.mp4"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),"-y","-i",str(raw),
       "-vf","setpts=1.4*PTS","-r","25","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",
       "-movflags","+faststart","-an",str(target)],check=True)
    receipt={"kind":"BA prototype browser recording; not product or native acceptance",
        "os":platform.platform(),"runner":os.environ.get("RUNNER_OS","local"),
        "run_id":os.environ.get("GITHUB_RUN_ID"),"commit":os.environ.get("GITHUB_SHA"),
        "source_sha256":hashlib.sha256(src).hexdigest(),
        "source_normalized_sha256":hashlib.sha256(src.replace(b"\r\n",b"\n")).hexdigest(),
        "source_git_blob_sha1":subprocess.check_output(["git","rev-parse","HEAD:docs/design/BA-USE-CASE-SIMULATOR.html"],cwd=ROOT,text=True).strip(),"scenes":len(SCENES),
        "actions":len(receipts),"page_errors":errors,
        "video_bytes":target.stat().st_size,
        "video_sha256":hashlib.sha256(target.read_bytes()).hexdigest(),
        "transitions":receipts}
    (OUT/"recording-receipt.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in receipt.items() if k!="transitions"},ensure_ascii=True))
if __name__ == "__main__":
    record()
