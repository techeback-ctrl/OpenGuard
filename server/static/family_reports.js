import {distinguish} from "/ui/dashboard-assets/profiles.js";
import {dateText, drawChart, duration, node, number, track, update} from "/ui/dashboard-assets/report_charts.js";

const byId = id => document.getElementById(id);
const root = byId("dashboard"), panel = byId("family-reports"), period = byId("report-period");
const preferences = () => ({period:"week", day:-1, app:"allowed", web:"blocked", more:""});
let state = preferences(), current = "", snapshot = null;
const address = (child, device) => "#reports/" + child + (device ? "/" + device : "");
const title = card => card.querySelector("h2").textContent;

function members(cards) {
  return cards.map((card, index) => {
    const id = card.dataset.dashboardChild;
    const tag = distinguish(card, cards), name = title(card) + (tag ? " · " + tag : "");
    const initials = title(card).split(/\s+/).slice(-2).map(w => w[0]).join("").toUpperCase();
    return {card, id, index, name, initials, hash:address(id)};
  });
}

function inventory(cards) {
  const children = members(cards);
  const machines = children.flatMap(child => Array.from(child.card.querySelectorAll("[data-device]"), (row, index) => {
    const id = row.dataset.device, revoked = !!row.querySelector(".revoked");
    const label = row.querySelector("[data-device-name]").textContent;
    return {id, index, revoked, owner:child.name, ownerIndex:child.index, childId:child.id,
      name:label + (revoked ? " · Đã thu hồi" : ""), hash:address(child.id, id)};
  }));
  const [, target, selected] = location.hash.split("/");
  // Older policy pages linked directly to #reports/<device>.
  const legacy = !selected && machines.find(m => m.id === target);
  const child = children.find(c => c.id === (legacy?.childId || target));
  const owned = machines.filter(m => m.childId === child?.id);
  const device = owned.find(m => m.id === (legacy?.id || selected));
  if ((target && !child) || (selected && !device)) return null;
  return {children, machines, child, device, owned};
}

function groupData(scope, data) {
  const {children, child, device} = scope;
  const matches = new Map(data.usage.map(row => [row.device_id, row]));
  const machines = scope.machines.filter(m => (!child || m.childId === child.id) &&
    (!device || m.id === device.id) && (!m.revoked || device || matches.has(m.id)));
  for (const m of machines) {
    const row = matches.get(m.id);
    if (row && row.child_id !== m.childId) throw new Error("inventory changed");
    m.seconds = row?.seconds || data.days.map(() => 0);
    matches.delete(m.id);
  }
  if (matches.size) throw new Error("inventory changed");
  for (const member of children) {
    const own = machines.filter(m => m.childId === member.id);
    member.count = own.length;
    member.seconds = data.days.map((_, i) => own.reduce((n, m) => n + m.seconds[i], 0));
  }
  return {...scope, machines};
}

function options(select, rows, selected) {
  const choices = rows.map(item => new Option(item.name, item.id));
  update(select, choices);
  if (select.value !== selected) select.value = selected;
}

function controls(scope) {
  const {child, device, children, owned} = scope;
  const back = byId("family-home");
  back.href = child ? "#reports" : "#overview";
  back.textContent = child ? "← Báo cáo gia đình" : "Gia đình của tôi";
  byId("workspace-title").textContent = child ? "Báo cáo của " + child.name : "Báo cáo gia đình";
  byId("report-controls").hidden = !child;
  for (const b of period.querySelectorAll("button")) {
    b.setAttribute("aria-pressed", String(b.dataset.reportPeriod === state.period));
  }
  if (!child) return;
  options(byId("report-child"), children, child.id);
  const all = {name:owned.length ? "Tất cả thiết bị" : "Chưa có thiết bị", id:""};
  options(byId("report-device"), [all, ...owned], device?.id || "");
  byId("report-device").disabled = !owned.length;
}

function contextualLinks({child, device}) {
  const links = byId("report-links");
  links.hidden = !child;
  if (!child) return;
  const base = "/ui/parent/" + child.id;
  const path = base + (device ? "/devices/" + device.id : "") + "/reports/" + state.period;
  byId("report-details").href = path;
  byId("report-requests").hidden = root.dataset.requestsEnabled !== "true";
  const audit = child.card.querySelector('[data-route="audit"]');
  byId("report-history").hidden = !audit;
  if (audit) byId("report-history").href = audit.pathname;
  byId("report-privacy").href = base + "/reports/" + state.period + "#privacy";
}

function describe(scope, data) {
  const {child, device, children, machines} = scope;
  const end = dateText(data.days.at(-1).date);
  const start = dateText(data.days[0].date);
  const range = start === end ? (state.period === "week" ? "Tuần từ " : "Hôm nay · ") + end : start + " – " + end;
  const detail = device?.name || (child ? "" : children.length + " trẻ · ") + machines.length + " thiết bị";
  byId("workspace-subtitle").textContent = range + " · " + detail;
  const time = new Date(data.server_time_utc / 1000).toLocaleTimeString("vi-VN",
    {timeZone:data.timezone, hour:"2-digit", minute:"2-digit"});
  const zone = data.timezone === "Asia/Ho_Chi_Minh" ? "UTC+7" : data.timezone;
  byId("report-stamp").textContent = "Dữ liệu đã đồng bộ · Lập lúc " + time + " (" + zone + ")";
}

function statistics(data) {
  for (const stat of panel.querySelectorAll("[data-stat]")) {
    const key = stat.dataset.stat, value = data[key];
    if (stat.dataset.value === String(value)) continue;
    stat.dataset.value = value;
    if (key === "app_duration_sec") {
      const parts = duration(value).split(" ");
      stat.replaceChildren(...parts.map((part, i) => i % 2 ? node("small", "", " " + part + " ") : part));
    } else {
      stat.replaceChildren(number(value), node("small", "", key === "domain_query_count" ? " truy vấn" : " lần"));
    }
  }
}

function rankRow(row, web, blocked, first, index) {
  const item = node("li", blocked ? "blocked" : "");
  const count = row.blocked_count ?? row.query_count ?? row.duration_sec;
  const label = blocked ? number(count) + " lần" : web ? number(count) + " truy vấn" : duration(count);
  const subject = node("span");
  subject.append(node("bdi", "", row.subject));
  if (!blocked) subject.append(track(count, first, web ? 1 : 0));
  item.append(node("span", "report-position", index + 1), subject, node("strong", "", label));
  return item;
}

function ranking(mode, data) {
  const block = byId("rank-" + mode), web = mode === "web", blocked = state[mode] === "blocked";
  for (const b of block.querySelectorAll("[data-rank]")) {
    b.setAttribute("aria-pressed", String(b.dataset.rank === mode + "-" + state[mode]));
  }
  const rows = data[(blocked ? "blocked_" : "top_") + (web ? "domains" : "apps")];
  const more = block.querySelector("[data-more]"), expanded = state.more === mode;
  more.hidden = rows.length <= 3;
  more.setAttribute("aria-expanded", String(expanded));
  more.textContent = expanded ? "Thu gọn ↑" : "Xem cả " + rows.length + (web ? " tên miền ↓" : " ứng dụng ↓");
  const first = rows[0]?.duration_sec ?? rows[0]?.query_count;
  const items = rows.slice(0, expanded ? 10 : 3).map((row, i) => rankRow(row, web, blocked, first, i));
  const name = web ? "tên miền" : "ứng dụng";
  if (!items.length) items.push(node("li", "rank-empty", "Chưa ghi nhận " + name + (blocked ? " bị chặn" : "") + " trong kỳ."));
  update(block.querySelector("ol"), items);
}

function clearData(message) {
  snapshot = null;
  byId("report-data").hidden = true;
  byId("report-status").textContent = message;
  byId("workspace-subtitle").textContent = "";
  for (const stat of panel.querySelectorAll("[data-stat]")) {
    delete stat.dataset.value;
    stat.replaceChildren();
  }
  for (const id of ["report-chart", "report-people", "report-focus", "report-stamp"]) byId(id).replaceChildren();
  for (const list of panel.querySelectorAll("ol")) list.replaceChildren();
  for (const id of ["report-details", "report-history", "report-privacy"]) byId(id).removeAttribute("href");
}

export function clearTrends() {
  if (!panel || !current) return;
  if (!panel.isConnected) {
    snapshot = null;
    current = "";
    panel.replaceChildren();
    return;
  }
  clearData("");
  byId("report-child").replaceChildren();
  byId("report-device").replaceChildren();
  byId("family-home").href = "#overview";
  byId("family-home").textContent = "Gia đình của tôi";
  panel.querySelector("details").open = false;
  state = preferences();
  current = "";
}

function display(scope, data) {
  if (snapshot?.data.days[0].date !== data.days[0].date) state.day = -1;
  snapshot = {scope, data};
  describe(scope, data);
  statistics(data);
  drawChart(data, scope, state.day);
  ranking("app", data);
  ranking("web", data);
  contextualLinks(scope);
  byId("report-status").textContent = data.event_count ? "" : "Chưa có hoạt động được đồng bộ trong kỳ này.";
  byId("report-data").hidden = false;
}

export async function showTrends(cards, read, signal) {
  const filters = inventory(cards);
  if (!filters) {
    clearTrends();
    history.replaceState(null, "", "#reports");
    return showTrends(cards, read, signal);
  }
  const {child, device} = filters;
  const path = ["/parent/reports", state.period, child?.id, device?.id].filter(Boolean).join("/");
  if (path !== current) {
    state.day = -1;
    state.more = "";
    current = path;
    clearData("Đang tải báo cáo…");
  }
  controls(filters);
  if (!cards.length) {
    clearData("Chưa có hồ sơ trẻ. ");
    const link = node("a", "", "Thêm hồ sơ trẻ");
    link.href = "#profiles";
    byId("report-status").append(link);
    return;
  }
  try {
    const data = await read(path, signal);
    if (!signal.aborted) display(groupData(filters, data), data);
  } catch {
    if (!signal.aborted) clearData("Chưa tải được báo cáo. Hệ thống sẽ thử lại khi đồng bộ.");
  }
}

function pickDay(day) {
  const {data, scope} = snapshot;
  state.day = day === state.day ? -1 : day;
  drawChart(data, scope, state.day);
}

panel?.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!snapshot || !button || button.disabled) return;
  const {rank, more, reportDay, wholeWeek} = button.dataset;
  if (reportDay !== undefined || wholeWeek !== undefined) return pickDay(Number(reportDay ?? -1));
  if (rank) {
    const [mode, filter] = rank.split("-");
    state[mode] = filter;
    state.more = "";
  } else if (more) state.more = state.more === more ? "" : more;
  ranking("app", snapshot.data);
  ranking("web", snapshot.data);
});

period.addEventListener("click", event => {
  const value = event.target.closest("button")?.dataset.reportPeriod;
  if (!panel || !value || value === state.period) return;
  state.period = value;
  root.dispatchEvent(new Event("report-period-change"));
});
byId("report-child")?.addEventListener("change", event => { location.hash = address(event.target.value); });
byId("report-device")?.addEventListener("change", event => {
  location.hash = address(byId("report-child").value, event.target.value);
});
