"use strict";
(() => {
  const report = document.getElementById("report-content");
  const notice = document.getElementById("notice");
  const countdown = document.getElementById("countdown");
  const form = document.getElementById("delete-form");
  let busy = false;
  let uncertain = false;
  let hidden = false;
  const start = performance.now();
  const seconds = countdown && countdown.dataset.seconds !== "" ? Number(countdown.dataset.seconds) : null;

  function hide(message) {
    hidden = true;
    report.hidden = true;
    report.replaceChildren();
    notice.textContent = message;
    const receipt = document.getElementById("deletion-receipt");
    if (receipt) receipt.hidden = true;
  }

  function refresh() {
    if (busy || uncertain || document.hidden || !navigator.onLine) return;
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
    if (performance.now() - start >= 15000 && !busy && !uncertain) refresh();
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

  if (!form) return;
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (busy || !form.elements.confirmation.checked) return;
    busy = true;
    uncertain = true;
    const button = form.querySelector("button");
    button.disabled = true;
    hide("Đang gửi yêu cầu xóa...");
    try {
      const response = await fetch(form.dataset.api, {
        method: "POST", credentials: "same-origin", cache: "no-store",
        headers: {"Content-Type": "application/json", "X-CSRF-Token": form.elements.csrf.value},
        body: JSON.stringify({confirmation: true, idempotency_key: form.elements.idempotency_key.value,
          expected_generation: Number(form.elements.expected_generation.value)})
      });
      if (response.status === 409) {
        notice.textContent = "Thế hệ xóa đã thay đổi hoặc biên nhận hết hạn. Tải lại trang để xác minh; không tự gửi lại.";
        return;
      }
      if (!response.ok) throw new Error("rejected");
      const value = await response.json();
      if (value.receipt_id !== form.elements.idempotency_key.value) throw new Error("receipt");
      uncertain = false;
      location.reload();
    } catch (_) {
      notice.textContent = "Chưa xác minh được kết quả xóa. Hãy thử lại cùng yêu cầu; không tạo mã mới.";
      button.disabled = false;
    } finally {
      busy = false;
    }
  });
})();
