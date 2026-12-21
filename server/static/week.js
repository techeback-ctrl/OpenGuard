const days = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"];
const clock = slot => String(Math.floor(slot / 2)).padStart(2, "0") + (slot % 2 ? ":30" : ":00");
const byId = id => document.getElementById(id);

export function ranges(bits) {
  return Array.from(bits.matchAll(/1+/g), match =>
    clock(match.index) + "–" + clock(match.index + match[0].length)).join(", ") || "Giới hạn cả ngày";
}

function dayRow(day, index, bits) {
  const row = document.createElement("div"), name = document.createElement("button");
  const grid = document.createElement("div");
  row.className = "week-row";
  name.type = "button";
  name.dataset.weekDay = index;
  name.textContent = index === 6 ? "CN" : "T" + (index + 2);
  name.setAttribute("aria-label", day);
  grid.className = "week-grid";
  grid.dataset.dayIndex = index;
  for (let slot = 0; slot < 48; slot++) {
    const input = document.createElement("input");
    input.type = "checkbox";
    input.dataset.slot = 48 * index + slot;
    input.checked = bits[input.dataset.slot] === "1";
    input.title = day + " · " + clock(slot) + "–" + clock(slot + 1);
    input.setAttribute("aria-label", input.title);
    grid.append(input);
  }
  row.append(name, grid);
  return row;
}

export function weekEditor(target) {
  const day = byId("range-day"), start = byId("range-start"), end = byId("range-end");
  const feedback = byId("range-feedback");
  days.forEach((name, i) => day.add(new Option(name, i)));
  for (let i = 0; i < 48; i++) {
    start.add(new Option(clock(i), i));
    end.add(new Option(clock(i + 1), i + 1));
  }
  start.value = "14";
  end.value = "42";
  const slots = () => Array.from(target.querySelectorAll("[data-slot]"));
  const bits = () => slots().map(input => input.checked ? "1" : "0").join("");
  const refresh = () => selectedDay(target, day, bits(), feedback);
  target.addEventListener("click", event => {
    const index = event.target.dataset.weekDay ?? event.target.dataset.dayIndex;
    if (index !== undefined) {
      day.value = index;
      refresh();
    }
  });
  target.addEventListener("change", event => {
    day.value = Math.floor(Number(event.target.dataset.slot) / 48);
    refresh();
  });
  day.addEventListener("change", refresh);
  for (const button of document.querySelectorAll("[data-set-range]")) {
    button.addEventListener("click", () => applyRange(button, slots(), day, start, end, refresh));
  }
  return {bits, render(value) {
    target.replaceChildren(...days.map((name, i) => dayRow(name, i, value)));
    refresh();
  }};
}

function selectedDay(target, day, bits, feedback) {
  feedback.textContent = "";
  const offset = Number(day.value) * 48;
  byId("day-ranges").textContent = days[day.value] + " · " + ranges(bits.slice(offset, offset + 48));
  for (const button of target.querySelectorAll("[data-week-day]")) {
    button.setAttribute("aria-pressed", String(day.value === button.dataset.weekDay));
  }
}

function applyRange(button, slots, day, start, end, refresh) {
  const from = Number(start.value), to = Number(end.value);
  const feedback = byId("range-feedback"), allowed = button.dataset.setRange === "allow";
  if (from >= to) {
    feedback.textContent = "Giờ kết thúc phải sau giờ bắt đầu.";
    return;
  }
  const offset = Number(day.value) * 48;
  for (const input of slots.slice(offset + from, offset + to)) input.checked = allowed;
  refresh();
  feedback.textContent = (allowed ? "Đã cho phép " : "Đã giới hạn ") + clock(from) + "–" + clock(to) + " trong bản nháp.";
  button.dispatchEvent(new Event("input", {bubbles: true}));
}
