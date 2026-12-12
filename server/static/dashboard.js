"use strict";
(() => {
  const root = document.getElementById("dashboard");
  if (!root) return;
  const panel = document.getElementById("pair-panel");
  const target = document.getElementById("pair-target");
  const consent = document.getElementById("pair-consent");
  const result = document.getElementById("pair-result");
  const submit = document.getElementById("pair-submit");
  const close = document.getElementById("pair-close");
  const readiness = document.getElementById("pair-readiness");
  const buttons = [...root.querySelectorAll("[data-pair-child]")];
  const revocations = [...root.querySelectorAll("details.revoke")];
  if (!panel || !target || !consent || !result || !submit || !close || !readiness) return;

  let child = null, busy = false, ready = false, epoch = 0, timer;
  function controls() {
    const usable = ready && !root.hidden && !busy;
    buttons.forEach(button => { button.disabled = !usable; });
    submit.disabled = !usable || panel.hidden || !child || !consent.checked;
  }
  function showResult(state, message = "") {
    result.dataset.state = state;
    result.textContent = message;
  }
  function clear() {
    epoch++;
    child = null;
    target.textContent = "";
    panel.hidden = true;
    consent.checked = false;
    showResult("idle");
    clearTimeout(timer);
    controls();
  }
  function clearRevocations(except = null) {
    revocations.forEach(section => {
      if (section === except) return;
      section.open = false;
      section.querySelector("form").reset();
    });
  }
  revocations.forEach(section => {
    section.addEventListener("toggle", () => {
      if (!section.open) section.querySelector("form").reset();
      else {
        clearRevocations(section);
        clear();
      }
    });
  });
  function selectChild(button) {
    if (!ready || root.hidden || busy || button.disabled) return;
    clearRevocations();
    clear();
    child = button.dataset.pairChild;
    const label = button.closest("section").querySelector("h2").textContent;
    target.textContent = label.includes(child) ? label : label + " · Mã hồ sơ " + child;
    panel.hidden = false;
    controls();
    consent.focus();
  }
  async function issue() {
    if (!ready || root.hidden || submit.disabled || !child || busy || !consent.checked) return;
    const attempt = epoch, selected = child;
    busy = true;
    controls();
    showResult("sending", "Đang tạo mã...");
    try {
      const response = await fetch("/enroll/code", {
        method: "POST", credentials: "same-origin", cache: "no-store",
        headers: {"Content-Type":"application/json","X-CSRF-Token":root.dataset.csrf},
        body: JSON.stringify({child_id:selected,consent_confirmation:true})
      });
      if (!response.ok) throw new Error("rejected");
      const value = await response.json();
      if (attempt !== epoch) return;
      if (!/^[A-Z2-9]{8}$/.test(value.pairing_code)) throw new Error("invalid");
      showResult("issued", "Mã: "+value.pairing_code+" · Dùng một lần, tối đa 10 phút.");
      consent.checked = false;
      timer = setTimeout(clear, 600000);
    } catch (_) {
      if (attempt === epoch) {
        consent.checked = false;
        showResult("error", "Không tạo được mã. Kiểm tra phiên đăng nhập.");
      }
    } finally {
      busy = false;
      controls();
    }
  }
  function suspend() {
    ready = false;
    root.dataset.pairReady = "false";
    root.hidden = true;
    clearRevocations();
    clear();
    const alias = root.querySelector("[name=alias]");
    if (alias) alias.value = "";
    root.querySelectorAll("[data-profile-label]").forEach(node => { node.textContent = ""; });
  }

  buttons.forEach(button => button.addEventListener("click", () => selectChild(button)));
  close.addEventListener("click", clear);
  consent.addEventListener("change", controls);
  submit.addEventListener("click", issue);
  window.addEventListener("pagehide", suspend);
  window.addEventListener("pageshow", event => { if (event.persisted) location.reload(); });
  window.addEventListener("offline", suspend);
  window.addEventListener("online", () => location.reload());
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      clear();
      clearRevocations();
    }
  });

  // Publish readiness only after all handlers are attached. The server markup
  // disables pairing by default, including when this asset cannot execute.
  ready = true;
  controls();
  readiness.hidden = true;
  root.dataset.pairReady = "true";
})();
