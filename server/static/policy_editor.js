import {PolicyFields, setLimit} from "/ui/dashboard-assets/policy_fields.js";
import {scopeInfo} from "/ui/dashboard-assets/policy_layers.js";
import {weekEditor} from "/ui/dashboard-assets/week.js";
import {configurePanels, reviewDialog} from "/ui/dashboard-assets/policy_review.js";
import {ApplicationPicker} from "/ui/dashboard-assets/policy_apps.js";
import {PolicyDelivery} from "/ui/dashboard-assets/policy_delivery.js";
import {pageNotices} from "/ui/dashboard-assets/dashboard_notices.js";

(() => {
  const root = document.getElementById("policy-editor");
  if (!root) return;
  pageNotices(root);
  const form = document.getElementById("policy-form");
  const fields = document.getElementById("policy-fields");
  const status = document.getElementById("policy-status");
  const route = "/parent/policies/" + encodeURIComponent(root.dataset.target);
  let modelData, reset = false;
  const byId = id => document.getElementById(id);
  const delivery = new PolicyDelivery("", byId("policy-delivery"));
  let version = null, busy = false, generation = 0;
  const preferredLabels = new Map();
  const appIdentities = new WeakMap();
  const picker = new ApplicationPicker(root, "", addApplication);
  const week = weekEditor(byId("schedule"));
  const review = reviewDialog(body => submit(body, true));
  const draftState = byId("draft-state");
  const sources = new PolicyFields({week, values, edited, addRule});
  configurePanels(form);
  function quota(id) {
    return byId(id).valueAsNumber * 60 + byId(id + "-rest").valueAsNumber;
  }
  function loadLimits(policy) {
    for (const key of ["weekday", "weekend"]) setLimit(key, policy?.quota[key + "_sec"]);
  }
  function edited() {
    reset = false;
    form.dataset.edited = "true";
    draftState.textContent = "Bản nháp chưa xuất bản";
    review.clear();
    sources.refresh();
  }
  form.addEventListener("input", event => {
    if (!event.target.matches(".range-fields select")) edited();
  });
  function addRule(kind,value={}) {
    const target=byId(kind==="app"?"apps":"domains");
    if(target.children.length>=256)return;
    const row=byId(kind+"-template").content.firstElementChild.cloneNode(true);
    if(kind==="app"){
      const {name, sha256} = value;
      appIdentities.set(row, {name, sha256});
      row.querySelector("[name=app-action]").value=value.action||"block";
      row.querySelector("[data-app-label]").textContent = preferredLabels.get(sha256)
        || name.replace(/\.exe$/i, "") || "Ứng dụng đã lưu";
    }else{
      row.querySelector("[name=domain]").value=value.domain||"";
      row.querySelector("[name=domain-action]").value=value.action||"block";
      row.querySelector("[name=subdomains]").checked=value.include_subdomains!==false;
    }
    row.querySelector("[data-remove]").addEventListener("click",() => {row.remove(); edited();});
    target.append(row);
    return row;
  }
  function addApplication(identity, label) {
    const rows = byId("apps").children;
    const existing = Array.from(rows).find(row => appIdentities.get(row)?.sha256 === identity.sha256);
    if (!existing && rows.length >= 256) return "Đã đạt giới hạn 256 quy tắc ứng dụng.";
    preferredLabels.set(identity.sha256, label);
    if (existing) {
      existing.querySelector("[data-app-label]").textContent = label;
      existing.querySelector("[name=app-action]").focus();
      return "Ứng dụng này đã có trong danh sách quy tắc.";
    }
    const row = addRule("app", {...identity, action: "block"});
    edited();
    row.querySelector("[name=app-action]").focus();
    return "Đã thêm vào bản nháp. Xuất bản để lưu quy tắc.";
  }
  function renderNt6(catalog) {
    const label = byId("nt6-version");
    const sources = new Map((catalog?.entries ?? []).map(entry => [entry.host, entry.source]));
    label.hidden = !catalog;
    label.textContent = catalog ? "Danh mục máy chủ phiên bản " + catalog.version : "";
    for (const row of byId("nt6-entries").children) {
      const source = sources.get(row.dataset.nt6Host);
      const published = row.querySelector("[data-nt6-published]");
      published.hidden = !source;
      published.textContent = source ? " · Đã công bố · Nguồn " + source : "";
    }
  }
  function render(model) {
    if (model.target !== root.dataset.target || !Number.isSafeInteger(model.version)) throw new Error("revision");
    modelData = model;
    reset = false;
    delete form.dataset.edited;
    scopeInfo(model, root.dataset.device, selectMachine, blockDefault);
    version=model.version;
    const policy=model.policy;
    renderNt6(policy?.safety_constraints?.nt6_catalog ?? model.nt6_catalog);
    loadLimits(policy);
    week.render(policy?policy.schedule:"1".repeat(336));

    draftState.textContent = version ? "Chưa có thay đổi · v" + version : "Thiết lập chính sách đầu tiên";
    byId("apps").replaceChildren(); byId("domains").replaceChildren();
    if(policy){
      policy.app_rules.forEach(rule=>addRule("app",rule));
      policy.domain_rules.forEach(rule=>addRule("domain",rule));
    }
    sources.load(model);
    byId("confirm-policy").checked=false;
    fields.disabled=false;

    const saved = model.target === "family" ? "Bản chung" : "Bản riêng";
    status.textContent = version ? saved + " · v" + version + " đã lưu" : policy
      ? (model.source ? "Đang dùng bản gần nhất của trẻ." : "Đang theo chính sách chung.")
      : "Nhập hạn mức và xác nhận lịch trước khi xuất bản.";
  }
  function selectMachine(machine) {
    picker.clear();
    byId("sync-name").textContent = machine ? " · " + machine.name : "";
    root.dataset.device = machine?.id || "";
    const path = "/parent/devices/" + encodeURIComponent(root.dataset.device);
    picker.route = path + "/app-picker";
    delivery.route = path + "/policy/sync";
    byId("no-receipt").hidden = !!machine?.version;
    status.dataset.version = String(machine?.version ?? modelData.version);
    delivery.watch(machine?.version || 0);
  }
  function blockDefault(rule) {
    const input = [...byId("domains").querySelectorAll("[name=domain]")].find(i => i.value === rule.domain);
    const row = input?.closest(".rule") || addRule("domain", {...rule, action:"block"});
    if (!row) return message("Đã đủ 256 quy tắc tên miền.");
    const action = row.querySelector("[name=domain-action]");
    action.value = "block";
    row.querySelector("[name=subdomains]").checked = rule.include_subdomains;
    action.dispatchEvent(new Event("input", {bubbles:true}));
    action.focus();
  }
  byId("inherit-all").onclick = () => {
    if (busy || fields.disabled || !modelData?.family || modelData.target === "family") return;
    const base = modelData.family;
    loadLimits(base);
    week.render(base.schedule);
    byId("apps").replaceChildren();
    byId("domains").replaceChildren();
    base.app_rules.forEach(r => addRule("app", r));
    base.domain_rules.forEach(r => addRule("domain", r));
    sources.releaseAll();
    edited();
    reset = true;
    byId("scope-differences").textContent = "Bản nháp đang dùng toàn bộ thiết lập của gia đình.";
    draftState.textContent = "Xuất bản để dùng lại chính sách chung.";
  };
  function draft() {
    const data = values();
    const inherit = reset ? {} : sources.releases(data);
    if (Object.keys(inherit).length) data.inherit = inherit;
    return {expected_version:version, stamp:modelData.stamp, reset, ...data};
  }
  function values() {
    const read=(row,name)=>row.querySelector("[name="+name+"]").value;
    return {quota:{weekday_sec:quota("weekday"),weekend_sec:quota("weekend")},
      schedule:week.bits(),
      app_rules:[...byId("apps").children].map(row=>({...appIdentities.get(row),action:read(row,"app-action")})),
      domain_rules:[...byId("domains").children].map(row=>({domain:read(row,"domain").trim().toLowerCase(),action:read(row,"domain-action"),include_subdomains:row.querySelector("[name=subdomains]").checked}))};
  }
  async function load() {
    const epoch=++generation;
    try{
      const response=await fetch(route,{credentials:"same-origin",cache:"no-store"});
      if(!response.ok)throw new Error("rejected");
      const model=await response.json();
      if(epoch===generation)render(model);
    }catch(_){if(epoch===generation)status.textContent="Không tải được chính sách. Hãy tải lại trang.";}
  }
  function message(text) {
    status.textContent = text;
    draftState.textContent = text;
  }
  function showPreview(model, body) {
    if (model.base !== version || !Array.isArray(model.changes)) throw new Error("preview");
    if (!model.changes.length) {
      draftState.textContent = "Chưa có thay đổi so với v" + version;
      return;
    }
    draftState.textContent = model.changes.length + " thay đổi trong bản nháp";
    if (!document.hidden) review.show(model, body);
  }
  async function submit(body, publish) {
    if (busy || fields.disabled || version === null || !navigator.onLine) return;
    if (publish && body !== JSON.stringify(draft())) return edited();
    picker.clear();
    const epoch = generation;
    busy = fields.disabled = true;
    draftState.textContent = publish ? "Đang xuất bản…" : "Đang so sánh…";
    try {
      const response = await fetch(publish ? route : route + "/preview", {
        method: "POST", credentials: "same-origin", cache: "no-store", referrerPolicy: "strict-origin",
        headers: {"Content-Type": "application/json", "X-CSRF-Token": root.dataset.csrf}, body
      });
      if (epoch !== generation) return;
      if (response.status === 409) return message("Phiên bản đã thay đổi. Tải lại trước khi chỉnh sửa.");
      if (response.status === 400) {
        fields.disabled = false;
        draftState.textContent = "Kiểm tra hạn mức, quy tắc trùng và giới hạn 256 mục sau khi gộp.";
        return;
      }
      if (!response.ok) throw new Error("rejected");
      const model = await response.json();
      if (epoch !== generation) return;
      if (publish) render(model);
      else {
        fields.disabled = false;
        showPreview(model, body);
      }
    } catch {
      if (epoch !== generation) return;
      if (publish) message("Chưa xác minh được kết quả. Tải lại chính sách trước khi gửi lại.");
      else {
        fields.disabled = false;
        draftState.textContent = "Chưa xem được thay đổi. Kiểm tra kết nối và phiên đăng nhập.";
      }
    } finally { busy = false; }
  }
  form.addEventListener("submit", event => {
    event.preventDefault();
    if (form.checkValidity()) submit(JSON.stringify(draft()), false);
  });
  byId("add-domain").addEventListener("click", () => {
    const row = addRule("domain");
    if (row) {
      edited();
      row.querySelector("input").focus();
    }
  });
  document.addEventListener("visibilitychange",()=>{if(document.hidden){picker.clear();review.clear();}});
  function pauseEditor() {
    generation++;
    review.clear();
    delivery.watch(0);
    picker.clear();
    fields.disabled = true;
  }
  window.addEventListener("offline",()=>{
    pauseEditor();
    status.textContent="Mất kết nối. Tải lại khi có mạng.";
  });
  window.addEventListener("pagehide",()=>{
    pauseEditor();
    preferredLabels.clear();
    modelData = null;
    sources.clear();
    for (const id of ["scope-title","scope-note","migration-note","scope-differences","review-scope","draft-target","sync-name"])
      byId(id).textContent = "";
    byId("policy-machine").replaceChildren();
    byId("profile-target").replaceChildren();
    form.reset();
    renderNt6(null);
    for (const id of ["apps","domains","schedule"]) byId(id).replaceChildren();
  });
  window.addEventListener("pageshow",event=>{if(event.persisted)load();});
  load();
})();
