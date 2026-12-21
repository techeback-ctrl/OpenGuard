// The server owns the reservation. Codes never enter URLs, storage or the shared device list.
const actions = "[data-pair-child],[data-resume-pair],[data-cancel-device],[data-rename-device]";
const byId = id => document.getElementById(id);

function describeProfile(card, target) {
  const alias = card.querySelector("[data-profile-label]");
  target.replaceChildren();
  if (alias) {
    const name = document.createElement("bdi");
    name.textContent = alias.textContent;
    target.append(name, document.createElement("br"));
  }
  target.append("Mã hồ sơ " + card.dataset.dashboardChild);
}

async function post(root, path, payload) {
  const response = await fetch(path, {
    method: "POST", credentials: "same-origin", cache: "no-store", mode: "same-origin", redirect: "manual",
    headers: {"Content-Type": "application/json", "X-CSRF-Token": root.dataset.csrf},
    body: JSON.stringify(payload)
  });
  if ([401, 403].includes(response.status) || response.type === "opaqueredirect") {
    root.dispatchEvent(new Event("dashboard-denied"));
  }
  if (!response.ok) throw response.status;
  return response.json();
}

function errorText(status, operation) {
  if (status === 400) return "Dùng 1–40 ký tự gồm chữ, số, khoảng trắng hoặc dấu - _ . ' ( ).";
  if (status === 409) {
    if (operation === "name") return "Tên đã dùng hoặc hồ sơ đã đủ thiết bị. Hãy kiểm tra lại danh sách.";
    return "Thiết bị đã ghép nối hoặc đã bị hủy. Hãy kiểm tra lại danh sách.";
  }
  return "Chưa xác nhận được kết quả. Hãy kiểm tra danh sách trước khi thử lại.";
}

const root = byId("dashboard");
const panel = byId("pair-panel"), target = byId("pair-target"), result = byId("pair-result");
const title = byId("device-heading"), form = byId("device-form"), input = byId("device-name");
const save = byId("device-save"), cancel = byId("device-cancel"), done = byId("pair-done");
const step = byId("pair-step"), submit = byId("pair-submit"), consent = byId("pair-consent");
const expiry = byId("pair-expiry");
const ready = () => !root.hidden && root.dataset.pairReady === "true";
const refresh = () => root.dispatchEvent(new Event("dashboard-refresh"));
let current, busy = false, timer;

function controls() {
  const usable = ready() && !busy;
  root.querySelectorAll(actions).forEach(button => { button.disabled = !usable; });
  save.disabled = cancel.disabled = input.disabled = !usable;
  submit.disabled = !usable || !current?.registration || step.hidden || !consent.checked;
}

function message(state, text = "") {
  result.dataset.state = state;
  result.textContent = text;
}

function stopExpiry() {
  clearInterval(timer);
  expiry.textContent = "";
  expiry.hidden = true;
}

function clear() {
  current = null;
  stopExpiry();
  if (panel.open) panel.close();
  panel.hidden = form.hidden = step.hidden = cancel.hidden = done.hidden = true;
  consent.checked = false;
  target.textContent = byId("pair-name").textContent = input.value = "";
  message("idle");
  controls();
}

function pair(view) {
  title.textContent = "Ghép nối thiết bị";
  form.hidden = true;
  step.hidden = false;
  byId("pair-name").textContent = view.name;
  consent.checked = false;
  submit.textContent = "Tạo mã ghép nối";
  done.textContent = "Để sau";
  done.hidden = false;
  message("idle");
  consent.focus();
}

function open(button) {
  if (!ready() || busy || button.disabled) return;
  clear();
  root.querySelectorAll("details.revoke[open]").forEach(section => { section.open = false; });
  const card = button.closest("[data-dashboard-child]");
  const row = button.closest("[data-device],[data-registration]");
  current = {card, child: card.dataset.dashboardChild, device: row?.dataset.device,
    name: row?.querySelector("[data-device-name]").textContent, registration: row?.dataset.registration};
  describeProfile(card, target);
  panel.hidden = false;
  done.textContent = "Đóng";
  panel.showModal();
  if (button.hasAttribute("data-cancel-device")) {
    title.textContent = "Hủy thêm thiết bị?";
    message("confirm", "Xóa “" + current.name + "” khỏi danh sách chờ và vô hiệu hóa mã ghép nối của máy này.");
    cancel.hidden = false;
    done.hidden = false;
    done.focus();
  } else if (current.registration) {
    pair(current);
  } else {
    title.textContent = current.device ? "Đổi tên “" + current.name + "”" : "Thêm thiết bị";
    save.textContent = current.device ? "Lưu tên" : "Lưu và tiếp tục";
    form.hidden = false;
    input.value = current.device && !row.hasAttribute("data-unnamed") ? current.name : "";
    input.focus();
    input.select();
  }
  controls();
}

async function change(operation, path, data, success) {
  if (!ready() || busy || !current) return;
  const attempt = current;
  busy = true;
  controls();
  stopExpiry();
  message("sending", operation === "pair" ? "Đang tạo mã…" : "Đang lưu…");
  try {
    const response = await post(root, path, data);
    if (attempt === current && ready()) success(response, attempt);
    if (operation !== "pair" && ready()) refresh();
  } catch (status) {
    if (attempt !== current) return;
    consent.checked = false;
    message("error", errorText(status, operation));
    if (status === 409) refresh();
  } finally {
    busy = false;
    controls();
  }
}

function nameDevice(event) {
  event.preventDefault();
  if (!current || form.hidden) return;
  const name = input.value.trim().normalize("NFC").replace(/ +/g, " ");
  if (!name) return message("error", "Hãy nhập tên thiết bị.");
  if (current.device) {
    return change("name", "/parent/devices/rename", {device_id: current.device, name}, clear);
  }
  change("name", "/parent/devices", {child_id: current.child, name}, (reply, view) => {
    view.name = name;
    view.registration = reply.registration_id;
    pair(view);
  });
}

function showExpiry(deadline) {
  function tick() {
    const left = Math.ceil((deadline - performance.now()) / 1000);
    if (left <= 0) {
      stopExpiry();
      message("expired", "Mã đã hết hạn. Xác nhận lại để tạo mã mới.");
      consent.checked = false;
      controls();
      return;
    }
    expiry.textContent = "Còn " + Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0");
  }
  expiry.hidden = false;
  timer = setInterval(tick, 1000);
  tick();
}

function issue() {
  if (submit.disabled || !consent.checked || !current?.registration) return;
  // Start before sending. Network latency must not extend the server's ten-minute window.
  const deadline = performance.now() + 600000;
  const data = {child_id: current.child, registration_id: current.registration, consent_confirmation: true};
  change("pair", "/enroll/code", data, reply => {
    if (!/^[A-Z2-9]{8}$/.test(reply.pairing_code)) throw new Error("invalid");
    message("issued", "Mã: " + reply.pairing_code);
    consent.checked = false;
    submit.textContent = "Tạo mã mới";
    done.textContent = "Đóng";
    done.hidden = false;
    showExpiry(deadline);
  });
}

function reconcile() {
  controls();
  if (!current) return;
  const {card, registration} = current;
  if (!card.isConnected) return clear();
  describeProfile(card, target);
  if (!registration || busy) return;
  if (Array.from(card.querySelectorAll("[data-registration]")).some(r => r.dataset.registration === registration)) return;
  const connected = Array.from(card.querySelectorAll("[data-device]")).some(r => r.dataset.device === registration);
  if (!connected) return clear();
  stopExpiry();
  title.textContent = "Đã ghép nối";
  message("idle");
  step.hidden = cancel.hidden = true;
  done.textContent = "Đóng";
  done.hidden = false;
  target.textContent = current.name + " đã sẵn sàng trong danh sách thiết bị.";
  current = null;
  done.focus();
}

export function deviceSetup() {
  root.addEventListener("click", event => {
    const button = event.target.closest(actions);
    if (button) open(button);
  });
  root.addEventListener("dashboard-ready", controls);
  root.addEventListener("dashboard-updated", reconcile);
  panel.addEventListener("cancel", event => { event.preventDefault(); clear(); });
  byId("pair-close").addEventListener("click", clear);
  done.addEventListener("click", clear);
  form.addEventListener("submit", nameDevice);
  consent.addEventListener("change", controls);
  submit.addEventListener("click", issue);
  cancel.addEventListener("click", () => {
    if (!cancel.hidden && current?.registration) {
      change("cancel", "/parent/devices/cancel", {registration_id: current.registration}, clear);
    }
  });
  return {clear};
}
