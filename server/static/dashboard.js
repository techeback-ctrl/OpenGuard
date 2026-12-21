import {deviceSetup} from "/ui/dashboard-assets/device_setup.js";

{
  const root = document.getElementById("dashboard");
  const pairing = deviceSetup();
  const readiness = document.getElementById("pair-readiness");
  const profileDialog = document.getElementById("profile-dialog");
  let ready = false, retired = false;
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
      pairing.clear();
    }
  }, true);
  function suspend() {
    if (retired) return;
    retired = true;
    ready = false;
    readiness.hidden = true;
    root.dataset.pairReady = "false";
    root.hidden = true;
    if (profileDialog?.open) profileDialog.close();
    clearRevocations();
    pairing.clear();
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

  root.addEventListener("dashboard-denied", suspend);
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
    readiness.hidden = true;
    root.dataset.pairReady = "true";
    root.dispatchEvent(new Event("dashboard-ready"));
  }
  initialize();
}
