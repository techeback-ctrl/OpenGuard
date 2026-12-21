"use strict";
{
  const nav = document.querySelector("[data-report-tabs]");
  const panel = document.querySelector("[data-report-view]");
  const notice = document.getElementById("report-tab-status");
  const footer = document.getElementById("report-footer");
  const reportFooter = footer.textContent;
  const scope = document.querySelector("[data-report-scope]");
  const tabs = new Map(Array.from(nav.querySelectorAll("[data-report-tab]"),
    link => [link.dataset.reportTab, link]));
  const fetchOptions = {mode: "same-origin", credentials: "same-origin", cache: "no-store"};
  const refreshMs = 15000;
  let controller, refreshTimer, loadedAt;
  let dirty = false;
  let submitting = false;
  let deletionFeedback = "";

  function period() {
    return location.pathname.endsWith("/week") ? "week" : "day";
  }

  function selection() {
    const match = /^#(requests|audit)(?:\/([1-9]\d{0,4}))?$/.exec(location.hash);
    if (match && tabs.has(match[1])) return {tab: match[1], page: match[2] || "1"};
    return {tab: period(), page: "1"};
  }

  function pagePath(tab, page) {
    const path = tabs.get(tab).pathname;
    if (tab === "audit") return path.slice(0, -1) + page;
    if (tab === "requests" && page !== "1") return path + "/page/" + page;
    return path;
  }

  function address(tab, page) {
    if (tab === "day" || tab === "week") return pagePath(tab, page);
    return location.pathname + "#" + tab + (page === "1" ? "" : "/" + page);
  }

  function markActive(tab) {
    for (const [key, link] of tabs) {
      if (key === tab) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    panel.setAttribute("aria-label", tabs.get(tab).textContent);
    const reportLink = document.querySelector('[data-work-link="reports"]');
    if (reportLink) reportLink.href = location.pathname;
    const allDevices = scope.querySelector(".all-devices");
    if (allDevices) allDevices.setAttribute("href", allDevices.pathname.replace(/\/(day|week)$/, "/" + period()));
    const labels = {requests: "Yêu cầu trên các thiết bị phụ huynh quản lý", audit: "Lịch sử của hồ sơ"};
    footer.textContent = labels[tab] ? "OpenGuard Kids · " + labels[tab] : reportFooter;
  }

  function message(text) {
    notice.textContent = text;
    notice.hidden = !text;
  }

  function stopLoading() {
    if (controller) controller.abort();
    controller = null;
    clearTimeout(refreshTimer);
  }

  function clear(text) {
    stopLoading();
    panel.replaceChildren();
    dirty = false;
    message(text);
  }

  function countdownSeconds(root = panel) {
    const output = root.querySelector("#countdown");
    return output && output.dataset.seconds !== "" ? Number(output.dataset.seconds) : null;
  }

  function refresh() {
    if (selection().tab === "requests" && (dirty || panel.contains(document.activeElement))) {
      refreshTimer = setTimeout(refresh, refreshMs);
    } else {
      load();
    }
  }

  function lifetime(root) {
    const expires = root.querySelector("#audit-content")?.dataset.expiryMs;
    const seconds = countdownSeconds(root);
    return Math.min(refreshMs, expires === undefined ? refreshMs : Number(expires),
      seconds === null ? refreshMs : seconds * 1000);
  }

  function updateCountdown() {
    const seconds = countdownSeconds();
    if (seconds === null) return;
    const left = Math.max(0, seconds - Math.ceil((performance.now() - loadedAt) / 1000));
    const days = Math.floor(left / 86400);
    const hours = Math.floor(left % 86400 / 3600);
    const minutes = Math.floor(left % 3600 / 60);
    panel.querySelector("#countdown").textContent =
      days + " ngày " + hours + " giờ " + minutes + " phút " + left % 60 + " giây";
  }

  async function readView(response) {
    if (!response.headers.get("Content-Type")?.startsWith("text/html")) throw new Error("report view");
    const html = new DOMParser().parseFromString(await response.text(), "text/html");
    const content = html.querySelector("[data-report-view]");
    if (!content) throw new Error("missing report view");
    return content;
  }

  function show(content) {
    const delay = lifetime(content);
    if (delay <= 0) {
      clear("Đang xác minh dữ liệu hiện hành…");
      refreshTimer = setTimeout(refresh, 1000);
      return;
    }
    const context = content.ownerDocument.querySelector("[data-report-scope]");
    if (context && !scope.contains(document.activeElement)) scope.replaceChildren(...context.children);
    panel.replaceChildren(...content.children);
    panel.dispatchEvent(new Event("report-loaded"));
    dirty = false;
    loadedAt = performance.now();
    message("");
    refreshTimer = setTimeout(refresh, delay);
  }

  async function load() {
    if (submitting || document.hidden) return;
    deletionFeedback = "";
    const {tab, page} = selection();
    markActive(tab);
    clear(navigator.onLine ? "Đang tải nội dung…" : "Mất kết nối. Nội dung sẽ tải lại khi có mạng.");
    if (!navigator.onLine) return;
    const attempt = new AbortController();
    controller = attempt;
    try {
      const response = await fetch(pagePath(tab, page), {...fetchOptions, signal: attempt.signal});
      if (!response.ok) throw new Error("report unavailable");
      const content = await readView(response);
      if (controller === attempt) show(content);
    } catch {
      if (controller === attempt) {
        scope.replaceChildren();
        message("Chưa tải được nội dung. Chọn lại tab để thử lại.");
      }
    } finally {
      if (controller === attempt) controller = null;
    }
  }

  function linkedView(link) {
    if (link.origin !== location.origin || link.search || link.hash) return null;
    const tab = link.dataset.reportTab;
    if (tabs.get(tab) === link) return {tab, page: "1"};
    if (!panel.contains(link)) return null;
    const active = selection().tab;
    if (active !== "requests" && active !== "audit") return null;
    if (link.pathname === pagePath(active, "1")) return {tab: active, page: "1"};
    const page = /\/([1-9]\d{0,4})$/.exec(link.pathname)?.[1];
    return page && link.pathname === pagePath(active, page) ? {tab: active, page} : null;
  }

  function navigate(event) {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey
        || event.shiftKey || event.altKey) return;
    const link = event.target.closest("a[href]");
    const target = link && linkedView(link);
    if (!target) return;
    event.preventDefault();
    if (submitting) return;
    const path = address(target.tab, target.page);
    if (path !== location.pathname + location.hash) history.pushState(null, "", path);
    load();
  }

  async function decide(form) {
    const body = new URLSearchParams(new FormData(form));
    const action = form.action;
    const initial = location.href;
    submitting = true;
    clear("Đang gửi phản hồi…");
    try {
      const response = await fetch(action, {...fetchOptions, method: "POST", body,
        referrerPolicy: "strict-origin"});
      const content = await readView(response);
      if (initial !== location.href || document.hidden || !navigator.onLine) return;
      history.replaceState(null, "", address("requests", "1"));
      show(content);
    } catch {
      if (initial === location.href && !document.hidden)
        message("Chưa xác minh được phản hồi. Chọn lại tab để kiểm tra danh sách.");
    } finally {
      submitting = false;
      if (initial !== location.href && !panel.firstElementChild) load();
    }
  }

  function hideActivity(text) {
    for (const selector of ["#notice", "#report-content", "#deletion-receipt"]) {
      const section = panel.querySelector(selector);
      if (!section) continue;
      section.replaceChildren();
      section.hidden = true;
    }
    message(text);
  }

  function deletionRequest(form) {
    const {csrf, idempotency_key, expected_generation} = form.elements;
    return {...fetchOptions, method: "POST",
      headers: {"Content-Type": "application/json", "X-CSRF-Token": csrf.value},
      body: JSON.stringify({confirmation: true, idempotency_key: idempotency_key.value,
        expected_generation: Number(expected_generation.value)})};
  }

  async function deleteActivity(form) {
    const initial = location.href;
    const button = form.querySelector("button");
    stopLoading();
    submitting = true;
    button.disabled = true;
    deletionFeedback = "Đang gửi yêu cầu xóa…";
    hideActivity(deletionFeedback);
    try {
      const response = await fetch(form.dataset.api, deletionRequest(form));
      if (response.status === 409) {
        deletionFeedback = "Thế hệ xóa đã thay đổi hoặc biên nhận hết hạn. Tải lại trang để xác minh; không tự gửi lại.";
        return;
      }
      if (!response.ok) throw new Error("deletion rejected");
      const receipt = await response.json();
      if (receipt.receipt_id !== form.elements.idempotency_key.value) throw new Error("receipt");
      deletionFeedback = "";
    } catch {
      deletionFeedback = "Chưa xác minh được kết quả xóa. Hãy thử lại cùng yêu cầu; không tạo mã mới.";
      button.disabled = false;
    } finally {
      submitting = false;
      if (initial !== location.href) load();
      else resume();
    }
  }

  function submit(event) {
    const form = event.target;
    if (!form.matches("#delete-form, form[data-decision]")) return;
    event.preventDefault();
    if (submitting || !navigator.onLine) return;
    if (form.id === "delete-form") {
      if (form.elements.confirmation.checked) deleteActivity(form);
    } else if (selection().tab === "requests") {
      decide(form);
    }
  }

  function suspend(text) {
    scope.replaceChildren();
    if (deletionFeedback) hideActivity(text);
    else clear(text);
  }

  function resume() {
    if (document.hidden || !navigator.onLine) return;
    if (deletionFeedback) message(deletionFeedback);
    else load();
  }

  nav.addEventListener("click", navigate);
  panel.addEventListener("click", navigate);
  panel.addEventListener("submit", submit);
  panel.addEventListener("change", () => { dirty = true; });
  panel.addEventListener("input", () => { dirty = true; });
  window.addEventListener("popstate", load);
  window.addEventListener("offline", () => suspend("Mất kết nối. Nội dung sẽ tải lại khi có mạng."));
  window.addEventListener("online", resume);
  window.addEventListener("pagehide", () => suspend("Báo cáo đã đóng."));
  window.addEventListener("pageshow", event => { if (event.persisted) resume(); });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) suspend("Báo cáo đã tạm ẩn.");
    else resume();
  });
  window.setInterval(updateCountdown, 1000);
  loadedAt = performance.now();
  if (selection().tab !== period()) load();
  else refreshTimer = setTimeout(refresh, lifetime(panel));
}
