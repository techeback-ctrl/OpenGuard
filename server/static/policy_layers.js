const byId = id => document.getElementById(id);
const categories = {education:"Giáo dục", entertainment:"Giải trí", social:"Mạng xã hội",
  games:"Trò chơi", age_inappropriate:"Không phù hợp độ tuổi", unclassified:"Chưa phân loại"};

function directory(model) {
  const profiles = byId("profile-target");
  profiles.replaceChildren(new Option(model.profiles.length ? "Chọn hồ sơ để chỉnh riêng" : "Chưa có hồ sơ trẻ", ""));
  profiles.options[0].disabled = true;
  for (const [i, p] of model.profiles.entries()) {
    const duplicate = model.profiles.some(other => other !== p && other.name === p.name);
    profiles.add(new Option(duplicate ? p.name + " · Hồ sơ " + (i+1) : p.name, p.target));
  }
  profiles.value = model.target === "family" ? "" : model.target;
  profiles.disabled = !model.profiles.length;
  profiles.onchange = () => {
    const target = profiles.value;
    profiles.value = model.target === "family" ? "" : model.target;
    if (target) location.assign("/ui/parent/policies/" + encodeURIComponent(target));
  };
  const common = !profiles.value;
  for (const area of document.querySelectorAll("[data-scope]")) {
    if ((area.dataset.scope === "family") === common) area.setAttribute("aria-current", "page");
    else area.removeAttribute("aria-current");
  }
  const title = common ? "Chính sách chung" : "Chính sách riêng · " + profiles.selectedOptions[0].text;
  const count = model.devices.length;
  byId("scope-title").textContent = title;
  byId("draft-target").textContent = title;
  byId("scope-note").textContent = common
    ? "Áp dụng cho " + model.profiles.length + " hồ sơ · " + count + " máy. Quy tắc riêng của từng trẻ được ưu tiên."
    : "Áp dụng cho " + count + " máy của trẻ và các máy ghép sau này.";
  byId("review-scope").textContent = title + " · " + byId("scope-note").textContent;
  const source = model.devices.find(d => d.id === model.source);
  byId("migration-note").textContent = source
    ? "Dùng bản lưu gần nhất từ " + source.name + " làm mẫu. Xuất bản để áp dụng trên mọi máy của trẻ."
    : common && !model.version && model.devices.some(d => d.version)
      ? "Lần đầu xuất bản, bản lưu gần nhất của mỗi trẻ được giữ làm thiết lập riêng cho các mục khác với gia đình." : "";
  byId("inherit-all").hidden = common || !model.family;
  if (!common && !model.family) {
    byId("scope-note").textContent += " Hãy xuất bản chính sách chung trước để có thể khôi phục từng mục.";
  }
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
  machines(model, current, change);
  defaultList(model.defaults, onBlock);
}
