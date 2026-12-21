// Keep expansion and drafts on their original, authenticated DOM nodes during inventory updates.
const byId = id => document.getElementById(id);
const root = byId("dashboard");
const list = byId("dashboard-children");
const zone = {timeZone: "Asia/Ho_Chi_Minh"};
const day = new Intl.DateTimeFormat("vi-VN", {...zone, day:"2-digit", month:"2-digit", year:"numeric"});
const time = new Intl.DateTimeFormat("vi-VN", {...zone, hour:"2-digit", minute:"2-digit"});
const nameOf = card => card.querySelector("h2").textContent;

function text(node, value) {
  if (node.textContent !== value) node.textContent = value;
}

function expand(card, open) {
  card.querySelector("[data-profile-toggle]").setAttribute("aria-expanded", String(open));
  card.querySelector(".profile-machines").hidden = !open;
}

function menuLabel(menu, label) {
  text(menu.querySelector("[data-menu-name]"), label);
  menu.querySelector("summary").setAttribute("aria-label", "Tùy chọn " + label);
}

function updateMachine(row, now) {
  const name = row.querySelector("[data-device-name]").textContent;
  row.classList.toggle("long-name", name.length > 20);
  menuLabel(row.querySelector(".profile-more"), name);
  const create = row.querySelector("[data-resume-pair]");
  if (create) create.setAttribute("aria-label", "Tạo mã cho " + name);
  if (!row.hasAttribute("data-device")) return;
  row.querySelector("[data-profile-detail]").setAttribute("aria-label", "Chi tiết " + name);
  const seen = Number(row.querySelector("[data-device-seen]").dataset.lastSeen);
  const date = day.format(seen) === day.format(now) ? "" : day.format(seen) + " · ";
  text(row.querySelector("[data-short-seen]"), seen ? "Lần cuối " + date + time.format(seen) : "Chưa có tín hiệu");
}

export function distinguish(card, cards) {
  const same = cards.filter(other => nameOf(other) === nameOf(card) && other !== card);
  if (!same.length) return "";
  const id = card.dataset.dashboardChild;
  let length = 6;
  while (length < id.length && same.some(other => other.dataset.dashboardChild.startsWith(id.slice(0, length)))) length++;
  return "HS-" + id.slice(0, length);
}

function profileHeading(card, cards) {
  const name = nameOf(card), heading = card.querySelector(".profile-heading");
  const tag = distinguish(card, cards), label = name + (tag ? " · " + tag : "");
  const active = card.querySelectorAll(".active-devices [data-device]").length;
  const pending = card.querySelectorAll("[data-registration]").length;
  const paired = active ? active + (pending ? " đã ghép" : " thiết bị") : "";
  const summary = heading.querySelector("[data-profile-summary]");
  const counts = [tag, paired].filter(Boolean);
  if (!active && !pending) counts.push("Chưa có thiết bị");
  const waiting = pending ? pending + " chờ ghép nối" : "";
  if (summary.textContent !== [...counts, waiting].filter(Boolean).join(" · ")) {
    summary.textContent = counts.join(" · ");
    if (pending) {
      const alert = document.createElement("span");
      alert.className = "profile-pending";
      alert.textContent = waiting;
      summary.append(counts.length ? " · " : "", alert);
    }
  }
  text(heading.querySelector(".avatar"), name.trim().split(/\s+/).slice(-2).map(s => s[0]).join("").toUpperCase());
  heading.querySelector("[data-profile-toggle]").setAttribute("aria-label", "Danh sách thiết bị của " + label);
  heading.querySelector("[data-pair-child]").setAttribute("aria-label", "Thêm thiết bị cho " + label);
  menuLabel(heading.querySelector(".profile-more"), label);
}

export function showProfiles(cards) {
  const now = Number(root.dataset.serverMs);
  byId("pending-count").parentElement.hidden = !Number(byId("pending-count").textContent);
  for (const card of cards) {
    profileHeading(card, cards);
    for (const row of card.querySelectorAll(".device")) updateMachine(row, now);
  }
  if (!cards.length || list.hasAttribute("data-initialized")) return;
  // Match the preview and surface pending pairing first. Never reopen a group on refresh.
  const initial = cards.find(card => card.querySelector("[data-registration]")) || cards[0];
  expand(initial, true);
  list.setAttribute("data-initialized", "");
}

function resetMenu(menu) {
  for (const child of menu.querySelectorAll("details[open]")) child.open = false;
  for (const form of menu.querySelectorAll("form")) form.reset();
}

function closeMenus(except = null) {
  for (const menu of list.querySelectorAll(".profile-more[open]")) {
    if (menu === except) continue;
    menu.open = false;
    resetMenu(menu);
  }
}

list.addEventListener("toggle", event => {
  const section = event.target, menu = section.closest(".profile-more");
  if (!menu) return;
  if (!section.open) {
    if (section === menu) resetMenu(menu);
    return;
  }
  if (!menu.open) return;
  if (section !== menu) {
    for (const other of menu.querySelectorAll("details[open]")) {
      if (other !== section) other.open = false;
    }
  }
  menu.querySelector(".profile-options").scrollIntoView({block:"nearest"});
}, true);

document.addEventListener("click", event => {
  const menu = event.target.closest(".profile-more");
  closeMenus(menu);
  if (menu && event.target.closest("[data-rename-device],[data-cancel-device],[data-open-child],a")) {
    closeMenus();
    menu.querySelector("summary").focus({preventScroll:true});
  }
}, true);

document.addEventListener("keydown", event => {
  if (event.key !== "Escape") return;
  const summary = list.querySelector(".profile-more[open] > summary");
  if (!summary) return;
  closeMenus();
  summary.focus({preventScroll:true});
});

list.addEventListener("click", event => {
  const button = event.target.closest("[data-profile-toggle],[data-pair-child]");
  if (!button || button.disabled) return;
  expand(button.closest("[data-dashboard-child]"), button.getAttribute("aria-expanded") !== "true");
});

list.addEventListener("submit", event => {
  const form = event.target;
  if (form.matches(".revoke form")) form.action = form.action.split("#")[0] + "#profiles";
});

// Links from a machine or an empty family row must open the intended child, even far down the list.
root.addEventListener("click", event => {
  const link = event.target.closest("[data-family-open],.family-empty-row,#manage-profile");
  if (!link || link.hash !== "#profiles" || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  const child = link.closest("[data-family-child]")?.dataset.familyChild || byId("child-select").value;
  const card = Array.from(list.children).find(node => node.dataset.dashboardChild === child);
  if (!card) return;
  expand(card, true);
  list.setAttribute("data-initialized", "");
  window.addEventListener("hashchange", () => requestAnimationFrame(() => {
    if (card.isConnected && !byId("profile-list").hidden) card.scrollIntoView({block:"nearest"});
  }), {once:true});
});

window.addEventListener("hashchange", () => closeMenus());
// Both the profile and polling modules keep a reference to this list after the dashboard is retired.
root.addEventListener("dashboard-suspended", () => list.replaceChildren());
