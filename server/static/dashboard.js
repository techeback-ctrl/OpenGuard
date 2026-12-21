"use strict";
{
  const root = document.getElementById("dashboard");
  const panel = document.getElementById("pair-panel");
  const target = document.getElementById("pair-target");
  const consent = document.getElementById("pair-consent");
  const result = document.getElementById("pair-result");
  const submit = document.getElementById("pair-submit");
  const close = document.getElementById("pair-close");
  const readiness = document.getElementById("pair-readiness");
  const profileDialog = document.getElementById("profile-dialog");
  const buttons = () => root.querySelectorAll("[data-pair-child]");

  let child = null, busy = false, ready = false, retired = false, epoch = 0, timer;
  if (profileDialog) {
    const addProfile = document.getElementById("add-profile");
    const profileForm = profileDialog.querySelector("form");
    profileForm.addEventListener("submit", () => { profileForm.action = "/parent/children#profiles"; });
    addProfile.addEventListener("click", () => {
      if (ready && !root.hidden && !profileDialog.open) profileDialog.showModal();
    });
    document.getElementById("close-profile").addEventListener("click", () => profileDialog.close());
    profileDialog.addEventListener("close", () => {
      profileForm.reset();
      if (ready && !root.hidden) addProfile.focus();
    });
  }

  function controls() {
    const usable = ready && !root.hidden && !busy;
    buttons().forEach(button => { button.disabled = !usable; });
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
    root.querySelectorAll("details.revoke").forEach(section => {
      if (section === except) return;
      section.open = false;
      section.querySelector("form").reset();
    });
  }
  root.addEventListener("toggle", event => {
    const section = event.target;
    if (!section.matches("details.revoke")) return;
    if (!section.open) section.querySelector("form").reset();
    else {
      clearRevocations(section);
      clear();
    }
  }, true);
  function selectChild(button) {
    if (!ready || root.hidden || busy || button.disabled) return;
    clearRevocations();
    clear();
    child = button.dataset.pairChild;
    const label = button.closest("section").querySelector("[data-profile-label]");
    if (label) {
      const name = document.createElement("bdi");
      name.textContent = label.textContent;
      target.append(name, document.createElement("br"));
    }
    target.append("Mã hồ sơ " + child);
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
      if (response.status === 401 || response.status === 403) {
        suspend();
        return;
      }
      if (attempt !== epoch) return;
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
    if (retired) return;
    retired = true;
    ready = false;
    readiness.hidden = true;
    root.dataset.pairReady = "false";
    root.hidden = true;
    if (profileDialog?.open) profileDialog.close();
    clearRevocations();
    clear();
    delete root.dataset.csrf;
    root.querySelectorAll("input").forEach(input => {
      input.disabled = true;
      input.value = input.defaultValue = "";
    });
    root.querySelectorAll("[data-profile-label],.identifier").forEach(node => { node.textContent = ""; });
    root.replaceChildren();
    document.getElementById("dashboard-paused").hidden = false;
    root.dispatchEvent(new Event("dashboard-suspended"));
  }
  let refreshing = false;
  function resume() {
    // A different parent can now have a valid cookie in this browser.
    if (!retired || document.hidden || !navigator.onLine || refreshing) return;
    refreshing = true;
    location.replace("/ui/parent");
  }

  root.addEventListener("click", event => {
    const button = event.target.closest("[data-pair-child]");
    if (button) selectChild(button);
  });
  root.addEventListener("dashboard-updated", () => {
    if (child && !Array.from(buttons()).some(button => button.dataset.pairChild === child)) clear();
    else controls();
  });
  root.addEventListener("dashboard-denied", suspend);
  close.addEventListener("click", clear);
  consent.addEventListener("change", controls);
  submit.addEventListener("click", issue);
  window.addEventListener("pagehide", suspend);
  window.addEventListener("pageshow", event => {
    if (event.persisted) resume();
  });
  window.addEventListener("offline", suspend);
  window.addEventListener("online", resume);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) suspend();
    else resume();
  });

  async function initialize() {
    if (document.hidden || !navigator.onLine) return suspend();
    // The account may have changed while this script was loading.
    try {
      const response = await fetch("/ui/parent", {
        method: "HEAD", credentials: "same-origin", cache: "no-store", redirect: "error",
        headers: {"X-CSRF-Token": root.dataset.csrf}
      });
      if (response.status !== 204 || retired || document.hidden || !navigator.onLine) return suspend();
    } catch (_) {
      return suspend();
    }
    ready = true;
    root.hidden = false;
    controls();
    readiness.hidden = true;
    root.dataset.pairReady = "true";
    root.dispatchEvent(new Event("dashboard-ready"));
  }
  initialize();
}
