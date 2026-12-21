import {pageNotices} from "/ui/dashboard-assets/dashboard_notices.js";
import {updateRequests, watchPage} from "/ui/assets/live_views.js";

const header = document.querySelector(".dashboard-header-actions");
const root = document.getElementById("request-content");
const notice = document.getElementById("request-notice");
const route = document.getElementById("request-refresh").pathname;
let submitting = false;

pageNotices(header);

function apply(page) {
  const next = page.getElementById("request-content");
  if (!next || next.dataset.sessionCheck !== root.dataset.sessionCheck) {
    throw new Error("request session changed");
  }
  if (root.hidden) {
    root.replaceChildren(...next.children);
    root.hidden = false;
    notice.textContent = "";
    document.getElementById("request-updated").textContent = page.getElementById("request-updated").textContent;
  } else {
    updateRequests(document, page);
  }
}

function clear(message) {
  root.hidden = true;
  root.replaceChildren();
  notice.textContent = message;
}

// A native POST may have returned an error document. Poll only a GET listing.
const path = location.pathname.startsWith(route + "/page/") ? location.pathname : route;
window.addEventListener("pageshow", event => { if (event.persisted) submitting = false; });
const stop = watchPage({path, apply, clear, busy: () => submitting});
root.addEventListener("submit", event => {
  if (submitting) return event.preventDefault();
  submitting = true;
  stop();
  root.querySelectorAll("button").forEach(button => button.disabled = true);
  notice.textContent = "Đang gửi. Không tạo yêu cầu mới trước khi xác minh kết quả.";
});
