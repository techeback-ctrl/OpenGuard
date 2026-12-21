import {updateAudit, watchPage} from "/ui/assets/live_views.js";

const content = document.getElementById("audit-content");

function selectVersion() {
  const links = Array.from(content.querySelectorAll("[data-policy-versions] a"));
  const selected = links.find(link => link.hash === location.hash) || links[0];
  for (const link of links) {
    if (link === selected) link.setAttribute("aria-current", "true");
    else link.removeAttribute("aria-current");
    const entry = document.getElementById(link.hash.slice(1));
    if (entry) entry.hidden = link !== selected;
  }
}

function clear(message) {
  content.hidden = true;
  content.replaceChildren();
  document.getElementById("audit-notice").textContent = message;
  const name = document.getElementById("history-device");
  if (name) name.textContent = "";
}

function apply(page) {
  const incoming = page.getElementById("audit-content");
  if (!incoming || Number(incoming.dataset.expiryMs) <= 0) return clear("Đang xác minh lịch sử hiện hành.");
  updateAudit(document, page);
  content.hidden = false;
  selectVersion();
}

content.addEventListener("click", event => {
  const link = event.target.closest("[data-policy-versions] a");
  if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  history.replaceState(null, "", link.hash);
  selectVersion();
});
window.addEventListener("hashchange", selectVersion);
selectVersion();
watchPage({path:location.pathname, apply, clear, expiry:() => Number(content.dataset.expiryMs)});
