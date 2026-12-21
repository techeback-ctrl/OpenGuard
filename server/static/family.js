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

function compact(seconds) {
  if (seconds === 0) return "Hết giờ";
  if (seconds < 60) return "Còn dưới 1 phút";
  const mins = Math.floor(seconds / 60), hours = Math.floor(mins / 60);
  if (!hours) return "Còn " + mins + " phút";
  return "Còn " + hours + " giờ" + (mins % 60 ? " " + mins % 60 + " phút" : "");
}

function lastSeen(ms, now) {
  if (!ms) return "Chưa có tín hiệu";
  const when = date.format(ms) === date.format(now) ? time.format(ms) : date.format(ms);
  return "Lần cuối " + when;
}

export function drawFamilyTimes(now) {
  for (const [output, source] of sources) {
    const balance = source.online ? remaining(source.clock, now) : null;
    output.classList.toggle("low", !!balance && balance.value <= 600);
    output.classList.toggle("quiet", !balance);
    text(output, balance ? compact(balance.value) :
      source.online ? "Chờ xác nhận" : lastSeen(source.seen, now));
  }
}

function machine(row, {id, source, waiting, area}) {
  const status = row.querySelector(".machine-status"), link = row.querySelector("[data-family-open]");
  const output = row.querySelector(".machine-time");
  text(link.querySelector("bdi"), source.querySelector("[data-device-name]").textContent);
  const state = source.querySelector("[data-device-presence]");
  const online = !!state?.classList.contains("online");
  text(status, waiting ? "Chờ ghép nối" : state.textContent);
  status.classList.toggle("online", online);
  status.classList.toggle("waiting", !!waiting);
  const target = area === "overview" ? null : source.querySelector('[data-route="' + area + '"]');
  const detail = "#overview/" + encodeURIComponent(id);
  copyLink(link, waiting ? "#profiles" : target?.pathname || detail);
  if (waiting) return text(output, "Ghép nối");
  sources.set(output, {online, clock: source.querySelector("[data-device-balance]"),
    seen: Number(source.querySelector("[data-device-seen]").dataset.lastSeen)});
}

function child(group, {card, area}) {
  const name = card.querySelector("h2").textContent;
  const fullReport = card.querySelector('[data-route="profile-report"]')?.pathname;
  const link = group.querySelector("h2 a"), report = group.querySelector(".family-report");
  text(link, name);
  text(group.querySelector(".avatar"), name.trim().split(/\s+/).slice(-2).map(w=>w[0]).join("").toUpperCase());
  copyLink(link, fullReport);
  copyLink(report, fullReport);
  report.hidden = !fullReport || area === "policy";
  report.setAttribute("aria-label", "Báo cáo của " + name);
  const active = Array.from(card.querySelectorAll(".active-devices [data-device]"),
    source => ({id: source.dataset.device, source, area}));
  const waiting = Array.from(card.querySelectorAll("[data-registration]"),
    source => ({id: "pending:" + source.dataset.registration, source, area, waiting: true}));
  text(group.querySelector("small"), active.length + " thiết bị");
  group.querySelector(".family-empty-row").hidden = active.length + waiting.length > 0;
  reconcile(group.querySelector(".family-machines"), [...active, ...waiting], "familyDevice", "family-row", machine);
}

export function drawFamily(cards, area, requestsEnabled) {
  sources.clear();
  const items = cards.map(card => ({id:card.dataset.dashboardChild, card, area}));
  reconcile(groups, items, "familyChild", "family-group", child);
  text(byId("family-count"), String(cards.length));
  const online = Array.from(sources.values()).filter(source => source.online).length;
  text(byId("family-online"), online + "/" + sources.size);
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
