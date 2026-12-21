import {requestNotices} from "/ui/dashboard-assets/dashboard_notices.js";

const root = document.getElementById("dashboard");
const countdown = document.getElementById("heartbeat-refresh");
const children = document.getElementById("dashboard-children");
const intervalMs = 15000;
const online = () => root.dataset.pairReady === "true" && navigator.onLine && !document.hidden;
const denied = () => root.dispatchEvent(new Event("dashboard-denied"));
const notices = requestNotices(root, online, denied);
let controller, timer, deadline;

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
  current.querySelector("[data-device-seen]").dataset.lastSeen = incoming.querySelector("[data-device-seen]").dataset.lastSeen;
  const clock = current.querySelector("[data-device-balance]"), source = incoming.querySelector("[data-device-balance]");
  for (const name of ["seconds", "counting", "seenMs", "untilMs"]) {
    if (source.dataset[name] === undefined) delete clock.dataset[name];
    else if (clock.dataset[name] !== source.dataset[name]) clock.dataset[name] = source.dataset[name];
  }
  if (source.dataset.seconds === undefined) {
    copyText(clock, source);
    clock.removeAttribute("data-clock");
    clock.nextElementSibling.textContent = "";
  }
  if (presence.classList.contains("revoked") !== next.classList.contains("revoked")) {
    current.querySelector("[data-device-actions]").replaceWith(incoming.querySelector("[data-device-actions]"));
  }
  presence.className = next.className;
}

function updateDashboard(page) {
  const next = page.getElementById("dashboard");
  if (next?.dataset.csrf !== root.dataset.csrf) return denied();
  root.dataset.serverMs = next.dataset.serverMs;
  for (const id of ["child-count", "device-count", "online-count", "pending-count"]) {
    copyText(document.getElementById(id), page.getElementById(id));
  }
  mergeRows(children, page.getElementById("dashboard-children"), "data-dashboard-child", (current, incoming) => {
    const title = current.querySelector("h2"), replacement = incoming.querySelector("h2");
    copyText(title, replacement);
    title.toggleAttribute("data-profile-label", replacement.hasAttribute("data-profile-label"));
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

function lastUpdate() {
  const time = new Date(Number(root.dataset.serverMs)).toLocaleTimeString("vi-VN", {timeZone:"Asia/Ho_Chi_Minh"});
  countdown.textContent = "Cập nhật lúc " + time + " · Tự đồng bộ mỗi 15 giây";
}

async function refresh() {
  if (controller || !online()) return;
  const attempt = new AbortController();
  controller = attempt;
  const timeout = setTimeout(() => attempt.abort(), 12000);
  try {
    const response = await fetch("/ui/parent", {
      credentials: "same-origin", cache: "no-store", mode: "same-origin", redirect: "manual",
      headers: {"X-CSRF-Token": root.dataset.csrf}, signal: attempt.signal
    });
    if (response.status === 401 || response.status === 403 || response.type === "opaqueredirect") return denied();
    if (!response.ok) throw new Error("dashboard unavailable");
    const page = new DOMParser().parseFromString(await response.text(), "text/html");
    if (online() && controller === attempt) {
      updateDashboard(page);
      if (online()) lastUpdate();
    }
  } catch {
    if (online() && controller === attempt) {
      countdown.textContent = "Chưa cập nhật được. Đang chờ lần thử tiếp theo.";
    }
  } finally {
    clearTimeout(timeout);
    if (controller === attempt) {
      controller = null;
      deadline = performance.now() + intervalMs;
    }
  }
}

function tick() {
  if (!online()) return;
  root.dispatchEvent(new Event("dashboard-tick"));
  if (!controller && performance.now() >= deadline) refresh();
}

function start() {
  if (timer) return;
  lastUpdate();
  deadline = performance.now() + intervalMs;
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
