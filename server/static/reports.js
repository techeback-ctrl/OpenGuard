"use strict";
(() => {
  const report = document.getElementById("report-content");
  const notice = document.getElementById("notice");
  const countdown = document.getElementById("countdown");
  let hidden = false;
  const start = performance.now();
  const seconds = countdown && countdown.dataset.seconds !== "" ? Number(countdown.dataset.seconds) : null;

  function hide(message) {
    hidden = true;
    report.hidden = true;
    report.replaceChildren();
    notice.textContent = message;
  }

  function refresh() {
    if (document.hidden || !navigator.onLine) return;
    hide("Đang lấy dữ liệu hiện hành...");
    location.reload();
  }

  function tick() {
    if (seconds !== null && !hidden) {
      const left = Math.max(0, seconds - Math.ceil((performance.now() - start) / 1000));
      const d = Math.floor(left / 86400);
      const h = Math.floor((left % 86400) / 3600);
      const m = Math.floor((left % 3600) / 60);
      const s = left % 60;
      countdown.textContent = d + " ngày " + h + " giờ " + m + " phút " + s + " giây";
      if (left === 0) {
        hide("Dữ liệu đã đến hạn xóa. Đang cập nhật.");
        refresh();
      }
    }
    if (performance.now() - start >= 15000) refresh();
  }

  window.addEventListener("offline", () => hide("Mất kết nối. Không hiển thị báo cáo cũ."));
  window.addEventListener("online", refresh);
  window.addEventListener("pagehide", () => hide("Báo cáo đã đóng."));
  window.addEventListener("pageshow", (event) => { if (event.persisted) refresh(); });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) hide("Báo cáo đã tạm ẩn.");
    else if (hidden) refresh();
  });
  window.setInterval(tick, 1000);

})();
