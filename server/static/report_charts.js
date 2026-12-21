// Daily columns, device bars and proportional shares use the exact synchronized seconds.
const byId = id => document.getElementById(id);
const palette = ["#346ed3", "#15937d", "#9969d2", "#d08329", "#467f9d", "#c15077"];
const days = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"];
const sum = values => values.reduce((a, b) => a + b, 0);
export const number = n => n.toLocaleString("vi-VN");
export const dateText = iso => iso.split("-").reverse().join("/");

export function node(tag, css, text) {
  const el = document.createElement(tag);
  if (css) el.className = css;
  if (text !== undefined) el.textContent = text;
  return el;
}

export function update(container, content) {
  const next = container.cloneNode(false);
  next.append(...content);
  if (container.isEqualNode(next)) return;
  const focus = document.activeElement;
  const index = Array.from(container.querySelectorAll("button,a")).indexOf(focus);
  container.replaceChildren(...next.childNodes);
  if (index >= 0) {
    const match = Array.from(container.querySelectorAll("button,a")).find(item =>
      item.getAttribute("href") === focus.getAttribute("href") && item.dataset.reportDay === focus.dataset.reportDay);
    match?.focus({preventScroll: true});
  }
}

export function duration(sec, compact = false) {
  const rounded = sec >= 3600 ? Math.round(sec / 60) * 60 : sec;
  const h = Math.floor(rounded / 3600), m = Math.floor(rounded % 3600 / 60), s = rounded % 60;
  if (compact) {
    if (h) return number(h) + "g" + (m ? String(m).padStart(2, "0") : "");
    return m ? m + "p" : s ? s + "s" : "0";
  }
  const parts = [h && number(h) + " giờ", m && m + " phút", !h && s && s + " giây"];
  return parts.filter(Boolean).join(" ") || "0 phút";
}

function tone(element, i) {
  const color = palette[i] || "hsl(" + Math.round(i * 137.5 % 360) + " 49% 45%)";
  element.style.setProperty("--series", color);
  return element;
}

export function track(value, max, index) {
  const bar = tone(node("span", "report-track"), index), fill = node("span");
  bar.setAttribute("aria-hidden", "true");
  fill.style.width = (max ? value / max * 100 : 0) + "%";
  bar.append(fill);
  return bar;
}

function key(item) {
  const name = tone(node("span", "series-key"), item.index);
  name.append(node("i"), node("bdi", "", item.name));
  return name;
}

function axis(maximum) {
  const step = [15, 30, 60, 300, 600, 900, 1800, 3600, 7200, 10800].find(n => n * 4 >= maximum)
    || Math.ceil(maximum / 14400) * 3600;
  const ticks = Math.max(3, Math.ceil(maximum / step)), lines = node("div", "report-axis");
  lines.setAttribute("aria-hidden", "true");
  for (let i = 0; i <= ticks; i++) {
    const tick = node("div");
    tick.append(node("span", "", duration(i * step, true)));
    tick.style.bottom = i * 100 / ticks + "%";
    lines.append(tick);
  }
  return {lines, ceiling: step * ticks};
}

function column(day, index, groups, ceiling, selected) {
  const button = node("button", "secondary report-column");
  button.type = "button";
  button.dataset.reportDay = index;
  button.setAttribute("aria-pressed", String(index === selected));
  const stack = node("span", "bar-stack"), pile = node("span", "bar-pile");
  button.append(stack, node("span", "bar-label", days[index]));
  if (!day) {
    button.disabled = true;
    button.setAttribute("aria-label", days[index] + " · Chưa đến");
    return button;
  }
  const total = day.app_duration_sec;
  const details = groups.map(group => group.name + " " + duration(group.seconds[index]));
  button.title = [dateText(day.date), duration(total), ...details].join(" · ");
  button.setAttribute("aria-label", button.title);
  pile.style.height = total / ceiling * 100 + "%";
  for (const group of groups) {
    if (!group.seconds[index]) continue;
    const piece = tone(node("span"), group.index);
    piece.style.height = group.seconds[index] / total * 100 + "%";
    pile.append(piece);
  }
  stack.append(node("span", "bar-value", duration(total, true)), pile);
  return button;
}

function week(data, groups, selected, single) {
  const totals = data.days.map(row => row.app_duration_sec);
  const {lines, ceiling} = axis(Math.max(...totals, 60));
  const legend = node("div", "report-legend");
  legend.append(...groups.map(key));
  const chart = node("div", "report-plot"), bars = node("div", "report-bars");
  bars.append(...days.map((_, i) => column(data.days[i], i, groups, ceiling, selected)));
  chart.append(lines, bars);
  const elements = [node("h2", "", "Thời gian theo ngày"), legend, chart];
  if (single) {
    const i = selected < 0 ? totals.indexOf(Math.max(...totals)) : selected;
    const text = !sum(totals) ? "Chưa ghi nhận thời gian sử dụng." :
      (selected < 0 ? "Cao nhất vào " : "") + dateText(data.days[i].date) + " · " + duration(totals[i]);
    const focus = node("p", "muted chart-focus", text);
    focus.setAttribute("aria-live", "polite");
    elements.push(focus);
  }
  return elements;
}

function deviceBars(machines) {
  const list = node("div", "daily-machines");
  const max = Math.max(0, ...machines.map(machine => machine.seconds[0]));
  for (const machine of machines) {
    const row = node("div"), caption = node("div", "chart-caption");
    row.dataset.dayMachine = machine.id;
    const name = node("bdi", "", machine.name);
    name.append(node("small", "", " · " + machine.owner));
    caption.append(name, node("strong", "", duration(machine.seconds[0])));
    row.append(caption, track(machine.seconds[0], max, machine.ownerIndex));
    list.append(row);
  }
  if (!machines.length) list.append(node("p", "muted", "Chưa có thiết bị ghi nhận hoạt động."));
  return [node("h2", "", "Thời gian theo thiết bị"), list];
}

function shares(data) {
  const total = data.app_duration_sec;
  const apps = data.top_apps.map(row => ({name: row.subject, value: row.duration_sec})).filter(item => item.value);
  const rest = total - sum(apps.map(item => item.value));
  if (rest > 0) apps.push({name: "Ứng dụng khác", value: rest});
  const parts = apps.map((app, index) => {
    const percent = app.value * 100 / total;
    return {...app, index, percent: Math.floor(percent), remainder: percent % 1};
  });
  const left = 100 - sum(parts.map(part => part.percent));
  for (const part of [...parts].sort((a, b) => b.remainder - a.remainder).slice(0, left)) part.percent++;
  return parts;
}

function splitApps(data) {
  const heading = node("h2", "", "Phân bổ thời gian dùng ứng dụng");
  if (!data.app_duration_sec) return [heading, node("p", "muted", "Chưa ghi nhận thời gian sử dụng hôm nay.")];
  const mix = node("div", "report-mix"), labels = node("div", "app-shares");
  labels.dataset.appShares = "";
  mix.setAttribute("aria-hidden", "true");
  for (const part of shares(data)) {
    const piece = tone(node("span"), part.index);
    piece.style.flexGrow = part.value;
    mix.append(piece);
    const item = key(part);
    item.append(node("strong", "", part.percent + "%"));
    labels.append(item);
  }
  return [heading, node("p", "muted", "Hôm nay · " + duration(data.app_duration_sec)), mix, labels];
}

function groupLink(item, isChild, selected) {
  const time = selected < 0 ? sum(item.seconds) : item.seconds[selected];
  const link = tone(node("a", "report-person"), item.index);
  link.href = item.hash;
  link.dataset[isChild ? "reportChild" : "reportMachine"] = item.id;
  const face = node("span", "report-face", isChild ? item.initials : "");
  face.setAttribute("aria-hidden", "true");
  if (!isChild) face.append(byId("family-row").content.querySelector("svg").cloneNode(true));
  const info = node("span");
  info.append(node("bdi", "", item.name), node("small", "", isChild ? item.count + " thiết bị" : "Xem riêng máy này"));
  const arrow = node("span", "report-arrow", "›");
  arrow.setAttribute("aria-hidden", "true");
  link.append(face, info, node("strong", "", duration(time)), arrow);
  return link;
}

export function drawChart(data, scope, selected) {
  const family = !scope.child;
  const groups = family ? scope.children : scope.machines;
  const whole = data.period === "week";
  const single = !family && groups.length <= 1;
  const visual = whole ? week(data, groups, selected, single) : family ? deviceBars(scope.machines) : splitApps(data);
  update(byId("report-chart"), visual);
  byId("report-breakdown").hidden = single;
  if (single) {
    byId("report-people").replaceChildren();
    return;
  }
  byId("report-group-title").textContent = family ? "Theo từng trẻ" : "Theo thiết bị";
  const day = data.days[selected];
  const when = day ? dateText(day.date) : whole ? "Cả tuần" : "Hôm nay";
  const focus = when + " · " + duration(day ? day.app_duration_sec : data.app_duration_sec);
  if (byId("report-focus").textContent !== focus) byId("report-focus").textContent = focus;
  byId("report-breakdown").querySelector("button").hidden = !day;
  update(byId("report-people"), groups.map(item => groupLink(item, family, selected)));
}
