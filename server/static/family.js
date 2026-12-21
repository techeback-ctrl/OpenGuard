// A read-only projection of the authenticated inventory. No implicit command target.
const byId = id => document.getElementById(id);
const groups = byId("family-groups");
const pending = byId("family-pending");
const zone = {timeZone: "Asia/Ho_Chi_Minh"};
const time = new Intl.DateTimeFormat("vi-VN", {...zone, hour: "2-digit", minute: "2-digit"});
const date = new Intl.DateTimeFormat("vi-VN", {...zone, day: "2-digit", month: "2-digit", year: "numeric"});
const sources = new Map();

function text(node, value) {
  if (node.textContent !== value) node.textContent = value;
}

function copyLink(node, path) {
  if (path && node.getAttribute("href") === path) return;
  if (path) node.setAttribute("href", path);
  else node.removeAttribute("href");
}

function template(id) {
  return byId(id).content.firstElementChild.cloneNode(true);
}

// Preserve the anchor under the keyboard or pointer between heartbeats.
function reconcile(parent, items, key, make, update) {
  const old = new Map(Array.from(parent.children, el => [el.dataset[key], el]));
  let next = parent.firstElementChild;
  for (const item of items) {
    const row = old.get(item.id) || template(make);
    row.dataset[key] = item.id;
    update(row, item);
    if (row !== next) parent.insertBefore(row, next);
    next = row.nextElementSibling;
    old.delete(item.id);
  }
  for (const row of old.values()) row.remove();
}

export function remaining(source, now) {
  const {seconds, counting, seenMs, untilMs} = source.dataset;
  if (seconds === undefined || now >= Number(untilMs)) return null;
  const age = Math.max(0, Math.floor((now - Number(seenMs)) / 1000));
  const running = counting === "1";
  return {age, running, value: Math.max(0, Number(seconds) - (running ? age : 0))};
}

export function clockText(seconds) {
  return [Math.floor(seconds / 3600), Math.floor(seconds / 60) % 60, seconds % 60]
    .map(value => String(value).padStart(2, "0")).join(":");
}

function lastSeen(ms, now) {
  if (!ms) return "Chưa có tín hiệu";
  const when = date.format(ms) === date.format(now) ? time.format(ms) : date.format(ms);
  return "Lần cuối " + when;
}

export function drawFamilyTimes(now) {
  for (const [output, source] of sources) {
    if (source.list.hidden) continue;
    const balance = source.online ? remaining(source.clock, now) : null;
    output.classList.toggle("low", !!balance && balance.value <= 600);
    output.classList.toggle("quiet", !balance);
    const fallback = source.online ? "Chờ xác nhận" : lastSeen(source.seen, now);
    text(output.firstElementChild, balance ? "Còn " + clockText(balance.value) : fallback);
    const note = !balance ? "" : !balance.value ? "Hết giờ" : balance.running ? "" : "Tạm dừng";
    text(output.lastElementChild, note);
  }
}

function machine(row, {id, source, waiting, area, online = false, list}) {
  const status = row.querySelector(".machine-status"), link = row.querySelector("[data-family-open]");
  const output = row.querySelector(".machine-time");
  text(link.querySelector("bdi"), source.querySelector("[data-device-name]").textContent);
  text(status, waiting ? "Chờ ghép nối" : source.querySelector("[data-device-presence]").textContent);
  status.classList.toggle("online", online);
  status.classList.toggle("waiting", !!waiting);
  const target = area === "overview" ? null : source.querySelector('[data-route="' + area + '"]');
  const detail = "#overview/" + encodeURIComponent(id);
  copyLink(link, waiting ? "#profiles" : target?.pathname || detail);
  if (waiting) return text(output.firstElementChild, "Ghép nối");
  sources.set(output, {online, list, clock: source.querySelector("[data-device-balance]"),
    seen: Number(source.querySelector("[data-device-seen]").dataset.lastSeen)});
}

function disclosure(group, name, area, total, online, waiting) {
  const toggle = group.querySelector("[data-family-toggle]");
  const machines = group.querySelector(".family-machines");
  const stats = group.querySelector(".family-stats");
  const empty = total + waiting === 0;
  group.querySelector(".family-empty-row").hidden = !empty;
  toggle.hidden = stats.hidden = empty || area !== "overview";
  // Keep expansion on the existing child row only. New rows start collapsed.
  if (empty) toggle.setAttribute("aria-expanded", "false");
  machines.hidden = !toggle.hidden && toggle.getAttribute("aria-expanded") !== "true";
  if (toggle.hidden) return;
  machines.id = "family-machines-" + encodeURIComponent(group.dataset.familyChild);
  toggle.setAttribute("aria-controls", machines.id);
  toggle.setAttribute("aria-label", "Danh sách thiết bị của " + name);
  const connected = stats.querySelector(".online"), offline = stats.querySelector(".offline");
  const pendingPair = stats.querySelector(".waiting");
  connected.hidden = offline.hidden = !total;
  text(connected, online + " trực tuyến");
  text(offline, total - online + " ngoại tuyến");
  pendingPair.hidden = !waiting;
  text(pendingPair, waiting + " chờ ghép nối");
}

groups.addEventListener("click", event => {
  const toggle = event.target.closest("[data-family-toggle]");
  if (!toggle || toggle.hidden) return;
  const machines = byId(toggle.getAttribute("aria-controls"));
  machines.hidden = !machines.hidden;
  toggle.setAttribute("aria-expanded", String(!machines.hidden));
  if (!machines.hidden) byId("dashboard").dispatchEvent(new Event("dashboard-tick"));
});

function child(group, {card, area}) {
  const name = card.querySelector("h2").textContent;
  const fullReport = card.querySelector('[data-route="profile-report"]')?.pathname;
  const link = group.querySelector("h2 a"), report = group.querySelector(".family-report");
  text(link, name);
  text(group.querySelector(".avatar"), name.trim().split(/\s+/).slice(-2).map(w=>w[0]).join("").toUpperCase());
  copyLink(link, fullReport);
  copyLink(report, fullReport && "#reports/" + encodeURIComponent(card.dataset.dashboardChild));
  report.hidden = !fullReport || area === "policy";
  report.setAttribute("aria-label", "Báo cáo của " + name);
  const list = group.querySelector(".family-machines");
  const active = Array.from(card.querySelectorAll(".active-devices [data-device]"),
    source => ({id: source.dataset.device, source, area, list, online: !!source.querySelector("[data-device-presence].online")}));
  const waiting = Array.from(card.querySelectorAll("[data-registration]"),
    source => ({id: "pending:" + source.dataset.registration, source, area, waiting: true}));
  text(group.querySelector("small"), active.length + " thiết bị");
  disclosure(group, name, area, active.length, active.filter(item => item.online).length, waiting.length);
  reconcile(list, [...active, ...waiting], "familyDevice", "family-row", machine);
}

export function drawFamily(cards, area, requestsEnabled) {
  sources.clear();
  const items = cards.map(card => ({id:card.dataset.dashboardChild, card, area}));
  reconcile(groups, items, "familyChild", "family-group", child);
  text(byId("family-count"), String(cards.length));
  const online = Array.from(sources.values()).filter(source => source.online).length;
  text(byId("family-total"), String(sources.size));
  text(byId("family-online"), String(online));
  text(byId("family-offline"), String(sources.size - online));
  byId("family-empty").hidden = !!cards.length;
  byId("family-note").hidden = !sources.size;
  pending.hidden = !requestsEnabled || !cards.length;
}

export function showPending(data) {
  const waiting = data?.requests.filter(item => item.status === "pending") || [];
  const grouped = new Map();
  for (const item of waiting) {
    if (!grouped.has(item.device_id)) grouped.set(item.device_id, []);
    grouped.get(item.device_id).push(item);
  }
  pending.classList.toggle("waiting", !!waiting.length);
  const count = waiting.length + " yêu cầu chờ duyệt";
  text(pending, !data ? "Xem danh sách yêu cầu" : data.truncated ? count + " trong 100 mục mới nhất" : count);
  for (const link of groups.querySelectorAll("[data-family-request]")) {
    const id = link.closest("[data-family-device]").dataset.familyDevice;
    const child = link.closest("[data-family-child]").dataset.familyChild;
    const items = (grouped.get(id) || []).filter(item => item.child_id === child);
    link.hidden = !items.length;
    if (!items.length) {
      link.removeAttribute("href");
      text(link, "");
      continue;
    }
    const item = items[0];
    copyLink(link, "/ui/parent/requests#request-" + encodeURIComponent(item.request_id));
    text(link, items.length > 1 ? items.length + " yêu cầu" :
      item.kind === "extra_time" ? "Xin thêm giờ" : "Báo chặn nhầm");
  }
}

export function clearFamily() {
  sources.clear();
  groups.replaceChildren();
  text(pending, "Yêu cầu của trẻ");
}
