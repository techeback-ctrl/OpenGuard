import {requestNotices} from "/ui/dashboard-assets/dashboard_notices.js";

const root = document.getElementById("dashboard");
const countdown = document.getElementById("heartbeat-refresh");
const children = document.getElementById("dashboard-children");
const intervalMs = 15000;
const online = () => root.dataset.pairReady === "true" && navigator.onLine && !document.hidden;
const denied = () => root.dispatchEvent(new Event("dashboard-denied"));
const notices = requestNotices(root, online, denied);
let controller, timer, deadline;
let retrying = false;

function copyText(current, incoming) {
  if (current.textContent !== incoming.textContent) current.textContent = incoming.textContent;
}

function mergeRows(current, incoming, attribute, update) {
  const existing = new Map(Array.from(current.children, node => [node.getAttribute(attribute), node]));
  let cursor = current.firstElementChild;
  for (const node of Array.from(incoming.children)) {
    const key = node.getAttribute(attribute);
    const old = existing.get(key);
    if (old) {
      if (key !== null) update(old, node);
      existing.delete(key);
      cursor = old.nextElementSibling;
    } else {
      current.insertBefore(node, cursor);
    }
  }
  for (const node of existing.values()) node.remove();
}

function updateDevice(current, incoming) {
  const presence = current.querySelector("[data-device-presence]");
  const next = incoming.querySelector("[data-device-presence]");
  current.toggleAttribute("data-unnamed", incoming.hasAttribute("data-unnamed"));
  for (const selector of ["[data-device-name]", "[data-rename-device]"]) {
    copyText(current.querySelector(selector), incoming.querySelector(selector));
  }
  for (const selector of ["[data-device-presence]", "[data-device-version]", "[data-device-seen]"]) {
    copyText(current.querySelector(selector), incoming.querySelector(selector));
  }
  current.querySelector("[data-quota]").replaceWith(incoming.querySelector("[data-quota]"));
  if (presence.classList.contains("revoked") !== next.classList.contains("revoked")) {
    current.querySelector("[data-device-actions]").replaceWith(incoming.querySelector("[data-device-actions]"));
  }
  presence.className = next.className;
}

function updateDashboard(page) {
  const next = page.getElementById("dashboard");
  if (next?.dataset.csrf !== root.dataset.csrf) return denied();
  root.dataset.serverMs = next.dataset.serverMs;
  for (const id of ["child-count", "device-count", "online-count"]) {
    copyText(document.getElementById(id), page.getElementById(id));
  }
  mergeRows(children, page.getElementById("dashboard-children"), "data-dashboard-child", (current, incoming) => {
    copyText(current.querySelector("h2"), incoming.querySelector("h2"));
    mergeRows(current.querySelector(".pending-devices"), incoming.querySelector(".pending-devices"),
      "data-registration", (row, nextRow) => {
        copyText(row.querySelector("[data-device-name]"), nextRow.querySelector("[data-device-name]"));
      });
    for (const selector of [".active-devices", ".revoked-devices"]) {
      mergeRows(current.querySelector(selector), incoming.querySelector(selector), "data-device", updateDevice);
    }
    const group = current.querySelector(".revoked-group");
    group.hidden = incoming.querySelector(".revoked-group").hidden;
    copyText(group.querySelector("summary"), incoming.querySelector(".revoked-group summary"));
  });
  root.dispatchEvent(new Event("dashboard-updated"));
}

function resetCountdown() {
  deadline = performance.now() + intervalMs;
  countdown.textContent = "Cập nhật sau " + intervalMs / 1000 + " giây";
}

async function refresh() {
  if (controller || !online()) return;
  const attempt = new AbortController();
  controller = attempt;
  countdown.textContent = "Đang cập nhật…";
  try {
    const response = await fetch("/ui/parent", {
      credentials: "same-origin", cache: "no-store", mode: "same-origin", redirect: "manual",
      headers: {"X-CSRF-Token": root.dataset.csrf}, signal: attempt.signal
    });
    if (response.status === 401 || response.status === 403 || response.type === "opaqueredirect") return denied();
    if (!response.ok) throw new Error("dashboard unavailable");
    const page = new DOMParser().parseFromString(await response.text(), "text/html");
    if (online() && controller === attempt) {
      retrying = false;
      updateDashboard(page);
    }
  } catch {
    if (online() && controller === attempt) {
      retrying = true;
      countdown.textContent = "Chưa cập nhật được. Đang chờ lần thử tiếp theo.";
    }
  } finally {
    if (controller === attempt) {
      controller = null;
      deadline = performance.now() + intervalMs;
    }
  }
}

function tick() {
  if (!online()) return;
  root.dispatchEvent(new Event("dashboard-tick"));
  if (controller) return;
  const seconds = Math.max(0, Math.ceil((deadline - performance.now()) / 1000));
  if (seconds === 0) refresh();
  else countdown.textContent = (retrying ? "Thử lại sau " : "Cập nhật sau ") + seconds + " giây";
}

function start() {
  if (timer) return;
  resetCountdown();
  timer = setInterval(tick, 1000);
  notices.start();
}

function stop() {
  clearInterval(timer);
  timer = null;
  if (controller) controller.abort();
  controller = null;
  notices.stop();
}

root.addEventListener("dashboard-ready", start);
root.addEventListener("dashboard-refresh", () => {
  controller?.abort();
  controller = null;
  refresh();
});
root.addEventListener("dashboard-suspended", stop);
if (online()) start();
