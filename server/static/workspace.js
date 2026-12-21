import {ranges} from "/ui/dashboard-assets/week.js";
import {showProfiles} from "/ui/dashboard-assets/profiles.js";
import {clearTrends, showTrends} from "/ui/dashboard-assets/family_reports.js";
import {clearFamily, clockText, drawFamily, drawFamilyTimes, remaining, showPending} from "/ui/dashboard-assets/family.js";

const root = document.getElementById("dashboard");
const requestsEnabled = root.dataset.requestsEnabled === "true";
const byId = id => document.getElementById(id);
const profilePicker = byId("child-select"), devicePicker = byId("device-select");
const all = (node, selector) => Array.from(node.querySelectorAll(selector));
const profiles = () => all(root, "[data-dashboard-child]");
const rail = key => root.querySelector('[data-work-link="' + key + '"]');
const route = (area, key) => area?.querySelector('[data-route="' + key + '"]')?.pathname;
const label = card => card.querySelector("h2").textContent;
const deviceName = row => row.querySelector("[data-device-name]").textContent;
const ready = () => root.dataset.pairReady === "true" && !root.hidden;
const vietnam = {timeZone: "Asia/Ho_Chi_Minh"};
const stamp = new Intl.DateTimeFormat("vi-VN", {...vietnam, dateStyle: "short", timeStyle: "short"});
let controller, current, expiry;
let selectedBalance = null;
// Use the server's sample age and a monotonic clock, independent of the parent's wall clock.
let serverOffset = Number(root.dataset.serverMs) - performance.now();

function options(select, choices, value, fallback) {
  const items = choices.length ? choices : [[fallback, ""]];
  if (items.length !== select.length || items.some(([text, id], i) =>
    select.options[i].value !== id || select.options[i].text !== text)) {
    select.replaceChildren(...items.map(([text, id]) => new Option(text, id)));
  }
  select.disabled = !choices.length;
  select.value = choices.some(([, id]) => id === value) ? value : items[0][1];
}

function selection(requested, child) {
  const cards = profiles();
  const match = cards.find(card => all(card, "[data-device]").some(row => row.dataset.device === requested));
  if ((requested && !match) || (child && !cards.some(card => card.dataset.dashboardChild === child))) return null;
  const names = cards.map(label);
  const rows = cards.map((card, i) => {
    const id = card.dataset.dashboardChild, name = names[i];
    return [names.indexOf(name) === names.lastIndexOf(name) ? name : name + " · " + id, id];
  });
  options(profilePicker, rows, match?.dataset.dashboardChild || child, "Chưa có hồ sơ");
  const card = cards.find(node => node.dataset.dashboardChild === profilePicker.value);
  for (const item of cards) item.querySelector("[data-selected]").hidden = item !== card;
  const devices = card ? all(card, "[data-device]") : [];
  const active = devices.find(row => row.querySelector(".online")) || devices.find(row => !row.querySelector(".revoked"));
  const items = devices.map(row => [deviceName(row) + (row.querySelector(".revoked") ? " · Đã thu hồi" : ""), row.dataset.device]);
  options(devicePicker, items, requested || active?.dataset.device, "Chưa ghép nối");
  const device = devices.find(row => row.dataset.device === devicePicker.value);
  if (child && device) history.replaceState(null, "", "#overview/" + device.dataset.device);
  return {card, device, name: card ? label(card) : "", count: cards.length};
}

function links(card, device) {
  const policy = route(device, "policy"), commands = route(device, "commands");
  const reports = route(device, "reports") || route(card, "profile-report");
  const targets = {policy, commands, schedule: policy && policy + "#schedule",
    history: policy && route(card, "audit") && policy + "/history/1",
    bonus: commands && commands + "#add15", lock: commands && commands + "#lock",
    web: reports && reports + "#web", apps: reports && reports + "#apps"};
  for (const link of all(root, "[data-target]")) {
    const dest = targets[link.dataset.target];
    link.hidden = !dest;
    if (dest) link.href = dest;
    else link.removeAttribute("href");
  }
  if (rail("policy")) rail("policy").href = "/ui/parent/policies/family";
  if (rail("reports")) rail("reports").href = "#reports";
  byId("today-policy").hidden = !policy;
  for (const panel of all(root, "[data-report-box]")) panel.hidden = !reports;
  return {policy, reports};
}

function pageHeader(scope, area) {
  const listing = area === "profiles", reporting = area === "reports";
  const date = new Date(Number(root.dataset.serverMs)).toLocaleDateString("vi-VN",
    {...vietnam, weekday: "long", day: "numeric", month: "numeric"});
  const titles = {profiles: "Hồ sơ trẻ", policy: "Chính sách", reports: "Báo cáo", overview: "Tổng quan gia đình"};
  if (!reporting) {
    byId("workspace-title").textContent = scope ? "Hôm nay của " + scope.name : titles[area];
    byId("workspace-subtitle").textContent = area === "policy" ?
      "Quản lý quy tắc chung và ngoại lệ cho từng trẻ." : date + " · giờ Việt Nam";
  }
  byId("workspace-subtitle").hidden = listing;
  byId("profile-counts").hidden = !listing;
  byId("current-avatar").textContent = scope ? scope.name.split(/\s+/).slice(-2).map(s => s[0]).join("").toUpperCase() : "";
  root.querySelector(".workspace-context").hidden = !scope;
  byId("family-home").hidden = !!scope;
  byId("profile-list").hidden = !listing;
  byId("workspace-overview").hidden = !scope;
  byId("family-overview").hidden = listing || reporting || !!scope;
  byId("report-period").hidden = !reporting;
  if (byId("family-reports")) byId("family-reports").hidden = !reporting;
  if (byId("add-profile")) byId("add-profile").hidden = reporting || (!listing && (!!scope || profiles().length > 0));
  for (const item of all(root, "[data-work-link]")) item.removeAttribute("aria-current");
  rail(area)?.setAttribute("aria-current", "page");
}

function deviceDetails(device) {
  const state = device?.querySelector("[data-device-presence]");
  byId("selected-presence").className = state?.className || "";
  byId("selected-presence").textContent = state?.textContent || "";
  byId("selected-device").textContent = device ? deviceName(device) : "Chưa có thiết bị ghép nối";
  const rename = byId("selected-rename");
  rename.hidden = !device;
  rename.textContent = device?.querySelector("[data-rename-device]").textContent || "";
  byId("selected-seen").textContent = device?.querySelector("[data-device-seen]").textContent || "";
  const balance = device?.querySelector("[data-device-balance]");
  selectedBalance = state && !state.classList.contains("revoked") ? balance : null;
  byId("selected-quota").hidden = !selectedBalance;
  if (!selectedBalance) {
    byId("selected-balance").textContent = "";
    byId("selected-quota").querySelector("[data-balance-note]").textContent = "";
  }
  const version = device?.querySelector("[data-device-version]").textContent;
  byId("published-policy").textContent = Number(version) ? "Đã xuất bản v" + version : "Chưa xuất bản chính sách";
}

function drawBalance(source, target, now) {
  const balance = remaining(source, now);
  const {seconds} = source.dataset;
  let text = source.textContent, note = "";
  if (balance) {
    const {age, running, value} = balance;
    text = clockText(value);
    const state = running ? (Number(seconds) > 0 ? "Ước tính · " : "") : "Tạm dừng · ";
    note = state + (age ? "Đồng bộ " + age + " giây trước" : "Đồng bộ vừa xong");
  } else if (seconds !== undefined) {
    text = "Chờ thiết bị xác nhận";
  }
  target.toggleAttribute("data-clock", !!balance);
  if (target.textContent !== text) target.textContent = text;
  target.nextElementSibling.textContent = note;
}

function drawBalances() {
  if (!ready()) return;
  const now = serverOffset + performance.now();
  if (!byId("family-overview").hidden) {
    drawFamilyTimes(now);
  } else if (!byId("profile-list").hidden) {
    for (const row of all(root, "[data-device-balance][data-seconds]")) drawBalance(row, row, now);
  } else if (selectedBalance) {
    drawBalance(selectedBalance, byId("selected-balance"), now);
  }
}

async function read(path, signal, html = false) {
  const response = await fetch(path, {signal, credentials: "same-origin", mode: "same-origin",
    cache: "no-store", redirect: "error", headers: {"X-CSRF-Token": root.dataset.csrf}});
  if ([401, 403].includes(response.status) && !signal.aborted) root.dispatchEvent(new Event("dashboard-denied"));
  if (!response.ok) throw new Error("unavailable");
  const data = html ? new DOMParser().parseFromString(await response.text(), "text/html") : await response.json();
  if (signal.aborted || !ready()) throw new Error("retired");
  return data;
}

function requestRow(item) {
  const row = document.createElement("div"), detail = document.createElement("div");
  const title = document.createElement("strong"), time = document.createElement("small");
  const link = document.createElement("a");
  title.textContent = item.kind === "extra_time" ? "Xin thêm giờ" : "Báo chặn nhầm · " + item.subject;
  const machine = all(root, "[data-device]").find(row => row.dataset.device === item.device_id);
  time.textContent = stamp.format(item.requested_at / 1000) + (machine ? " · " + deviceName(machine) : "");
  link.href = "/ui/parent/requests#request-" + encodeURIComponent(item.request_id);
  link.className = "workspace-button" + (item.status === "pending" ? " primary" : "");
  link.textContent = {granted: "Đã chấp thuận", pending: "Phản hồi", denied: "Đã từ chối"}[item.status];
  detail.append(title, time);
  row.append(detail, link);
  return row;
}

async function requests(card, device, signal) {
  const list = byId("queue-items"), count = byId("queue-count");
  byId("queue-panel").hidden = !requestsEnabled;
  if (!requestsEnabled) return;
  try {
    const data = await read("/parent/requests", signal);
    if (signal.aborted) return;
    if (!card) return showPending(data);
    const items = data.requests.filter(item => item.child_id === card.dataset.dashboardChild &&
      (!device || item.device_id === device.dataset.device));
    const pending = items.filter(item => item.status === "pending");
    const recent = [...pending, ...items.filter(item => item.status !== "pending")].slice(0, 5);
    count.textContent = pending.length + (data.truncated ? "+ đang chờ" : " đang chờ");
    count.classList.toggle("waiting", !!pending.length);
    const next = list.cloneNode(false);
    next.append(...recent.map(requestRow));
    if (!recent.length) next.textContent = "Chưa có yêu cầu gần đây.";
    if (data.truncated) next.append("Đang xét 100 yêu cầu mới nhất của gia đình.");
    if (!list.isEqualNode(next)) list.replaceChildren(...next.childNodes);
  } catch {
    if (!signal.aborted) {
      if (!card) return showPending(null);
      count.textContent = "";
      list.textContent = "Chưa tải được yêu cầu. Mở danh sách để kiểm tra.";
    }
  }
}

function clearReports(message) {
  clearTimeout(expiry);
  byId("today-web").textContent = message;
  byId("today-apps").textContent = message;
}

async function activities(path, signal) {
  try {
    const page = await read(path, signal, true);
    if (signal.aborted) return;
    const table = page.querySelector(".web-table");
    const remaining = page.querySelector("#countdown")?.dataset.seconds;
    if (!table || remaining === "0") throw new Error("unavailable");
    const apps = all(page, "[data-top-apps] tr").filter(row => row.querySelector("td")).slice(0, 4);
    for (const row of all(table, "tbody tr").slice(5)) row.remove();
    clearTimeout(expiry);
    const web = byId("today-web"), list = byId("today-apps");
    if (!table.querySelector("tbody tr")) web.textContent = "Chưa có dữ liệu hôm nay.";
    else if (!table.isEqualNode(web.firstElementChild)) web.replaceChildren(table);
    const rows = apps.map(row => {
      const line = document.createElement("div"), value = document.createElement("strong");
      value.textContent = row.cells[1].textContent;
      line.append(row.cells[0].textContent, value);
      return line;
    });
    if (!rows.length) list.textContent = "Chưa có dữ liệu hôm nay.";
    else if (list.children.length !== rows.length || rows.some((r,i) => !r.isEqualNode(list.children[i]))) {
      list.replaceChildren(...rows);
    }
    if (remaining && Number(remaining) * 1000 <= 2 ** 31 - 1) {
      expiry = setTimeout(() => clearReports("Đang xác minh dữ liệu…"), Number(remaining) * 1000);
    }
  } catch {
    if (!signal.aborted) clearReports("Chưa tải được báo cáo.");
  }
}

async function policyDetails(path, signal) {
  const route = path.slice(3);
  const state = byId("confirmed-policy"), schedule = byId("today-schedule");
  try {
    const model = await read(route, signal);
    if (signal.aborted) return;
    if (!model.policy) {
      state.textContent = schedule.textContent = "";
      return;
    }
    const day = new Intl.DateTimeFormat("en-US", {...vietnam, weekday: "short"}).format(new Date());
    const index = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].indexOf(day);
    const seconds = model.policy.quota[index < 5 ? "weekday_sec" : "weekend_sec"];
    const quota = Math.floor(seconds / 60) + " phút" + (seconds % 60 ? " " + seconds % 60 + " giây" : "");
    const hours = ranges(model.policy.schedule.slice(index * 48, (index + 1) * 48));
    schedule.textContent = "Hạn mức hôm nay · " + quota + " · Lịch v" + model.version + " · " + hours;
    const result = await read(route + "/sync", signal);
    if (signal.aborted) return;
    const applied = result.version === model.version && result.state === "applied" && result.ack_ms > 0;
    state.textContent = applied ? "Thiết bị đã xác nhận v" + result.version : "Chưa xác nhận áp dụng v" + model.version;
  } catch {
    if (!signal.aborted) {
      schedule.textContent = "";
      state.textContent = "Chưa kiểm tra được trạng thái áp dụng.";
    }
  }
}

function resolveView() {
  const [target, id] = location.hash.slice(1).split("/");
  if (id && ["overview", "child"].includes(target)) {
    const scope = target === "child" ? selection(null, id) : selection(id);
    if (scope) return {area:"overview", scope};
  }
  const area = ["profiles", "reports", "policy"].includes(target) && rail(target) ? target : "overview";
  for (const item of all(root, "[data-selected]")) item.hidden = true;
  return {area, scope:null};
}

function show() {
  if (!ready()) return;
  controller?.abort();
  controller = new AbortController();
  const {area, scope} = resolveView();
  const {card, device} = scope || {};
  const {policy, reports} = links(card, device);
  if (area !== "reports") clearTrends();
  pageHeader(scope, area);
  const key = [area, card?.dataset.dashboardChild, device?.dataset.device, policy, reports].join("|");
  if (key !== current) {
    clearFamily();
    byId("queue-items").textContent = "Đang tải yêu cầu…";
    for (const id of ["queue-count", "confirmed-policy", "today-schedule"]) byId(id).textContent = "";
    clearReports("Đang tải báo cáo…");
    current = key;
  }
  deviceDetails(device);
  if (area === "reports") return showTrends(profiles(), read, controller.signal);
  if (!scope && area !== "profiles") drawFamily(profiles(), area, requestsEnabled);
  drawBalances();
  if (area === "profiles") return showProfiles(profiles());
  const signal = controller.signal;
  if (card || profiles().length) requests(card, device, signal);
  if (reports) activities(reports, signal);
  if (policy) policyDetails(policy, signal);
}

function openDetail(hash) {
  byId("pair-close").click();
  history.pushState(null, "", hash);
  show();
  window.scrollTo(0, 0);
}

profilePicker.addEventListener("change", () => openDetail("#child/" + profilePicker.value));
devicePicker.addEventListener("change", () => openDetail("#overview/" + devicePicker.value));
byId("selected-rename").addEventListener("click", () => {
  const row = all(root, "[data-device]").find(node => node.dataset.device === devicePicker.value);
  row?.querySelector("[data-rename-device]").click();
});
root.addEventListener("click", event => {
  const button = event.target.closest("[data-open-child]");
  if (!button) return;
  openDetail("#child/" + button.closest("[data-dashboard-child]").dataset.dashboardChild);
});
window.addEventListener("hashchange", () => {
  if (!ready()) return;
  byId("pair-close").click();
  show();
  window.scrollTo(0, 0);
});
root.addEventListener("dashboard-suspended", () => {
  controller?.abort();
  selectedBalance = null;
  clearTrends();
  clearFamily();
  clearTimeout(expiry);
});
root.addEventListener("dashboard-ready", show);
root.addEventListener("report-period-change", show);
root.addEventListener("dashboard-tick", drawBalances);
root.addEventListener("dashboard-updated", () => {
  // A refresh of the same heartbeat must never rewind the countdown.
  serverOffset = Math.max(serverOffset, Number(root.dataset.serverMs) - performance.now());
  show();
});
if (ready()) show();
