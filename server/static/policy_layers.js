const byId = id => document.getElementById(id);
const categories = {education:"Giáo dục", entertainment:"Giải trí", social:"Mạng xã hội",
  games:"Trò chơi", age_inappropriate:"Không phù hợp độ tuổi", unclassified:"Chưa phân loại"};

function directory(model) {
  const profiles = byId("profile-target");
  profiles.replaceChildren(new Option("Chọn hồ sơ trẻ", ""));
  for (const [i, p] of model.profiles.entries()) {
    const duplicate = model.profiles.some(other => other !== p && other.name === p.name);
    profiles.add(new Option(duplicate ? p.name + " · Hồ sơ " + (i+1) : p.name, p.target));
  }
  profiles.value = model.target === "family" ? "" : model.target;
  profiles.disabled = !model.profiles.length;
  profiles.onchange = () => {
    if (profiles.value) location.assign("/ui/parent/policies/" + encodeURIComponent(profiles.value));
  };
  const common = !profiles.value;
  if (common) byId("family-link").setAttribute("aria-current", "page");
  const title = common ? "Chính sách chung" : "Chính sách riêng · " + profiles.selectedOptions[0].text;
  const count = model.devices.length;
  byId("scope-title").textContent = title;
  byId("scope-note").textContent = common
    ? "Áp dụng cho " + model.profiles.length + " hồ sơ · " + count + " máy. Quy tắc riêng của từng trẻ được ưu tiên."
    : "Áp dụng cho " + count + " máy và máy ghép sau này. Các mục chưa chỉnh riêng sẽ theo gia đình.";
  byId("review-scope").textContent = title + " · " + byId("scope-note").textContent;
  const source = model.devices.find(d => d.id === model.source);
  byId("migration-note").textContent = source
    ? "Dùng bản lưu gần nhất từ " + source.name + " làm mẫu. Xuất bản để áp dụng trên mọi máy của trẻ."
    : common && !model.version && model.devices.some(d => d.version)
      ? "Lần đầu xuất bản, bản lưu gần nhất của mỗi trẻ được giữ làm thiết lập riêng cho các mục khác với gia đình." : "";
  byId("inherit-all").hidden = common || !model.family;
}

function machines(model, initial, change) {
  const select = byId("policy-machine");
  select.replaceChildren(...model.devices.map(d => new Option(d.child + " · " + d.name, d.id)));
  if (model.devices.some(d => d.id === initial)) select.value = initial;
  byId("receipt-box").hidden = !model.devices.length;
  byId("load-apps").hidden = !model.devices.length;
  if (!model.devices.length)
    byId("picker-help").textContent = "Ghép máy Windows để lấy danh sách ứng dụng. Em vẫn có thể nhận hạn mức, lịch và quy tắc trang web khi ghép máy.";
  select.onchange = () => {
    const current = model.devices.find(d => d.id === select.value);
    if (byId("device-history") && current)
      byId("device-history").href = "/ui/parent/devices/" + encodeURIComponent(current.id) + "/policy/history/1";
    change(current);
  };
  select.onchange();
}

function defaultList(defaults, onBlock) {
  const rules = byId("builtin-list"), groups = byId("category-list");
  rules.replaceChildren();
  groups.replaceChildren();
  for (const rule of defaults.allow) {
    const row = document.createElement("div"), action = document.createElement("button");
    row.textContent = rule.domain + (rule.include_subdomains ? " · cả miền con" : "");
    action.type = "button";
    action.textContent = "Chặn";
    action.className = "secondary";
    action.onclick = () => onBlock(rule);
    row.append(action);
    rules.append(row);
  }
  for (const [key, allowed] of Object.entries(defaults.categories)) {
    const row = document.createElement("div");
    row.textContent = categories[key] + " · " + (allowed ? "Cho phép" : "Chặn");
    groups.append(row);
  }
}

export function scopeInfo(model, current, change, onBlock) {
  directory(model);
  differences(model);
  machines(model, current, change);
  defaultList(model.defaults, onBlock);
}

function differences(model) {
  const panel = byId("scope-differences"), patch = model.overrides;
  panel.replaceChildren();
  panel.hidden = model.target === "family" || !model.family;
  if (panel.hidden) return;
  const parts = [];
  if (patch) {
    if ("weekday_sec" in patch.quota) parts.push("hạn mức ngày thường");
    if ("weekend_sec" in patch.quota) parts.push("hạn mức cuối tuần");
    const slots = Object.keys(patch.slots).length;
    if (slots) parts.push(slots + " khung giờ");
    for (const [group, text] of [["app_rules","ứng dụng"], ["domain_rules","tên miền"]]) {
      const count = Object.keys(patch[group]).length;
      if (count) parts.push(count + " quy tắc " + text);
    }
  }
  panel.textContent = parts.length ? "Đã chỉnh riêng · " + parts.join(", ") : "Đang dùng toàn bộ thiết lập của gia đình.";
  const omitted = [];
  for (const item of model.family.domain_rules)
    if (patch?.domain_rules[item.domain] === null) omitted.push(item.domain);
  for (const item of model.family.app_rules)
    if (patch?.app_rules[item.sha256] === null) omitted.push(item.name);
  if (omitted.length) {
    const detail = document.createElement("p");
    detail.textContent = "Đã bỏ khỏi chính sách của trẻ · " + omitted.join(", ");
    panel.append(detail);
  }
}

export function annotate(row, family, kind, value) {
  const group = kind === "app" ? "app_rules" : "domain_rules";
  const id = kind === "app" ? "sha256" : "domain";
  const base = family[group].find(r => r[id] === value[id]);
  const same = base && base.action === value.action && base.include_subdomains === value.include_subdomains;
  const tag = document.createElement("span");
  tag.className = same ? "origin" : "origin private";
  tag.textContent = same ? "Theo gia đình" : "Riêng của trẻ";
  if (base && !same) tag.textContent += " · Gia đình " + (base.action === "block" ? "chặn" : "cho phép");
  row.prepend(tag);
  row.addEventListener("input", () => {
    tag.className = "origin private";
    tag.textContent = "Đang chỉnh riêng";
  });
}
