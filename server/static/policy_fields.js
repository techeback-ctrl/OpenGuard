// Scope-aware controls. A saved exception can equal the current family setting.
const byId = id => document.getElementById(id);
const groups = ["quota", "slots", "app_rules", "domain_rules"];
const limits = {weekday:"Ngày thường", weekend:"Cuối tuần"};
const days = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"];
const label = custom => custom ? "Thiết lập riêng" : "Theo gia đình";
const keyOf = rule => rule.sha256 ?? rule.domain;
const ruleMap = rules => new Map(rules.map(rule => [keyOf(rule), rule]));

function indexed(policy) {
  return {
    quota:new Map(Object.entries(policy.quota)),
    slots:new Map(Object.entries([...policy.schedule])),
    app_rules:ruleMap(policy.app_rules), domain_rules:ruleMap(policy.domain_rules)
  };
}

function same(a, b) {
  if (a === b) return true;
  if (!a || !b || typeof a !== "object" || typeof b !== "object") return false;
  return a.action === b.action && a.include_subdomains === b.include_subdomains && a.name === b.name;
}

export function setLimit(key, seconds) {
  byId(key).value = seconds === undefined ? "" : Math.floor(seconds / 60);
  const rest = byId(key + "-rest");
  rest.value = (seconds || 0) % 60;
  rest.closest("label").hidden = !Number(rest.value);
}

function badge(container, custom) {
  let tag = container.querySelector(".origin");
  if (!tag) {
    tag = document.createElement("span");
    container.prepend(tag);
  }
  tag.className = "origin" + (custom ? " private" : "");
  tag.textContent = label(custom);
}

function annotate(container, custom, name, restore) {
  badge(container, custom);
  let button = container.querySelector("[data-restore]");
  if (!custom || !restore) return button?.remove();
  if (!button) {
    button = document.createElement("button");
    button.type = "button";
    button.className = "secondary restore-field";
    button.dataset.restore = "";
    button.append(byId("inherit-all").querySelector("svg").cloneNode(true), "Khôi phục");
    container.append(button);
  }
  button.setAttribute("aria-label", "Khôi phục " + name + " theo gia đình");
  button.onclick = restore;
}

function familyAction(rule) {
  if (!rule) return "Gia đình chưa đặt quy tắc";
  const action = rule.action === "block" ? "Chặn" : "Cho phép";
  return "Gia đình · " + action + (rule.include_subdomains ? " cả miền con" : "");
}

function ruleHeader(row, note) {
  let head = row.querySelector(".field-origin");
  if (!head) {
    head = document.createElement("div");
    head.className = "field-origin";
    head.append(document.createElement("small"));
    row.prepend(head);
  }
  head.querySelector("small").textContent = note;
  return head;
}

function bounds(day) {
  const offset = day * 48;
  return [offset + Number(byId("range-start").value), offset + Number(byId("range-end").value)];
}

export class PolicyFields {
  constructor({values, edited, week, addRule}) {
    Object.assign(this, {values, edited, week, addRule});
    byId("schedule-panel").addEventListener("change", () => this.refreshWeek());
    byId("schedule").addEventListener("click", () => this.refreshWeek());
    byId("inherit-range").onclick = () => this.restoreSlots(...bounds(Number(byId("range-day").value)));
    byId("inherit-day").onclick = () => {
      const offset = Number(byId("range-day").value) * 48;
      this.restoreSlots(offset, offset + 48);
    };
  }

  load(model) {
    this.child = model.target !== "family";
    this.family = this.child && model.family ? indexed(model.family) : null;
    this.saved = model.overrides || {};
    this.original = new WeakMap();
    this.lastSchedule = null;
    this.released = Object.fromEntries(groups.map(group => [group, new Set()]));
    this.refresh();
  }

  clear() {
    this.family = this.saved = this.released = null;
    this.lastSchedule = null;
    for (const id of ["removed-domains", "removed-apps"]) byId(id).replaceChildren();
    for (const node of document.querySelectorAll("[data-limit] .field-origin, [data-baseline]")) node.replaceChildren();
    byId("inherit-all").hidden = true;
  }

  releaseAll() {
    this.lastSchedule = null;
    for (const group of groups) this.released[group] = new Set(Object.keys(this.saved[group] || {}));
  }

  releases(values) {
    if (!this.family) return {};
    const data = indexed(values), result = {};
    for (const group of groups) {
      const valid = [...this.released[group]].filter(key =>
        Object.hasOwn(this.saved[group] || {}, key) && same(data[group].get(key), this.family[group].get(key)));
      if (valid.length) result[group] = valid;
    }
    return result;
  }

  custom(group, key, value) {
    if (!this.child || !this.family) return this.child;
    if (!same(this.family[group].get(key), value)) return true;
    const saved = this.saved[group] || {};
    return Object.hasOwn(saved, key) && !this.released[group].has(key) && same(saved[key] ?? undefined, value);
  }

  refresh() {
    if (!this.saved) return;
    const data = this.values();
    const quotas = Object.keys(limits).filter(key => this.limit(key, data.quota));
    if (this.lastSchedule !== data.schedule) this.refreshWeek(data.schedule);
    const slots = this.slotCount;
    const apps = this.rules("app", data.app_rules);
    const domains = this.rules("domain", data.domain_rules);
    const note = byId("scope-differences");
    note.hidden = !this.family;
    if (!this.family) return;
    const parts = [...quotas.map(k => "hạn mức " + limits[k].toLowerCase()),
      slots && slots + " khung giờ", apps && apps + " ứng dụng", domains && domains + " tên miền"].filter(Boolean);
    note.textContent = parts.length ? "Chỉnh riêng · " + parts.join(", ") : "Đang theo toàn bộ chính sách gia đình.";
    byId("inherit-all").hidden = !parts.length;
  }

  limit(key, quota) {
    const field = key + "_sec", baseline = this.family?.quota.get(field);
    const custom = this.custom("quota", field, quota[field]);
    const panel = byId(key).closest("[data-limit]");
    const restore = () => {
      this.released.quota.add(field);
      setLimit(key, baseline);
      this.edited();
      byId(key).focus({preventScroll:true});
    };
    annotate(panel.querySelector(".field-origin"), custom, limits[key].toLowerCase(), this.family && restore);
    const remainder = baseline % 60;
    panel.querySelector("[data-baseline]").textContent = custom && this.family
      ? "Gia đình · " + Math.floor(baseline / 60) + " phút" + (remainder ? " " + remainder + " giây" : "") : "";
    return custom;
  }

  restoreSlots(from, to) {
    if (!this.family || from >= to) return;
    const bits = [...this.week.bits()];
    for (let i = from; i < to; i++) {
      bits[i] = this.family.slots.get(String(i));
      this.released.slots.add(String(i));
    }
    this.week.render(bits.join(""));
    this.lastSchedule = null;
    this.edited();
    byId("range-feedback").textContent = "Đã khôi phục khung giờ theo gia đình trong bản nháp.";
    byId("range-start").focus({preventScroll:true});
  }

  refreshWeek(bits = this.week.bits()) {
    if (!this.saved) return 0;
    const day = Number(byId("range-day").value), [from, to] = bounds(day);
    const different = [];
    for (const input of byId("schedule").querySelectorAll("[data-slot]")) {
      const key = input.dataset.slot;
      const custom = this.custom("slots", key, bits[key]);
      if (custom) different.push(Number(key));
      input.toggleAttribute("data-private", custom && !!this.family);
      if (!input.dataset.slotName) input.dataset.slotName = input.title;
      const text = input.dataset.slotName + " · " + label(custom);
      if (input.title !== text) {
        input.title = text;
        input.setAttribute("aria-label", text);
      }
    }
    const rangePrivate = different.some(i => i >= from && i < to);
    const dayPrivate = different.some(i => Math.floor(i/48) === day);
    byId("private-legend").hidden = !this.family || !different.length;
    byId("range-origin").hidden = from >= to;
    badge(byId("range-origin"), rangePrivate);
    badge(byId("day-origin"), dayPrivate);
    byId("inherit-range").hidden = !this.family || !rangePrivate;
    byId("inherit-day").hidden = !this.family || !dayPrivate;
    byId("inherit-day").setAttribute("aria-label", "Khôi phục cả ngày " + days[day] + " theo gia đình");
    this.lastSchedule = bits;
    this.slotCount = different.length;
  }

  rules(kind, rules) {
    const group = kind + "_rules", section = kind + "s";
    const rows = byId(section).children, present = ruleMap(rules), renamed = new Set();
    let count = 0;
    rules.forEach((rule, index) => {
      const row = rows[index], key = keyOf(rule);
      if (!this.original.has(row)) this.original.set(row, key);
      const old = this.original.get(row);
      const moved = old !== key && !present.has(old) && this.family?.[group].has(old);
      if (moved) renamed.add(old);
      const target = moved ? old : key;
      const custom = moved || this.custom(group, key, rule);
      const base = this.family?.[group].get(target);
      const hint = moved ? base.domain + " · " + familyAction(base) : familyAction(base);
      const header = ruleHeader(row, custom && this.family ? hint : "");
      const name = rule.name || rule.domain || "tên miền mới";
      annotate(header, custom, name, this.family && (() => this.restoreRule(kind, target, base, row)));
      if (custom) count++;
    });
    const removed = byId("removed-" + section);
    removed.replaceChildren();
    if (!this.family) return count;
    const candidates = new Set([...this.family[group].keys(), ...Object.keys(this.saved[group] || {})]);
    for (const key of candidates) {
      if (present.has(key) || renamed.has(key) || !this.custom(group, key, undefined)) continue;
      const base = this.family[group].get(key);
      const name = base?.name || this.saved[group]?.[key]?.name || (kind === "app" ? "Ứng dụng" : key);
      const row = document.createElement("div");
      row.className = "omitted-rule";
      row.textContent = name + " · Đã bỏ ở hồ sơ này";
      annotate(ruleHeader(row, familyAction(base)), true, name, () => this.restoreRule(kind, key, base));
      removed.append(row);
      count++;
    }
    return count;
  }

  restoreRule(kind, key, base, row) {
    const target = byId(kind + "s");
    if (base && !row && target.children.length >= 256) {
      byId("draft-state").textContent = "Đã có 256 quy tắc. Hãy bỏ một quy tắc trước khi khôi phục.";
      return;
    }
    const next = row?.nextElementSibling;
    row?.remove();
    const restored = base && this.addRule(kind, base);
    if (restored && next) next.before(restored);
    this.released[kind + "_rules"].add(key);
    this.edited();
    const focus = restored?.querySelector("select") || byId(kind === "app" ? "load-apps" : "add-domain");
    focus.focus({preventScroll:true});
  }
}
