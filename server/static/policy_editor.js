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
  const route = "/parent/devices/"+encodeURIComponent(root.dataset.device)+"/policy";
  const byId = id => document.getElementById(id);
  const delivery = new PolicyDelivery(route, byId("policy-delivery"));
  let version = null, busy = false, generation = 0;
  const preferredLabels = new Map();
  const picker = new ApplicationPicker(root, route.replace(/\/policy$/, "/app-picker"), addApplication);
  const days = ["Thứ hai","Thứ ba","Thứ tư","Thứ năm","Thứ sáu","Thứ bảy","Chủ nhật"];
  function schedule(bits) {
    const target = byId("schedule"); target.replaceChildren();
    days.forEach((day,index) => {
      const section = document.createElement("details");
      const summary = document.createElement("summary"); summary.textContent = day; section.append(summary);
      const grid = document.createElement("div"); grid.className = "slots";
      for(let slot=0;slot<48;slot++){
        const label = document.createElement("label");
        const input = document.createElement("input"); input.type="checkbox";
        input.dataset.slot=String(index*48+slot); input.checked=bits[index*48+slot]==="1";
        const time = String(Math.floor(slot/2)).padStart(2,"0")+":"+(slot%2?"30":"00");
        label.append(input,document.createTextNode(" "+time)); grid.append(label);
      }
      const bar = document.createElement("div"); bar.className="toolbar";
      for(const allowed of [true,false]){
        const button=document.createElement("button");button.type="button";
        button.textContent=allowed?"Cho phép cả ngày":"Bỏ chọn cả ngày";
        button.addEventListener("click",()=>grid.querySelectorAll("input").forEach(input=>input.checked=allowed));
        bar.append(button);
      }
      section.append(bar,grid);target.append(section);
    });
  }
  function addRule(kind,value={}) {
    const target=byId(kind==="app"?"apps":"domains");
    if(target.children.length>=256)return;
    const row=byId(kind+"-template").content.firstElementChild.cloneNode(true);
    if(kind==="app"){
      const name = row.querySelector("[name=app-name]");
      const label = row.querySelector("[data-app-label]");
      name.value=value.name||"";
      row.querySelector("[name=app-hash]").value=value.sha256||"";
      row.querySelector("[name=app-action]").value=value.action||"block";
      label.textContent=preferredLabels.get(value.sha256) || (value.name||"").replace(/\.exe$/i,"") || "Ứng dụng mới";
      name.addEventListener("input",()=>{label.textContent=name.value.replace(/\.exe$/i,"") || "Ứng dụng mới";});
      row.querySelector("[data-app-details]").open=!value.name;
    }else{
      row.querySelector("[name=domain]").value=value.domain||"";
      row.querySelector("[name=domain-action]").value=value.action||"block";
      row.querySelector("[name=subdomains]").checked=value.include_subdomains!==false;
    }
    row.querySelector("[data-remove]").addEventListener("click",()=>row.remove());
    target.append(row);
    return row;
  }
  function addApplication(identity, label) {
    const existing = Array.from(byId("apps").children)
      .find(row => row.querySelector("[name=app-hash]").value === identity.sha256);
    if (existing) {
      existing.querySelector("[name=app-action]").focus();
      return "Ứng dụng này đã có trong danh sách quy tắc.";
    }
    if (byId("apps").children.length >= 256) return "Đã đạt giới hạn 256 quy tắc ứng dụng.";
    preferredLabels.set(identity.sha256, label);
    const row = addRule("app", {...identity, action: "block"});
    row.querySelector("[name=app-action]").focus();
    return "Đã thêm vào bản nháp. Xuất bản để lưu quy tắc.";
  }
  function renderNt6(catalog) {
    const list=byId("nt6-entries"), label=byId("nt6-version");
    list.replaceChildren();
    label.textContent=catalog?"Danh mục phiên bản "+catalog.version+" · chỉ xem":"Chưa có danh mục trong chính sách này. Chưa thể xác nhận địa chỉ được ưu tiên.";
    if(!catalog)return;
    const names={school:"Cổng trường",child_help:"Thông tin 111",rescue_info:"Thông tin cứu hộ"};
    for(const entry of catalog.entries){
      const item=document.createElement("li");
      const title=document.createElement("strong"), source=document.createElement("small");
      title.textContent=names[entry.category]||"Tài nguyên thiết yếu";
      source.textContent="Nguồn: "+entry.source;
      item.append(title,document.createTextNode(entry.host),source);
      list.append(item);
    }
  }
  function render(model) {
    if(model.device_id!==root.dataset.device||!Number.isSafeInteger(model.version))throw new Error("revision");
    version=model.version;
    const policy=model.policy;
    renderNt6(policy?.safety_constraints?.nt6_catalog ?? model.nt6_catalog);
    byId("weekday").value=policy?policy.quota.weekday_sec:"";
    byId("weekend").value=policy?policy.quota.weekend_sec:"";
    schedule(policy?policy.schedule:"1".repeat(336));
    byId("apps").replaceChildren(); byId("domains").replaceChildren();
    if(policy){
      policy.app_rules.forEach(rule=>addRule("app",rule));
      policy.domain_rules.forEach(rule=>addRule("domain",rule));
    }
    byId("confirm-policy").checked=false;
    fields.disabled=false;
    status.dataset.version=String(version);
    status.textContent=policy?"Đã xuất bản phiên bản "+version+".":"Chưa có chính sách. Nhập hạn mức và xác nhận lịch trước khi xuất bản.";
    delivery.watch(version);
  }
  function draft() {
    const read=(row,name)=>row.querySelector("[name="+name+"]").value;
    return {expected_version:version,
      quota:{weekday_sec:byId("weekday").valueAsNumber,weekend_sec:byId("weekend").valueAsNumber},
      schedule:[...document.querySelectorAll("[data-slot]")].map(input=>input.checked?"1":"0").join(""),
      app_rules:[...byId("apps").children].map(row=>({name:read(row,"app-name"),sha256:read(row,"app-hash"),action:read(row,"app-action")})),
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
  form.addEventListener("submit",async event=>{
    event.preventDefault();
    if(busy||fields.disabled||version===null||!form.checkValidity())return;
    picker.clear();
    delivery.watch(0);
    const value=draft(),epoch=generation;busy=true;fields.disabled=true;
    status.textContent="Đang xuất bản...";
    try{
      const response=await fetch(route,{method:"POST",credentials:"same-origin",cache:"no-store",
        headers:{"Content-Type":"application/json","X-CSRF-Token":root.dataset.csrf},body:JSON.stringify(value)});
      if(epoch!==generation)return;
      if(response.status===409){status.textContent="Phiên bản đã thay đổi. Tải lại trước khi chỉnh sửa.";return;}
      if(response.status===400){fields.disabled=false;delivery.watch(version);status.textContent="Cấu hình không hợp lệ. Kiểm tra từng trường.";return;}
      if(!response.ok)throw new Error("rejected");
      const model=await response.json();
      if(epoch===generation)render(model);
    }catch(_){if(epoch===generation)status.textContent="Chưa xác minh được kết quả. Tải lại chính sách trước khi gửi lại.";}
    finally{busy=false;}
  });
  byId("add-app").addEventListener("click",()=>addRule("app"));
  byId("add-domain").addEventListener("click",()=>addRule("domain"));
  form.addEventListener("invalid", event => {
    const details = event.target.closest("[data-app-details]");
    if (details) details.open = true;
  }, true);
  document.addEventListener("visibilitychange",()=>{if(document.hidden)picker.clear();});
  function pauseEditor() {
    generation++;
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
    form.reset();
    renderNt6(null);
    for (const id of ["apps","domains","schedule"]) byId(id).replaceChildren();
  });
  window.addEventListener("pageshow",event=>{if(event.persisted)load();});
  load();
})();
