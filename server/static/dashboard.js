"use strict";
(() => {
  const root = document.getElementById("dashboard");
  if (!root) return;
  const panel = document.getElementById("pair-panel");
  const consent = document.getElementById("pair-consent");
  const result = document.getElementById("pair-result");
  const submit = document.getElementById("pair-submit");
  let child = null, busy = false, epoch = 0, timer;
  function clear() {
    epoch++; child = null; panel.hidden = true; consent.checked = false;
    result.textContent = ""; clearTimeout(timer);
  }
  document.querySelectorAll("[data-pair-child]").forEach(button => {
    button.addEventListener("click", () => {
      if (busy) return;
      clear(); child = button.dataset.pairChild; panel.hidden = false;
      consent.focus();
    });
  });
  document.getElementById("pair-close").addEventListener("click", clear);
  submit.addEventListener("click", async () => {
    if (!child || busy || !consent.checked) return;
    const attempt = epoch; busy = true; submit.disabled = true;
    result.textContent = "Đang tạo mã...";
    try {
      const response = await fetch("/enroll/code", {method:"POST", credentials:"same-origin",cache:"no-store",
        headers:{"Content-Type":"application/json","X-CSRF-Token":root.dataset.csrf},
        body:JSON.stringify({child_id:child,consent_confirmation:true})});
      if (!response.ok) throw new Error("rejected");
      const value = await response.json();
      if (attempt!==epoch) return;
      if (!/^[A-Z2-9]{8}$/.test(value.pairing_code)) throw new Error("invalid");
      result.textContent = "Mã: "+value.pairing_code+" · Dùng một lần, tối đa 10 phút.";
      timer = setTimeout(clear, 600000);
      consent.checked = false;
    } catch (_) {
      if (attempt===epoch) result.textContent = "Không tạo được mã. Kiểm tra phiên đăng nhập.";
    } finally { busy = false; submit.disabled = false; }
  });
  window.addEventListener("pagehide",()=>{clear();root.hidden=true;});
  window.addEventListener("pageshow",event=>{if(event.persisted)location.reload();});
  window.addEventListener("offline",()=>{clear();root.hidden=true;});
  window.addEventListener("online",()=>location.reload());
  document.addEventListener("visibilitychange",()=>{if(document.hidden)clear();});
})();
