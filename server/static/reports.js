import {updateReport, watchPage} from "/ui/assets/live_views.js";

const panel = document.querySelector("[data-report-view]");
const notice = document.getElementById("report-tab-status");
let loadedAt = performance.now();

function seconds(node) {
  const value = node.querySelector("#countdown")?.dataset.seconds;
  return value ? Number(value) : null;
}

function clear(message) {
  panel.replaceChildren();
  notice.hidden = false;
  notice.textContent = message;
}

function apply(page) {
  const view = page.querySelector("[data-report-view]");
  if (!view?.querySelector("#report-content") || seconds(view) === 0) throw new Error("report unavailable");
  if (!panel.firstElementChild) panel.replaceChildren(...view.children);
  else updateReport(panel, view);
  loadedAt = performance.now();
  notice.hidden = true;
  notice.textContent = "";
  panel.dispatchEvent(new Event("report-loaded"));
}

function tick() {
  const total = seconds(panel);
  if (total === null) return;
  const left = Math.max(0, total - Math.ceil((performance.now() - loadedAt) / 1000));
  const days = Math.floor(left / 86400), hours = Math.floor(left % 86400 / 3600);
  const minutes = Math.floor(left % 3600 / 60);
  panel.querySelector("#countdown").textContent =
    days + " ngày " + hours + " giờ " + minutes + " phút " + left % 60 + " giây";
}

watchPage({path:location.pathname, apply, clear, expiry:() => {
  const total = seconds(panel);
  return total === null ? null : total * 1000;
}});
window.setInterval(tick, 1000);
